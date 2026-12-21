"""Preserve historical Groq reservations and account for each route."""

import sqlalchemy as sa
from alembic import op

revision = "0007_inference_routes"
down_revision = "0006_eval_inference"


def upgrade() -> None:
    op.add_column(
        "eval_inference", sa.Column("provider", sa.String(), nullable=False, server_default="groq")
    )
    op.add_column("eval_inference", sa.Column("cooldown_until", sa.DateTime(timezone=True)))
    op.add_column("eval_inference", sa.Column("latency_ms", sa.Integer()))


def downgrade() -> None:
    # Refuse a lossy rollback that would silently reprice fallback traffic as Groq.
    op.execute("""DO $$ BEGIN
 IF EXISTS (SELECT FROM eval_inference WHERE provider <> 'groq') THEN
 RAISE EXCEPTION 'Preserve non-Groq provider accounting before downgrade';
 END IF; END $$""")
    for column in ("latency_ms", "cooldown_until", "provider"):
        op.drop_column("eval_inference", column)
