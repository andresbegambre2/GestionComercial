"""add documents and collections

Revision ID: a1b2c3d4e5f6
Revises: f4e8a1d2c9b0
"""
from alembic import op
import sqlalchemy as sa

revision = "a1b2c3d4e5f6"
down_revision = "f4e8a1d2c9b0"
branch_labels = None
depends_on = None


def upgrade():
    op.create_table("documentos_archivo", sa.Column("id", sa.Integer(), primary_key=True), sa.Column("clave", sa.String(255), nullable=False), sa.Column("nombre_original", sa.String(255), nullable=False), sa.Column("tipo_mime", sa.String(100), nullable=False), sa.Column("tamano", sa.Integer(), nullable=False), sa.Column("creado_en", sa.DateTime(), nullable=False), sa.UniqueConstraint("clave"))
    op.create_table("recibos_pago", sa.Column("id", sa.Integer(), primary_key=True), sa.Column("numero", sa.String(50), nullable=False), sa.Column("fecha", sa.Date(), nullable=False), sa.Column("valor", sa.Numeric(12,2), nullable=False), sa.Column("saldo_anterior", sa.Numeric(12,2), nullable=False), sa.Column("saldo_posterior", sa.Numeric(12,2), nullable=False), sa.Column("pago_id", sa.Integer(), nullable=False), sa.Column("venta_id", sa.Integer(), nullable=False), sa.Column("cliente_id", sa.Integer(), nullable=False), sa.Column("archivo_id", sa.Integer()), sa.ForeignKeyConstraint(["pago_id"],["pagos_venta.id"]), sa.ForeignKeyConstraint(["venta_id"],["ventas.id"]), sa.ForeignKeyConstraint(["cliente_id"],["clientes.id"]), sa.ForeignKeyConstraint(["archivo_id"],["documentos_archivo.id"]), sa.UniqueConstraint("numero"), sa.UniqueConstraint("pago_id"))
    op.create_table("facturas_finales", sa.Column("id", sa.Integer(), primary_key=True), sa.Column("numero", sa.String(50), nullable=False), sa.Column("fecha", sa.Date(), nullable=False), sa.Column("venta_id", sa.Integer(), nullable=False), sa.Column("cliente_id", sa.Integer(), nullable=False), sa.Column("archivo_id", sa.Integer()), sa.ForeignKeyConstraint(["venta_id"],["ventas.id"]), sa.ForeignKeyConstraint(["cliente_id"],["clientes.id"]), sa.ForeignKeyConstraint(["archivo_id"],["documentos_archivo.id"]), sa.UniqueConstraint("numero"), sa.UniqueConstraint("venta_id"))
    op.create_table("gestiones_cobranza", sa.Column("id", sa.Integer(), primary_key=True), sa.Column("venta_id", sa.Integer(), nullable=False), sa.Column("cliente_id", sa.Integer(), nullable=False), sa.Column("fecha_hora", sa.DateTime(), nullable=False), sa.Column("tipo", sa.String(30), nullable=False), sa.Column("resultado", sa.String(30), nullable=False), sa.Column("observacion", sa.Text()), sa.Column("compromiso", sa.String(200)), sa.Column("fecha_prometida", sa.Date()), sa.Column("estado", sa.String(20), nullable=False), sa.ForeignKeyConstraint(["venta_id"],["ventas.id"]), sa.ForeignKeyConstraint(["cliente_id"],["clientes.id"]))
    op.create_index("ix_gestiones_cobranza_venta_id", "gestiones_cobranza", ["venta_id"])
    op.create_index("ix_gestiones_cobranza_cliente_id", "gestiones_cobranza", ["cliente_id"])


def downgrade():
    op.drop_index("ix_gestiones_cobranza_cliente_id", table_name="gestiones_cobranza")
    op.drop_index("ix_gestiones_cobranza_venta_id", table_name="gestiones_cobranza")
    op.drop_table("gestiones_cobranza")
    op.drop_table("facturas_finales")
    op.drop_table("recibos_pago")
    op.drop_table("documentos_archivo")
