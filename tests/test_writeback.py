import os
from collections.abc import Iterator
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass, field
from datetime import date
from threading import Event
from uuid import UUID, uuid4

import pytest
from pydantic import ValidationError
from sqlalchemy import Engine, delete, event, func, select, update
from sqlalchemy.orm import Session

from relay_ndr.core.config import Settings
from relay_ndr.domain.ndr import NdrIdentity
from relay_ndr.domain.recovery import (
    ChangeDisposition,
    Evidence,
    Operation,
    Reattempt,
    State,
    WriteOutcome,
    commands,
)
from relay_ndr.persistence.database import create_db_engine
from relay_ndr.persistence.ledger import AuditEvent, LedgerEntry
from relay_ndr.persistence.ndr import NdrEvent, store_page
from relay_ndr.services.writeback import advance, due_operations, submit, timeline


@dataclass
class Target:
    engine: Engine
    source: str
    key: UUID = field(default_factory=uuid4)

    def enqueue(self) -> State:
        return submit(
            self.engine, self.key, self.source, "event", ChangeDisposition(kind="prepaid")
        )

    def expire(self) -> None:
        # Advance only this fixture's persisted retry deadline or worker lease.
        with self.engine.begin() as conn:
            conn.execute(
                update(LedgerEntry)
                .where(LedgerEntry.key == self.key)
                .values(eligible_at=func.clock_timestamp())
            )


@pytest.fixture
def target() -> Iterator[Target]:
    if os.environ.get("RELAY_TEST_POSTGRES", "").lower() != "true":
        pytest.skip("requires migrated PostgreSQL")
    engine = create_db_engine(Settings())
    source = "fixture-" + uuid4().hex
    store_page(engine, source, [NdrIdentity(ndr_id="event", awb="parcel")])
    try:
        yield Target(engine, source)
    finally:
        with engine.begin() as conn:
            keys = select(LedgerEntry.key).where(LedgerEntry.source == source)
            conn.execute(delete(AuditEvent).where(AuditEvent.operation_key.in_(keys)))
            conn.execute(delete(LedgerEntry).where(LedgerEntry.source == source))
            conn.execute(delete(NdrEvent).where(NdrEvent.source == source))
        engine.dispose()


class Remote:
    """Controlled fixture. A successful mutation is independently visible by operation key."""

    def __init__(self) -> None:
        self.calls: list[UUID] = []
        self.applied: dict[UUID, Operation] = {}
        self.lose_reply = False
        self.result = WriteOutcome.ACKNOWLEDGED
        self.unavailable = False

    def apply(self, op: Operation) -> WriteOutcome:
        self.calls.append(op.key)
        if self.result is WriteOutcome.ACKNOWLEDGED:
            self.applied[op.key] = op
        if self.lose_reply:
            raise TimeoutError("fixture")
        return self.result

    def verify(self, op: Operation) -> Evidence:
        if self.unavailable:
            raise TimeoutError("fixture")
        return Evidence.VERIFIED if self.applied.get(op.key) == op else Evidence.INCONCLUSIVE


def test_command_shapes_exclude_credentials() -> None:
    assert commands.validate_python(
        {"kind": "reattempt", "day": "2026-01-01", "slot": "morning"}
    ) == Reattempt(kind="reattempt", day=date(2026, 1, 1), slot="morning")
    with pytest.raises(ValidationError):
        commands.validate_python({"kind": "prepaid", "tms_api_key": "synthetic"})


def test_duplicate_requests_and_key_conflict(target: Target) -> None:
    with ThreadPoolExecutor(4) as workers:
        results = list(workers.map(lambda _: target.enqueue(), range(8)))
    assert set(results) == {State.QUEUED}
    remote = Remote()
    with ThreadPoolExecutor(4) as workers:
        list(workers.map(lambda _: advance(target.engine, target.key, remote), range(12)))
    assert advance(target.engine, target.key, remote) is State.VERIFIED
    assert target.enqueue() is State.VERIFIED
    assert remote.calls == [target.key]
    assert [e.state for e in timeline(target.engine, target.source, "parcel")] == [
        State.QUEUED,
        State.SENDING,
        State.CHECK,
        State.VERIFYING,
        State.VERIFIED,
    ]
    assert timeline(target.engine, target.source + "-other", "parcel") == []
    with pytest.raises(ValueError, match="another intent"):
        submit(target.engine, target.key, target.source, "event", ChangeDisposition(kind="opt_out"))


