from app import db


class Venta(db.Model):
    __tablename__ = "ventas"

    id = db.Column(db.Integer, primary_key=True)
    numero = db.Column(db.String(30), unique=True, nullable=False)
    fecha = db.Column(db.Date, nullable=False)
    fecha_vencimiento = db.Column(db.Date, nullable=True)
    cliente_id = db.Column(
        db.Integer,
        db.ForeignKey("clientes.id"),
        nullable=False
    )
    tipo_pago = db.Column(db.String(20), nullable=False)
    total = db.Column(db.Numeric(12, 2), nullable=False)
    saldo = db.Column(db.Numeric(12, 2), nullable=False)
    estado = db.Column(db.String(20), nullable=False)
    observaciones = db.Column(db.Text)

    cliente = db.relationship("Cliente", back_populates="ventas")
    detalles = db.relationship(
        "DetalleVenta",
        back_populates="venta",
        cascade="all, delete-orphan"
    )
    pagos = db.relationship(
        "PagoVenta",
        back_populates="venta",
        cascade="all, delete-orphan"
    )
