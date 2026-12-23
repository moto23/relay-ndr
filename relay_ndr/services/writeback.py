"""Drive one durable transition at a time. Adapter I/O happens between transactions."""

from dataclasses import dataclass
from datetime import datetime, timedelta
from uuid import UUID, uuid4

from sqlalchemy import Connection, Engine, func, select
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.orm import Session

from relay_ndr.domain.recovery import (
    TERMINAL,
    Evidence,
    Operation,
    RecoveryCommand,
    State,
    WriteAdapter,
    WriteOutcome,
    commands,
)
from relay_ndr.persistence.chat import Contact, Conversation
from relay_ndr.persistence.ledger import AuditEvent, LedgerEntry
from relay_ndr.persistence.ndr import NdrEvent

MAX_ATTEMPTS = 3
MAX_STOP_CHECKS = MAX_ATTEMPTS + 2
STOP_RECOVERY_DELAY = 2
LEASE = timedelta(seconds=60)


def _now(db: Session) -> datetime:
    return db.execute(select(func.clock_timestamp())).scalar_one()


def _transition(db: Session, row: LedgerEntry, state: State, reason: str) -> None:
    row.state = state
    db.add(AuditEvent(operation_key=row.key, state=state, reason=reason))


def cancel_unsent(db: Session, key: UUID) -> bool:
    """Cancel only work for which the ledger can rule out an applied mutation."""
    row = db.get_one(LedgerEntry, key, with_for_update=True)
    if row.checks or row.state not in (State.QUEUED, State.RETRY_WRITE):
        return False
    _transition(db, row, State.REJECTED, "customer_changed_request")
    return True


def _can_recheck_stop(db: Session, row: LedgerEntry) -> bool:
    if row.checks >= MAX_STOP_CHECKS:
        return False
    if row.checks >= MAX_ATTEMPTS:
        last_reason = db.scalar(
            select(AuditEvent.reason)
            .where(AuditEvent.operation_key == row.key)
            .order_by(AuditEvent.id.desc())
            .limit(1)
        )
        if last_reason != Evidence.UNAVAILABLE.value:
            return False
    return bool(
        db.scalar(
            select(Contact.stopped)
            .join(Conversation)
            .where(
                Conversation.operation == row.key,
                Conversation.source == row.source,
                Conversation.ndr_id == row.ndr_id,
                Conversation.stage
                == ("stopped" if row.command["kind"] == "opt_out" else "optout_pending"),
            )
        )
    )


def submit(engine: Engine, key: UUID, source: str, ndr_id: str, command: RecoveryCommand) -> State:
    """Caller reuses the UUID of this confirmed intent across delivery attempts."""
    with Session(engine) as db, db.begin():
        return submit_in_session(db, key, source, ndr_id, command)


def submit_in_session(
    db: Session, key: UUID, source: str, ndr_id: str, command: RecoveryCommand
) -> State:
    """Record the intent inside an existing application transaction."""
    payload = commands.dump_python(commands.validate_python(command), mode="json")
    event = db.get(NdrEvent, (source, ndr_id))
    if event is None:
        raise ValueError("Unknown source event")
    created = db.scalar(
        insert(LedgerEntry)
        .values(
            key=key,
            source=source,
            ndr_id=ndr_id,
            awb=event.awb,
            command=payload,
            state=State.QUEUED,
            writes=0,
            checks=0,
            eligible_at=_now(db),
        )
        .on_conflict_do_nothing()
        .returning(LedgerEntry.key)
    )
    row = db.get(LedgerEntry, key)
    if row is None:
        raise ValueError("Shipment already has an unresolved operation")
    if (row.source, row.ndr_id, row.command) != (source, ndr_id, payload):
        raise ValueError("Operation key already belongs to another intent")
    if created is not None:
        _transition(db, row, State.QUEUED, "intent_recorded")
    return State(row.state)


@dataclass(frozen=True)
class Claim:
    operation: Operation
    token: UUID
    state: State


def _claim(engine: Engine | Connection, key: UUID, *, verify_only: bool = False) -> Claim | State:
    with Session(engine) as db, db.begin():
        row = db.get(LedgerEntry, key, with_for_update=True)
        if row is None:
            raise ValueError("Unknown operation")
        now = _now(db)
        state = State(row.state)
        if row.eligible_at > now:
            return state
        stop_recheck = state == State.ESCALATED and _can_recheck_stop(db, row)
        if state == State.ESCALATED:
            if not stop_recheck:
                return state
        elif state in TERMINAL:
            return state
        token = uuid4()
        # Once read-back was required, even a scheduled retry is ambiguous.
        # A STOP, correction or verify-only caller can only reconcile it.
        replay = state == State.RETRY_WRITE and row.checks > 0
        if replay and (
            verify_only
            or not db.scalar(
                select(Conversation.id)
                .join(Contact)
                .where(
                    Conversation.operation == row.key,
                    Conversation.source == row.source,
                    Conversation.ndr_id == row.ndr_id,
                    Conversation.stage
                    == ("stopped" if row.command["kind"] == "opt_out" else "submitted"),
                    Contact.stopped.is_(row.command["kind"] == "opt_out"),
                )
            )
        ):
            state = State.CHECK
            replay = False
        if state in (State.QUEUED, State.RETRY_WRITE):
            if verify_only:
                return state
            # STOP cancels unsent work. Ambiguous sends still require read-back.
            if (
                not replay
                and row.command["kind"] != "opt_out"
                and db.scalar(
                    select(Contact.stopped)
                    .join(Conversation)
                    .where(Conversation.source == row.source, Conversation.ndr_id == row.ndr_id)
                )
            ):
                _transition(db, row, State.REJECTED, "contact_suppressed")
                return State.REJECTED
            row.writes += 1
            state, reason = State.SENDING, "dispatch_claimed"
        else:
            if row.checks >= MAX_ATTEMPTS and not stop_recheck:
                _transition(db, row, State.ESCALATED, "verification_exhausted")
                row.claim = None
                return State.ESCALATED
            row.checks += 1
            reason = (
                "expired_claim_check"
                if state in (State.SENDING, State.VERIFYING)
                else "readback_claimed"
            )
            if state == State.ESCALATED:
                reason = "optout_blocker_recheck"
            state = State.VERIFYING
        row.eligible_at = now + LEASE
        row.claim = token
        _transition(db, row, state, reason)
        operation = Operation(
            key, row.source, row.awb, commands.validate_python(row.command), replay=replay
        )
        return Claim(operation, token, state)


