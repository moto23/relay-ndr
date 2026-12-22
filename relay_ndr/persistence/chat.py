from datetime import datetime
from uuid import UUID

from sqlalchemy import BigInteger, DateTime, ForeignKey, ForeignKeyConstraint, UniqueConstraint
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column

from relay_ndr.persistence.database import Base


class Contact(Base):
    __tablename__ = "chat_contact"
    source: Mapped[str] = mapped_column(primary_key=True)
    ref: Mapped[UUID] = mapped_column(primary_key=True)
    stopped: Mapped[bool]


class Conversation(Base):
    __tablename__ = "conversation"
    __table_args__ = (
        UniqueConstraint("source", "ndr_id"),
        ForeignKeyConstraint(["source", "ndr_id"], ["ndr_event.source", "ndr_event.ndr_id"]),
        ForeignKeyConstraint(
            ["source", "contact_ref"], ["chat_contact.source", "chat_contact.ref"]
        ),
    )
    id: Mapped[UUID] = mapped_column(primary_key=True)
    source: Mapped[str]
    ndr_id: Mapped[str]
    contact_ref: Mapped[UUID]
    reason: Mapped[str]
    policy: Mapped[dict] = mapped_column(JSONB)
    language: Mapped[str]
    stage: Mapped[str]
    version: Mapped[int]
    draft: Mapped[dict] = mapped_column(JSONB)
    answered: Mapped[bool]
    reminded: Mapped[bool]
    deadline: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), index=True)
    opened_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    taken_over_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    customer_digest: Mapped[str | None]
    operation: Mapped[UUID | None]


class WorkflowDecision(Base):
    """Content-free workflow evidence, committed with its conversation transition."""

    __tablename__ = "workflow_decision"
    id: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    chat_id: Mapped[UUID] = mapped_column(
        ForeignKey("conversation.id", ondelete="CASCADE"), index=True
    )
    at: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    origin: Mapped[str]
    outcome: Mapped[str]
    language: Mapped[str]
    subject: Mapped[str]


class ChatTurn(Base):
    __tablename__ = "chat_turn"
    __table_args__ = (UniqueConstraint("chat_id", "delivery_id"),)
    id: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    chat_id: Mapped[UUID] = mapped_column(ForeignKey("conversation.id"))
    delivery_id: Mapped[UUID]
    inbound: Mapped[str | None]
    outbound: Mapped[str | None]


class OperatorReply(Base):
    """The outbound turn stores the text once. Its audit marker follows session cleanup."""

    __tablename__ = "operator_reply"
    turn_id: Mapped[int] = mapped_column(
        ForeignKey("chat_turn.id", ondelete="CASCADE"), primary_key=True
    )
    sent_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))


class AddressSnapshot(Base):
    __tablename__ = "confirmed_address"
    id: Mapped[UUID] = mapped_column(primary_key=True)
    chat_id: Mapped[UUID] = mapped_column(ForeignKey("conversation.id"))
    line: Mapped[str]
    landmark: Mapped[str]
    pincode: Mapped[str]


class EvaluationChat(Base):
    """Local timer ownership survives expiry. Session capabilities stay in memory."""

    __tablename__ = "evaluation_chat"
    chat_id: Mapped[UUID] = mapped_column(
        ForeignKey("conversation.id", ondelete="CASCADE"), primary_key=True
    )
