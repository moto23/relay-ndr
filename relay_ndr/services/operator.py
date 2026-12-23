"""Operator actions share the conversation locks and command submission rules."""

from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import Session

from relay_ndr.domain.chat import BrandPolicy, valid_day
from relay_ndr.domain.chat_copy import say
from relay_ndr.domain.recovery import ChangeDisposition, Reattempt, State
from relay_ndr.persistence.chat import ChatTurn, Conversation, OperatorReply
from relay_ndr.persistence.ledger import LedgerEntry
from relay_ndr.services.conversations import ACTIVE, ConversationService
from relay_ndr.services.writeback import submit_in_session


def takeover(service: ConversationService, case_id: UUID) -> None:
    with Session(service.engine) as db, db.begin():
        row, contact = service._locked(db, case_id)
        if contact.stopped:
            raise ValueError("Case cannot be taken over")
        if row.stage == "human":
            return
        if row.operation is not None:
            prior = db.get_one(LedgerEntry, row.operation, with_for_update=True)
            failed = prior.state in (State.ESCALATED, State.REJECTED)
            disputed = prior.state == State.VERIFIED and row.stage == "handoff"
            if not (failed or disputed) or row.stage not in {"submitted", "handoff"}:
                raise ValueError("Case cannot be taken over")
            # Retain ambiguous and disputed operations for reply-only review.
            if prior.state == State.REJECTED:
                row.operation = None
        elif row.stage not in ACTIVE | {"handoff", "provider_unavailable"}:
            raise ValueError("Case cannot be taken over")
        row.stage = "human"
        row.taken_over_at = service.clock()
        row.deadline = None
        row.draft = {}
        row.version += 1


def resolve(
    service: ConversationService, case_id: UUID, key: UUID, command: Reattempt | ChangeDisposition
) -> UUID:
    with Session(service.engine) as db, db.begin():
        row, contact = service._locked(db, case_id)
        if contact.stopped or row.taken_over_at is None:
            raise ValueError("Manual resolution unavailable")
        prior = db.get(LedgerEntry, key)
        if row.operation == key and prior and prior.command == command.model_dump(mode="json"):
            return key
        policy = BrandPolicy.model_validate(row.policy)
        if (
            row.operation
            or row.stage != "human"
            or not service.allows(policy, row.reason, command.kind)
        ):
            raise ValueError("Manual action prohibited")
        if isinstance(command, Reattempt) and not valid_day(
            command.day.isoformat(), service._today()
        ):
            raise ValueError("Invalid delivery day")
        service.record(db, row, "operator_attested", command.kind, origin="operator")
        submit_in_session(db, key, row.source, row.ndr_id, command)
        row.stage, row.operation = "submitted", key
        row.version += 1
        return key


def reply_options(row: Conversation) -> list[str]:
    if row.stage != "human" or row.taken_over_at is None:
        return []
    if row.operation:
        return [say("operator_review", row.language)]
    policy = BrandPolicy.model_validate(row.policy)
    keys = ["operator_review", "help"]
    if ConversationService.allows(policy, row.reason, "reattempt"):
        keys.append("slot")
    if ConversationService.allows(policy, row.reason, "prepaid"):
        keys.append("operator_prepaid")
    return [say(key, row.language) for key in keys]


def send_reply(
    service: ConversationService, case_id: UUID, source: str, key: UUID, text: str
) -> None:
    with Session(service.engine) as db, db.begin():
        row, contact = service._locked(db, case_id)
        if row.source != source or contact.stopped:
            raise ValueError("Reply unavailable")
        prior = db.scalar(
            select(ChatTurn).where(ChatTurn.chat_id == case_id, ChatTurn.delivery_id == key)
        )
        if prior:
            if prior.outbound == text and db.get(OperatorReply, prior.id):
                return
            raise ValueError("Conflicting delivery")
        # Revalidate the exact preview after locking, including the current language and policy.
        if text not in reply_options(row):
            raise ValueError("Reply unavailable")
        turn = ChatTurn(chat_id=case_id, delivery_id=key, outbound=text)
        db.add(turn)
        db.flush()
        db.add(OperatorReply(turn_id=turn.id, sent_at=service.clock()))
