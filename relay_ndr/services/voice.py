"""Single-conversation voice leg. No phone numbers or credentials enter workflow history."""

from datetime import datetime, timedelta
from typing import TYPE_CHECKING
from uuid import UUID, uuid5
from zoneinfo import ZoneInfo

from pydantic import AwareDatetime, Field, SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from relay_ndr.integrations.voice import Infobip, Prompt, SimulatedVoice, VoiceProvider
from relay_ndr.persistence.chat import Conversation, EvaluationChat, WorkflowDecision
from relay_ndr.persistence.ndr import NdrEvent

if TYPE_CHECKING:
    from relay_ndr.services.conversations import ConversationService

PROMPTS = {
    "en": Prompt("en", "Hello, this is Relay N D R. Please choose a new delivery time in the app."),
    "hi": Prompt("hi", "नमस्ते। यह रिले एन डी आर है। कृपया ऐप में डिलीवरी का नया समय चुनें।"),
    "hinglish": Prompt(
        "hinglish", "Namaste, Relay N D R se reminder hai. App mein delivery ka naya time chuniye."
    ),
    "ta": Prompt("ta", "வணக்கம். இது ரிலே என் டி ஆர். செயலியில் புதிய விநியோக நேரத்தைத் தேர்வு செய்யுங்கள்."),
}
IST = ZoneInfo("Asia/Kolkata")
TRIAL_SOURCE = "voice-trial"
RESERVED = "voice_reserved"
PENDING = {RESERVED, "voice_pending", "voice_uncertain"}


class TrialSettings(BaseSettings):
    """Private process environment only. Never sourced from evaluator or browser inputs."""

    model_config = SettingsConfigDict(env_prefix="RELAY_INFOBIP_", hide_input_in_errors=True)
    voice_enabled: bool = False
    max_calls: int = Field(default=0, ge=0, le=2)
    # Both preflight attempts count. A fresh DB cannot reclaim the allowance.
    previous_attempts: int = Field(default=2, ge=0, le=2)
    expires_at: AwareDatetime
    consent_until: AwareDatetime
    consent_chat: UUID
    base_url: str
    api_key: SecretStr
    from_number: SecretStr
    test_to_number: SecretStr


def message_id(chat_id: UUID) -> UUID:
    return uuid5(chat_id, "voice-reminder-v1")


class VoiceReminders:
    def __init__(self, provider: VoiceProvider, trial: TrialSettings | None = None):
        if trial is None and type(provider) is not SimulatedVoice:
            raise ValueError("A trial grant is required")
        self.provider = provider
        self.trial = trial

    def permitted(self, row: Conversation, now: datetime) -> bool:
        cfg = self.trial
        return bool(
            cfg
            and cfg.voice_enabled
            and row.source == TRIAL_SOURCE
            and row.id == cfg.consent_chat
            and now + timedelta(minutes=1) < min(cfg.expires_at, cfg.consent_until)
            and now.astimezone(IST).weekday() != 6
        )

    def reserve(self, service: "ConversationService", db: Session, row: Conversation) -> bool:
        """Part of the existing reminder transaction. Only its winner can dispatch."""
        cfg = self.trial
        if cfg is None:
            if row.source.startswith("review-") and row.language in PROMPTS:
                outcome = self.provider.send(message_id(row.id), PROMPTS[row.language])
                service.record(db, row, outcome, PROMPTS[row.language].text)
            return False
        if row.source != TRIAL_SOURCE or row.id != cfg.consent_chat:
            return False
        if db.get(EvaluationChat, row.id):
            return False
        event = db.get_one(NdrEvent, (row.source, row.ndr_id))
        if not (
            self.permitted(row, service.clock())
            and event.awb.startswith("SYNTHETIC-")
            and row.language == "en"
            and not row.taken_over_at
            and not row.operation
        ):
            service.record(db, row, "voice_unavailable", "no_response")
            return False
        # Serialize the global lifetime budget across workers. Never recycle a reservation.
        db.execute(select(func.pg_advisory_xact_lock(742032)))
        attempts = select(WorkflowDecision.chat_id).where(WorkflowDecision.outcome == RESERVED)
        used = db.scalar(select(func.count()).select_from(attempts.subquery()))
        if used + cfg.previous_attempts >= cfg.max_calls or db.scalar(
            attempts.where(WorkflowDecision.chat_id == row.id)
        ):
            service.record(db, row, "voice_budget_exhausted", "no_response")
            return False
        service.record(db, row, RESERVED, "no_response")
        return True

    def dispatch(self, service: "ConversationService", chat_id: UUID, version: int) -> None:
        # The reservation is durable. Hold the same contact lock as STOP through the bounded POST.
        with Session(service.engine) as db, db.begin():
            row, contact = service._locked(db, chat_id)
            previous = self.latest(db, chat_id)
            if not previous or previous.outcome != RESERVED:
                return
            now = service.clock()
            if (
                not self.permitted(row, now)
                or contact.stopped
                or row.version != version
                or row.stage != "open"
                or not row.reminded
                or row.answered
                or row.taken_over_at
                or row.operation
                or not row.deadline
                or now >= row.deadline
                or row.language != "en"
                or db.get(EvaluationChat, chat_id)
            ):
                state = "voice_suppressed"
            else:
                try:
                    state = self.provider.send(message_id(chat_id), PROMPTS[row.language])
                except Exception:
                    state = "voice_uncertain"
            service.record(db, row, state, "no_response")

    @staticmethod
    def latest(db: Session, chat_id: UUID) -> WorkflowDecision | None:
        return db.scalar(
            select(WorkflowDecision)
            .where(
                WorkflowDecision.chat_id == chat_id,
                WorkflowDecision.outcome.startswith("voice_", autoescape=True),
            )
            .order_by(WorkflowDecision.id.desc())
            .limit(1)
        )

    def reconcile(self, service: "ConversationService") -> None:
        """Bounded, filtered GET only. No contact, write-back or repeat send on a missing report."""
        if not self.trial:
            return
        chat_id = self.trial.consent_chat
        with Session(service.engine) as db, db.begin():
            row = db.get(Conversation, chat_id)
            if not row or row.source != TRIAL_SOURCE or db.get(EvaluationChat, chat_id):
                return
            db.execute(select(func.pg_advisory_xact_lock(func.hashtext(str(chat_id)))))
            last = self.latest(db, chat_id)
            now = service.clock()
            if not last or last.outcome not in PENDING or now - last.at < timedelta(seconds=10):
                return
            started = db.scalar(
                select(WorkflowDecision.at).where(
                    WorkflowDecision.chat_id == chat_id, WorkflowDecision.outcome == RESERVED
                )
            )
            if not started or now - started > timedelta(minutes=3):
                state = "voice_unresolved"
            else:
                try:
                    state = self.provider.report(message_id(chat_id))
                except Exception:
                    state = "voice_uncertain"
            service.record(db, row, state, "no_response")


def trial_cycle(service: "ConversationService", cfg: TrialSettings) -> None:
    """One private scheduler iteration for an explicitly bound synthetic chat only."""
    if not cfg.voice_enabled:
        return
    with Session(service.engine) as db:
        row = db.get(Conversation, cfg.consent_chat)
        if not row or row.source != TRIAL_SOURCE or db.get(EvaluationChat, row.id):
            return
    try:
        provider = Infobip(cfg.base_url, cfg.api_key, cfg.from_number, cfg.test_to_number)
    except ValueError:
        service.tick(cfg.consent_chat)
        return
    voice = VoiceReminders(provider, cfg)
    service.tick(cfg.consent_chat, voice=voice)
    voice.reconcile(service)
