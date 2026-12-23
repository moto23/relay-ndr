"""Private same-origin API for operator and shipment-scoped customer clients."""

from collections.abc import Iterator
from dataclasses import asdict, dataclass, replace
from datetime import datetime, timedelta
from hmac import compare_digest
from secrets import token_urlsafe
from typing import Annotated, Literal
from uuid import NAMESPACE_URL, UUID, uuid5

from fastapi import APIRouter, Depends, Header, HTTPException, Query, Request, Response
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from pydantic import BaseModel, ConfigDict, Field, SecretStr, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict
from sqlalchemy import Connection, Engine, and_, case, func, select, update
from sqlalchemy.exc import OperationalError
from sqlalchemy.exc import TimeoutError as PoolTimeout
from sqlalchemy.orm import Session
from sqlalchemy.schema import CreateSchema

from relay_ndr.domain.chat import DAYS, SLOTS, BrandPolicy, Interpretation, Language
from relay_ndr.domain.ndr import NdrIdentity
from relay_ndr.domain.recovery import ChangeDisposition, Reattempt, State
from relay_ndr.persistence.chat import (
    ChatTurn,
    Contact,
    Conversation,
    OperatorReply,
    WorkflowDecision,
)
from relay_ndr.persistence.database import Base
from relay_ndr.persistence.ledger import AuditEvent, LedgerEntry
from relay_ndr.persistence.ndr import NdrEvent, store_page
from relay_ndr.services import reviewer
from relay_ndr.services.conversations import ConversationService, RetryTurn
from relay_ndr.services.operator import reply_options, resolve, send_reply, takeover
from relay_ndr.services.reviewer import digest
from relay_ndr.services.writeback import timeline


class ErrorResponse(BaseModel):
    detail: str


router = APIRouter(
    prefix="/api/frontend",
    tags=["frontend"],
    responses={code: {"model": ErrorResponse} for code in (401, 403, 404, 409, 422, 429, 503)},
)
bearer = HTTPBearer(auto_error=False)
Token = Annotated[HTTPAuthorizationCredentials | None, Depends(bearer)]
DEMO_SCHEMA = "relay_frontend_demo"


class FrontendSettings(BaseSettings):
    model_config = SettingsConfigDict(
        env_prefix="RELAY_FRONTEND_",
        env_file=".env",
        env_file_encoding="utf-8-sig",
        extra="ignore",
        env_ignore_empty=True,
        hide_input_in_errors=True,
    )
    mode: Literal["disabled", "live", "demo"] = "disabled"
    source: str | None = None
    operator_token: SecretStr | None = None
    viewer_token: SecretStr | None = None
    reviewer_enabled: bool = False

    @model_validator(mode="after")
    def check_role_separation(self):
        if self.reviewer_enabled and self.mode != "demo":
            raise ValueError("Reviewer sessions require synthetic demo mode")
        if self.mode != "disabled":
            tokens = [
                token.get_secret_value()
                for token in (self.viewer_token, self.operator_token)
                if token is not None
            ]
            if any(
                len(token) < 32 or not token.isascii() or not token.isprintable() or " " in token
                for token in tokens
            ):
                raise ValueError("Use at least 32 printable ASCII characters without spaces")
            if len(tokens) != len(set(tokens)):
                raise ValueError("Viewer and operator tokens must differ")
        return self


class DemoClassifier:
    def interpret(self, *, masked: str, stage: str, language: Language) -> Interpretation:
        tokens = set(masked.split())
        intent = "detail"
        if "refuse" in tokens or {"never", "ordered"} <= tokens:
            intent = "refusal"
        elif {"prepaid", "online", "ऑनलाइन", "ஆன்லைன்"} & tokens:
            intent = "prepaid"
        elif any(tokens.intersection(terms) for terms in (*DAYS.values(), *SLOTS.values())):
            intent = "reattempt"
        return Interpretation(intent=intent, language=language)


@dataclass
class FrontendRuntime:
    service: ConversationService
    settings: FrontendSettings
    source: str
    demo: bool
    reviewer_id: UUID | None = None
    reviewer_operator: bool = False
    connection: Connection | None = None


def reviewer_service(bind: Connection) -> ConversationService:
    return ConversationService(
        bind,
        DemoClassifier(),
        reminder_delay=timedelta(minutes=30),
        handoff_delay=timedelta(minutes=30),
        serviceable=reviewer.serviceable,
    )


