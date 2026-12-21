"""Opt-in evaluator routes. An authorized TMS resolver must be supplied by the deployment."""

from collections.abc import Callable
from dataclasses import dataclass
from threading import Lock
from time import monotonic, sleep
from typing import Annotated
from uuid import UUID, uuid4

from fastapi import APIRouter, Header, HTTPException
from pydantic import BaseModel, Field, SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict
from sqlalchemy.orm import Session

from relay_ndr.domain.chat import BrandPolicy, Language
from relay_ndr.domain.chat_copy import say
from relay_ndr.domain.recovery import TERMINAL, State, WriteAdapter
from relay_ndr.persistence.chat import Conversation
from relay_ndr.services.conversations import ConversationService, RetryTurn
from relay_ndr.services.writeback import advance


class EvalSettings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_prefix="RELAY_", extra="ignore")
    eval_enabled: bool = False


@dataclass(frozen=True)
class EvaluationShipment:
    source: str
    ndr_id: str
    contact_ref: UUID
    reason: str
    language: Language
    policy: BrandPolicy
    writer: WriteAdapter


@dataclass(frozen=True)
class Binding:
    chat_id: UUID
    writer: WriteAdapter
    expires: float


class EvaluationRuntime:
    def __init__(
        self, service: ConversationService, resolve: Callable[[str, SecretStr], EvaluationShipment]
    ):
        self.service = service
        self.resolve = resolve
        self.sessions: dict[UUID, Binding] = {}
        self.lock = Lock()

    def open(self, awb: str, key: SecretStr) -> tuple[UUID, list[str]]:
        shipment = self.resolve(awb, key)
        with self.lock:
            self.sessions = {k: b for k, b in self.sessions.items() if b.expires > monotonic()}
            if len(self.sessions) >= 1024:
                raise HTTPException(503, "Evaluation capacity reached")
            chat_id, msg = self.service.start(
                shipment.source,
                shipment.ndr_id,
                shipment.contact_ref,
                shipment.reason,
                shipment.language,
                shipment.policy,
            )
            session_id = uuid4()
            self.sessions[session_id] = Binding(chat_id, shipment.writer, monotonic() + 3600)
        return session_id, msg

    def reply(self, session_id: UUID, delivery_id: UUID, text: str) -> list[str]:
        with self.lock:
            binding = self.sessions.get(session_id)
            if not binding or binding.expires <= monotonic():
                self.sessions.pop(session_id, None)
                raise HTTPException(404, "Evaluation session unavailable")
        try:
            messages = self.service.receive(binding.chat_id, delivery_id, text)
        except RetryTurn:
            raise HTTPException(409, "Retry the turn") from None
        except ValueError:
            raise HTTPException(409, "Turn rejected") from None
        with Session(self.service.engine) as db:
            row = db.get_one(Conversation, binding.chat_id)
            operation, stage, language = row.operation, row.stage, row.language
        if stage == "optout_pending":
            raise HTTPException(503, "Opt-out pending reconciliation")
        if operation is not None:
            deadline = monotonic() + 12
            while monotonic() < deadline:
                state = advance(self.service.engine, operation, binding.writer)
                if state is State.VERIFIED:
                    notice = self.service.verified_update(binding.chat_id)
                    # A repeated confirmation gets the same verified response.
                    if not notice and stage == "verified" and messages == [say("queued", language)]:
                        notice = [say("verified", language)]
                    messages += notice
                    break
                if state in TERMINAL:
                    raise HTTPException(409, "Write requires review")
                if state != State.CHECK:
                    sleep(0.25)
            else:
                raise HTTPException(503, "Verification pending")
        return messages


class OpenRequest(BaseModel):
    awb: str = Field(min_length=1, max_length=200)
    tms_api_key: SecretStr = Field(min_length=1)


class Message(BaseModel):
    text: str = Field(min_length=1, max_length=2000)


class Replies(BaseModel):
    messages: list[Message]


class Opened(Replies):
    conversation_id: UUID


def evaluation_router(runtime: EvaluationRuntime | None) -> APIRouter:
    router = APIRouter(prefix="/api/eval/conversations")

    def configured() -> EvaluationRuntime:
        if runtime is None:
            raise HTTPException(503, "Authorized evaluation adapter unavailable")
        return runtime

    @router.post("")
    def start(body: OpenRequest) -> Opened:
        identity, messages = configured().open(body.awb, body.tms_api_key)
        return Opened(conversation_id=identity, messages=[Message(text=m) for m in messages])

    @router.post("/{id}/messages")
    def reply(
        id: UUID, body: Message, idempotency_key: Annotated[UUID | None, Header()] = None
    ) -> Replies:
        messages = configured().reply(id, idempotency_key or uuid4(), body.text)
        return Replies(messages=[Message(text=m) for m in messages])

    return router
