from datetime import datetime
from flask import Blueprint, flash, redirect, request, url_for
from sqlalchemy.exc import SQLAlchemyError
from app.services.cobranza_service import registrar_gestion

cobranza_bp=Blueprint("cobranzas", __name__, url_prefix="/cobranzas")

@cobranza_bp.post("/ventas/<int:venta_id>")
def nueva(venta_id):
    try: registrar_gestion(venta_id, request.form.get("tipo"), request.form.get("resultado"), request.form.get("observacion"), request.form.get("compromiso"), _fecha(request.form.get("fecha_prometida")))
    except (ValueError, SQLAlchemyError): flash("No fue posible registrar la gestión.", "danger")
    else: flash("Gestión registrada correctamente.", "success")
    return redirect(request.referrer or url_for("ventas.detalle", venta_id=venta_id))

def _fecha(valor):
    return datetime.strptime(valor, "%Y-%m-%d").date() if valor else None
