from app import db


class DetalleVenta(db.Model):
    __tablename__ = "detalle_ventas"

    id = db.Column(db.Integer, primary_key=True)
    venta_id = db.Column(
        db.Integer,
        db.ForeignKey("ventas.id"),
        nullable=False
    )
    unidad_id = db.Column(
        db.Integer,
        db.ForeignKey("unidades.id"),
        nullable=False,
        unique=True
    )
    precio_unitario = db.Column(db.Numeric(12, 2), nullable=False)
    subtotal = db.Column(db.Numeric(12, 2), nullable=False)

    venta = db.relationship("Venta", back_populates="detalles")
    unidad = db.relationship("Unidad", back_populates="detalle_venta")
