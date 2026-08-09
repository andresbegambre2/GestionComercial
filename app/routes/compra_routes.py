from flask import Blueprint, flash, redirect, render_template, request, url_for
from sqlalchemy.exc import IntegrityError, SQLAlchemyError

from app.forms.compra_form import CompraForm
from app.forms.unidad_compra_form import UnidadCompraForm
from app.models.producto import Producto
from app.models.proveedor import Proveedor
from app.services.compra_service import (
    crear_compra,
    obtener_compra,
    obtener_compras
)
from app.services.unidad_service import (
    obtener_detalle_compra,
    obtener_resumen_unidades_compra,
    registrar_unidad_desde_compra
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

    try:
        resumen_unidades = obtener_resumen_unidades_compra(compra)
    except SQLAlchemyError:
        flash(
            "No fue posible cargar el ingreso de unidades. Intenta nuevamente.",
            "danger"
        )
        resumen_unidades = []

    return render_template(
        "compras/detalle.html",
        compra=compra,
        resumen_unidades=resumen_unidades
    )


@compra_bp.route(
    "/<int:compra_id>/detalles/<int:detalle_id>/unidades/nueva",
    methods=["GET", "POST"]
)
def nueva_unidad(compra_id, detalle_id):
    try:
        compra = obtener_compra(compra_id)
        detalle = obtener_detalle_compra(compra_id, detalle_id)
    except SQLAlchemyError:
        flash(
            "No fue posible cargar la información de la compra. Intenta nuevamente.",
            "danger"
        )
        return redirect(url_for("compras.lista"))

    if compra is None or detalle is None:
        return "Compra o detalle de compra no encontrado", 404

    try:
        resumen_unidades = obtener_resumen_unidades_compra(compra)
    except SQLAlchemyError:
        flash(
            "No fue posible cargar el ingreso de unidades. Intenta nuevamente.",
            "danger"
        )
        return redirect(url_for("compras.detalle", compra_id=compra.id))

    resumen_detalle = next(
        resumen
        for resumen in resumen_unidades
        if resumen["detalle"].id == detalle.id
    )

    form = UnidadCompraForm()

    if form.validate_on_submit():
        try:
            registrar_unidad_desde_compra(
                compra_id=compra.id,
                detalle_id=detalle.id,
                numero_serie=form.numero_serie.data or None
            )
        except ValueError as error:
            flash(str(error), "danger")
        except IntegrityError:
            flash(
                "El número de serie ya está registrado. Verifica la información.",
                "danger"
            )
        except SQLAlchemyError:
            flash(
                "No fue posible registrar la unidad. Intenta nuevamente.",
                "danger"
            )
        else:
            flash("Unidad registrada correctamente.", "success")
            return redirect(url_for("compras.detalle", compra_id=compra.id))

    return render_template(
        "compras/registrar_unidad.html",
        form=form,
        compra=compra,
        detalle=detalle,
        resumen_detalle=resumen_detalle
    )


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
