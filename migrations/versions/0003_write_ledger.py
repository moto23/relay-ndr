"""Persist confirmed write intents, worker claims, and audit events."""

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects.postgresql import JSONB

revision = "0003_write_ledger"
down_revision = "0002_ndr_identity"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "write_operation",
        sa.Column("key", sa.Uuid(), primary_key=True),
        sa.Column("source", sa.String(), nullable=False),
        sa.Column("ndr_id", sa.String(), nullable=False),
        sa.Column("awb", sa.String(), nullable=False),
        sa.Column("command", JSONB(), nullable=False),
        sa.Column("state", sa.String(), nullable=False),
        sa.Column("writes", sa.Integer(), nullable=False),
        sa.Column("checks", sa.Integer(), nullable=False),
        sa.Column("eligible_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("claim", sa.Uuid()),
        sa.ForeignKeyConstraint(["source", "ndr_id"], ["ndr_event.source", "ndr_event.ndr_id"]),
    )
    op.create_index(
        "uq_write_active_shipment",
        "write_operation",
        ["source", "awb"],
        unique=True,
        postgresql_where=sa.text("state NOT IN ('verified', 'rejected')"),
    )
    op.create_index("ix_write_due", "write_operation", ["eligible_at"])
    op.create_index("ix_write_shipment", "write_operation", ["source", "awb"])
    op.create_table(
        "write_audit",
        sa.Column("id", sa.BigInteger(), primary_key=True),
        sa.Column("operation_key", sa.Uuid(), sa.ForeignKey("write_operation.key"), nullable=False),
        sa.Column(
            "occurred_at",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.func.clock_timestamp(),
        ),
        sa.Column("state", sa.String(), nullable=False),
        sa.Column("reason", sa.String(), nullable=False),
    )
    op.create_index("ix_write_audit_operation", "write_audit", ["operation_key", "id"])


def downgrade() -> None:
    op.drop_table("write_audit")
    op.drop_table("write_operation")
