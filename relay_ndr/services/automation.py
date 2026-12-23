"""Periodic work inside the single API process. External messaging is out of scope."""

import asyncio
import logging
from collections.abc import Awaitable, Callable, Mapping
from dataclasses import dataclass
from time import monotonic
from typing import Protocol
from uuid import UUID

from pydantic import SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict
from sqlalchemy import and_, func, or_, select
from sqlalchemy.orm import Session

from relay_ndr.domain.recovery import (
    TERMINAL,
    Evidence,
    Operation,
    State,
    WriteAdapter,
    WriteOutcome,
)
from relay_ndr.integrations.dellivery import Dellivery
from relay_ndr.integrations.tms import TmsReadError
from relay_ndr.persistence.chat import Conversation, EvaluationChat
from relay_ndr.persistence.ledger import AuditEvent, LedgerEntry
from relay_ndr.persistence.ndr import NdrEvent
from relay_ndr.services.conversations import REASONS, ConversationService
from relay_ndr.services.dellivery import BrandSettings, ShipmentWriter, ingest_open
from relay_ndr.services.writeback import MAX_ATTEMPTS, MAX_STOP_CHECKS, advance

logger = logging.getLogger(__name__)


class AutomationSettings(BaseSettings):
    model_config = SettingsConfigDict(
        env_prefix="RELAY_AUTOMATION_", hide_input_in_errors=True, env_ignore_empty=True
    )
    enabled: bool = False
    writes: bool = False
    tms_key: SecretStr | None = None


class SessionWriter(Protocol):
    @property
    def expires(self) -> float: ...

    @property
    def writer(self) -> WriteAdapter: ...


async def periodic(job: Callable[[], Awaitable[object]], seconds: int) -> None:
    while True:
        try:
            await job()
        except Exception:
            logger.warning("automation_cycle_failed")
        await asyncio.sleep(seconds)


def maintain(
    service: ConversationService,
    *,
    bindings: Mapping[UUID, SessionWriter] | None = None,
    client: Dellivery | None = None,
    writes: bool = False,
) -> None:
    """Scope before discovery. A bound evaluator can only advance its own conversation."""
    if (bindings is None) == (client is None):
        raise ValueError("Exactly one automation scope is required")
    scope = Conversation.source == client.source if client else Conversation.id.in_(bindings)
    deadlines = scope if client else Conversation.id.in_(select(EvaluationChat.chat_id))
    with Session(service.engine) as db:
        due = db.scalars(
            select(Conversation.id)
            .where(
                deadlines,
                Conversation.deadline <= service.clock(),
                Conversation.stage == "open",
            )
            .order_by(Conversation.deadline)
            .limit(100)
        ).all()
        pending = db.execute(
            select(
                Conversation.id,
                Conversation.stage,
                LedgerEntry.key,
                LedgerEntry.awb,
                LedgerEntry.ndr_id,
                LedgerEntry.state,
            )
            .outerjoin(
                LedgerEntry,
                and_(
                    LedgerEntry.key == Conversation.operation,
                    LedgerEntry.source == Conversation.source,
                    LedgerEntry.ndr_id == Conversation.ndr_id,
                ),
            )
            .where(
                scope,
                or_(
                    and_(
                        LedgerEntry.state.not_in(TERMINAL),
                        LedgerEntry.eligible_at <= func.clock_timestamp(),
                    ),
                    and_(Conversation.stage == "submitted", LedgerEntry.state == State.VERIFIED),
                    and_(
                        Conversation.stage.in_(("optout_pending", "stopped")),
                        LedgerEntry.state == State.ESCALATED,
                        LedgerEntry.checks < MAX_STOP_CHECKS,
                        or_(
                            LedgerEntry.checks < MAX_ATTEMPTS,
                            select(AuditEvent.reason)
                            .where(AuditEvent.operation_key == LedgerEntry.key)
                            .order_by(AuditEvent.id.desc())
                            .limit(1)
                            .scalar_subquery()
                            == Evidence.UNAVAILABLE.value,
                        ),
                        LedgerEntry.eligible_at <= func.clock_timestamp(),
                    ),
                    and_(
                        Conversation.stage == "optout_pending",
                        or_(
                            LedgerEntry.state.in_([State.VERIFIED, State.REJECTED]),
                            LedgerEntry.key.is_(None),
                        ),
                    ),
                ),
            )
            .order_by(LedgerEntry.eligible_at, Conversation.id)
            .limit(25)
        ).all()
    for chat_id in due:
        service.tick(chat_id)
    for chat_id, stage, key, awb, ndr_id, state in pending:
        if stage == "optout_pending" and (key is None or state in (State.VERIFIED, State.REJECTED)):
            service.retry_optout(chat_id)
            continue
        if state == State.VERIFIED:
            service.verified_update(chat_id)
            continue
        if bindings is not None:
            binding = bindings[chat_id]
            if binding.expires <= monotonic():
                continue
            writer = binding.writer
        elif client and writes:
            writer = TenantWriter(service, client, awb, ndr_id)
        else:
            continue
        if advance(service.engine, key, writer) == State.VERIFIED:
            service.verified_update(chat_id)


