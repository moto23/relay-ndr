"""Opt-in evaluator inference. The cumulative ceiling belongs to this database."""

import json
import logging
from collections import Counter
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
    MODEL,
    ROUTER_PRICES,
    AgentSettings,
    AgentUnavailable,
    DisabledAgent,
    FallbackAgent,
    GroqAgent,
    OpenRouterAgent,
    StructuredAgent,
)
from relay_ndr.persistence.database import create_db_engine
from relay_ndr.persistence.inference import InferenceAttempt

logger = logging.getLogger(__name__)
PRICES = {"groq": (0.17, 0.36), "openrouter": ROUTER_PRICES}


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


class RouterSettings(InferenceSettings):
    model_config = SettingsConfigDict(env_prefix="RELAY_EVAL_OPENROUTER_")


class SpendingSettings(BaseSettings):
    model_config = SettingsConfigDict(env_prefix="RELAY_EVAL_", env_ignore_empty=True)
    max_total_starts: int | None = Field(default=None, ge=0, le=200)


def evaluator_agent(
    engine: Engine, config: InferenceSettings | None = None, router: RouterSettings | None = None
) -> Agent:
    config = config or InferenceSettings()
    if not config.enabled:
        return DisabledAgent()
    if not config.api_key or not config.max_starts:
        raise ValueError("Evaluator Groq requires a dedicated credential and positive ceiling")
    settings = AgentSettings(_env_file=None, groq_api_key=config.api_key, groq_model=MODEL)
    router = router or RouterSettings()
    ceiling = SpendingSettings().max_total_starts
    if ceiling is None:
        ceiling = config.max_starts + (router.max_starts if router.enabled else 0)
    primary = BudgetedAgent(engine, config, GroqAgent(settings), ceiling)
    if not router.enabled:
        return primary
    if not router.api_key or not router.max_starts or router.api_key == config.api_key:
        raise ValueError("OpenRouter requires a separate credential and positive ceiling")
    return FallbackAgent(
        primary, BudgetedAgent(engine, router, OpenRouterAgent(router.api_key), ceiling)
    )


class BudgetedAgent:
    def __init__(
        self, engine: Engine, config: InferenceSettings, provider: StructuredAgent, ceiling: int
    ):
        self.engine = engine
        self.config = config
        self.provider = provider
        self.ceiling = ceiling

    def reserve(self) -> UUID:
        with Session(self.engine) as db, db.begin():
            # Serialize admission only. Release the lock before any HTTP work.
            db.execute(select(func.pg_advisory_xact_lock(751130)))
            scope = InferenceAttempt.provider == self.provider.provider
            total, starts = db.execute(
                select(func.count(), func.count().filter(scope)).select_from(InferenceAttempt)
            ).one()
            if total >= self.ceiling:
                raise AgentUnavailable("overall budget exhausted")
            latest = db.scalar(
                select(InferenceAttempt)
                .where(scope)
                .order_by(InferenceAttempt.started.desc())
                .limit(1)
            )
            now = db.scalar(select(func.clock_timestamp()))
            if latest:
                interval = self.config.spacing_seconds
                if latest.outcome != "validated":
                    interval = max(interval, 60)
                cooling = (
                    latest.cooldown_until and now < latest.cooldown_until
                ) or now < latest.started + timedelta(seconds=interval)
                if starts >= self.config.max_starts or cooling:
                    # Deny failover after permanent, in-flight or unclassified outcomes.
                    if latest.outcome not in {"validated", "quota", "transient", "timeout"}:
                        raise AgentUnavailable("provider blocked")
                    if starts >= self.config.max_starts:
                        raise AgentUnavailable("provider budget exhausted", category="quota")
                    raise AgentUnavailable("provider cooling down", category="transient")
            key = uuid4()
            db.add(
                InferenceAttempt(
                    id=key, provider=self.provider.provider, started=now, outcome="reserved"
                )
            )
            return key

    def interpret(self, *, masked: str, stage: str, language: Language) -> Interpretation:
        try:
            key = self.reserve()
        except SQLAlchemyError:
            raise AgentUnavailable("budget unavailable") from None
        outcome = "unknown"
        cooldown = 0.0
        with capture_usage() as attempts:
            try:
                result = self.provider.interpret(masked=masked, stage=stage, language=language)
                outcome = "validated"
                return result
            except AgentUnavailable as exc:
                outcome = exc.category
                cooldown = exc.cooldown
                raise
            finally:
                try:
                    with Session(self.engine) as db, db.begin():
                        row = db.get_one(InferenceAttempt, key)
                        row.outcome = outcome
                        if cooldown:
                            row.cooldown_until = db.scalar(
                                select(func.clock_timestamp())
                            ) + timedelta(seconds=min(cooldown, 31536000))
                        if attempts and attempts[0].latency_ms is not None:
                            row.latency_ms = round(attempts[0].latency_ms)
                        if attempts:
                            row.input_tokens = attempts[0].input_tokens
                            row.output_tokens = attempts[0].output_tokens
                except SQLAlchemyError:
                    logger.warning("inference_meter_unavailable")


def summary(engine: Engine) -> dict:
    with Session(engine) as db:
        rows = db.scalars(select(InferenceAttempt)).all()
    # The two cumulative ceilings bound this table to at most 200 rows.
    providers = {}
    for name, (price_in, price_out) in PRICES.items():
        calls = [row for row in rows if row.provider == name]
        latencies = [row.latency_ms for row in calls if row.latency_ms is not None]
        inputs = sum(row.input_tokens or 0 for row in calls)
        outputs = sum(row.output_tokens or 0 for row in calls)
        providers[name] = dict(
            starts=len(calls),
            outcomes=Counter(row.outcome for row in calls),
            input_tokens=inputs,
            output_tokens=outputs,
            mean_latency_ms=sum(latencies) / len(latencies) if latencies else None,
            metered_usd=(inputs * price_in + outputs * price_out) / 1e6,
        )
    unknown = sum(row.input_tokens is None or row.output_tokens is None for row in rows)
    metered = sum(p["metered_usd"] for p in providers.values())
    return dict(
        model=MODEL,
        providers=providers,
        starts=len(rows),
        outcomes=Counter(row.outcome for row in rows),
        unmetered=unknown,
        input_tokens=sum(p["input_tokens"] for p in providers.values()),
        output_tokens=sum(p["output_tokens"] for p in providers.values()),
        metered_usd=metered,
        estimated_total_usd=None if unknown else metered,
    )


if __name__ == "__main__":
    engine = create_db_engine(Settings())
    try:
        print(json.dumps(summary(engine)))
    finally:
        engine.dispose()
