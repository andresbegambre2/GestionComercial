from datetime import date, timedelta
from decimal import Decimal

from sqlalchemy import and_, case, func, or_, select
from sqlalchemy.orm import selectinload

from app import db
from app.models.cliente import Cliente
from app.models.pago_venta import PagoVenta
from app.models.venta import Venta
from app.services.cartera_estado_service import DIAS_PROXIMOS_VENCIMIENTO, calcular_estado_cartera
from app.services.pagination_service import DEFAULT_PAGE_SIZE, MAX_PAGE_SIZE

ESTADOS_CARTERA = {"TODOS", "AL_DIA", "PROXIMA_A_VENCER", "ATRASADA", "PAGADA"}


def consultar_creditos(
    busqueda="", estado="TODOS", cliente_id=None, vencimiento_desde=None,
    vencimiento_hasta=None, pendientes=None, pagina=None, por_pagina=None, hoy=None,
):
    hoy = hoy or date.today()
    estado = estado if estado in ESTADOS_CARTERA else "TODOS"
    consulta = _consulta_creditos(
        busqueda, estado, cliente_id, vencimiento_desde, vencimiento_hasta,
        pendientes, hoy
    )
    consulta = consulta.order_by(*_orden_cartera(hoy))

    if pagina is None:
        return [_convertir_credito(fila, hoy) for fila in consulta.all()]

    pagina, por_pagina = _normalizar_paginacion(pagina, por_pagina)
    paginacion = consulta.paginate(
        page=pagina, per_page=por_pagina, error_out=False
    )
    return [_convertir_credito(fila, hoy) for fila in paginacion.items], paginacion


def obtener_resumen_cartera(hoy=None):
    hoy = hoy or date.today()
    limite_proximo = hoy + timedelta(days=DIAS_PROXIMOS_VENCIMIENTO)
    pendiente = Venta.saldo > 0
    atrasada = and_(pendiente, Venta.fecha_vencimiento.is_not(None), Venta.fecha_vencimiento < hoy)
    proxima = and_(
        pendiente,
        Venta.fecha_vencimiento.is_not(None),
        Venta.fecha_vencimiento >= hoy,
        Venta.fecha_vencimiento <= limite_proximo,
    )
    al_dia = and_(
        pendiente,
        or_(Venta.fecha_vencimiento.is_(None), Venta.fecha_vencimiento > limite_proximo),
    )
    fila = db.session.query(
        func.coalesce(func.sum(case((pendiente, Venta.saldo), else_=0)), 0),
        func.sum(case((pendiente, 1), else_=0)),
        func.sum(case((atrasada, 1), else_=0)),
        func.sum(case((proxima, 1), else_=0)),
        func.sum(case((al_dia, 1), else_=0)),
        func.sum(case((Venta.saldo <= 0, 1), else_=0)),
        func.coalesce(func.sum(case((atrasada, Venta.saldo), else_=0)), 0),
        func.count(func.distinct(case((atrasada, Venta.cliente_id)))),
    ).filter(Venta.tipo_pago == "CREDITO").one()

    return {
        "saldo_pendiente": Decimal(fila[0]),
        "creditos_pendientes": fila[1] or 0,
        "creditos_vencidos": fila[2] or 0,
        "creditos_proximos_a_vencer": fila[3] or 0,
        "creditos_al_dia": fila[4] or 0,
        "creditos_finalizados": fila[5] or 0,
        "cartera_vencida": Decimal(fila[6]),
        "clientes_vencidos": fila[7] or 0,
    }


def obtener_clientes_para_cobranza(estado="ATRASADA", limite=50, hoy=None):
    if estado not in {"ATRASADA", "PROXIMA_A_VENCER"}:
        raise ValueError("El estado de cartera solicitado no es válido.")
    if not isinstance(limite, int) or limite <= 0:
        raise ValueError("El límite debe ser un número entero positivo.")
    creditos, _ = consultar_creditos(
        estado=estado, pagina=1, por_pagina=limite, hoy=hoy
    )
    return [
        {
            "cliente_id": credito["cliente"].id,
            "nombre": credito["cliente"].nombre,
            "cedula": credito["cliente"].cedula,
            "telefono": credito["cliente"].telefono,
            "venta_numero": credito["venta"].numero,
            "saldo": credito["saldo"],
            "fecha_vencimiento": credito["fecha_vencimiento"],
            "dias_atraso": credito["dias_atraso"],
            "estado": credito["estado"],
        }
        for credito in creditos
    ]