def test_lost_response_verified_after_restart(target: Target) -> None:
    target.enqueue()
    remote = Remote()
    remote.lose_reply = True
    assert advance(target.engine, target.key, remote) is State.CHECK
    restarted = create_db_engine(Settings())
    try:
        assert target.key in due_operations(restarted)
        assert advance(restarted, target.key, remote) is State.VERIFIED
        assert target.key not in due_operations(restarted)
    finally:
        restarted.dispose()
    assert remote.calls == [target.key]


def test_remote_success_then_local_audit_failure(target: Target) -> None:
    target.enqueue()
    remote = Remote()

    def fail_finish(mapper, connection, entry: AuditEvent) -> None:
        if entry.state == State.CHECK:
            raise RuntimeError("simulated storage interruption")

    event.listen(AuditEvent, "before_insert", fail_finish)
    try:
        with pytest.raises(RuntimeError, match="storage interruption"):
            advance(target.engine, target.key, remote)
    finally:
        event.remove(AuditEvent, "before_insert", fail_finish)
    assert timeline(target.engine, target.source, "parcel")[-1].state is State.SENDING
    assert target.key not in due_operations(target.engine)
    target.expire()
    assert target.key in due_operations(target.engine)
    assert advance(target.engine, target.key, remote) is State.VERIFIED
    assert remote.calls == [target.key]


def test_unavailable_readback_exhausts_only_verification(target: Target) -> None:
    target.enqueue()
    remote = Remote()
    remote.unavailable = True
    assert advance(target.engine, target.key, remote) is State.CHECK
    for expected in (State.CHECK, State.CHECK, State.ESCALATED):
        target.expire()
        assert advance(target.engine, target.key, remote) is expected
    assert remote.calls == [target.key]
    with pytest.raises(ValueError, match="unresolved"):
        submit(
            target.engine,
            uuid4(),
            target.source,
            "event",
            ChangeDisposition(kind="return_to_origin"),
        )


@pytest.mark.parametrize(
    "result,attempts",
    [(WriteOutcome.RETRYABLE_NOT_APPLIED, 3), (WriteOutcome.DEFINITELY_REJECTED, 1)],
)
def test_definite_failure_policy(target: Target, result: WriteOutcome, attempts: int) -> None:
    target.enqueue()
    remote = Remote()
    remote.result = result
    for _ in range(attempts - 1):
        assert advance(target.engine, target.key, remote) is State.RETRY_WRITE
        assert target.key not in due_operations(target.engine)
        assert advance(target.engine, target.key, remote) is State.RETRY_WRITE
        target.expire()
    assert advance(target.engine, target.key, remote) is State.REJECTED
    assert remote.calls == [target.key] * attempts


def test_partial_remote_effect_escalates(target: Target) -> None:
    class PartialRemote(Remote):
        def verify(self, op: Operation) -> Evidence:
            return Evidence.PARTIAL

    remote = PartialRemote()
    target.enqueue()
    assert advance(target.engine, target.key, remote) is State.CHECK
    assert advance(target.engine, target.key, remote) is State.ESCALATED
    assert advance(target.engine, target.key, remote) is State.ESCALATED
    assert timeline(target.engine, target.source, "parcel")[-1].reason == "partial"
    assert remote.calls == [target.key]


def test_expired_dispatcher_cannot_overwrite_new_decision(target: Target) -> None:
    entered, release = Event(), Event()

    class SlowRemote(Remote):
        def apply(self, op: Operation) -> WriteOutcome:
            entered.set()
            assert release.wait(timeout=10)
            return super().apply(op)

    remote = SlowRemote()
    target.enqueue()
    with ThreadPoolExecutor(1) as worker:
        pending = worker.submit(advance, target.engine, target.key, remote)
        try:
            assert entered.wait(timeout=5)
            assert advance(target.engine, target.key, remote) is State.SENDING
            target.expire()
            assert advance(target.engine, target.key, remote) is State.ESCALATED
        finally:
            release.set()
        assert pending.result() is State.ESCALATED
    with Session(target.engine) as db:
        assert db.get_one(LedgerEntry, target.key).state == State.ESCALATED
    assert remote.calls == [target.key]
