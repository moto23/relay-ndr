"""Public synthetic session storage, admission and cleanup within the demo schema."""

import re
from datetime import timedelta
from hashlib import sha256
from secrets import token_urlsafe
from uuid import UUID, uuid4

from sqlalchemy import (
    Column,
    Connection,
    DateTime,
    Engine,
    Integer,
    MetaData,
    String,
    Table,
    Uuid,
    delete,
    func,
    insert,
    select,
)

from relay_ndr.domain.chat import BrandPolicy
from relay_ndr.domain.recovery import Evidence, Operation, State, WriteOutcome
from relay_ndr.persistence.chat import AddressSnapshot, ChatTurn, Contact, Conversation
from relay_ndr.persistence.ledger import AuditEvent, LedgerEntry
from relay_ndr.persistence.ndr import NdrEvent
from relay_ndr.services.conversations import ConversationService
from relay_ndr.services.writeback import advance

TTL = timedelta(minutes=45)
MAX_SESSIONS = 60
STARTS_PER_MINUTE = 10
MUTATIONS = 90
# One database-wide transaction lock for admission across workers.
ADMISSION_LOCK = 742031
metadata = MetaData()
sessions = Table(
    "reviewer_session",
    metadata,
    Column("id", Uuid, primary_key=True),
    Column("digest", String(64), nullable=False),
    Column("created_at", DateTime(timezone=True), nullable=False),
    Column("expires_at", DateTime(timezone=True), nullable=False, index=True),
    Column("remaining", Integer, nullable=False),
)
TOKEN = re.compile(r"(review|review-chat)\.([a-f0-9]{32})\.[A-Za-z0-9_-]{43}")


def digest(value: str) -> str:
    return sha256(value.encode()).hexdigest()


def new_token(kind: str, session_id: UUID) -> str:
    return f"{kind}.{session_id.hex}.{token_urlsafe(32)}"


def source_for(session_id: UUID) -> str:
    return "review-" + session_id.hex


def purge_expired(conn: Connection) -> int:
    ids = conn.scalars(
        select(sessions.c.id)
        .where(sessions.c.expires_at <= func.clock_timestamp())
        .with_for_update(skip_locked=True)
        .limit(MAX_SESSIONS)
    ).all()
    if not ids:
        return 0
    sources = [source_for(value) for value in ids]
    cases = select(Conversation.id).where(Conversation.source.in_(sources))
    operations = select(LedgerEntry.key).where(LedgerEntry.source.in_(sources))
    for table, condition in (
        (AddressSnapshot, AddressSnapshot.chat_id.in_(cases)),
        (ChatTurn, ChatTurn.chat_id.in_(cases)),
        (AuditEvent, AuditEvent.operation_key.in_(operations)),
        (LedgerEntry, LedgerEntry.source.in_(sources)),
        (Conversation, Conversation.source.in_(sources)),
        (Contact, Contact.source.in_(sources)),
        (NdrEvent, NdrEvent.source.in_(sources)),
    ):
        conn.execute(delete(table).where(condition))
    conn.execute(delete(sessions).where(sessions.c.id.in_(ids)))
    return len(ids)


def cleanup(engine: Engine) -> None:
    with engine.begin() as conn:
        purge_expired(conn)


class CapacityExhausted(Exception):
    pass


def admit(conn: Connection):
    if not conn.scalar(select(func.pg_try_advisory_xact_lock(ADMISSION_LOCK))):
        raise CapacityExhausted
    purge_expired(conn)
    now = conn.scalar(select(func.clock_timestamp()))
    active, recent = conn.execute(
        select(
            func.count(), func.count().filter(sessions.c.created_at > now - timedelta(minutes=1))
        )
    ).one()
    if active >= MAX_SESSIONS or recent >= STARTS_PER_MINUTE:
        raise CapacityExhausted
    session_id = uuid4()
    token = new_token("review", session_id)
    expiry = now + TTL
    conn.execute(
        insert(sessions).values(
            id=session_id,
            digest=digest(token),
            created_at=now,
            expires_at=expiry,
            remaining=MUTATIONS,
        )
    )
    return session_id, token, expiry


def seed(service: ConversationService, conn: Connection, source: str) -> None:
    policy = BrandPolicy(
        brand="Synthetic Demo",
        tone="warm",
        languages=("en", "hi", "hinglish", "ta"),
        actions={"prepaid", "reattempt", "correct_address", "return_to_origin"},
    )
    for number, reason in enumerate(
        ("COD_NOT_READY", "FUTURE_DELIVERY_REQUESTED", "ADDRESS_ISSUE"), 1
    ):
        key = f"demo-{number}"
        conn.execute(insert(NdrEvent).values(source=source, ndr_id=key, awb=f"SYNTHETIC-{number}"))
        service.start(source, key, uuid4(), reason, "en", policy)


class SimulatedWrite:
    def __init__(self, source: str):
        self.source = source
        self.applied: Operation | None = None

    def apply(self, op: Operation) -> WriteOutcome:
        if op.source != self.source:
            return WriteOutcome.DEFINITELY_REJECTED
        self.applied = op
        return WriteOutcome.ACKNOWLEDGED

    def verify(self, op: Operation) -> Evidence:
        return Evidence.VERIFIED if self.applied == op else Evidence.INCONCLUSIVE


def simulate(conn: Connection, source: str, key: UUID) -> State:
    writer = SimulatedWrite(source)
    state = advance(conn, key, writer)
    return advance(conn, key, writer) if state == State.CHECK else state
