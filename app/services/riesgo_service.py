from datetime import date
from decimal import Decimal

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


def obtener_riesgos(filtro="TODOS", hoy=None):
    hoy = hoy or date.today()
    riesgos = []
    for venta in Venta.query.filter_by(tipo_pago="CREDITO").all():
        estado, dias_atraso = calcular_estado_riesgo(venta, hoy)
        if filtro != "TODOS" and estado != filtro:
            continue
        riesgos.append({"venta": venta, "estado": estado, "dias_atraso": dias_atraso, "pagado": Decimal(venta.total) - Decimal(venta.saldo)})
    return sorted(riesgos, key=lambda riesgo: (riesgo["estado"] != "ATRASADA", -riesgo["dias_atraso"], -riesgo["venta"].saldo, riesgo["venta"].id))


def obtener_indicadores_riesgo(hoy=None):
    riesgos = obtener_riesgos(hoy=hoy)
    atrasados = [riesgo for riesgo in riesgos if riesgo["estado"] == "ATRASADA"]
    proximos = [riesgo for riesgo in riesgos if riesgo["estado"] == "PROXIMA_A_VENCER"]
    return {"clientes_atrasados": len({riesgo["venta"].cliente_id for riesgo in atrasados}), "ventas_atrasadas": len(atrasados), "cartera_vencida": sum((riesgo["venta"].saldo for riesgo in atrasados), Decimal("0.00")), "pagos_proximos": len(proximos)}
