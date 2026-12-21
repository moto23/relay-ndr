"""Track frontend session access and conversation milestone times."""

import sqlalchemy as sa
from alembic import op

revision = "0005_frontend_access"
down_revision = "0004_chat"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column("conversation", sa.Column("opened_at", sa.DateTime(timezone=True)))
    op.add_column("conversation", sa.Column("taken_over_at", sa.DateTime(timezone=True)))
    op.add_column("conversation", sa.Column("customer_digest", sa.String()))


def downgrade() -> None:
    for field in ("customer_digest", "taken_over_at", "opened_at"):
        op.drop_column("conversation", field)
