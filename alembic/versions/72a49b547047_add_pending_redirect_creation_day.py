"""add_pending_redirect_creation_day

Revision ID: 72a49b547047
Revises: 1d9095f58579
Create Date: 2026-12-31 18:56:13.619463

"""

import sqlalchemy as sa

from alembic import op

# revision identifiers, used by Alembic.
revision = "72a49b547047"
down_revision = "1d9095f58579"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column("redirects_pending", sa.Column("creation_day", sa.Date(), nullable=True))


def downgrade() -> None:
    op.drop_column("redirects_pending", "creation_day")
