"""feat: add purchase to inventory units

Revision ID: 9a4b2c6d8e1f
Revises: 11548e1e1a0f
Create Date: 2026-08-09

"""
from alembic import op
import sqlalchemy as sa


revision = "9a4b2c6d8e1f"
down_revision = "11548e1e1a0f"
branch_labels = None
depends_on = None


def upgrade():
    with op.batch_alter_table("unidades", schema=None) as batch_op:
        batch_op.add_column(sa.Column("compra_id", sa.Integer(), nullable=True))
        batch_op.create_foreign_key(
            "fk_unidades_compra_id",
            "compras",
            ["compra_id"],
            ["id"]
        )


def downgrade():
    with op.batch_alter_table("unidades", schema=None) as batch_op:
        batch_op.drop_constraint("fk_unidades_compra_id", type_="foreignkey")
        batch_op.drop_column("compra_id")
