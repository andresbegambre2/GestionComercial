from flask import Blueprint, flash, render_template, request
from sqlalchemy.exc import SQLAlchemyError
from app.services.riesgo_service import obtener_riesgos
from app.services.pagination_service import obtener_pagina

riesgo_bp = Blueprint("riesgos", __name__, url_prefix="/riesgos")


@riesgo_bp.route("/")
def lista():
    filtro = request.args.get("estado", "TODOS")
    busqueda = request.args.get("q", "").strip()
    if filtro not in {"TODOS", "AL_DIA", "PROXIMA_A_VENCER", "ATRASADA", "PAGADA"}:
        filtro = "TODOS"
    try:
        pagina, por_pagina = obtener_pagina(request.args.get("page"))
        riesgos, pagination = obtener_riesgos(
            filtro, busqueda, pagina=pagina, por_pagina=por_pagina
        )
    except SQLAlchemyError:
        flash("No fue posible cargar los riesgos. Intenta nuevamente.", "danger")
        riesgos = []
        pagination = None
    return render_template(
        "riesgos/lista.html", riesgos=riesgos, pagination=pagination,
        filtro=filtro, busqueda=busqueda
    )
