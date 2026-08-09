from flask import Blueprint, flash, render_template
from sqlalchemy.exc import SQLAlchemyError

from app.services.reporte_service import obtener_resumen_operativo


reporte_bp = Blueprint("reportes", __name__, url_prefix="/reportes")


@reporte_bp.route("/")
def resumen():
    try:
        resumen_operativo = obtener_resumen_operativo()
    except SQLAlchemyError:
        flash("No fue posible cargar los reportes. Intenta nuevamente.", "danger")
        resumen_operativo = {
            "clientes_activos": 0,
            "unidades_disponibles": 0,
            "ventas_registradas": 0,
            "ventas_totales": 0,
            "saldo_creditos": 0,
            "ultimas_ventas": [],
            "clientes_atrasados": 0,
            "ventas_atrasadas": 0,
            "cartera_vencida": 0,
            "pagos_proximos": 0
        }

    return render_template("reportes/resumen.html", resumen=resumen_operativo)
