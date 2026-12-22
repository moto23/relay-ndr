"""Keep workflow evidence separate from transcripts and carrier operations."""

import sqlalchemy as sa
from alembic import op

revision = "0009_workflow_decision"
down_revision = "0008_operator_reply"


def upgrade() -> None:
    op.create_table(
        "workflow_decision",
        sa.Column("id", sa.BigInteger(), primary_key=True),
        sa.Column(
            "chat_id",
            sa.Uuid(),
            sa.ForeignKey("conversation.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column("at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("origin", sa.String(), nullable=False),
        sa.Column("outcome", sa.String(), nullable=False),
        sa.Column("language", sa.String(), nullable=False),
        sa.Column("subject", sa.String(), nullable=False),
    )
    op.create_index("ix_workflow_decision_chat_id", "workflow_decision", ["chat_id"])


def downgrade() -> None:
    if op.get_bind().scalar(sa.text("SELECT EXISTS (SELECT FROM workflow_decision)")):
        raise RuntimeError("Restore the previous snapshot to preserve workflow evidence")
    op.drop_table("workflow_decision")
