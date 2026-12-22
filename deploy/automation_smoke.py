"""One approved sandbox rehearsal on a fresh, dedicated PostgreSQL database."""

import argparse
import asyncio
from datetime import UTC, datetime, timedelta
from uuid import uuid4

import httpx
from sqlalchemy import select
from sqlalchemy.orm import Session

from relay_ndr.core.config import Settings
from relay_ndr.domain.recovery import WriteOutcome
from relay_ndr.integrations.dellivery import IST, SANDBOX, Dellivery
from relay_ndr.integrations.recovery_agent import DisabledAgent
from relay_ndr.integrations.tms import TmsReadError
from relay_ndr.persistence.chat import Conversation
from relay_ndr.persistence.database import create_db_engine
from relay_ndr.persistence.ledger import LedgerEntry
from relay_ndr.persistence.ndr import NdrEvent
from relay_ndr.services.automation import AutomationSettings, Operations
from relay_ndr.services.conversations import ConversationService
from relay_ndr.services.dellivery import ingest_open


def require(condition: bool) -> None:
    if not condition:
        raise RuntimeError("Sandbox check stopped")


class BoundedTransport(httpx.AsyncBaseTransport):
    """Count every wire attempt and consume each mutation permission before sending."""

    def __init__(self, fixture=None):
        self.fixture = fixture
        self.starts = 0
        self.posts = 0
        self.allowed = set()
        self.failed = False

    async def handle_async_request(self, request):
        if self.failed or self.starts >= 24 or not str(request.url).startswith(SANDBOX + "/v1/"):
            self.failed = True
            raise RuntimeError("Sandbox request blocked")
        if request.method != "GET":
            if request.method != "POST" or request.url.path not in self.allowed or self.posts >= 2:
                self.failed = True
                raise RuntimeError("Sandbox mutation blocked")
            self.allowed.remove(request.url.path)
            self.posts += 1
        self.starts += 1
        if self.fixture:
            response = self.fixture(request)
        else:
            async with httpx.AsyncHTTPTransport(trust_env=False) as transport:
                response = await transport.handle_async_request(request)
                await response.aread()
        return response


class SmokeDellivery(Dellivery):
    """Stop the rehearsal when the shared client has exhausted its read policy."""

    async def _get(self, *args, **kwargs):
        require(not self.transport.failed)
        try:
            return await super()._get(*args, **kwargs)
        except TmsReadError:
            self.transport.failed = True
            raise

    async def send(self, op, action, body, *, authorized):
        outcome = await super().send(op, action, body, authorized=authorized)
        if outcome in {WriteOutcome.DEFINITELY_REJECTED, WriteOutcome.RETRYABLE_NOT_APPLIED}:
            self.transport.failed = True
        return outcome


def check(engine, key, wire: BoundedTransport) -> int:
    client = SmokeDellivery(key, transport=wire)
    with Session(engine) as db:
        require(db.scalar(select(NdrEvent.ndr_id).limit(1)) is None)
    now = datetime.now(UTC)
    delay = timedelta(minutes=30)
    service = ConversationService(
        engine, DisabledAgent(), reminder_delay=delay, handoff_delay=delay, clock=lambda: now
    )
    ops = Operations(service, client, client.source, writes=False)
    asyncio.run(ingest_open(engine, client, pages=1))
    asyncio.run(ops.prepare())
    with Session(engine) as db:
        rows = db.execute(
            select(Conversation.id, Conversation.contact_ref, NdrEvent.awb)
            .join(NdrEvent)
            .where(Conversation.source == client.source, Conversation.stage == "open")
            .order_by(Conversation.ndr_id)
        ).all()
    require(not wire.failed and len(rows) >= 3)
    silent, stop, retry = rows[:3]
    require(len({row.contact_ref for row in rows}) == len({row.awb for row in rows}) == len(rows))
    day = now.astimezone(IST).date() + timedelta(days=1)
    if day.weekday() == 6:
        day += timedelta(days=1)
    service.receive(retry.id, uuid4(), f"{day} morning")
    with Session(engine) as db:
        require(db.get_one(Conversation, retry.id).stage == "confirm")
        require(db.scalar(select(LedgerEntry.key).limit(1)) is None)
    delivery = uuid4()
    service.receive(retry.id, delivery, "yes")
    service.receive(retry.id, delivery, "yes")
    require(service.receive(stop.id, uuid4(), "STOP") == [])
    require(service.receive(stop.id, uuid4(), "hello") == [])
    for _ in range(2):
        now += delay + timedelta(seconds=1)
        asyncio.run(ops.reconcile())
        asyncio.run(ops.reconcile())
        require(len(service.history(silent.id)) == 2)
    with Session(engine) as db:
        require(db.get_one(Conversation, silent.id).stage == "handoff")
        require(db.get_one(Conversation, stop.id).stage == "stopped")
        require(db.get_one(Conversation, retry.id).stage == "submitted")
    wire.allowed = {f"/v1/shipments/{stop.awb}/opt-out", f"/v1/shipments/{retry.awb}/reattempt"}
    ops.writes = True
    for _ in range(3):
        asyncio.run(ops.reconcile())
        require(not wire.failed)
    with Session(engine) as db:
        entries = db.scalars(select(LedgerEntry)).all()
        require(len(entries) == 2 and not wire.allowed)
        require(all(e.state == "verified" and e.writes == 1 for e in entries))
        require(db.get_one(Conversation, retry.id).stage == "verified")
    return wire.starts


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--approved-sandbox-writes", action="store_true", required=True)
    parser.parse_args()
    settings = Settings()
    automation = AutomationSettings()
    require(settings.db_name.startswith("relay_smoke_"))
    require(automation.writes and not automation.enabled and automation.tms_key is not None)
    engine = create_db_engine(settings)
    try:
        starts = check(engine, automation.tms_key, BoundedTransport())
        print(f"Verified reminder, handoff, suppression and two writes in {starts} requests")
    finally:
        engine.dispose()


if __name__ == "__main__":
    try:
        main()
    except Exception:
        raise SystemExit("Check stopped. Examine the protected ledger before any retry.") from None
