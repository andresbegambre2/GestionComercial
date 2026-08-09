"""feat: add customer identification

Revision ID: c5a9e2f7d1b3
Revises: b8f1a6d4c2e9
Create Date: 2026-08-09
"""
from alembic import op
import sqlalchemy as sa


revision = "c5a9e2f7d1b3"
down_revision = "b8f1a6d4c2e9"
branch_labels = None
depends_on = None


def upgrade():
    op.add_column("clientes", sa.Column("cedula", sa.String(length=20), nullable=True))
    # Las instalaciones anteriores no contaban con cédula. Conservamos sus
    # registros con un identificador numérico temporal y único para que el
    # administrador pueda actualizar la cédula real desde la aplicación.
    op.execute("UPDATE clientes SET cedula = LPAD(CAST(id AS CHAR), 20, '0') WHERE cedula IS NULL")

    with op.batch_alter_table("clientes", schema=None) as batch_op:
        batch_op.alter_column("cedula", existing_type=sa.String(length=20), nullable=False)
        batch_op.create_unique_constraint("uq_clientes_cedula", ["cedula"])


def downgrade():
    with op.batch_alter_table("clientes", schema=None) as batch_op:
        batch_op.drop_constraint("uq_clientes_cedula", type_="unique")
        batch_op.drop_column("cedula")
