from app.services.cartera_estado_service import calcular_estado_cartera
from app.services.cartera_service import consultar_creditos, obtener_resumen_cartera


def calcular_estado_riesgo(venta, hoy=None):
    return calcular_estado_cartera(venta, hoy)


def obtener_riesgos(filtro="TODOS", busqueda="", pagina=None, por_pagina=None, hoy=None):
    resultado = consultar_creditos(
        busqueda=busqueda,
        estado=filtro,
        pagina=pagina,
        por_pagina=por_pagina,
        hoy=hoy,
    )
    if pagina is None:
        return [_convertir_credito(credito) for credito in resultado]
    creditos, paginacion = resultado
    return [_convertir_credito(credito) for credito in creditos], paginacion


def obtener_indicadores_riesgo(hoy=None):
    resumen = obtener_resumen_cartera(hoy)
    return {
        "clientes_atrasados": resumen["clientes_vencidos"],
        "ventas_atrasadas": resumen["creditos_vencidos"],
        "cartera_vencida": resumen["cartera_vencida"],
        "pagos_proximos": resumen["creditos_proximos_a_vencer"],
    }


def _convertir_credito(credito):
    return {**credito, "pagado": credito["total_abonado"]}
