from flask import Blueprint, flash, redirect, render_template, request, url_for
from sqlalchemy.exc import SQLAlchemyError

from app.forms.compra_form import CompraForm
from app.models.producto import Producto
from app.models.proveedor import Proveedor
from app.services.compra_service import (
    crear_compra,
    obtener_compra,
    obtener_compras
)


compra_bp = Blueprint(
    "compras",
    __name__,
    url_prefix="/compras"
)


@compra_bp.route("/")
def lista():
    try:
        compras = obtener_compras()
    except SQLAlchemyError:
        flash(
            "No fue posible cargar las compras. Intenta nuevamente.",
            "danger"
        )
        compras = []

    return render_template("compras/lista.html", compras=compras)


@compra_bp.route("/nueva", methods=["GET", "POST"])
def nueva():
    form = CompraForm()

    try:
        proveedores = _obtener_proveedores_activos()
        productos = _obtener_productos_activos()
    except SQLAlchemyError:
        flash(
            "No fue posible cargar la información para la compra. Intenta nuevamente.",
            "danger"
        )
        return redirect(url_for("compras.lista"))

    form.proveedor_id.choices = [(0, "Selecciona un proveedor")] + [
        (proveedor.id, proveedor.nombre)
        for proveedor in proveedores
    ]

    detalles = _obtener_detalles_formulario()

    if form.validate_on_submit():
        try:
            crear_compra(
                proveedor_id=form.proveedor_id.data,
                fecha=form.fecha.data,
                observaciones=form.observaciones.data or None,
                detalles=detalles
            )
        except ValueError as error:
            flash(str(error), "danger")
        except SQLAlchemyError:
            flash(
                "No fue posible guardar la compra. Intenta nuevamente.",
                "danger"
            )
        else:
            flash("Compra creada correctamente.", "success")
            return redirect(url_for("compras.lista"))

    return render_template(
        "compras/formulario.html",
        form=form,
        productos=productos,
        detalles=detalles
    )


@compra_bp.route("/<int:compra_id>")
def detalle(compra_id):
    try:
        compra = obtener_compra(compra_id)
    except SQLAlchemyError:
        flash(
            "No fue posible cargar la compra. Intenta nuevamente.",
            "danger"
        )
        return redirect(url_for("compras.lista"))

    if compra is None:
        return "Compra no encontrada", 404

    return render_template("compras/detalle.html", compra=compra)


def _obtener_proveedores_activos():
    return (
        Proveedor.query
        .filter_by(activo=True)
        .order_by(Proveedor.nombre.asc())
        .all()
    )


def _obtener_productos_activos():
    return (
        Producto.query
        .filter_by(activo=True)
        .order_by(Producto.nombre.asc())
        .all()
    )


def _obtener_detalles_formulario():
    producto_ids = request.form.getlist("producto_id[]")
    cantidades = request.form.getlist("cantidad[]")
    costos_unitarios = request.form.getlist("costo_unitario[]")

    cantidad_filas = max(
        len(producto_ids),
        len(cantidades),
        len(costos_unitarios),
        1
    )

    return [
        {
            "producto_id": producto_ids[indice] if indice < len(producto_ids) else "",
            "cantidad": cantidades[indice] if indice < len(cantidades) else "",
            "costo_unitario": (
                costos_unitarios[indice]
                if indice < len(costos_unitarios)
                else ""
            )
        }
        for indice in range(cantidad_filas)
    ]