def build_runtime(engine: Engine, settings: FrontendSettings) -> FrontendRuntime:
    demo = settings.mode == "demo"
    if not demo and not settings.source:
        raise ValueError("Frontend live mode requires a source")
    if demo:
        with engine.begin() as db:
            db.execute(CreateSchema(DEMO_SCHEMA, if_not_exists=True))
        engine = engine.execution_options(schema_translate_map={None: DEMO_SCHEMA})
        Base.metadata.create_all(engine)
        if settings.reviewer_enabled:
            reviewer.metadata.create_all(engine)
    service = ConversationService(
        engine,
        DemoClassifier() if demo else None,
        reminder_delay=timedelta(minutes=30),
        handoff_delay=timedelta(minutes=30),
    )
    source = "synthetic" if demo else settings.source
    if demo and (not settings.reviewer_enabled or settings.operator_token or settings.viewer_token):
        policy = BrandPolicy(
            brand="Synthetic Demo",
            tone="warm",
            languages=("en", "hi", "hinglish", "ta"),
            actions={"prepaid", "reattempt", "return_to_origin"},
        )
        for n, reason in enumerate(
            ("COD_NOT_READY", "FUTURE_DELIVERY_REQUESTED", "ADDRESS_ISSUE"), 1
        ):
            key = f"demo-{n}"
            store_page(engine, source, [NdrIdentity(ndr_id=key, awb=f"SYNTHETIC-{n}")])
            service.start(source, key, uuid5(NAMESPACE_URL, key), reason, "en", policy)
    return FrontendRuntime(service, settings, source, demo)


def runtime(request: Request) -> FrontendRuntime:
    value = getattr(request.app.state, "frontend", None)
    if value is None:
        raise HTTPException(503, "Frontend unavailable")
    return value


REVIEW_COOKIE = "__Host-relay-review"


def browser_credential(request: Request, *, resume: bool = False) -> tuple[UUID, str]:
    # The custom header requires a same-origin browser request. Never enable CORS here.
    if request.headers.get("sec-fetch-site") != "same-origin":
        raise HTTPException(403, "Same-origin review required")
    value = request.cookies.get(REVIEW_COOKIE, "")
    match = reviewer.TOKEN.fullmatch(value)
    if not match or match[1] != "review":
        raise HTTPException(401, "No active reviewer session")
    if not resume and request.headers.get("x-relay-session") != match[2]:
        raise HTTPException(401, "Reviewer workspace changed")
    return UUID(hex=match[2]), value


def scoped_runtime(request: Request, token: Token) -> Iterator[FrontendRuntime]:
    rt = runtime(request)
    value = token.credentials if token else ""
    if rt.settings.reviewer_enabled and "x-relay-session" in request.headers:
        if token:
            raise HTTPException(403, "Ambiguous authorization")
        _, value = browser_credential(request)
    match = reviewer.TOKEN.fullmatch(value) if rt.settings.reviewer_enabled else None
    if match is None:
        yield rt
        return
    kind, raw_id = match.groups()
    session_id = UUID(hex=raw_id)
    operator_token = kind == "review"
    reading = request.method == "GET"
    with rt.service.engine.begin() as conn:
        try:
            row = conn.execute(
                select(reviewer.sessions)
                .where(
                    reviewer.sessions.c.id == session_id,
                    reviewer.sessions.c.expires_at > func.clock_timestamp(),
                    reviewer.sessions.c.digest != "",
                )
                .with_for_update(read=reading, key_share=True, nowait=True)
            ).one_or_none()
        except OperationalError as exc:
            if getattr(exc.orig, "sqlstate", "") == "55P03":
                raise HTTPException(409, "Demo session busy. Retry this action.") from None
            raise
        if row is None or (operator_token and not compare_digest(row.digest, digest(value))):
            raise HTTPException(401, "Demo session expired or unavailable. Open a new demo.")
        scoped = replace(
            rt,
            source=reviewer.source_for(session_id),
            reviewer_id=session_id,
            reviewer_operator=operator_token,
            connection=conn,
            service=reviewer_service(conn),
        )
        if not operator_token:
            case_id = request.path_params.get("case_id")
            if not case_id or not request.url.path.startswith("/api/frontend/chat/"):
                raise HTTPException(401, "Demo chat access is limited to one conversation")
            try:
                identity = UUID(case_id)
            except ValueError:
                raise HTTPException(404, "Session unavailable") from None
            with Session(conn) as db:
                customer(db, scoped, identity, token)
        if not reading:
            if row.remaining <= 0:
                raise HTTPException(429, "Demo action limit reached")
            conn.execute(
                update(reviewer.sessions)
                .where(reviewer.sessions.c.id == session_id)
                .values(remaining=reviewer.sessions.c.remaining - 1)
            )
        yield scoped


