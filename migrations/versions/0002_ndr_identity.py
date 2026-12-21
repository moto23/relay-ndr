"""Record source-scoped identities from NDR events."""

import sqlalchemy as sa
from alembic import op

revision = "0002_ndr_identity"
down_revision = "0001_baseline"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "ndr_event",
        sa.Column("source", sa.String(), primary_key=True),
        sa.Column("ndr_id", sa.String(), primary_key=True),
        sa.Column("awb", sa.String(), nullable=False),
    )


def downgrade() -> None:
    op.drop_table("ndr_event")
