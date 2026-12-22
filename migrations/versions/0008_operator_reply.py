"""Attribute operator replies without rewriting existing conversations."""

import sqlalchemy as sa
from alembic import op

revision = "0008_operator_reply"
down_revision = "0007_inference_routes"


def upgrade() -> None:
    op.create_table(
        "operator_reply",
        sa.Column(
            "turn_id",
            sa.BigInteger(),
            sa.ForeignKey("chat_turn.id", ondelete="CASCADE"),
            primary_key=True,
            autoincrement=False,
        ),
        sa.Column("sent_at", sa.DateTime(timezone=True), nullable=False),
    )


def downgrade() -> None:
    if op.get_bind().scalar(sa.text("SELECT EXISTS (SELECT FROM operator_reply)")):
        raise RuntimeError("Preserve reply attribution by restoring the pre-upgrade backup")
    op.drop_table("operator_reply")
