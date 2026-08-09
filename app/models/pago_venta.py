from app import db


class PagoVenta(db.Model):
    __tablename__ = "pagos_venta"

    id = db.Column(db.Integer, primary_key=True)
    venta_id = db.Column(
        db.Integer,
        db.ForeignKey("ventas.id"),
        nullable=False
    )
    fecha = db.Column(db.Date, nullable=False)
    valor = db.Column(db.Numeric(12, 2), nullable=False)
    observaciones = db.Column(db.Text)

    venta = db.relationship("Venta", back_populates="pagos")
