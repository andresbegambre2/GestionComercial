from decimal import Decimal, InvalidOperation

from sqlalchemy.exc import SQLAlchemyError

from app import db
from app.models.compra import Compra
from app.models.detalle_compra import DetalleCompra
from app.models.producto import Producto
from app.models.proveedor import Proveedor
from app.models.unidad import Unidad


def generar_numero_compra():
    ultima_compra = (
        Compra.query
        .order_by(Compra.id.desc())
        .first()
    )

    siguiente = 1 if ultima_compra is None else ultima_compra.id + 1

    return f"COM-{siguiente:06d}"


def crear_compra(proveedor_id, fecha, observaciones, detalles):
    if not detalles:
        raise ValueError("Debes agregar al menos un producto a la compra.")

    try:
        with db.session.begin_nested():
            proveedor = db.session.get(Proveedor, proveedor_id)

            if proveedor is None or not proveedor.activo:
                raise ValueError("El proveedor seleccionado no existe.")

            compra = Compra(
                numero=generar_numero_compra(),
                fecha=fecha,
                proveedor_id=proveedor.id,
                total=Decimal("0.00"),
                observaciones=observaciones or None
            )

            db.session.add(compra)
            db.session.flush()

            total = Decimal("0.00")
            productos_agregados = set()

            for detalle in detalles:
                producto_id = _obtener_producto_id(detalle.get("producto_id"))
                cantidad = _obtener_cantidad(detalle.get("cantidad"))
                costo_unitario = _obtener_costo_unitario(
                    detalle.get("costo_unitario")
                )

                if producto_id in productos_agregados:
                    raise ValueError(
                        "No puedes agregar el mismo producto más de una vez."
                    )

                producto = db.session.get(Producto, producto_id)

                if producto is None or not producto.activo:
                    raise ValueError(
                        "Uno de los productos seleccionados no está disponible."
                    )

                productos_agregados.add(producto_id)

                subtotal = (
                    Decimal(cantidad) * costo_unitario
                ).quantize(Decimal("0.01"))

                detalle_compra = DetalleCompra(
                    producto_id=producto.id,
                    cantidad=cantidad,
                    costo_unitario=costo_unitario,
                    subtotal=subtotal
                )
                compra.detalles.append(detalle_compra)
                db.session.flush()

                for _ in range(cantidad):
                    unidad = Unidad(
                        codigo="PENDIENTE",
                        estado="DISPONIBLE",
                        producto_id=producto.id,
                        compra_id=compra.id
                    )
                    db.session.add(unidad)
                    db.session.flush()
                    unidad.codigo = f"UNI-{unidad.id:06d}"

                total += subtotal

            compra.total = total.quantize(Decimal("0.01"))

        db.session.commit()
    except (ValueError, SQLAlchemyError):
        db.session.rollback()
        raise

    return compra


def obtener_compras():
    return Compra.query.order_by(Compra.fecha.desc(), Compra.id.desc()).all()


def obtener_compra(compra_id):
    return db.session.get(Compra, compra_id)


def _obtener_producto_id(valor):
    try:
        producto_id = int(valor)
    except (TypeError, ValueError):
        raise ValueError("Debes seleccionar un producto válido.") from None

    if producto_id <= 0:
        raise ValueError("Debes seleccionar un producto válido.")

    return producto_id


def _obtener_cantidad(valor):
    try:
        cantidad = int(valor)
    except (TypeError, ValueError):
        raise ValueError("La cantidad de cada producto debe ser un número entero.") from None

    if cantidad <= 0:
        raise ValueError("La cantidad de cada producto debe ser mayor que cero.")

    return cantidad


def _obtener_costo_unitario(valor):
    try:
        costo_unitario = Decimal(str(valor))
    except (InvalidOperation, TypeError, ValueError):
        raise ValueError("El costo unitario debe ser un valor válido.") from None

    if not costo_unitario.is_finite():
        raise ValueError("El costo unitario debe ser un valor válido.")

    if costo_unitario < 0:
        raise ValueError("El costo unitario no puede ser negativo.")

    if costo_unitario.as_tuple().exponent < -2:
        raise ValueError("El costo unitario puede tener máximo dos decimales.")

    return costo_unitario.quantize(Decimal("0.01"))
