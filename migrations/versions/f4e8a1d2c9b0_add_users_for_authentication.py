"""add users for authentication

Revision ID: f4e8a1d2c9b0
Revises: d6e8f2a4b3c1
"""
from alembic import op
import sqlalchemy as sa


revision = "f4e8a1d2c9b0"
down_revision = "d6e8f2a4b3c1"
branch_labels = None
depends_on = None


def upgrade():
    op.create_table(
        "usuarios",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("nombre_usuario", sa.String(length=80), nullable=False),
        sa.Column("password_hash", sa.String(length=255), nullable=False),
        sa.Column("activo", sa.Boolean(), nullable=False, server_default=sa.true()),
        sa.UniqueConstraint("nombre_usuario"),
    )


def downgrade():
    op.drop_table("usuarios")
