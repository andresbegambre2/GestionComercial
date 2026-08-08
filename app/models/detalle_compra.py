from app import db


class DetalleCompra(db.Model):
    __tablename__ = "detalle_compras"

    id = db.Column(
        db.Integer,
        primary_key=True
    )

    compra_id = db.Column(
        db.Integer,
        db.ForeignKey("compras.id"),
        nullable=False
    )

    producto_id = db.Column(
        db.Integer,
        db.ForeignKey("productos.id"),
        nullable=False
    )

    cantidad = db.Column(
        db.Integer,
        nullable=False
    )

    costo_unitario = db.Column(
        db.Numeric(12, 2),
        nullable=False
    )

    subtotal = db.Column(
        db.Numeric(12, 2),
        nullable=False
    )

    compra = db.relationship(
        "Compra",
        back_populates="detalles"
    )

    producto = db.relationship(
        "Producto"
    )