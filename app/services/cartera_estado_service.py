from datetime import date, timedelta

DIAS_PROXIMOS_VENCIMIENTO = 7


def calcular_estado_cartera(venta, hoy=None):
    hoy = hoy or date.today()
    if venta.saldo <= 0:
        return "PAGADA", 0
    if venta.fecha_vencimiento and venta.fecha_vencimiento < hoy:
        return "ATRASADA", (hoy - venta.fecha_vencimiento).days
    if venta.fecha_vencimiento and venta.fecha_vencimiento <= hoy + timedelta(days=DIAS_PROXIMOS_VENCIMIENTO):
        return "PROXIMA_A_VENCER", 0
    return "AL_DIA", 0
