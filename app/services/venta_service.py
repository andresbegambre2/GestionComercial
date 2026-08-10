from decimal import Decimal, InvalidOperation

from sqlalchemy import select
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import selectinload

from app import db
from app.models.cliente import Cliente
from app.models.detalle_venta import DetalleVenta
from app.models.pago_venta import PagoVenta
from app.models.unidad import Unidad
from app.models.venta import Venta


def generar_numero_venta():
    ultima = Venta.query.order_by(Venta.id.desc()).first()
    return f"VEN-{1 if ultima is None else ultima.id + 1:06d}"


def crear_venta(cliente_id, fecha, tipo_pago, abono_inicial, observaciones, unidad_ids, fecha_vencimiento=None):
    ids = _obtener_unidad_ids(unidad_ids)
    try:
        cliente_id = int(cliente_id)
    except (TypeError, ValueError):
        raise ValueError("Debes seleccionar un cliente válido.") from None
    if cliente_id <= 0:
        raise ValueError("Debes seleccionar un cliente válido.")
    tipo_pago = str(tipo_pago).upper()
    if tipo_pago not in {"CONTADO", "CREDITO"}:
        raise ValueError("La forma de pago seleccionada no es válida.")
    if tipo_pago == "CREDITO" and fecha_vencimiento is None:
        raise ValueError("La fecha de vencimiento es obligatoria para una venta a crédito.")
    if fecha_vencimiento is not None and fecha_vencimiento < fecha:
        raise ValueError("La fecha de vencimiento no puede ser anterior a la venta.")
    if tipo_pago == "CONTADO":
        fecha_vencimiento = None
    abono = _obtener_valor(abono_inicial, "El abono inicial")
    try:
        with db.session.begin_nested():
            cliente = db.session.get(Cliente, cliente_id)
            if cliente is None or not cliente.activo:
                raise ValueError("El cliente seleccionado no está disponible.")
            unidades = db.session.execute(select(Unidad).where(Unidad.id.in_(ids)).with_for_update()).scalars().all()
            if len(unidades) != len(ids) or any(unidad.estado != "DISPONIBLE" for unidad in unidades):
                raise ValueError("Una o más unidades ya no están disponibles para la venta.")
            venta = Venta(numero=generar_numero_venta(), fecha=fecha, fecha_vencimiento=fecha_vencimiento, cliente_id=cliente.id, tipo_pago=tipo_pago, total=Decimal("0.00"), saldo=Decimal("0.00"), estado="PAGADA", observaciones=observaciones or None)
            db.session.add(venta)
            total = Decimal("0.00")
            for unidad in unidades:
                precio = unidad.producto.precio_contado if tipo_pago == "CONTADO" else unidad.producto.precio_credito
                precio = Decimal(precio).quantize(Decimal("0.01"))
                venta.detalles.append(DetalleVenta(unidad_id=unidad.id, precio_unitario=precio, subtotal=precio))
                unidad.estado = "VENDIDA"
                total += precio
            total = total.quantize(Decimal("0.01"))
            if tipo_pago == "CONTADO" and abono != total:
                raise ValueError("Una venta de contado debe pagarse en su totalidad.")
            if tipo_pago == "CREDITO" and abono > total:
                raise ValueError("El abono inicial no puede superar el total de la venta.")
            venta.total = total
            venta.saldo = total - abono
            venta.estado = "PAGADA" if venta.saldo <= Decimal("0.00") else "PENDIENTE"
            if abono > 0:
                venta.pagos.append(PagoVenta(fecha=fecha, valor=abono, observaciones="Abono inicial"))
        db.session.commit()
    except (ValueError, SQLAlchemyError):
        db.session.rollback()
        raise
    return venta


def registrar_pago(venta_id, fecha, valor, observaciones=None, devolver_pago=False, commit=True):
    abono = _obtener_valor(valor, "El valor del abono")
    try:
        with db.session.begin_nested():
            venta = db.session.execute(select(Venta).where(Venta.id == venta_id).with_for_update()).scalar_one_or_none()
            if venta is None:
                raise ValueError("La venta seleccionada no existe.")
            if venta.saldo <= 0:
                raise ValueError("Esta venta no tiene saldo pendiente.")
            if abono > venta.saldo:
                raise ValueError("El abono no puede superar el saldo pendiente.")
            pago = PagoVenta(fecha=fecha, valor=abono, observaciones=observaciones or None)
            venta.pagos.append(pago)
            venta.saldo = (Decimal(venta.saldo) - abono).quantize(Decimal("0.01"))
            venta.estado = "PAGADA" if venta.saldo <= Decimal("0.00") else "PENDIENTE"
        if commit:
            db.session.commit()
        else:
            db.session.flush()
    except (ValueError, SQLAlchemyError):
        db.session.rollback()
        raise
    return pago if devolver_pago else venta


def obtener_ventas():
    return Venta.query.order_by(Venta.fecha.desc(), Venta.id.desc()).all()


def obtener_ventas_recientes(limite=5):
    return Venta.query.options(selectinload(Venta.cliente)).order_by(
        Venta.fecha.desc(), Venta.id.desc()
    ).limit(limite).all()


def obtener_venta(venta_id):
    return db.session.get(Venta, venta_id)


def _obtener_unidad_ids(valores):
    if not valores:
        raise ValueError("Debes agregar al menos una unidad a la venta.")
    try:
        ids = [int(valor) for valor in valores]
    except (TypeError, ValueError):
        raise ValueError("Debes seleccionar unidades válidas.") from None
    if any(valor <= 0 for valor in ids) or len(ids) != len(set(ids)):
        raise ValueError("No puedes agregar una unidad más de una vez.")
    return ids


def _obtener_valor(valor, campo):
    try:
        numero = Decimal(str(valor))
    except (InvalidOperation, TypeError, ValueError):
        raise ValueError(f"{campo} debe ser un valor válido.") from None
    if not numero.is_finite() or numero < 0 or numero.as_tuple().exponent < -2:
        raise ValueError(f"{campo} debe ser un valor válido.")
    return numero.quantize(Decimal("0.01"))
