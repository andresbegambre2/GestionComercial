from sqlalchemy import func, select
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import selectinload

from app import db
from app.models.compra import Compra
from app.models.detalle_compra import DetalleCompra
from app.models.producto import Producto
from app.models.unidad import Unidad


def generar_codigo_unidad():
    ultima_unidad = (
        Unidad.query
        .order_by(Unidad.id.desc())
        .first()
    )

    if ultima_unidad is None:
        siguiente = 1
    else:
        siguiente = ultima_unidad.id + 1

    return f"UNI-{siguiente:06d}"


def obtener_inventario_disponible(limite=10):
    consulta = Unidad.query.filter_by(estado="DISPONIBLE").options(
        selectinload(Unidad.producto)
    ).order_by(Unidad.fecha_ingreso.asc(), Unidad.id.asc())
    return {
        "total": consulta.count(),
        "unidades": consulta.limit(limite).all(),
    }


def crear_unidad(producto_id, numero_serie=None):
    producto = db.session.get(Producto, producto_id)
    if producto is None or not producto.activo:
        raise ValueError("El producto seleccionado no está disponible.")

    unidad = Unidad(
        codigo=generar_codigo_unidad(),
        numero_serie=(numero_serie or "").strip() or None,
        producto_id=producto.id,
        estado="DISPONIBLE"
    )

    try:
        db.session.add(unidad)
        db.session.commit()
    except SQLAlchemyError:
        db.session.rollback()
        raise

    return unidad


def obtener_detalle_compra(compra_id, detalle_id):
    return (
        DetalleCompra.query
        .filter_by(id=detalle_id, compra_id=compra_id)
        .first()
    )


def obtener_resumen_unidades_compra(compra):
    cantidades = dict(
        db.session.query(
            Unidad.producto_id,
            func.count(Unidad.id)
        )
        .filter(Unidad.compra_id == compra.id)
        .group_by(Unidad.producto_id)
        .all()
    )

    return [
        {
            "detalle": detalle,
            "registradas": cantidades.get(detalle.producto_id, 0),
            "pendientes": max(
                detalle.cantidad - cantidades.get(detalle.producto_id, 0),
                0
            )
        }
        for detalle in compra.detalles
    ]


def registrar_unidad_desde_compra(compra_id, detalle_id, numero_serie=None):
    try:
        with db.session.begin_nested():
            detalle = db.session.execute(
                select(DetalleCompra)
                .where(
                    DetalleCompra.id == detalle_id,
                    DetalleCompra.compra_id == compra_id
                )
                .with_for_update()
            ).scalar_one_or_none()

            if detalle is None:
                raise ValueError("El detalle de compra seleccionado no existe.")

            compra = db.session.get(Compra, compra_id)

            if compra is None:
                raise ValueError("La compra seleccionada no existe.")

            unidades_registradas = db.session.scalar(
                select(func.count(Unidad.id))
                .where(
                    Unidad.compra_id == compra.id,
                    Unidad.producto_id == detalle.producto_id
                )
            )

            if unidades_registradas >= detalle.cantidad:
                raise ValueError(
                    "Ya registraste todas las unidades compradas de este producto."
                )

            unidad = Unidad(
                codigo=generar_codigo_unidad(),
                numero_serie=numero_serie or None,
                estado="DISPONIBLE",
                producto_id=detalle.producto_id,
                compra_id=compra.id
            )

            db.session.add(unidad)

        db.session.commit()
    except (ValueError, SQLAlchemyError):
        db.session.rollback()
        raise

    return unidad
