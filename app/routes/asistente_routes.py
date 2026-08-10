from flask import Blueprint, current_app, jsonify, render_template, request
from sqlalchemy.exc import SQLAlchemyError

from app.services.asistente import ejecutar_consulta, interpretar_consulta


asistente_bp = Blueprint("asistente", __name__, url_prefix="/asistente")


@asistente_bp.get("/")
def inicio():
    return render_template("asistente/index.html")


@asistente_bp.post("/consulta")
def consulta():
    datos = request.get_json(silent=True)
    texto = datos.get("consulta") if isinstance(datos, dict) else None
    if not isinstance(texto, str) or not texto.strip() or len(texto) > 500:
        return _respuesta_error("Envía una consulta válida de hasta 500 caracteres.", 400)

    solicitud = interpretar_consulta(texto)
    if solicitud is None:
        return _respuesta_error("No pude identificar una consulta disponible.", 400)

    try:
        resultado = ejecutar_consulta(solicitud)
    except SQLAlchemyError:
        current_app.logger.exception("No fue posible procesar la consulta interna.")
        return _respuesta_error("No fue posible procesar la consulta. Intenta nuevamente.", 503)
    except Exception:
        current_app.logger.exception("Ocurrió un error al procesar la consulta interna.")
        return _respuesta_error("No fue posible procesar la consulta. Intenta nuevamente.", 500)
    return jsonify(resultado.como_dict())


def _respuesta_error(mensaje, codigo):
    return jsonify({
        "mensaje": mensaje,
        "tipo_resultado": "error",
        "datos": None,
    }), codigo
