from decimal import Decimal
from sqlalchemy import or_, and_
from sqlalchemy.exc import IntegrityError
from app import db
from app.models.documento_archivo import DocumentoArchivo
from app.models.factura_final import FacturaFinal
from app.models.pago_venta import PagoVenta
from app.models.recibo_pago import ReciboPago
from app.models.venta import Venta
from app.services.almacenamiento_documentos_service import eliminar_archivo, guardar_archivo


def registrar_recibo(pago_id, numero, fecha, archivo=None, commit=True):
    pago = db.session.get(PagoVenta, pago_id)
    if pago is None or ReciboPago.query.filter_by(pago_id=pago_id).first():
        raise ValueError("No fue posible registrar el recibo.")
    venta = pago.venta
    saldo_anterior, saldo_posterior = _saldos_al_momento_del_pago(venta, pago)
    recibo = ReciboPago(numero=_numero(numero), fecha=fecha, valor=pago.valor, saldo_anterior=saldo_anterior, saldo_posterior=saldo_posterior, pago_id=pago.id, venta_id=venta.id, cliente_id=venta.cliente_id)
    _asignar_archivo(recibo, archivo)
    _guardar(recibo, commit=commit)
    return recibo


def registrar_factura(venta_id, numero, fecha, archivo=None):
    venta = db.session.get(Venta, venta_id)
    if venta is None or venta.tipo_pago != "CREDITO" or venta.saldo > 0 or FacturaFinal.query.filter_by(venta_id=venta_id).first():
        raise ValueError("No fue posible registrar la factura.")
    factura = FacturaFinal(numero=_numero(numero), fecha=fecha, venta_id=venta.id, cliente_id=venta.cliente_id)
    _asignar_archivo(factura, archivo)
    _guardar(factura)
    return factura


def adjuntar_archivo(documento, archivo):
    anterior = documento.archivo
    _asignar_archivo(documento, archivo)
    _guardar(documento)
    if anterior:
        eliminar_archivo(anterior.clave)
        db.session.delete(anterior); db.session.commit()

def adjuntar_recibo(recibo_id, archivo):
    recibo = db.session.get(ReciboPago, recibo_id)
    if recibo is None: raise ValueError("No fue posible actualizar el archivo.")
    adjuntar_archivo(recibo, archivo)

def adjuntar_factura(factura_id, archivo):
    factura = db.session.get(FacturaFinal, factura_id)
    if factura is None: raise ValueError("No fue posible actualizar el archivo.")
    adjuntar_archivo(factura, archivo)


def buscar_documentos(termino="", cliente_id=None, venta_id=None):
    consulta = ReciboPago.query
    if termino: consulta = consulta.filter(ReciboPago.numero.ilike(f"%{termino}%"))
    if cliente_id: consulta = consulta.filter_by(cliente_id=cliente_id)
    if venta_id: consulta = consulta.filter_by(venta_id=venta_id)
    return consulta.order_by(ReciboPago.fecha.desc(), ReciboPago.id.desc()).all()


def creditos_pagados_sin_factura():
    return Venta.query.outerjoin(FacturaFinal).filter(Venta.tipo_pago=="CREDITO", Venta.saldo<=0, FacturaFinal.id.is_(None)).all()


def documentos_cliente(cliente_id, limite=5):
    return {"recibos": buscar_documentos(cliente_id=cliente_id)[:limite], "facturas": FacturaFinal.query.filter_by(cliente_id=cliente_id).order_by(FacturaFinal.fecha.desc()).limit(limite).all()}


def _asignar_archivo(documento, archivo):
    datos = guardar_archivo(archivo)
    if datos: documento.archivo = DocumentoArchivo(**datos)


def _guardar(documento, commit=True):
    try:
        db.session.add(documento)
        if commit: db.session.commit()
        else: db.session.flush()
    except IntegrityError:
        db.session.rollback(); raise ValueError("El número de documento ya existe.") from None


def _numero(numero):
    numero = (numero or "").strip()
    if not numero or len(numero)>50: raise ValueError("El número de documento no es válido.")
    return numero


def _saldos_al_momento_del_pago(venta, pago):
    anteriores = PagoVenta.query.filter(
        PagoVenta.venta_id == venta.id,
        or_(PagoVenta.fecha < pago.fecha, and_(PagoVenta.fecha == pago.fecha, PagoVenta.id < pago.id)),
    ).all()
    acumulado_anterior = sum((Decimal(item.valor) for item in anteriores), Decimal("0"))
    saldo_anterior = Decimal(venta.total) - acumulado_anterior
    saldo_posterior = saldo_anterior - Decimal(pago.valor)
    return max(saldo_anterior, Decimal("0")), max(saldo_posterior, Decimal("0"))
