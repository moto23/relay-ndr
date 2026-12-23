"""Opt-in evaluator routes. The session owns the credential-bound adapter."""

import asyncio
from collections.abc import Callable
from dataclasses import dataclass, field
from datetime import timedelta
from threading import Lock
from time import monotonic, sleep
from typing import Annotated
from uuid import UUID, uuid4

from fastapi import APIRouter, Header, HTTPException, Request
from pydantic import BaseModel, Field, SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict
from sqlalchemy import Engine, select
from sqlalchemy.orm import Session

from relay_ndr.domain.chat import BrandPolicy, Language
from relay_ndr.domain.chat_copy import say
from relay_ndr.domain.recovery import TERMINAL, State, WriteAdapter
from relay_ndr.integrations.dellivery import Dellivery
from relay_ndr.integrations.tms import TmsReadError
from relay_ndr.persistence.chat import Contact, Conversation, EvaluationChat
from relay_ndr.persistence.ledger import LedgerEntry
from relay_ndr.persistence.ndr import store_page
from relay_ndr.services.conversations import REASONS, ConversationService, RetryTurn
from relay_ndr.services.dellivery import BrandSettings, ShipmentWriter
from relay_ndr.services.evaluator_agent import evaluator_agent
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
    serviceable: Callable[[str], bool] | None = None
    address: dict[str, str] | None = field(default=None, repr=False)


@dataclass(frozen=True)
class Binding:
    chat_id: UUID
    writer: WriteAdapter
    expires: float
    serviceable: Callable[[str], bool] | None
    address: dict[str, str] | None = field(default=None, repr=False)


class EvaluationRuntime:
    def __init__(
        self, service: ConversationService, resolve: Callable[[str, SecretStr], EvaluationShipment]
    ):
        self.service = service
        self.resolve = resolve
        self.sessions: dict[UUID, Binding] = {}
        self.lock = Lock()

    def active_bindings(self) -> dict[UUID, Binding]:
        with self.lock:
            now = monotonic()
            self.sessions = {k: b for k, b in self.sessions.items() if b.expires > now}
            return {b.chat_id: b for b in self.sessions.values()}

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
                evaluation=True,
            )
            session_id = uuid4()
            self.sessions[session_id] = Binding(
                chat_id, shipment.writer, monotonic() + 3600, shipment.serviceable, shipment.address
            )
        return session_id, msg

    def reply(self, session_id: UUID, delivery_id: UUID, text: str) -> list[str]:
        with self.lock:
            binding = self.sessions.get(session_id)
            if not binding or binding.expires <= monotonic():
                self.sessions.pop(session_id, None)
                raise HTTPException(404, "Evaluation session unavailable")
        try:
            messages = self.service.receive(
                binding.chat_id,
                delivery_id,
                text,
                serviceable_lookup=binding.serviceable,
                existing_address=binding.address,
            )
        except RetryTurn:
            raise HTTPException(409, "Retry the turn") from None
        except ValueError:
            raise HTTPException(409, "Turn rejected") from None
        with Session(self.service.engine) as db:
            row = db.get_one(Conversation, binding.chat_id)
            operation, stage, language = row.operation, row.stage, row.language
        if stage in {"handoff", "human", "optout_review"}:
            return messages
        if stage == "optout_pending":
            # Resolve the blocker first. The existing claim logic rejects suppressed
            # unsent work, and a possibly applied write can only be read back.
            if operation is not None:
                advance(self.service.engine, operation, binding.writer)
            self.service.retry_optout(binding.chat_id)
            with Session(self.service.engine) as db:
                current = db.get_one(Conversation, binding.chat_id)
                if current.stage != "stopped" or current.operation is None:
                    raise HTTPException(503, "Opt-out pending reconciliation")
                operation = current.operation
            messages = []
        if operation is not None:
            deadline = monotonic() + 12
            while monotonic() < deadline:
                state = advance(self.service.engine, operation, binding.writer)
                if state is State.VERIFIED:
                    notice = self.service.verified_update(binding.chat_id)
                    # A repeated confirmation gets the same verified response.
                    if not notice and messages == [say("queued", language)]:
                        with Session(self.service.engine) as db:
                            current = db.get_one(Conversation, binding.chat_id)
                            if db.get_one(Contact, (current.source, current.contact_ref)).stopped:
                                return []
                            if current.stage == "verified" and current.operation == operation:
                                notice = [say("verified", language)]
                    messages += notice
                    break
                if state in TERMINAL:
                    raise HTTPException(409, "Write requires review")
                sleep(0.1)
            else:
                raise HTTPException(503, "Verification pending")
        # A concurrent STOP can commit while this request is waiting on read-back.
        with Session(self.service.engine) as db:
            current = db.get_one(Conversation, binding.chat_id)
            if db.get_one(Contact, (current.source, current.contact_ref)).stopped:
                return []
        return messages


