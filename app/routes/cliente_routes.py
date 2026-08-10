from flask import Blueprint, flash, redirect, render_template, request, url_for
from sqlalchemy import or_
from app.models.cliente import Cliente
from sqlalchemy.exc import IntegrityError, SQLAlchemyError

from app.forms.cliente_form import ClienteForm
from app.services.cliente_service import (
    actualizar_cliente,
    crear_cliente,
    obtener_cliente,
    obtener_clientes
)
from app.services.pagination_service import obtener_pagina


cliente_bp = Blueprint(
    "clientes",
    __name__,
    url_prefix="/clientes"
)


@cliente_bp.route("/")
def lista():
    try:
        busqueda = request.args.get("q", "").strip()
        consulta = Cliente.query
        if busqueda:
            patron = f"%{busqueda}%"
            consulta = consulta.filter(
                or_(
                    Cliente.nombre.ilike(patron),
                    Cliente.cedula.ilike(patron),
                )
            )
        pagina, por_pagina = obtener_pagina(request.args.get("page"))
        clientes_paginados = consulta.order_by(Cliente.nombre.asc()).paginate(
            page=pagina, per_page=por_pagina, error_out=False
        )
        clientes = clientes_paginados.items
    except SQLAlchemyError:
        flash(
            "No fue posible cargar los clientes. Intenta nuevamente.",
            "danger"
        )
        clientes = None
        clientes_paginados = None

    return render_template(
        "clientes/lista.html", clientes=clientes, pagination=clientes_paginados,
        busqueda=busqueda
    )


@cliente_bp.route("/nuevo", methods=["GET", "POST"])
def nuevo():
    form = ClienteForm()

    if form.validate_on_submit():
        try:
            crear_cliente(
                cedula=form.cedula.data,
                nombre=form.nombre.data,
                telefono=form.telefono.data or None,
                direccion=form.direccion.data or None,
                municipio=form.municipio.data or None,
                observaciones=form.observaciones.data or None,
                activo=form.activo.data
            )
        except ValueError as error:
            flash(str(error), "danger")
        except (IntegrityError, SQLAlchemyError):
            flash(
                "No fue posible guardar el cliente. Intenta nuevamente.",
                "danger"
            )
        else:
            flash("Cliente creado correctamente.", "success")
            return redirect(url_for("clientes.lista"))

    return render_template("clientes/formulario.html", form=form)


@cliente_bp.route("/<int:cliente_id>/editar", methods=["GET", "POST"])
def editar(cliente_id):
    cliente = obtener_cliente(cliente_id)

    if cliente is None:
        return "Cliente no encontrado", 404

    form = ClienteForm(obj=cliente)

    if form.validate_on_submit():
        try:
            actualizar_cliente(
                cliente=cliente,
                cedula=form.cedula.data,
                nombre=form.nombre.data,
                telefono=form.telefono.data or None,
                direccion=form.direccion.data or None,
                municipio=form.municipio.data or None,
                observaciones=form.observaciones.data or None,
                activo=form.activo.data
            )
        except ValueError as error:
            flash(str(error), "danger")
        except (IntegrityError, SQLAlchemyError):
            flash("No fue posible actualizar el cliente. Intenta nuevamente.", "danger")
        else:
            flash("Cliente actualizado correctamente.", "success")
            return redirect(url_for("clientes.lista"))

    return render_template("clientes/formulario.html", form=form, cliente=cliente)
