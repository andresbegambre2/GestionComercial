from flask import Blueprint, render_template, redirect, url_for, flash, request
from app.models.categoria import Categoria
from app.services.categoria_service import (
    crear_categoria,
    obtener_categorias
)

categoria_bp = Blueprint(
    "categorias",
    __name__,
    url_prefix="/categorias"
)


@categoria_bp.route("/")
def lista():
    categorias = obtener_categorias()

    return render_template(
        "categorias/lista.html",
        categorias=categorias
    )


@categoria_bp.route("/nueva", methods=["GET", "POST"])
def nueva():

    if request.method == "POST":
        nombre = request.form.get("nombre")
        descripcion = request.form.get("descripcion")

        if not nombre:
            flash("El nombre de la categoría es obligatorio.", "danger")
            return redirect(url_for("categorias.nueva"))

        crear_categoria(
            nombre=nombre,
            descripcion=descripcion
        )

        flash("Categoría creada correctamente.", "success")

        return redirect(url_for("categorias.lista"))

    return render_template(
        "categorias/formulario.html"
    )