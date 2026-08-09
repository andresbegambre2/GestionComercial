from sqlalchemy.exc import SQLAlchemyError

from app import db
from app.models.categoria import Categoria
from app.models.producto import Producto


def crear_producto(
    codigo,
    nombre,
    descripcion,
    categoria_id,
    costo,
    precio_contado,
    precio_credito
):
    codigo = (codigo or "").strip()

    if not codigo:
        raise ValueError("El código del producto es obligatorio.")

    if Producto.query.filter_by(codigo=codigo).first() is not None:
        raise ValueError("Ya existe un producto con este código.")

    if db.session.get(Categoria, categoria_id) is None:
        raise ValueError("La categoría seleccionada no existe.")

    producto = Producto(
        codigo=codigo,
        nombre=nombre,
        descripcion=descripcion,
        categoria_id=categoria_id,
        costo=costo,
        precio_contado=precio_contado,
        precio_credito=precio_credito,
        activo=True
    )

    try:
        db.session.add(producto)
        db.session.commit()
    except SQLAlchemyError:
        db.session.rollback()
        raise

    return producto


def obtener_productos():
    return (
        Producto.query
        .order_by(Producto.nombre.asc())
        .all()
    )


def obtener_producto(producto_id):
    return db.session.get(Producto, producto_id)


def actualizar_producto(
    producto,
    codigo,
    nombre,
    descripcion,
    categoria_id,
    costo,
    precio_contado,
    precio_credito
):
    producto.codigo = codigo
    producto.nombre = nombre
    producto.descripcion = descripcion
    producto.categoria_id = categoria_id
    producto.costo = costo
    producto.precio_contado = precio_contado
    producto.precio_credito = precio_credito

    db.session.commit()

    return producto


def desactivar_producto(producto):
    producto.activo = False

    db.session.commit()

    return producto
