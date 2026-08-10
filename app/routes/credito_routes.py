from flask import Blueprint, flash, render_template, request
from sqlalchemy import or_
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import selectinload

from app.models.cliente import Cliente
from app.models.venta import Venta
from app.services.credito_service import obtener_creditos
from app.services.pagination_service import obtener_pagina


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
        pagina, por_pagina = obtener_pagina(request.args.get("page"))
        creditos_paginados = consulta.options(selectinload(Venta.cliente)).order_by(
            Venta.estado.asc(), Venta.fecha.desc(), Venta.id.desc()
        ).paginate(page=pagina, per_page=por_pagina, error_out=False)
        creditos = creditos_paginados.items
    except SQLAlchemyError:
        flash("No fue posible cargar los créditos. Intenta nuevamente.", "danger")
        creditos = None
        creditos_paginados = None

    return render_template(
        "creditos/lista.html", creditos=creditos,
        pagination=creditos_paginados, busqueda=busqueda, estado=estado
    )
