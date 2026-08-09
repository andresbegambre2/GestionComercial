from flask import Blueprint, render_template, request
from app.services.riesgo_service import obtener_riesgos

riesgo_bp = Blueprint("riesgos", __name__, url_prefix="/riesgos")


@riesgo_bp.route("/")
def lista():
    filtro = request.args.get("estado", "TODOS")
    busqueda = request.args.get("q", "").strip()
    if filtro not in {"TODOS", "AL_DIA", "PROXIMA_A_VENCER", "ATRASADA", "PAGADA"}:
        filtro = "TODOS"
    riesgos = obtener_riesgos(filtro)
    if busqueda:
        termino = busqueda.casefold()
        riesgos = [
            riesgo for riesgo in riesgos
            if termino in riesgo["venta"].cliente.nombre.casefold()
            or termino in riesgo["venta"].cliente.cedula.casefold()
        ]
    return render_template(
        "riesgos/lista.html", riesgos=riesgos, filtro=filtro, busqueda=busqueda
    )