Runtime = Annotated[FrontendRuntime, Depends(scoped_runtime, scope="function")]


def role(rt: Runtime, token: Token) -> Literal["operator", "viewer"]:
    if rt.reviewer_operator:
        return "operator"
    if token:
        for label, key in (
            ("operator", rt.settings.operator_token),
            ("viewer", rt.settings.viewer_token),
        ):
            if (
                key
                and len(key.get_secret_value()) >= 32
                and compare_digest(digest(token.credentials), digest(key.get_secret_value()))
            ):
                return label
    raise HTTPException(
        401, "Valid operations token required", headers={"WWW-Authenticate": "Bearer"}
    )


Role = Annotated[Literal["operator", "viewer"], Depends(role)]


def operator(current: Role) -> None:
    if current != "operator":
        raise HTTPException(403, "Operator role required")


Operator = Annotated[None, Depends(operator)]


def visible(db: Session, rt: FrontendRuntime, case_id: UUID) -> Conversation:
    row = db.get(Conversation, case_id)
    if row is None or row.source != rt.source:
        raise HTTPException(404, "Case unavailable")
    return row


def customer(
    db: Session, rt: FrontendRuntime, case_id: UUID, token: HTTPAuthorizationCredentials | None
) -> Conversation:
    row = visible(db, rt, case_id)
    if (
        not token
        or rt.reviewer_operator
        or not row.customer_digest
        or not compare_digest(row.customer_digest, digest(token.credentials))
    ):
        raise HTTPException(404, "Session unavailable")
    return row


status_expr = case(
    (Contact.stopped.is_(True), "stopped"),
    (Conversation.stage.in_(("human", "handoff")), Conversation.stage),
    (LedgerEntry.state.in_(("verified", "rejected", "escalated")), LedgerEntry.state),
    else_=Conversation.stage,
)
brand_expr = Conversation.policy["brand"].as_string()


def cases(source: str):
    return (
        select(Conversation, NdrEvent.awb, status_expr.label("status"))
        .join(
            NdrEvent,
            and_(NdrEvent.source == Conversation.source, NdrEvent.ndr_id == Conversation.ndr_id),
        )
        .join(
            Contact,
            and_(Contact.source == Conversation.source, Contact.ref == Conversation.contact_ref),
        )
        .outerjoin(LedgerEntry, LedgerEntry.key == Conversation.operation)
        .where(Conversation.source == source)
    )


class CaseSummary(BaseModel):
    id: UUID
    ndr_id: str
    awb: str
    brand: str
    language: Language
    reason: str
    status: str
    opened_at: datetime | None


class CasePage(BaseModel):
    demo: bool
    items: list[CaseSummary]
    total: int
    offset: int
    limit: int


class Turn(BaseModel):
    role: Literal["customer", "assistant", "operator"]
    text: str


class TimelineItem(BaseModel):
    at: datetime
    action: str
    state: str
    reason: str
    key: UUID | None


class CaseDetail(CaseSummary):
    demo: bool
    history: list[Turn]
    timeline: list[TimelineItem]
    taken_over_at: datetime | None
    allowed_manual_actions: list[str]
    reply_options: list[str]


class Metrics(BaseModel):
    demo: bool
    cases: int
    contacted: int
    resolved: int
    rescued: int
    rescued_pct: float | None
    mean_resolution_seconds: float | None
    median_resolution_seconds: float | None
    timed_cases: int


class Access(BaseModel):
    access_token: str


class ReviewerAvailability(BaseModel):
    enabled: bool


class ReviewerAccess(Access):
    expires_at: datetime


@router.get("/reviewer")
def reviewer_availability(request: Request) -> ReviewerAvailability:
    rt = getattr(request.app.state, "frontend", None)
    return ReviewerAvailability(enabled=bool(rt and rt.settings.reviewer_enabled))


