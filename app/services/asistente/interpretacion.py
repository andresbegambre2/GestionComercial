import re
import unicodedata

from app.services.asistente import catalogo
from app.services.asistente.dto import SolicitudConsulta


def interpretar_consulta(texto):
    consulta = _normalizar(texto)
    if not consulta:
        return None

    if any(frase in consulta for frase in (
        "cuanto dinero me deben", "saldo total pendiente", "pendiente por cobrar",
        "total pendiente por cobrar", "cuanto me deben",
    )):
        return SolicitudConsulta(catalogo.SALDO_PENDIENTE)
    if "cartera vencida" in consulta:
        return SolicitudConsulta(catalogo.CARTERA_VENCIDA)
    if any(frase in consulta for frase in ("quienes estan vencidos", "clientes vencidos")):
        return SolicitudConsulta(catalogo.CLIENTES_VENCIDOS)
    if any(frase in consulta for frase in (
        "vencen esta semana", "proximos a vencer", "clientes proximos",
    )):
        return SolicitudConsulta(catalogo.CLIENTES_PROXIMOS)
    if any(frase in consulta for frase in ("creditos con mayor saldo", "creditos mayores", "mayor saldo")):
        return SolicitudConsulta(catalogo.CREDITOS_MAYOR_SALDO)
    if any(frase in consulta for frase in ("ventas recientes", "ultimas ventas")):
        return SolicitudConsulta(catalogo.VENTAS_RECIENTES)
    if any(frase in consulta for frase in (
        "inventario disponible", "unidades disponibles", "cuantas unidades tengo",
    )):
        return SolicitudConsulta(catalogo.INVENTARIO_DISPONIBLE)
    if any(frase in consulta for frase in ("resumen del negocio", "resumen general", "estado del negocio")):
        return SolicitudConsulta(catalogo.RESUMEN_NEGOCIO)

    cliente = _extraer_cliente(consulta, r"(?:cuanto|cuantos) (?:debe|adeuda) (.+)")
    if cliente:
        return SolicitudConsulta(catalogo.SALDO_CLIENTE, cliente)
    cliente = _extraer_cliente(consulta, r"(?:cuanto|cuantos) ha (?:abonado|pagado) (.+)")
    if cliente:
        return SolicitudConsulta(catalogo.ABONOS_CLIENTE, cliente)
    cliente = _extraer_cliente(consulta, r"(?:creditos activos|creditos pendientes) de (.+)")
    if cliente:
        return SolicitudConsulta(catalogo.CREDITOS_ACTIVOS_CLIENTE, cliente)
    cliente = _extraer_cliente(consulta, r"(?:que compro|compras|adquisiciones)(?: de)? (.+)")
    if cliente:
        return SolicitudConsulta(catalogo.ADQUISICIONES_CLIENTE, cliente)
    cliente = _extraer_cliente(consulta, r"(?:buscar cliente|busca cliente|cliente) (.+)")
    if cliente:
        return SolicitudConsulta(catalogo.BUSCAR_CLIENTE, cliente)
    return None


def _extraer_cliente(consulta, patron):
    coincidencia = re.fullmatch(patron, consulta)
    return coincidencia.group(1).strip() if coincidencia else None


def _normalizar(texto):
    if not isinstance(texto, str):
        return ""
    texto = unicodedata.normalize("NFKD", texto)
    texto = "".join(caracter for caracter in texto if not unicodedata.combining(caracter))
    return " ".join(texto.lower().strip().replace("?", "").split())