def sandbox_runtime(engine: Engine) -> EvaluationRuntime:
    brands = BrandSettings()
    service = ConversationService(
        engine,
        agent=evaluator_agent(engine),
        reminder_delay=timedelta(minutes=30),
        handoff_delay=timedelta(minutes=30),
    )

    def resolve(awb: str, key: SecretStr) -> EvaluationShipment:
        try:
            client = Dellivery(key)
            shipment = asyncio.run(client.shipment(awb))
            writer = ShipmentWriter(engine, client, shipment)
            # A lost acknowledgement can close the upstream NDR. Reconcile with
            # the newly supplied tenant credential before testing eligibility.
            with Session(engine) as db:
                pending = db.execute(
                    select(Conversation.id, LedgerEntry.key)
                    .join(EvaluationChat, EvaluationChat.chat_id == Conversation.id)
                    .join(LedgerEntry, Conversation.operation == LedgerEntry.key)
                    .where(
                        Conversation.source == client.source,
                        LedgerEntry.source == client.source,
                        LedgerEntry.ndr_id == Conversation.ndr_id,
                        LedgerEntry.awb == awb,
                        LedgerEntry.state.in_([State.CHECK, State.VERIFYING, State.SENDING]),
                    )
                ).one_or_none()
            if pending and advance(engine, pending.key, writer, verify_only=True) == State.VERIFIED:
                service.verified_update(pending.id)
            event = asyncio.run(client.event(awb))
        except TmsReadError as exc:
            code = exc.status if exc.status in (401, 403, 404, 429) else 503
            raise HTTPException(code, "TMS shipment unavailable") from None
        except ValueError:
            raise HTTPException(422, "Invalid TMS request") from None
        if event.reason_code not in REASONS or shipment.opted_out or shipment.status != "NDR":
            raise HTTPException(409, "Shipment unavailable for outreach")
        try:
            store_page(engine, client.source, [event])
        except ValueError:
            raise HTTPException(409, "Shipment identity changed") from None
        return EvaluationShipment(
            client.source,
            event.ndr_id,
            client.contact(event),
            event.reason_code,
            event.customer.preferred_language or "en",
            brands.resolve(event.brand),
            writer,
            writer.serviceable,
            {
                "line": shipment.address.line1.get_secret_value(),
                "pin": shipment.address.pincode.get_secret_value(),
                "landmark": shipment.address.landmark.get_secret_value()
                if shipment.address.landmark
                else "",
            },
        )

    return EvaluationRuntime(service, resolve)


class OpenRequest(BaseModel):
    awb: str = Field(min_length=1, max_length=200)
    tms_api_key: SecretStr = Field(min_length=1)


class Message(BaseModel):
    text: str = Field(min_length=1, max_length=2000)


class Replies(BaseModel):
    messages: list[Message]


class Opened(Replies):
    conversation_id: UUID


def evaluation_router() -> APIRouter:
    router = APIRouter(prefix="/api/eval/conversations")

    def configured(request: Request) -> EvaluationRuntime:
        runtime = getattr(request.app.state, "evaluation", None)
        if runtime is None:
            raise HTTPException(503, "Authorized evaluation adapter unavailable")
        return runtime

    @router.post("")
    def start(body: OpenRequest, request: Request) -> Opened:
        identity, messages = configured(request).open(body.awb, body.tms_api_key)
        return Opened(conversation_id=identity, messages=[Message(text=m) for m in messages])

    @router.post("/{id}/messages")
    def reply(
        id: UUID,
        body: Message,
        request: Request,
        idempotency_key: Annotated[UUID | None, Header()] = None,
    ) -> Replies:
        messages = configured(request).reply(id, idempotency_key or uuid4(), body.text)
        return Replies(messages=[Message(text=m) for m in messages])

    return router
