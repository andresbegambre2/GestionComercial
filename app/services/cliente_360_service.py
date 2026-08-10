from datetime import date
from decimal import Decimal

from sqlalchemy import case, func
from sqlalchemy.orm import selectinload

from app import db
from app.models.cliente import Cliente
from app.models.detalle_venta import DetalleVenta
from app.models.pago_venta import PagoVenta
from app.models.unidad import Unidad
from app.models.venta import Venta
from app.services.cartera_service import consultar_creditos
from app.services.cobranza_service import compromisos_pendientes, gestiones_cliente
from app.services.documento_service import documentos_cliente


def obtener_cliente_360(cliente_id, hoy=None, limite=5):
    cliente = db.session.get(Cliente, cliente_id)
    if cliente is None:
        return None
    hoy = hoy or date.today()
    resumen = _obtener_resumen(cliente_id)
    creditos_activos, _ = consultar_creditos(
        cliente_id=cliente_id, pendientes=True, pagina=1, por_pagina=limite, hoy=hoy
    )
    creditos_finalizados, _ = consultar_creditos(
        cliente_id=cliente_id, estado="PAGADA", pagina=1, por_pagina=limite, hoy=hoy
    )
    return {
        "cliente": cliente,
        "resumen": resumen,
        "creditos_activos": creditos_activos,
        "creditos_finalizados": creditos_finalizados,
        "abonos_recientes": obtener_historial_abonos(cliente_id, limite=limite),
        "adquisiciones_recientes": obtener_adquisiciones(cliente_id, limite=limite),
        "atrasos": [
            credito for credito in creditos_activos
            if credito["estado"] == "ATRASADA"
        ],
        "documentos": documentos_cliente(cliente_id, limite=limite),
        "gestiones_cobranza": gestiones_cliente(cliente_id, limite=limite),
        "proximos_compromisos": compromisos_pendientes(cliente_id)[:limite],
    }


def obtener_historial_abonos(cliente_id, pagina=None, por_pagina=None, limite=None):
    consulta = PagoVenta.query.join(Venta).filter(
        Venta.cliente_id == cliente_id
    ).options(selectinload(PagoVenta.venta)).order_by(
        PagoVenta.fecha.desc(), PagoVenta.id.desc()
    )
    if pagina is not None:
        return consulta.paginate(page=pagina, per_page=por_pagina, error_out=False)
    return consulta.limit(limite).all() if limite else consulta.all()


def obtener_adquisiciones(cliente_id, pagina=None, por_pagina=None, limite=None):
    consulta = DetalleVenta.query.join(Venta).filter(
        Venta.cliente_id == cliente_id
    ).options(
        selectinload(DetalleVenta.venta),
        selectinload(DetalleVenta.unidad).selectinload(Unidad.producto),
    ).order_by(Venta.fecha.desc(), DetalleVenta.id.desc())
    if pagina is not None:
        return consulta.paginate(page=pagina, per_page=por_pagina, error_out=False)
    return consulta.limit(limite).all() if limite else consulta.all()


def _obtener_resumen(cliente_id):
    total_ventas, valor_ventas, saldo_pendiente, creditos_activos, creditos_finalizados = db.session.query(
        func.count(Venta.id),
        func.coalesce(func.sum(Venta.total), 0),
        func.coalesce(func.sum(Venta.saldo), 0),
        func.sum(case(((Venta.tipo_pago == "CREDITO") & (Venta.saldo > 0), 1), else_=0)),
        func.sum(case(((Venta.tipo_pago == "CREDITO") & (Venta.saldo <= 0), 1), else_=0)),
    ).filter(Venta.cliente_id == cliente_id).one()
    total_abonado = db.session.query(
        func.coalesce(func.sum(PagoVenta.valor), 0)
    ).join(Venta).filter(Venta.cliente_id == cliente_id).scalar()
    unidades_adquiridas = db.session.query(func.count(DetalleVenta.id)).join(Venta).filter(
        Venta.cliente_id == cliente_id
    ).scalar()
    return {
        "total_ventas": total_ventas or 0,
        "valor_ventas": Decimal(valor_ventas),
        "saldo_pendiente": Decimal(saldo_pendiente),
        "creditos_activos": creditos_activos or 0,
        "creditos_finalizados": creditos_finalizados or 0,
        "total_abonado": Decimal(total_abonado),
        "unidades_adquiridas": unidades_adquiridas or 0,
    }
