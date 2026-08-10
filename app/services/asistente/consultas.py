from decimal import Decimal

from app.services.asistente import catalogo
from app.services.asistente.dto import ResultadoConsulta
from app.services.cartera_service import (
    consultar_creditos,
    obtener_clientes_cartera,
    obtener_creditos_con_mayor_saldo,
    obtener_resumen_cartera,
)
from app.services.cliente_360_service import obtener_cliente_360
from app.services.cliente_service import buscar_clientes
from app.services.reporte_service import obtener_resumen_operativo
from app.services.unidad_service import obtener_inventario_disponible
from app.services.venta_service import obtener_ventas_recientes


def ejecutar_consulta(solicitud):
    ejecutores = {
        catalogo.SALDO_PENDIENTE: _saldo_pendiente,
        catalogo.CARTERA_VENCIDA: _cartera_vencida,
        catalogo.CLIENTES_VENCIDOS: _clientes_vencidos,
        catalogo.CLIENTES_PROXIMOS: _clientes_proximos,
        catalogo.CREDITOS_MAYOR_SALDO: _creditos_mayor_saldo,
        catalogo.SALDO_CLIENTE: _saldo_cliente,
        catalogo.ABONOS_CLIENTE: _abonos_cliente,
        catalogo.CREDITOS_ACTIVOS_CLIENTE: _creditos_activos_cliente,
        catalogo.ADQUISICIONES_CLIENTE: _adquisiciones_cliente,
        catalogo.VENTAS_RECIENTES: _ventas_recientes,
        catalogo.INVENTARIO_DISPONIBLE: _inventario_disponible,
        catalogo.BUSCAR_CLIENTE: _buscar_cliente,
        catalogo.RESUMEN_NEGOCIO: _resumen_negocio,
    }
    ejecutor = ejecutores.get(solicitud.intencion)
    if ejecutor is None:
        return ResultadoConsulta("La consulta no está disponible.", "error")
    return ejecutor(solicitud.cliente) if solicitud.cliente else ejecutor()


def _saldo_pendiente():
    resumen = obtener_resumen_cartera()
    return ResultadoConsulta(
        f"El saldo total pendiente por cobrar es ${_moneda(resumen['saldo_pendiente'])}.",
        "resumen_cartera", {"saldo_pendiente": _moneda(resumen["saldo_pendiente"])},
    )


def _cartera_vencida():
    resumen = obtener_resumen_cartera()
    return ResultadoConsulta(
        f"La cartera vencida es ${_moneda(resumen['cartera_vencida'])} en {resumen['creditos_vencidos']} crédito(s).",
        "resumen_cartera", {
            "cartera_vencida": _moneda(resumen["cartera_vencida"]),
            "creditos_vencidos": resumen["creditos_vencidos"],
        },
    )


def _clientes_vencidos():
    clientes = obtener_clientes_cartera("ATRASADA")
    return ResultadoConsulta(
        f"Hay {len(clientes)} cliente(s) con créditos vencidos.",
        "clientes_cartera", {"clientes": [_cliente_cartera(cliente) for cliente in clientes]},
    )


def _clientes_proximos():
    clientes = obtener_clientes_cartera("PROXIMA_A_VENCER")
    return ResultadoConsulta(
        f"Hay {len(clientes)} cliente(s) con créditos próximos a vencer.",
        "clientes_cartera", {"clientes": [_cliente_cartera(cliente) for cliente in clientes]},
    )


def _creditos_mayor_saldo():
    creditos = obtener_creditos_con_mayor_saldo()
    return ResultadoConsulta(
        f"Se encontraron {len(creditos)} crédito(s) con mayor saldo.",
        "creditos", {"creditos": [_credito(credito) for credito in creditos]},
    )


def _saldo_cliente(termino):
    cliente, resultado = _resolver_cliente(termino)
    if resultado:
        return resultado
    ficha = obtener_cliente_360(cliente.id)
    saldo = ficha["resumen"]["saldo_pendiente"]
    return ResultadoConsulta(
        f"{cliente.nombre} tiene un saldo pendiente de ${_moneda(saldo)}.",
        "cliente_cartera", {"cliente": _cliente(cliente), "saldo_pendiente": _moneda(saldo)},
    )


def _abonos_cliente(termino):
    cliente, resultado = _resolver_cliente(termino)
    if resultado:
        return resultado
    ficha = obtener_cliente_360(cliente.id)
    total = ficha["resumen"]["total_abonado"]
    return ResultadoConsulta(
        f"{cliente.nombre} ha abonado ${_moneda(total)}.",
        "cliente_cartera", {"cliente": _cliente(cliente), "total_abonado": _moneda(total)},
    )


