from datetime import datetime, timedelta, timezone
from decimal import Decimal

from sqlalchemy import func, select

from app import db
from app.models.pago_venta import PagoVenta
from app.models.venta import Venta
from app.services.cartera_service import obtener_resumen_cartera


def fecha_comercial():
    return datetime.now(timezone(timedelta(hours=-5))).date()


def obtener_inicio(hoy):
    recibido = db.session.scalar(
        select(func.sum(PagoVenta.valor)).where(PagoVenta.fecha == hoy)
    )
    pendientes = Venta.query.filter(Venta.tipo_pago == "CREDITO", Venta.saldo > 0)
    vencen_hoy = pendientes.filter(Venta.fecha_vencimiento == hoy).with_entities(
        func.count(func.distinct(Venta.cliente_id))
    ).scalar()
    cartera = obtener_resumen_cartera(hoy)
    return {
        "recibido": recibido or Decimal("0"),
        "vencen_hoy": vencen_hoy,
        "atrasados": cartera["creditos_vencidos"],
        "saldo_atrasado": cartera["cartera_vencida"],
    }


def formato_cop(valor):
    entero, centavos = f"{valor:,.2f}".split(".")
    return f"$ {entero.replace(',', '.')}" + (f",{centavos}" if centavos != "00" else "")
