from app import db
from app.models.categoria import Categoria


def crear_categoria(nombre, descripcion=None):
    categoria = Categoria(
        nombre=nombre,
        descripcion=descripcion
    )

    db.session.add(categoria)
    db.session.commit()

    return categoria


def obtener_categorias():
    return Categoria.query.order_by(Categoria.nombre.asc()).all()


def obtener_categoria(categoria_id):
    return db.session.get(Categoria, categoria_id)