from flask import Blueprint, flash, redirect, render_template, url_for
from sqlalchemy.exc import SQLAlchemyError

from app.forms.proveedor_form import ProveedorForm
from app.services.proveedor_service import (
    crear_proveedor,
    obtener_proveedores
)


proveedor_bp = Blueprint(
    "proveedores",
    __name__,
    url_prefix="/proveedores"
)


@proveedor_bp.route("/")
def lista():
    try:
        proveedores = obtener_proveedores()
    except SQLAlchemyError:
        flash(
            "No fue posible cargar los proveedores. Intenta nuevamente.",
            "danger"
        )
        proveedores = []

    return render_template(
        "proveedores/lista.html",
        proveedores=proveedores
    )


@proveedor_bp.route("/nuevo", methods=["GET", "POST"])
def nuevo():
    form = ProveedorForm()

    if form.validate_on_submit():
        try:
            crear_proveedor(
                nombre=form.nombre.data,
                telefono=form.telefono.data or None,
                direccion=form.direccion.data or None,
                municipio=form.municipio.data or None,
                observaciones=form.observaciones.data or None,
                activo=form.activo.data
            )
        except SQLAlchemyError:
            flash(
                "No fue posible guardar el proveedor. Intenta nuevamente.",
                "danger"
            )
        else:
            flash("Proveedor creado correctamente.", "success")
            return redirect(url_for("proveedores.lista"))

    return render_template(
        "proveedores/formulario.html",
        form=form
    )
