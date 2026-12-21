from datetime import datetime
from uuid import UUID

from sqlalchemy import BigInteger, DateTime, ForeignKey, ForeignKeyConstraint, Index, func, text
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column

from relay_ndr.persistence.database import Base


class LedgerEntry(Base):
    __tablename__ = "write_operation"
    __table_args__ = (
        ForeignKeyConstraint(["source", "ndr_id"], ["ndr_event.source", "ndr_event.ndr_id"]),
        Index(
            "uq_write_active_shipment",
            "source",
            "awb",
            unique=True,
            postgresql_where=text("state NOT IN ('verified', 'rejected')"),
        ),
        Index("ix_write_due", "eligible_at"),
        Index("ix_write_shipment", "source", "awb"),
    )

    key: Mapped[UUID] = mapped_column(primary_key=True)
    source: Mapped[str]
    ndr_id: Mapped[str]
    awb: Mapped[str]
    command: Mapped[dict] = mapped_column(JSONB)
    state: Mapped[str]
    writes: Mapped[int]
    checks: Mapped[int]
    eligible_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    claim: Mapped[UUID | None]


class AuditEvent(Base):
    __tablename__ = "write_audit"
    __table_args__ = (Index("ix_write_audit_operation", "operation_key", "id"),)

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    operation_key: Mapped[UUID] = mapped_column(ForeignKey("write_operation.key"))
    occurred_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.clock_timestamp()
    )
    state: Mapped[str]
    reason: Mapped[str]
