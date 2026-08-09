from flask import Blueprint, render_template, request, redirect, url_for
from sqlalchemy import or_

from app.models.unidad import Unidad
from app.models.producto import Producto
from app.services.unidad_service import crear_unidad


unidad_bp = Blueprint(
    "unidades",
    __name__,
    url_prefix="/unidades"
)


@unidad_bp.route("/")
def lista():
    busqueda = request.args.get("q", "").strip()
    estado = request.args.get("estado", "")
    consulta = Unidad.query
    if busqueda:
        consulta = consulta.filter(Unidad.numero_serie.ilike(f"%{busqueda}%"))
    if estado in {"DISPONIBLE", "VENDIDA"}:
        consulta = consulta.filter_by(estado=estado)
    unidades = consulta.order_by(Unidad.id.desc()).all()

    return render_template(
        "unidades/lista.html",
        unidades=unidades, busqueda=busqueda, estado=estado
    )


@unidad_bp.route("/nueva", methods=["GET", "POST"])
def nueva():

    productos = (
        Producto.query
        .filter_by(activo=True)
        .order_by(Producto.nombre)
        .all()
    )

    if request.method == "POST":

        producto_id = request.form.get("producto_id")
        numero_serie = request.form.get("numero_serie")

        crear_unidad(
            producto_id=producto_id,
            numero_serie=numero_serie or None
        )

        return redirect(url_for("unidades.lista"))

    return render_template(
        "unidades/formulario.html",
        productos=productos
    )