@dataclass
class TenantWriter:
    """Reconstruct a writer only after claiming work, including after restart."""

    service: ConversationService
    client: Dellivery
    awb: str
    ndr_id: str

    def apply(self, op: Operation) -> WriteOutcome:
        try:
            if asyncio.run(self.client.event(self.awb)).ndr_id != self.ndr_id:
                return WriteOutcome.DEFINITELY_REJECTED
            current = asyncio.run(self.client.shipment(self.awb))
        except TmsReadError:
            return WriteOutcome.RETRYABLE_NOT_APPLIED
        writer = ShipmentWriter(self.service.engine, self.client, current)
        return writer.apply(op, current=current)

    def verify(self, op: Operation) -> Evidence:
        current = asyncio.run(self.client.shipment(self.awb))
        writer = ShipmentWriter(self.service.engine, self.client, current)
        return writer.verify(op, current=current)


class Operations:
    def __init__(self, service: ConversationService, client: Dellivery, source: str, writes: bool):
        if source != client.source:
            raise ValueError("Automation credential does not match operations source")
        self.service = service
        self.client = client
        self.writes = writes
        self.brands = BrandSettings()
        self.cursor: str | None = None

    def serviceable(self, pin: str) -> bool:
        return asyncio.run(self.client.serviceable(pin))

    async def ingest(self) -> None:
        await ingest_open(self.service.engine, self.client)

    def candidates(self) -> list[tuple[str, str]]:
        query = select(NdrEvent.ndr_id, NdrEvent.awb).where(
            NdrEvent.source == self.client.source,
            ~select(Conversation.id)
            .where(Conversation.source == NdrEvent.source, Conversation.ndr_id == NdrEvent.ndr_id)
            .exists(),
        )
        if self.cursor is not None:
            query = query.where(NdrEvent.ndr_id > self.cursor)
        with Session(self.service.engine) as db:
            return db.execute(query.order_by(NdrEvent.ndr_id).limit(4)).tuples().all()

    async def prepare(self) -> None:
        candidates = await asyncio.to_thread(self.candidates)
        if not candidates:
            self.cursor = None
        for ndr_id, awb in candidates:
            self.cursor = ndr_id
            try:
                event = await self.client.event(awb)
                if event.ndr_id != ndr_id or event.reason_code not in REASONS:
                    continue
                shipment = await self.client.shipment(awb)
                if shipment.opted_out or shipment.status != "NDR":
                    continue
                await asyncio.to_thread(
                    self.service.start,
                    self.client.source,
                    ndr_id,
                    self.client.contact(event),
                    event.reason_code,
                    event.customer.preferred_language or "en",
                    self.brands.resolve(event.brand),
                )
            except (TmsReadError, ValueError):
                logger.warning("automation_opening_deferred")

    async def reconcile(self) -> None:
        await asyncio.to_thread(maintain, self.service, client=self.client, writes=self.writes)
