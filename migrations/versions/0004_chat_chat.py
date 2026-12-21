"""Durable recovery conversations and confirmed addresses.

Revision ID: 0004_chat
Revises: 0003_write_ledger
"""

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

revision = "0004_chat"
down_revision = "0003_write_ledger"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "chat_contact",
        sa.Column("source", sa.String(), nullable=False),
        sa.Column("ref", sa.Uuid(), nullable=False),
        sa.Column("stopped", sa.Boolean(), nullable=False),
        sa.PrimaryKeyConstraint("source", "ref"),
    )
    op.create_table(
        "conversation",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("source", sa.String(), nullable=False),
        sa.Column("ndr_id", sa.String(), nullable=False),
        sa.Column("contact_ref", sa.Uuid(), nullable=False),
        sa.Column("reason", sa.String(), nullable=False),
        sa.Column("policy", postgresql.JSONB(astext_type=sa.Text()), nullable=False),
        sa.Column("language", sa.String(), nullable=False),
        sa.Column("stage", sa.String(), nullable=False),
        sa.Column("version", sa.Integer(), nullable=False),
        sa.Column("draft", postgresql.JSONB(astext_type=sa.Text()), nullable=False),
        sa.Column("answered", sa.Boolean(), nullable=False),
        sa.Column("reminded", sa.Boolean(), nullable=False),
        sa.Column("deadline", sa.DateTime(timezone=True), nullable=True),
        sa.Column("operation", sa.Uuid(), nullable=True),
        sa.ForeignKeyConstraint(
            ["source", "contact_ref"],
            ["chat_contact.source", "chat_contact.ref"],
        ),
        sa.ForeignKeyConstraint(
            ["source", "ndr_id"],
            ["ndr_event.source", "ndr_event.ndr_id"],
        ),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("source", "ndr_id"),
    )
    op.create_index(op.f("ix_conversation_deadline"), "conversation", ["deadline"], unique=False)
    op.create_table(
        "chat_turn",
        sa.Column("id", sa.BigInteger(), nullable=False),
        sa.Column("chat_id", sa.Uuid(), nullable=False),
        sa.Column("delivery_id", sa.Uuid(), nullable=False),
        sa.Column("inbound", sa.String(), nullable=True),
        sa.Column("outbound", sa.String(), nullable=True),
        sa.ForeignKeyConstraint(
            ["chat_id"],
            ["conversation.id"],
        ),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("chat_id", "delivery_id"),
    )
    op.create_table(
        "confirmed_address",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("chat_id", sa.Uuid(), nullable=False),
        sa.Column("line", sa.String(), nullable=False),
        sa.Column("landmark", sa.String(), nullable=False),
        sa.Column("pincode", sa.String(), nullable=False),
        sa.ForeignKeyConstraint(
            ["chat_id"],
            ["conversation.id"],
        ),
        sa.PrimaryKeyConstraint("id"),
    )


def downgrade() -> None:
    op.drop_table("confirmed_address")
    op.drop_table("chat_turn")
    op.drop_index(op.f("ix_conversation_deadline"), table_name="conversation")
    op.drop_table("conversation")
    op.drop_table("chat_contact")
