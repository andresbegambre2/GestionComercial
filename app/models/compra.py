from app import db


class Compra(db.Model):
    __tablename__ = "compras"

    id = db.Column(db.Integer, primary_key=True)

    numero = db.Column(
        db.String(30),
        unique=True,
        nullable=False
    )

    fecha = db.Column(
        db.Date,
        nullable=False
    )

    proveedor_id = db.Column(
        db.Integer,
        db.ForeignKey("proveedores.id"),
        nullable=False
    )

    total = db.Column(
        db.Numeric(12, 2),
        nullable=False
    )

    observaciones = db.Column(db.Text)

    proveedor = db.relationship(
        "Proveedor",
        back_populates="compras"
    )

    detalles = db.relationship(
        "DetalleCompra",
        back_populates="compra",
        cascade="all, delete-orphan"
    )

    unidades = db.relationship(
        "Unidad",
        back_populates="compra"
    )
