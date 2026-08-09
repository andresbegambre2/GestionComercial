"""add credit due date

Revision ID: d6e8f2a4b3c1
Revises: c5a9e2f7d1b3
"""
from alembic import op
import sqlalchemy as sa

revision = "d6e8f2a4b3c1"
down_revision = "c5a9e2f7d1b3"
branch_labels = None
depends_on = None


def upgrade():
    op.add_column("ventas", sa.Column("fecha_vencimiento", sa.Date(), nullable=True))


def downgrade():
    op.drop_column("ventas", "fecha_vencimiento")
