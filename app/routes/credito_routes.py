from flask import Blueprint, flash, render_template, request
from sqlalchemy import or_
from sqlalchemy.exc import SQLAlchemyError

from app.models.cliente import Cliente
from app.models.venta import Venta
from app.services.credito_service import obtener_creditos


credito_bp = Blueprint("creditos", __name__, url_prefix="/creditos")


@credito_bp.route("/")
def lista():
    try:
        busqueda = request.args.get("q", "").strip()
        estado = request.args.get("estado", "")
        consulta = Venta.query.join(Cliente).filter(Venta.tipo_pago == "CREDITO")
        if busqueda:
            patron = f"%{busqueda}%"
            consulta = consulta.filter(
                or_(Cliente.nombre.ilike(patron), Cliente.cedula.ilike(patron))
            )
        if estado in {"PENDIENTE", "PAGADA"}:
            consulta = consulta.filter(Venta.estado == estado)
        creditos = consulta.order_by(
            Venta.estado.asc(), Venta.fecha.desc(), Venta.id.desc()
        ).all()
    except SQLAlchemyError:
        flash("No fue posible cargar los créditos. Intenta nuevamente.", "danger")
        creditos = []

    return render_template(
        "creditos/lista.html", creditos=creditos, busqueda=busqueda, estado=estado
    )
