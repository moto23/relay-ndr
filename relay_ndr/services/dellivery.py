"""Bind live tenant credentials to the shared recovery services."""

import asyncio
from datetime import datetime
from typing import Literal

from pydantic import field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict
from sqlalchemy import Engine, func, select
from sqlalchemy.orm import Session

from relay_ndr.domain.chat import BrandPolicy, valid_day
from relay_ndr.domain.recovery import (
    CorrectAddress,
    Evidence,
    Operation,
    Reattempt,
    State,
    WriteOutcome,
)
from relay_ndr.integrations.dellivery import IST, Dellivery, Shipment, matches
from relay_ndr.integrations.tms import TmsReadError
from relay_ndr.persistence.chat import AddressSnapshot, Contact, Conversation
from relay_ndr.persistence.ledger import LedgerEntry
from relay_ndr.services.ingestion import Page, ingest_feed


async def ingest_open(
    engine: Engine,
    client: Dellivery,
    *,
    pages: int | None = None,
    status: Literal["open", "closed"] = "open",
) -> int:
    if pages is not None and pages < 1:
        raise ValueError("Expected a positive page count")

    async def fetch(token: str | None) -> Page:
        feed = await client.page(int(token or 1), status=status)
        continuation = str(feed.next_page) if feed.next_page and feed.page != pages else None
        return Page(tuple(feed.data), continuation)

    return await ingest_feed(engine, client.source, fetch)


class ShipmentWriter:
    """Synchronous ledger boundary. Each HTTP client lives on a single event loop."""

    def __init__(self, engine: Engine, client: Dellivery, shipment: Shipment):
        self.engine = engine
        self.client = client
        self.awb = shipment.awb
        self.city = shipment.address.city

    def serviceable(self, pin: str) -> bool:
        return asyncio.run(self.client.serviceable(pin))

    def _payload(self, op: Operation) -> tuple[str, dict]:
        if op.source != self.client.source or op.awb != self.awb:
            raise ValueError("Operation outside shipment binding")
        cmd = op.command
        if isinstance(cmd, Reattempt):
            return "reattempt", {
                "date": cmd.day.isoformat(),
                "slot": cmd.slot,
                "note": "Customer confirmed",
            }
        if isinstance(cmd, CorrectAddress):
            with Session(self.engine) as db:
                snapshot = db.get_one(AddressSnapshot, cmd.address_ref)
                chat = db.get_one(Conversation, snapshot.chat_id)
                if chat.operation != op.key or chat.source != op.source:
                    raise ValueError("Address outside confirmed operation")
                return "address", {
                    "line1": snapshot.line,
                    "landmark": snapshot.landmark,
                    "city": self.city,
                    "pincode": snapshot.pincode,
                }
        if cmd.kind == "prepaid":
            return "payment-mode", {"mode": "prepaid"}
        if cmd.kind == "return_to_origin":
            return "rto", {"reason": "Customer refused delivery"}
        return "opt-out", {}

    def apply(self, op: Operation, *, current: Shipment | None = None) -> WriteOutcome:
        action, body = self._payload(op)
        return asyncio.run(self._dispatch(op, action, body, current))

    async def _dispatch(
        self, op: Operation, action: str, body: dict, current: Shipment | None
    ) -> WriteOutcome:
        try:
            if current is None:
                current = await self.client.shipment(self.awb)
            if current.awb != self.awb:
                return WriteOutcome.DEFINITELY_REJECTED
            if action == "address":
                if current.address.city != self.city or not await self.client.serviceable(
                    body["pincode"]
                ):
                    return WriteOutcome.DEFINITELY_REJECTED
        except TmsReadError:
            return WriteOutcome.RETRYABLE_NOT_APPLIED
        if matches(current, op, body) == Evidence.VERIFIED:
            # Already satisfied. Recheck through the normal ledger verification path.
            return WriteOutcome.ACKNOWLEDGED
        if action != "opt-out" and (current.opted_out or current.status != "NDR"):
            return WriteOutcome.DEFINITELY_REJECTED
        if isinstance(op.command, Reattempt) and (
            current.next_attempt is not None
            or not valid_day(body["date"], datetime.now(IST).date())
        ):
            return WriteOutcome.DEFINITELY_REJECTED
        if action == "payment-mode" and current.payment_mode != "COD":
            return WriteOutcome.DEFINITELY_REJECTED
        return await self.client.send(op, action, body, authorized=lambda: self._authorized(op))

    def _authorized(self, op: Operation) -> bool:
        """Revalidate the committed operation after all preflight reads and rate waits."""
        opt_out = op.command.kind == "opt_out"
        with Session(self.engine) as db:
            return (
                db.scalar(
                    select(Conversation.id)
                    .join(Contact)
                    .join(LedgerEntry, LedgerEntry.key == Conversation.operation)
                    .where(
                        Conversation.source == op.source,
                        Conversation.ndr_id == LedgerEntry.ndr_id,
                        Conversation.stage == ("stopped" if opt_out else "submitted"),
                        Contact.stopped.is_(opt_out),
                        LedgerEntry.source == op.source,
                        LedgerEntry.awb == op.awb,
                        LedgerEntry.key == op.key,
                        LedgerEntry.state == State.SENDING,
                        LedgerEntry.eligible_at > func.clock_timestamp(),
                    )
                )
                is not None
            )

    def verify(self, op: Operation, *, current: Shipment | None = None) -> Evidence:
        _, body = self._payload(op)
        return matches(current or asyncio.run(self.client.shipment(self.awb)), op, body)


def pilot_policy(brand: str) -> BrandPolicy:
    return BrandPolicy(
        brand=brand,
        tone="warm",
        languages=("en", "hi", "hinglish", "ta"),
        actions={"reattempt", "correct_address", "prepaid", "return_to_origin"},
    )


class BrandSettings(BaseSettings):
    """Only deployment configuration supplies overrides. Match the trusted event exactly."""

    model_config = SettingsConfigDict(env_prefix="RELAY_", hide_input_in_errors=True)
    brand_policies: tuple[BrandPolicy, ...] = ()

    @field_validator("brand_policies")
    @classmethod
    def unique_brands(cls, policies: tuple[BrandPolicy, ...]) -> tuple[BrandPolicy, ...]:
        if len({p.brand for p in policies}) != len(policies):
            raise ValueError("Duplicate brand policy")
        return policies

    def resolve(self, brand: str) -> BrandPolicy:
        for policy in self.brand_policies:
            if policy.brand == brand:
                return policy
        return pilot_policy(brand)