@router.post("/reviewer", status_code=201)
def start_reviewer(
    request: Request, response: Response, x_relay_review: Annotated[Literal["1"], Header()]
) -> ReviewerAccess:
    rt = getattr(request.app.state, "frontend", None)
    if rt is None or not rt.settings.reviewer_enabled:
        raise HTTPException(404, "Reviewer demo unavailable")
    browser = request.headers.get("x-relay-browser")
    if browser == "resume":
        session_id, credential = browser_credential(request, resume=True)
        with rt.service.engine.connect() as conn:
            expiry = conn.scalar(
                select(reviewer.sessions.c.expires_at).where(
                    reviewer.sessions.c.id == session_id,
                    reviewer.sessions.c.digest == digest(credential),
                    reviewer.sessions.c.expires_at > func.clock_timestamp(),
                )
            )
        if not expiry:
            raise HTTPException(401, "Reviewer session expired")
        return ReviewerAccess(access_token="workspace." + session_id.hex, expires_at=expiry)
    if browser is not None and (
        browser != "start" or request.headers.get("sec-fetch-site") != "same-origin"
    ):
        raise HTTPException(403, "Same-origin review required")
    try:
        with rt.service.engine.connect() as conn:
            with conn.begin():
                identity, token, expiry = reviewer.admit(conn)
            # The reservation counts against both caps. No token leaves before all
            # cases commit. A crash can strand one unissued slot until normal expiry.
            with conn.begin():
                reserved = conn.scalar(
                    select(reviewer.sessions.c.id)
                    .where(
                        reviewer.sessions.c.id == identity,
                        reviewer.sessions.c.expires_at > func.clock_timestamp(),
                    )
                    .with_for_update()
                )
                if reserved is None:
                    raise reviewer.CapacityExhausted
                reviewer.seed(reviewer_service(conn), conn, reviewer.source_for(identity))
    except (reviewer.CapacityExhausted, PoolTimeout):
        raise HTTPException(
            429, "Demo is at capacity. Please try again later.", headers={"Retry-After": "60"}
        ) from None
    if browser == "start":
        response.set_cookie(
            REVIEW_COOKIE,
            token,
            secure=True,
            httponly=True,
            samesite="strict",
            max_age=int(reviewer.TTL.total_seconds()),
            path="/",
        )
        # The UI holds only a non-secret selector, never the cookie credential.
        token = "workspace." + identity.hex
    return ReviewerAccess(access_token=token, expires_at=expiry)


@router.delete("/reviewer", status_code=204)
def end_reviewer(request: Request, response: Response) -> None:
    rt = runtime(request)
    if not rt.settings.reviewer_enabled:
        raise HTTPException(404, "Reviewer demo unavailable")
    session_id, credential = browser_credential(request)
    # Keep the reservation until normal cleanup so logout cannot reset admission limits.
    with rt.service.engine.begin() as conn:
        conn.execute(
            update(reviewer.sessions)
            .where(
                reviewer.sessions.c.id == session_id,
                reviewer.sessions.c.digest == digest(credential),
            )
            .values(digest="")
        )
    response.delete_cookie(REVIEW_COOKIE, secure=True, httponly=True, samesite="strict")


class Chat(BaseModel):
    demo: bool
    id: UUID
    status: str
    history: list[Turn]


class MessageIn(BaseModel):
    text: Annotated[str, Field(min_length=1, max_length=2000)]


class MessageResult(BaseModel):
    status: str
    messages: list[str]


class Disposition(BaseModel):
    model_config = ConfigDict(extra="forbid")
    kind: Literal["prepaid", "return_to_origin"]


class ManualRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")
    customer_confirmed: Literal[True]
    command: Annotated[Reattempt | Disposition, Field(discriminator="kind")]


class ManualResult(BaseModel):
    operation_id: UUID
    state: State


def summary(row, awb, status) -> CaseSummary:
    return CaseSummary(
        id=row.id,
        ndr_id=row.ndr_id,
        awb=awb,
        status=status,
        reason=row.reason,
        language=row.language,
        brand=row.policy["brand"],
        opened_at=row.opened_at,
    )


def history(rt: FrontendRuntime, case_id: UUID) -> list[Turn]:
    return [Turn(role=role, text=text) for role, text in rt.service.history(case_id)]


class Identity(BaseModel):
    role: Literal["operator", "viewer"]
    demo: bool


@router.get("/identity")
def identity(rt: Runtime, current: Role) -> Identity:
    return Identity(role=current, demo=rt.demo)


