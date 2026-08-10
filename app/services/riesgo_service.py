from datetime import date, timedelta
from decimal import Decimal

from sqlalchemy import and_, case, func, or_
from sqlalchemy.orm import selectinload

from app import db
from app.models.cliente import Cliente
from app.models.venta import Venta

DIAS_PROXIMOS_VENCIMIENTO = 7


def calcular_estado_riesgo(venta, hoy=None):
    hoy = hoy or date.today()
    if venta.saldo <= 0:
        return "PAGADA", 0
    if venta.fecha_vencimiento and venta.fecha_vencimiento < hoy:
        return "ATRASADA", (hoy - venta.fecha_vencimiento).days
    if venta.fecha_vencimiento and (venta.fecha_vencimiento - hoy).days <= DIAS_PROXIMOS_VENCIMIENTO:
        return "PROXIMA_A_VENCER", 0
    return "AL_DIA", 0


def obtener_riesgos(filtro="TODOS", busqueda="", pagina=None, por_pagina=None, hoy=None):
    hoy = hoy or date.today()
    atrasada = and_(
        Venta.saldo > 0,
        Venta.fecha_vencimiento.is_not(None),
        Venta.fecha_vencimiento < hoy,
    )
    consulta = _consulta_riesgos(filtro, busqueda, hoy).options(
        selectinload(Venta.cliente)
    ).order_by(
        case((atrasada, 0), else_=1),
        case((atrasada, Venta.fecha_vencimiento), else_=date.max),
        Venta.saldo.desc(),
        Venta.id.asc(),
    )

    if pagina is None:
        return [_convertir_riesgo(venta, hoy) for venta in consulta.all()]

    paginacion = consulta.paginate(
        page=pagina, per_page=por_pagina, error_out=False
    )
    return [_convertir_riesgo(venta, hoy) for venta in paginacion.items], paginacion


def obtener_indicadores_riesgo(hoy=None):
    hoy = hoy or date.today()
    limite_proximo = hoy + timedelta(days=DIAS_PROXIMOS_VENCIMIENTO)
    base = [
        Venta.tipo_pago == "CREDITO",
        Venta.saldo > 0,
        Venta.fecha_vencimiento.is_not(None),
    ]
    clientes_atrasados, ventas_atrasadas, cartera_vencida = db.session.query(
        func.count(func.distinct(Venta.cliente_id)),
        func.count(Venta.id),
        func.coalesce(func.sum(Venta.saldo), 0),
    ).filter(*base, Venta.fecha_vencimiento < hoy).one()
    pagos_proximos = Venta.query.filter(
        *base,
        Venta.fecha_vencimiento >= hoy,
        Venta.fecha_vencimiento <= limite_proximo,
    ).count()

    return {
        "clientes_atrasados": clientes_atrasados,
        "ventas_atrasadas": ventas_atrasadas,
        "cartera_vencida": Decimal(cartera_vencida),
        "pagos_proximos": pagos_proximos,
    }


def _consulta_riesgos(filtro, busqueda, hoy):
    limite_proximo = hoy + timedelta(days=DIAS_PROXIMOS_VENCIMIENTO)
    consulta = Venta.query.join(Cliente).filter(Venta.tipo_pago == "CREDITO")
    if busqueda:
        patron = f"%{busqueda}%"
        consulta = consulta.filter(
            or_(Cliente.nombre.ilike(patron), Cliente.cedula.ilike(patron))
        )
    if filtro == "PAGADA":
        return consulta.filter(Venta.saldo <= 0)
    if filtro == "ATRASADA":
        return consulta.filter(Venta.saldo > 0, Venta.fecha_vencimiento.is_not(None), Venta.fecha_vencimiento < hoy)
    if filtro == "PROXIMA_A_VENCER":
        return consulta.filter(
            Venta.saldo > 0, Venta.fecha_vencimiento.is_not(None),
            Venta.fecha_vencimiento >= hoy, Venta.fecha_vencimiento <= limite_proximo,
        )
    if filtro == "AL_DIA":
        return consulta.filter(
            Venta.saldo > 0,
            or_(Venta.fecha_vencimiento.is_(None), Venta.fecha_vencimiento > limite_proximo),
        )
    return consulta


def _convertir_riesgo(venta, hoy):
    estado, dias_atraso = calcular_estado_riesgo(venta, hoy)
    return {
        "venta": venta,
        "estado": estado,
        "dias_atraso": dias_atraso,
        "pagado": Decimal(venta.total) - Decimal(venta.saldo),
    }
