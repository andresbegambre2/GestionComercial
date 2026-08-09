from flask import Blueprint, render_template, request
from app.services.riesgo_service import obtener_riesgos

riesgo_bp = Blueprint("riesgos", __name__, url_prefix="/riesgos")


@riesgo_bp.route("/")
def lista():
    filtro = request.args.get("estado", "TODOS")
    if filtro not in {"TODOS", "AL_DIA", "PROXIMA_A_VENCER", "ATRASADA", "PAGADA"}:
        filtro = "TODOS"
    return render_template("riesgos/lista.html", riesgos=obtener_riesgos(filtro), filtro=filtro)