@router.get("/metrics")
def metrics(rt: Runtime, _role: Role) -> Metrics:
    verified_at = (
        select(AuditEvent.operation_key, func.min(AuditEvent.occurred_at).label("at"))
        .where(AuditEvent.state == State.VERIFIED)
        .group_by(AuditEvent.operation_key)
        .subquery()
    )
    recovery = (
        select(
            LedgerEntry.ndr_id,
            func.min(verified_at.c.at).label("at"),
            func.bool_or(
                LedgerEntry.command["kind"]
                .as_string()
                .in_(("reattempt", "correct_address", "prepaid"))
            ).label("rescued"),
        )
        .join(verified_at, verified_at.c.operation_key == LedgerEntry.key)
        .where(LedgerEntry.source == rt.source, LedgerEntry.state == State.VERIFIED)
        .group_by(LedgerEntry.ndr_id)
        .subquery()
    )
    elapsed = func.extract("epoch", recovery.c.at - Conversation.opened_at)
    with Session(rt.service.engine) as db:
        counts = db.execute(
            select(
                func.count(),
                func.count().filter(Conversation.answered),
                func.count(recovery.c.at),
                func.count().filter(recovery.c.rescued),
                func.avg(elapsed),
                func.percentile_cont(0.5).within_group(elapsed),
                func.count(elapsed),
            )
            .select_from(Conversation)
            .outerjoin(recovery, recovery.c.ndr_id == Conversation.ndr_id)
            .where(Conversation.source == rt.source)
        ).one()
    total, contacted, done, saved, mean, median, timed = counts
    return Metrics(
        demo=rt.demo,
        cases=total,
        contacted=contacted,
        resolved=done,
        rescued=saved,
        rescued_pct=100 * saved / total if total else None,
        mean_resolution_seconds=mean,
        median_resolution_seconds=median,
        timed_cases=timed,
    )


@router.get("/cases")
def list_cases(
    rt: Runtime,
    _role: Role,
    status: str | None = None,
    reason: str | None = None,
    brand: str | None = None,
    language: Language | None = None,
    offset: Annotated[int, Query(ge=0)] = 0,
    limit: Annotated[int, Query(ge=1, le=100)] = 25,
) -> CasePage:
    stmt = cases(rt.source)
    for column, value in (
        (status_expr, status),
        (Conversation.reason, reason),
        (brand_expr, brand),
        (Conversation.language, language),
    ):
        if value is not None:
            stmt = stmt.where(column == value)
    with Session(rt.service.engine) as db:
        total = db.scalar(select(func.count()).select_from(stmt.subquery()))
        items = [
            summary(*row)
            for row in db.execute(
                stmt.order_by(Conversation.opened_at.desc().nulls_last(), Conversation.id)
                .offset(offset)
                .limit(limit)
            )
        ]
    return CasePage(demo=rt.demo, items=items, total=total, offset=offset, limit=limit)


@router.get("/cases/{case_id}")
def detail(rt: Runtime, _role: Role, case_id: UUID) -> CaseDetail:
    with Session(rt.service.engine) as db:
        found = db.execute(cases(rt.source).where(Conversation.id == case_id)).one_or_none()
        if not found:
            raise HTTPException(404, "Case unavailable")
        row, awb, status = found
        data = summary(*found).model_dump()
        events = [TimelineItem(**asdict(e)) for e in timeline(rt.service.engine, rt.source, awb)]
        # Only a source-authorized case reaches this point. Keep the public envelope unchanged.
        decisions = db.scalars(
            select(WorkflowDecision)
            .where(WorkflowDecision.chat_id == row.id)
            .order_by(WorkflowDecision.id)
        )
        events.extend(
            TimelineItem(
                at=item.at,
                action=item.origin,
                state=item.outcome,
                reason=f"{item.language}:{item.subject}",
                key=None,
            )
            for item in decisions
        )
        if row.taken_over_at:
            sent = db.scalars(
                select(OperatorReply.sent_at).join(ChatTurn).where(ChatTurn.chat_id == case_id)
            )
            events.extend(
                TimelineItem(
                    at=at, action="operator_reply", state="human", reason="sent_in_chat", key=None
                )
                for at in sent
            )
            events.append(
                TimelineItem(
                    at=row.taken_over_at,
                    action="takeover",
                    state="human",
                    reason="operator_takeover",
                    key=None,
                )
            )
        allowed = [
            a
            for a in ("reattempt", "prepaid", "return_to_origin")
            if status == "human"
            and row.operation is None
            and rt.service.allows(BrandPolicy.model_validate(row.policy), row.reason, a)
        ]
        return CaseDetail(
            **data,
            demo=rt.demo,
            history=history(rt, case_id),
            timeline=sorted(events, key=lambda e: e.at),
            taken_over_at=row.taken_over_at,
            allowed_manual_actions=allowed,
            reply_options=reply_options(row) if status == "human" and _role == "operator" else [],
        )


