from datetime import date

from app import db


class Unidad(db.Model):
    __tablename__ = "unidades"

    id = db.Column(
        db.Integer,
        primary_key=True
    )

    codigo = db.Column(
        db.String(30),
        unique=True,
        nullable=False
    )

    numero_serie = db.Column(
        db.String(100),
        unique=True
    )

    estado = db.Column(
        db.String(20),
        nullable=False,
        default="DISPONIBLE"
    )

    fecha_ingreso = db.Column(
        db.Date,
        nullable=False,
        default=date.today
    )

    producto_id = db.Column(
        db.Integer,
        db.ForeignKey("productos.id"),
        nullable=False
    )

    producto = db.relationship(
        "Producto",
        back_populates="unidades"
    )