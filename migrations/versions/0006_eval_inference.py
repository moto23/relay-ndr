"""Content-free evaluator inference reservations."""

import sqlalchemy as sa
from alembic import op

revision = "0006_eval_inference"
down_revision = "0005_frontend_access"


def upgrade() -> None:
    op.create_table(
        "evaluation_chat",
        sa.Column(
            "chat_id",
            sa.Uuid(),
            sa.ForeignKey("conversation.id", ondelete="CASCADE"),
            primary_key=True,
        ),
    )
    op.create_table(
        "eval_inference",
        sa.Column("id", sa.Uuid(), primary_key=True),
        sa.Column("started", sa.DateTime(timezone=True), nullable=False),
        sa.Column("outcome", sa.String(), nullable=False),
        sa.Column("input_tokens", sa.Integer()),
        sa.Column("output_tokens", sa.Integer()),
    )


def downgrade() -> None:
    op.drop_table("evaluation_chat")
    op.drop_table("eval_inference")
