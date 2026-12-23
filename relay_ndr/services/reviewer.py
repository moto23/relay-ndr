"""Public synthetic session storage, admission and cleanup within the demo schema."""

import re
import time
from copy import copy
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
from relay_ndr.integrations.voice import SimulatedVoice
from relay_ndr.persistence.chat import (
    AddressSnapshot,
    ChatTurn,
    Contact,
    Conversation,
    WorkflowDecision,
)
from relay_ndr.persistence.ledger import AuditEvent, LedgerEntry
from relay_ndr.persistence.ndr import NdrEvent
from relay_ndr.services.conversations import ConversationService
from relay_ndr.services.operator import takeover
from relay_ndr.services.voice import VoiceReminders
from relay_ndr.services.writeback import advance

TTL = timedelta(minutes=45)
MAX_SESSIONS = 60
STARTS_PER_MINUTE = 10
MUTATIONS = 90
# Offline reviewer examples only. Never used to predict carrier coverage.
SERVICEABLE_PINS = frozenset({"411001", "110001", "560001", "600001"})
TEMPORARY_FAILURE_PIN = "411003"


def serviceable(pin: str) -> bool | None:
    if pin == TEMPORARY_FAILURE_PIN:
        return None
    return pin in SERVICEABLE_PINS


def opening_address() -> dict[str, str]:
    return dict(line="12 Fixture Lane", landmark="Demo Gate", pin="411001")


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
    # Serialize only admission and reservation. The seed runs after this commit.
    deadline = time.monotonic() + 6
    while not conn.scalar(select(func.pg_try_advisory_xact_lock(ADMISSION_LOCK))):
        remaining = deadline - time.monotonic()
        if remaining <= 0:
            raise CapacityExhausted
        time.sleep(min(0.1, remaining))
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


# Independently authored examples. Position is the stable sample shipment number.
SAMPLE_CASES = (
    ("COD_NOT_READY", "en", "open", ()),
    ("FUTURE_DELIVERY_REQUESTED", "en", "open", ()),
    ("ADDRESS_ISSUE", "en", "open", ()),
    ("CUSTOMER_NOT_REACHABLE", "hi", "reminder", ()),
    ("CUSTOMER_REFUSED", "ta", "takeover", ()),
    ("COD_NOT_READY", "hi", "chat", ("ऑनलाइन भुगतान", "हाँ")),
    ("ADDRESS_ISSUE", "hinglish", "chat", ("mera pata galat hai",)),
    ("FUTURE_DELIVERY_REQUESTED", "ta", "open", ()),
    ("CUSTOMER_NOT_REACHABLE", "en", "handoff", ()),
    ("CUSTOMER_REFUSED", "hi", "chat", ("मैसेज बंद",)),
    ("COD_NOT_READY", "ta", "chat", ("ஆன்லைன்",)),
    ("ADDRESS_ISSUE", "hi", "takeover", ("पता गलत है",)),
    ("FUTURE_DELIVERY_REQUESTED", "hinglish", "reminder", ()),
    ("CUSTOMER_NOT_REACHABLE", "ta", "chat", ("நிறுத்து",)),
    ("CUSTOMER_REFUSED", "en", "chat", ("I never ordered this",)),
    ("COD_NOT_READY", "hinglish", "chat", ("online karna hai", "haan")),
    ("ADDRESS_ISSUE", "ta", "open", ()),
    ("FUTURE_DELIVERY_REQUESTED", "hi", "open", ()),
    ("CUSTOMER_NOT_REACHABLE", "hinglish", "open", ()),
    ("CUSTOMER_REFUSED", "hinglish", "open", ()),
)
SAMPLE_BRANDS = ("Moss Shuttle Goods", "Paper Kite Loom", "Fern Dial Studio")


def seed(service: ConversationService, conn: Connection, source: str) -> None:
    historical = copy(service)
    now = service.clock()
    events, contacts, chats, decisions, openings = [], [], [], [], []
    for number, (reason, language, scenario, _) in enumerate(SAMPLE_CASES, 1):
        opened = now - timedelta(minutes=number)
        if scenario in {"reminder", "handoff"}:
            opened -= service.reminder_delay
        if scenario == "handoff":
            opened -= service.handoff_delay
        policy = BrandPolicy(
            brand=SAMPLE_BRANDS[(number - 1) % len(SAMPLE_BRANDS)],
            tone="formal" if number % 3 == 2 else "warm",
            languages=("en", "hi", "hinglish", "ta"),
            actions={"prepaid", "reattempt", "correct_address", "return_to_origin"},
        )
        key = f"demo-{number}"
        ref = uuid4()
        events.append(dict(source=source, ndr_id=key, awb=f"SYNTHETIC-{number}"))
        contacts.append(dict(source=source, ref=ref, stopped=False))
        chat, decision, turn = service.opening_rows(
            source, key, ref, reason, language, policy, stopped=False, opened=opened
        )
        chats.append(chat)
        decisions.append(decision)
        openings.append(turn)
    # This source is exclusively reserved for one new visitor. Plain inserts
    # fail the transaction on any collision. Never reseed existing contacts.
    for model, rows in (
        (NdrEvent, events),
        (Contact, contacts),
        (Conversation, chats),
        (WorkflowDecision, decisions),
        (ChatTurn, openings),
    ):
        conn.execute(insert(model).values(rows))

    for chat, (_, _, scenario, turns) in zip(chats, SAMPLE_CASES, strict=True):
        case_id, opened = chat["id"], chat["opened_at"]
        if scenario in {"handoff", "reminder"}:
            historical.clock = lambda at=opened + service.reminder_delay: at
            historical.tick(case_id, voice=VoiceReminders(SimulatedVoice()))
        if scenario == "handoff":
            service.tick(case_id)
        for text in turns:
            service.receive(case_id, uuid4(), text)
        if scenario == "takeover":
            takeover(service, case_id)
        if turns:
            operation = conn.scalar(
                select(Conversation.operation).where(Conversation.id == case_id)
            )
            if operation and simulate(conn, source, operation) == State.VERIFIED:
                service.verified_update(case_id)


class SimulatedWrite:
    def __init__(self, conn: Connection, source: str):
        self.conn = conn
        self.source = source
        self.applied: Operation | None = None

    def apply(self, op: Operation) -> WriteOutcome:
        if op.source != self.source:
            return WriteOutcome.DEFINITELY_REJECTED
        if op.command.kind == "correct_address":
            pin = self.conn.scalar(
                select(AddressSnapshot.pincode)
                .join(Conversation, Conversation.id == AddressSnapshot.chat_id)
                .where(
                    Conversation.source == self.source,
                    Conversation.operation == op.key,
                    AddressSnapshot.id == op.command.address_ref,
                )
            )
            if not pin or serviceable(pin) is not True:
                return WriteOutcome.DEFINITELY_REJECTED
        self.applied = op
        return WriteOutcome.ACKNOWLEDGED

    def verify(self, op: Operation) -> Evidence:
        return Evidence.VERIFIED if self.applied == op else Evidence.INCONCLUSIVE


def simulate(conn: Connection, source: str, key: UUID) -> State:
    writer = SimulatedWrite(conn, source)
    state = advance(conn, key, writer)
    return advance(conn, key, writer) if state == State.CHECK else state