def _creditos_activos_cliente(termino):
    cliente, resultado = _resolver_cliente(termino)
    if resultado:
        return resultado
    creditos, _ = consultar_creditos(cliente_id=cliente.id, pendientes=True, pagina=1, por_pagina=10)
    return ResultadoConsulta(
        f"{cliente.nombre} tiene {len(creditos)} crédito(s) activo(s).",
        "creditos", {"cliente": _cliente(cliente), "creditos": [_credito(credito) for credito in creditos]},
    )


def _adquisiciones_cliente(termino):
    cliente, resultado = _resolver_cliente(termino)
    if resultado:
        return resultado
    ficha = obtener_cliente_360(cliente.id)
    adquisiciones = [
        {
            "venta": detalle.venta.numero,
            "producto": detalle.unidad.producto.nombre,
            "unidad": detalle.unidad.codigo,
            "valor": _moneda(detalle.subtotal),
        }
        for detalle in ficha["adquisiciones_recientes"]
    ]
    return ResultadoConsulta(
        f"Se encontraron {len(adquisiciones)} adquisición(es) reciente(s) de {cliente.nombre}.",
        "adquisiciones", {"cliente": _cliente(cliente), "adquisiciones": adquisiciones},
    )


def _ventas_recientes():
    ventas = obtener_ventas_recientes()
    return ResultadoConsulta(
        f"Estas son las {len(ventas)} venta(s) más reciente(s).",
        "ventas", {"ventas": [
            {"numero": venta.numero, "fecha": venta.fecha.isoformat(), "cliente": venta.cliente.nombre,
             "total": _moneda(venta.total), "saldo": _moneda(venta.saldo)}
            for venta in ventas
        ]},
    )


def _inventario_disponible():
    inventario = obtener_inventario_disponible()
    return ResultadoConsulta(
        f"Hay {inventario['total']} unidad(es) disponible(s).",
        "inventario", {"total": inventario["total"], "unidades": [
            {"codigo": unidad.codigo, "producto": unidad.producto.nombre,
             "numero_serie": unidad.numero_serie}
            for unidad in inventario["unidades"]
        ]},
    )


def _buscar_cliente(termino):
    clientes = buscar_clientes(termino)
    return ResultadoConsulta(
        f"Se encontraron {len(clientes)} cliente(s).",
        "clientes", {"clientes": [_cliente(cliente) for cliente in clientes]},
    )


def _resumen_negocio():
    resumen = obtener_resumen_operativo()
    datos = {
        "clientes_activos": resumen["clientes_activos"],
        "unidades_disponibles": resumen["unidades_disponibles"],
        "ventas_registradas": resumen["ventas_registradas"],
        "ventas_totales": _moneda(resumen["ventas_totales"]),
        "saldo_creditos": _moneda(resumen["saldo_creditos"]),
        "cartera_vencida": _moneda(resumen["cartera_vencida"]),
        "clientes_atrasados": resumen["clientes_atrasados"],
        "ventas_atrasadas": resumen["ventas_atrasadas"],
        "pagos_proximos": resumen["pagos_proximos"],
    }
    return ResultadoConsulta("Resumen general del negocio disponible.", "resumen_negocio", datos)


def _resolver_cliente(termino):
    clientes = buscar_clientes(termino)
    if not clientes:
        return None, ResultadoConsulta("No se encontró el cliente solicitado.", "cliente_no_encontrado")
    termino_normalizado = termino.strip().lower()
    exacto = next(
        (cliente for cliente in clientes if cliente.cedula == termino.strip() or cliente.nombre.lower() == termino_normalizado),
        None,
    )
    if exacto:
        return exacto, None
    if len(clientes) == 1:
        return clientes[0], None
    return None, ResultadoConsulta(
        "La consulta coincide con varios clientes. Especifica el nombre o la identificación.",
        "seleccion_cliente", {"clientes": [_cliente(cliente) for cliente in clientes]},
    )


def _cliente(cliente):
    return {"id": cliente.id, "nombre": cliente.nombre, "cedula": cliente.cedula, "telefono": cliente.telefono}


def _cliente_cartera(cliente):
    return {
        **cliente,
        "saldo_pendiente": _moneda(cliente["saldo_pendiente"]),
        "fecha_vencimiento": cliente["fecha_vencimiento"].isoformat() if cliente["fecha_vencimiento"] else None,
    }


def _credito(credito):
    return {
        "venta": credito["venta"].numero,
        "cliente": _cliente(credito["cliente"]),
        "saldo": _moneda(credito["saldo"]),
        "total_abonado": _moneda(credito["total_abonado"]),
        "estado": credito["estado"],
        "fecha_vencimiento": credito["fecha_vencimiento"].isoformat() if credito["fecha_vencimiento"] else None,
        "dias_atraso": credito["dias_atraso"],
    }


def _moneda(valor):
    return format(Decimal(valor).quantize(Decimal("0.01")), ".2f")
