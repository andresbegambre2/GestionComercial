from app import db


class Producto(db.Model):
    __tablename__ = "productos"

    id = db.Column(db.Integer, primary_key=True)

    codigo = db.Column(db.String(20), unique=True, nullable=False)

    nombre = db.Column(db.String(150), nullable=False)

    descripcion = db.Column(db.Text)

    categoria_id = db.Column(
        db.Integer,
        db.ForeignKey("categorias.id"),
        nullable=False
    )

    costo = db.Column(db.Numeric(12, 2), nullable=False)

    precio_contado = db.Column(db.Numeric(12, 2), nullable=False)

    precio_credito = db.Column(db.Numeric(12, 2), nullable=False)

    activo = db.Column(db.Boolean, default=True, nullable=False)

    categoria = db.relationship(
        "Categoria",
        back_populates="productos"
    )

    unidades = db.relationship(
        "Unidad",
        back_populates="producto",
        cascade="all, delete-orphan"
    )