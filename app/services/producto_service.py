from app import db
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

    db.session.add(producto)
    db.session.commit()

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