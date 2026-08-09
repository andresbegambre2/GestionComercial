from flask import Blueprint, render_template, redirect, url_for, flash

from app.models.categoria import Categoria
from app.services.producto_service import (
    crear_producto,
    obtener_productos
)
from app.forms.producto_form import ProductoForm


producto_bp = Blueprint(
    "productos",
    __name__,
    url_prefix="/productos"
)


@producto_bp.route("/")
def lista():
    productos = obtener_productos()

    return render_template(
        "productos/lista.html",
        productos=productos
    )


@producto_bp.route("/nuevo", methods=["GET", "POST"])
def nuevo():
    form = ProductoForm()

    categorias = Categoria.query.order_by(Categoria.nombre.asc()).all()

    form.categoria_id.choices = [
        (categoria.id, categoria.nombre)
        for categoria in categorias
    ]

    if form.validate_on_submit():

        crear_producto(
            codigo=form.codigo.data,
            nombre=form.nombre.data,
            descripcion=form.descripcion.data,
            categoria_id=form.categoria_id.data,
            costo=form.costo.data,
            precio_contado=form.precio_contado.data,
            precio_credito=form.precio_credito.data
        )

        flash("Producto creado correctamente.", "success")

        return redirect(url_for("productos.lista"))

    return render_template(
        "productos/formulario.html",
        form=form
    )