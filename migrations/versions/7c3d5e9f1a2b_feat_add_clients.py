"""feat: add clients

Revision ID: 7c3d5e9f1a2b
Revises: 9a4b2c6d8e1f
Create Date: 2026-08-09

"""
from alembic import op
import sqlalchemy as sa


revision = "7c3d5e9f1a2b"
down_revision = "9a4b2c6d8e1f"
branch_labels = None
depends_on = None


def upgrade():
    op.create_table(
        "clientes",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("nombre", sa.String(length=150), nullable=False),
        sa.Column("telefono", sa.String(length=30), nullable=True),
        sa.Column("direccion", sa.String(length=200), nullable=True),
        sa.Column("municipio", sa.String(length=100), nullable=True),
        sa.Column("observaciones", sa.Text(), nullable=True),
        sa.Column("activo", sa.Boolean(), nullable=False),
        sa.PrimaryKeyConstraint("id")
    )


def downgrade():
    op.drop_table("clientes")