def obtener_mayores_carteras(limite=10):
    if not isinstance(limite, int) or limite <= 0:
        raise ValueError("El límite debe ser un número entero positivo.")
    filas = db.session.query(
        Cliente,
        func.coalesce(func.sum(Venta.saldo), 0).label("saldo_pendiente"),
        func.count(Venta.id).label("creditos_pendientes"),
    ).join(Venta).filter(
        Venta.tipo_pago == "CREDITO", Venta.saldo > 0
    ).group_by(Cliente.id).order_by(
        func.sum(Venta.saldo).desc(), Cliente.nombre.asc()
    ).limit(limite).all()
    return [
        {
            "cliente": cliente,
            "saldo_pendiente": Decimal(saldo),
            "creditos_pendientes": creditos,
        }
        for cliente, saldo, creditos in filas
    ]


def obtener_creditos_con_mayor_saldo(limite=10, hoy=None):
    if not isinstance(limite, int) or limite <= 0:
        raise ValueError("El límite debe ser un número entero positivo.")
    hoy = hoy or date.today()
    filas = _consulta_creditos(pendientes=True, hoy=hoy).order_by(
        Venta.saldo.desc(), Venta.fecha_vencimiento.asc(), Venta.id.asc()
    ).limit(limite).all()
    return [_convertir_credito(fila, hoy) for fila in filas]


def obtener_clientes_cartera(estado="ATRASADA", limite=10, hoy=None):
    if estado not in {"ATRASADA", "PROXIMA_A_VENCER"}:
        raise ValueError("El estado de cartera solicitado no es válido.")
    if not isinstance(limite, int) or limite <= 0:
        raise ValueError("El límite debe ser un número entero positivo.")
    hoy = hoy or date.today()
    consulta = Venta.query.join(Cliente).filter(Venta.tipo_pago == "CREDITO")
    consulta = _filtrar_por_estado(consulta, estado, hoy)
    filas = consulta.with_entities(
        Cliente.id,
        Cliente.nombre,
        Cliente.cedula,
        Cliente.telefono,
        func.coalesce(func.sum(Venta.saldo), 0).label("saldo_pendiente"),
        func.count(Venta.id).label("creditos_pendientes"),
        func.min(Venta.fecha_vencimiento).label("fecha_vencimiento"),
    ).group_by(
        Cliente.id, Cliente.nombre, Cliente.cedula, Cliente.telefono
    ).order_by(
        func.min(Venta.fecha_vencimiento).asc(), func.sum(Venta.saldo).desc()
    ).limit(limite).all()
    return [
        {
            "cliente_id": fila.id,
            "nombre": fila.nombre,
            "cedula": fila.cedula,
            "telefono": fila.telefono,
            "saldo_pendiente": Decimal(fila.saldo_pendiente),
            "creditos_pendientes": fila.creditos_pendientes,
            "fecha_vencimiento": fila.fecha_vencimiento,
            "dias_atraso": (
                (hoy - fila.fecha_vencimiento).days
                if estado == "ATRASADA" and fila.fecha_vencimiento else 0
            ),
        }
        for fila in filas
    ]


def obtener_detalle_credito(venta_id, hoy=None):
    consulta = _consulta_creditos(cliente_id=None, hoy=hoy).filter(Venta.id == venta_id)
    fila = consulta.one_or_none()
    return _convertir_credito(fila, hoy or date.today()) if fila else None


