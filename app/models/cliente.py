from app import db


class Cliente(db.Model):
    __tablename__ = "clientes"

    id = db.Column(db.Integer, primary_key=True)

    cedula = db.Column(
        db.String(20),
        nullable=False,
        unique=True
    )

    nombre = db.Column(
        db.String(150),
        nullable=False
    )

    telefono = db.Column(
        db.String(30)
    )

    direccion = db.Column(
        db.String(200)
    )

    municipio = db.Column(
        db.String(100)
    )

    observaciones = db.Column(
        db.Text
    )

    activo = db.Column(
        db.Boolean,
        default=True,
        nullable=False
    )

    ventas = db.relationship(
        "Venta",
        back_populates="cliente"
    )