def _finish(engine: Engine | Connection, claim: Claim, outcome: WriteOutcome | Evidence) -> State:
    with Session(engine) as db, db.begin():
        row = db.get_one(LedgerEntry, claim.operation.key, with_for_update=True)
        if row.claim != claim.token:
            return State(row.state)
        delay = 0
        if claim.operation.replay and outcome in (
            WriteOutcome.RETRYABLE_NOT_APPLIED,
            WriteOutcome.DEFINITELY_REJECTED,
        ):
            # A second attempt cannot rule out an effect from the first.
            state = State.CHECK
        elif outcome is WriteOutcome.RETRYABLE_NOT_APPLIED:
            state = State.RETRY_WRITE if row.writes < MAX_ATTEMPTS else State.REJECTED
            delay = 2**row.writes
        elif outcome is WriteOutcome.DEFINITELY_REJECTED:
            state = State.REJECTED
        elif outcome in (WriteOutcome.ACKNOWLEDGED, WriteOutcome.UNKNOWN, WriteOutcome.HTTP_500):
            state = State.CHECK
        elif (
            outcome is Evidence.UNCHANGED
            and max(row.writes, row.checks) < MAX_ATTEMPTS
            # Only a direct read-back of a recorded 500 qualifies. A timeout,
            # unavailable read, expired lease or restart gives no replay authority.
            and db.scalar(
                select(AuditEvent.reason)
                .where(AuditEvent.operation_key == row.key)
                .order_by(AuditEvent.id.desc())
                .offset(1)
                .limit(1)
            )
            == WriteOutcome.HTTP_500.value
        ):
            state = State.RETRY_WRITE
            delay = 2**row.writes
        elif outcome is Evidence.VERIFIED:
            state = State.VERIFIED
        elif outcome is Evidence.UNAVAILABLE and row.checks < MAX_ATTEMPTS:
            state = State.CHECK
            delay = 2**row.checks
        else:
            state = State.ESCALATED
            if outcome is Evidence.UNAVAILABLE and row.checks < MAX_STOP_CHECKS:
                delay = STOP_RECOVERY_DELAY if row.checks == MAX_ATTEMPTS else 60
            elif row.checks > 1:
                delay = 60
        row.eligible_at = _now(db) + timedelta(seconds=delay)
        row.claim = None
        _transition(db, row, state, outcome.value)
        return state


def advance(
    engine: Engine | Connection, key: UUID, adapter: WriteAdapter, *, verify_only: bool = False
) -> State:
    """Perform at most one external action. Loss of this worker leaves a recoverable claim."""
    claim = _claim(engine, key, verify_only=verify_only)
    if isinstance(claim, State):
        return claim
    if claim.state is State.SENDING:
        try:
            result = adapter.apply(claim.operation)
        except Exception:
            result = WriteOutcome.UNKNOWN
        outcome = result if isinstance(result, WriteOutcome) else WriteOutcome.UNKNOWN
    else:
        try:
            evidence = adapter.verify(claim.operation)
        except Exception:
            evidence = Evidence.UNAVAILABLE
        outcome = evidence if isinstance(evidence, Evidence) else Evidence.INCONCLUSIVE
    return _finish(engine, claim, outcome)


def due_operations(engine: Engine, limit: int = 100) -> list[UUID]:
    """Discover work after restart. Competing consumers still claim each candidate under lock."""
    if limit < 1:
        raise ValueError("Positive batch size required")
    with Session(engine) as db:
        return list(
            db.scalars(
                select(LedgerEntry.key)
                .where(
                    LedgerEntry.state.not_in(TERMINAL),
                    LedgerEntry.eligible_at <= func.clock_timestamp(),
                )
                .order_by(LedgerEntry.eligible_at, LedgerEntry.key)
                .limit(limit)
            )
        )


@dataclass(frozen=True)
class TimelineEvent:
    key: UUID
    at: datetime
    action: str
    state: State
    reason: str


def timeline(engine: Engine | Connection, source: str, awb: str) -> list[TimelineEvent]:
    with Session(engine) as db:
        rows = db.execute(
            select(AuditEvent, LedgerEntry.command)
            .join(LedgerEntry, LedgerEntry.key == AuditEvent.operation_key)
            .where(LedgerEntry.source == source, LedgerEntry.awb == awb)
            .order_by(AuditEvent.id)
        )
        return [
            TimelineEvent(
                event.operation_key,
                event.occurred_at,
                cmd["kind"],
                State(event.state),
                event.reason,
            )
            for event, cmd in rows
        ]
