from app import db


class Proveedor(db.Model):
    __tablename__ = "proveedores"

    id = db.Column(db.Integer, primary_key=True)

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

    compras = db.relationship(
        "Compra",
        back_populates="proveedor"
    )