def _consulta_creditos(
    busqueda="", estado="TODOS", cliente_id=None, vencimiento_desde=None,
    vencimiento_hasta=None, pendientes=None, hoy=None,
):
    hoy = hoy or date.today()
    total_abonado = select(
        func.coalesce(func.sum(PagoVenta.valor), 0)
    ).where(PagoVenta.venta_id == Venta.id).correlate(Venta).scalar_subquery()
    ultima_fecha = select(PagoVenta.fecha).where(
        PagoVenta.venta_id == Venta.id
    ).order_by(PagoVenta.fecha.desc(), PagoVenta.id.desc()).limit(1).correlate(Venta).scalar_subquery()
    ultimo_valor = select(PagoVenta.valor).where(
        PagoVenta.venta_id == Venta.id
    ).order_by(PagoVenta.fecha.desc(), PagoVenta.id.desc()).limit(1).correlate(Venta).scalar_subquery()

    consulta = db.session.query(
        Venta,
        total_abonado.label("total_abonado"),
        ultima_fecha.label("ultima_fecha_pago"),
        ultimo_valor.label("ultimo_valor_pago"),
    ).join(Cliente).filter(Venta.tipo_pago == "CREDITO").options(
        selectinload(Venta.cliente)
    )
    if busqueda:
        patron = f"%{busqueda.strip()}%"
        consulta = consulta.filter(
            or_(Cliente.nombre.ilike(patron), Cliente.cedula.ilike(patron), Venta.numero.ilike(patron))
        )
    if cliente_id is not None:
        consulta = consulta.filter(Venta.cliente_id == cliente_id)
    if vencimiento_desde is not None:
        consulta = consulta.filter(Venta.fecha_vencimiento >= vencimiento_desde)
    if vencimiento_hasta is not None:
        consulta = consulta.filter(Venta.fecha_vencimiento <= vencimiento_hasta)
    if pendientes is True:
        consulta = consulta.filter(Venta.saldo > 0)
    elif pendientes is False:
        consulta = consulta.filter(Venta.saldo <= 0)
    return _filtrar_por_estado(consulta, estado, hoy)


def _filtrar_por_estado(consulta, estado, hoy):
    limite_proximo = hoy + timedelta(days=DIAS_PROXIMOS_VENCIMIENTO)
    if estado == "PAGADA":
        return consulta.filter(Venta.saldo <= 0)
    if estado == "ATRASADA":
        return consulta.filter(Venta.saldo > 0, Venta.fecha_vencimiento.is_not(None), Venta.fecha_vencimiento < hoy)
    if estado == "PROXIMA_A_VENCER":
        return consulta.filter(
            Venta.saldo > 0, Venta.fecha_vencimiento.is_not(None),
            Venta.fecha_vencimiento >= hoy, Venta.fecha_vencimiento <= limite_proximo,
        )
    if estado == "AL_DIA":
        return consulta.filter(
            Venta.saldo > 0,
            or_(Venta.fecha_vencimiento.is_(None), Venta.fecha_vencimiento > limite_proximo),
        )
    return consulta


def _orden_cartera(hoy):
    atrasada = and_(
        Venta.saldo > 0,
        Venta.fecha_vencimiento.is_not(None),
        Venta.fecha_vencimiento < hoy,
    )
    return (
        case((atrasada, 0), else_=1),
        case((atrasada, Venta.fecha_vencimiento), else_=date.max),
        Venta.saldo.desc(),
        Venta.id.asc(),
    )


def _convertir_credito(fila, hoy):
    venta, total_abonado, ultima_fecha_pago, ultimo_valor_pago = fila
    estado, dias_atraso = _estado_credito(venta, hoy)
    return {
        "venta": venta,
        "cliente": venta.cliente,
        "estado": estado,
        "dias_atraso": dias_atraso,
        "saldo": Decimal(venta.saldo),
        "total_abonado": Decimal(total_abonado),
        "fecha_vencimiento": venta.fecha_vencimiento,
        "ultimo_abono": (
            {"fecha": ultima_fecha_pago, "valor": Decimal(ultimo_valor_pago)}
            if ultima_fecha_pago is not None else None
        ),
    }


def _estado_credito(venta, hoy):
    return calcular_estado_cartera(venta, hoy)


def _normalizar_paginacion(pagina, por_pagina):
    try:
        pagina = int(pagina)
    except (TypeError, ValueError):
        pagina = 1
    try:
        por_pagina = int(por_pagina)
    except (TypeError, ValueError):
        por_pagina = DEFAULT_PAGE_SIZE
    return max(pagina, 1), min(max(por_pagina, 1), MAX_PAGE_SIZE)
