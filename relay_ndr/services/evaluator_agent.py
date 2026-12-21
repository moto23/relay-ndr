"""Opt-in evaluator inference. The cumulative ceiling belongs to this database."""

import json
import logging
from datetime import timedelta
from uuid import UUID, uuid4

from pydantic import Field, SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict
from sqlalchemy import Engine, func, select
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from relay_ndr.core.config import Settings
from relay_ndr.domain.chat import Agent, Interpretation, Language
from relay_ndr.integrations.inference_usage import capture_usage
from relay_ndr.integrations.recovery_agent import (
    AgentSettings,
    AgentUnavailable,
    DisabledAgent,
    GroqAgent,
)
from relay_ndr.persistence.database import create_db_engine
from relay_ndr.persistence.inference import InferenceAttempt

logger = logging.getLogger(__name__)
MODEL = "openai/gpt-oss-20b"


class InferenceSettings(BaseSettings):
    model_config = SettingsConfigDict(
        env_prefix="RELAY_EVAL_GROQ_",
        extra="ignore",
        hide_input_in_errors=True,
        env_ignore_empty=True,
    )
    enabled: bool = False
    api_key: SecretStr | None = Field(default=None, min_length=1)
    max_starts: int = Field(default=0, ge=0, le=100)
    spacing_seconds: int = Field(default=16, ge=16, le=3600)


def evaluator_agent(engine: Engine, config: InferenceSettings | None = None) -> Agent:
    config = config or InferenceSettings()
    if not config.enabled:
        return DisabledAgent()
    if not config.api_key or not config.max_starts:
        raise ValueError("Evaluator Groq requires a dedicated credential and positive ceiling")
    settings = AgentSettings(_env_file=None, groq_api_key=config.api_key, groq_model=MODEL)
    return BudgetedGroq(engine, config, GroqAgent(settings))


class BudgetedGroq:
    def __init__(self, engine: Engine, config: InferenceSettings, provider: GroqAgent):
        self.engine = engine
        self.config = config
        self.provider = provider

    def reserve(self) -> UUID:
        with Session(self.engine) as db, db.begin():
            # Serialize admission only. Release the lock before any HTTP work.
            db.execute(select(func.pg_advisory_xact_lock(751130)))
            total = db.scalar(select(func.count()).select_from(InferenceAttempt))
            if total >= self.config.max_starts:
                raise AgentUnavailable("budget exhausted")
            latest = db.scalar(
                select(InferenceAttempt).order_by(InferenceAttempt.started.desc()).limit(1)
            )
            now = db.scalar(select(func.clock_timestamp()))
            if latest:
                interval = self.config.spacing_seconds
                if latest.outcome != "validated":
                    interval = max(interval, 60)
                if now < latest.started + timedelta(seconds=interval):
                    raise AgentUnavailable("provider cooling down")
            key = uuid4()
            db.add(InferenceAttempt(id=key, started=now, outcome="reserved"))
            return key

    def interpret(self, *, masked: str, stage: str, language: Language) -> Interpretation:
        try:
            key = self.reserve()
        except SQLAlchemyError:
            raise AgentUnavailable("budget unavailable") from None
        outcome = "unknown"
        with capture_usage() as attempts:
            try:
                result = self.provider.interpret(masked=masked, stage=stage, language=language)
                outcome = "validated"
                return result
            except AgentUnavailable as exc:
                outcome = exc.category
                raise
            finally:
                try:
                    with Session(self.engine) as db, db.begin():
                        row = db.get_one(InferenceAttempt, key)
                        row.outcome = outcome
                        if attempts:
                            row.input_tokens = attempts[0].input_tokens
                            row.output_tokens = attempts[0].output_tokens
                except SQLAlchemyError:
                    logger.warning("inference_meter_unavailable")


def summary(engine: Engine) -> dict:
    with Session(engine) as db:
        rows = db.execute(
            select(
                InferenceAttempt.outcome,
                func.count(),
                func.count(InferenceAttempt.input_tokens),
                func.sum(InferenceAttempt.input_tokens),
                func.sum(InferenceAttempt.output_tokens),
            ).group_by(InferenceAttempt.outcome)
        ).all()
    inputs = sum(row[3] or 0 for row in rows)
    outputs = sum(row[4] or 0 for row in rows)
    unknown = sum(row[1] - row[2] for row in rows)
    metered = (inputs * 17 + outputs * 36) / 100_000_000
    return dict(
        model=MODEL,
        starts=sum(row[1] for row in rows),
        outcomes={row[0]: row[1] for row in rows},
        unmetered=unknown,
        input_tokens=inputs,
        output_tokens=outputs,
        metered_usd=metered,
        estimated_total_usd=None if unknown else metered,
    )


if __name__ == "__main__":
    engine = create_db_engine(Settings())
    try:
        print(json.dumps(summary(engine)))
    finally:
        engine.dispose()