@router.post("/cases/{case_id}/takeover", status_code=204)
def take_case(rt: Runtime, _operator: Operator, case_id: UUID) -> None:
    with Session(rt.service.engine) as db:
        visible(db, rt, case_id)
    try:
        takeover(rt.service, case_id)
    except ValueError:
        raise HTTPException(409, "Case cannot be taken over") from None


@router.post("/cases/{case_id}/replies", status_code=204)
def reply_to_customer(
    rt: Runtime,
    _operator: Operator,
    case_id: UUID,
    body: MessageIn,
    idempotency_key: Annotated[UUID, Header()],
) -> None:
    with Session(rt.service.engine) as db:
        visible(db, rt, case_id)
    try:
        send_reply(rt.service, case_id, rt.source, idempotency_key, body.text)
    except ValueError:
        raise HTTPException(409, "Reply unavailable. Refresh the case.") from None


@router.post("/cases/{case_id}/resolve", status_code=202)
def resolve_case(
    rt: Runtime,
    _operator: Operator,
    case_id: UUID,
    body: ManualRequest,
    idempotency_key: Annotated[UUID, Header()],
) -> ManualResult:
    with Session(rt.service.engine) as db:
        visible(db, rt, case_id)
    proposal = body.command
    command = (
        ChangeDisposition(kind=proposal.kind) if isinstance(proposal, Disposition) else proposal
    )
    try:
        key = resolve(rt.service, case_id, idempotency_key, command)
    except ValueError:
        raise HTTPException(409, "Manual resolution unavailable") from None
    if rt.connection is not None:
        reviewer.simulate(rt.connection, rt.source, key)
    with Session(rt.service.engine) as db:
        return ManualResult(operation_id=key, state=db.get_one(LedgerEntry, key).state)


@router.post("/cases/{case_id}/customer-access", status_code=201)
def issue_access(rt: Runtime, _operator: Operator, case_id: UUID) -> Access:
    value = (
        reviewer.new_token("review-chat", rt.reviewer_id) if rt.reviewer_id else token_urlsafe(32)
    )
    with Session(rt.service.engine) as db, db.begin():
        visible(db, rt, case_id)
        row, contact = rt.service._locked(db, case_id)
        if contact.stopped:
            raise HTTPException(409, "Contact opted out")
        row.customer_digest = digest(value)
    return Access(access_token=value)


@router.get("/chat/{case_id}")
def chat(rt: Runtime, token: Token, case_id: UUID) -> Chat:
    with Session(rt.service.engine) as db:
        customer(db, rt, case_id, token)
        _, _, status = db.execute(cases(rt.source).where(Conversation.id == case_id)).one()
    return Chat(demo=rt.demo, id=case_id, status=status, history=history(rt, case_id))


@router.post("/chat/{case_id}/messages")
def message(
    rt: Runtime,
    token: Token,
    case_id: UUID,
    body: MessageIn,
    idempotency_key: Annotated[UUID, Header()],
) -> MessageResult:
    with Session(rt.service.engine) as db:
        expected = customer(db, rt, case_id, token).customer_digest
    try:
        messages = rt.service.receive(
            case_id,
            idempotency_key,
            body.text,
            access_digest=expected,
            existing_address=reviewer.opening_address() if rt.reviewer_id else None,
        )
    except PermissionError:
        raise HTTPException(404, "Session unavailable") from None
    except (RetryTurn, ValueError):
        raise HTTPException(409, "Turn rejected or changed; refresh case") from None
    if rt.connection is not None:
        with Session(rt.connection) as db:
            key = db.get_one(Conversation, case_id).operation
        if key and reviewer.simulate(rt.connection, rt.source, key) == State.VERIFIED:
            rt.service.verified_update(case_id)
    with Session(rt.service.engine) as db:
        _, _, status = db.execute(cases(rt.source).where(Conversation.id == case_id)).one()
    return MessageResult(status=status, messages=messages)
