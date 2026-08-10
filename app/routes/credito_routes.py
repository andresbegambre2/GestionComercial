from datetime import datetime

from flask import Blueprint, flash, render_template, request
from sqlalchemy.exc import SQLAlchemyError

from app.services.cartera_service import consultar_creditos, obtener_resumen_cartera
from app.services.pagination_service import obtener_pagina

credito_bp = Blueprint("creditos", __name__, url_prefix="/creditos")


@credito_bp.route("/")
def lista():
    busqueda = request.args.get("q", "").strip()
    estado = request.args.get("estado", "")
    riesgo = request.args.get("riesgo", "TODOS")
    fecha_desde = _fecha_parametro(request.args.get("vencimiento_desde", ""))
    fecha_hasta = _fecha_parametro(request.args.get("vencimiento_hasta", ""))
    pendientes = True if estado == "PENDIENTE" else False if estado == "PAGADA" else None
    try:
        pagina, por_pagina = obtener_pagina(request.args.get("page"))
        creditos, pagination = consultar_creditos(
            busqueda=busqueda,
            estado=riesgo,
            vencimiento_desde=fecha_desde,
            vencimiento_hasta=fecha_hasta,
            pendientes=pendientes,
            pagina=pagina,
            por_pagina=por_pagina,
        )
        resumen = obtener_resumen_cartera()
    except SQLAlchemyError:
        flash("No fue posible cargar los créditos. Intenta nuevamente.", "danger")
        creditos = []
        pagination = None
        resumen = None

    return render_template(
        "creditos/lista.html",
        creditos=creditos,
        pagination=pagination,
        resumen=resumen,
        busqueda=busqueda,
        estado=estado,
        riesgo=riesgo,
        vencimiento_desde=request.args.get("vencimiento_desde", ""),
        vencimiento_hasta=request.args.get("vencimiento_hasta", ""),
    )


def _fecha_parametro(valor):
    try:
        return datetime.strptime(valor, "%Y-%m-%d").date() if valor else None
    except ValueError:
        return None
