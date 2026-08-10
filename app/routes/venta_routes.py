from flask import Blueprint, flash, redirect, render_template, request, url_for
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy import or_
from sqlalchemy.orm import selectinload
from app import db

from app.forms.venta_form import PagoVentaForm, VentaForm
from app.models.cliente import Cliente
from app.models.unidad import Unidad
from app.services.venta_service import crear_venta, obtener_venta, obtener_ventas, registrar_pago
from app.services.documento_service import registrar_recibo
from app.services.pagination_service import obtener_pagina


venta_bp = Blueprint("ventas", __name__, url_prefix="/ventas")


@venta_bp.route("/")
def lista():
    busqueda = request.args.get("q", "").strip()
    tipo_pago = request.args.get("tipo_pago", "")
    estado = request.args.get("estado", "")
    from app.models.venta import Venta
    try:
        consulta = Venta.query.join(Cliente).options(selectinload(Venta.cliente))
        if busqueda:
            patron = f"%{busqueda}%"
            consulta = consulta.filter(or_(Venta.numero.ilike(patron), Cliente.nombre.ilike(patron)))
        if tipo_pago in {"CONTADO", "CREDITO"}:
            consulta = consulta.filter(Venta.tipo_pago == tipo_pago)
        if estado in {"PENDIENTE", "PAGADA"}:
            consulta = consulta.filter(Venta.estado == estado)
        pagina, por_pagina = obtener_pagina(request.args.get("page"))
        ventas_paginadas = consulta.order_by(Venta.fecha.desc(), Venta.id.desc()).paginate(
            page=pagina, per_page=por_pagina, error_out=False
        )
        ventas = ventas_paginadas.items
    except SQLAlchemyError:
        flash("No fue posible cargar las ventas. Intenta nuevamente.", "danger")
        ventas = None
        ventas_paginadas = None
    return render_template(
        "ventas/lista.html", ventas=ventas, pagination=ventas_paginadas,
        busqueda=busqueda, tipo_pago=tipo_pago, estado=estado
    )


@venta_bp.route("/nueva", methods=["GET", "POST"])
def nueva():
    form = VentaForm()
    clientes = Cliente.query.filter_by(activo=True).order_by(Cliente.nombre.asc()).all()
    form.cliente_id.choices = [(0, "Selecciona un cliente")] + [
        (cliente.id, f"{cliente.nombre} - {cliente.cedula}")
        for cliente in clientes
    ]
    unidades = Unidad.query.filter_by(estado="DISPONIBLE").order_by(Unidad.codigo.asc()).all()
    unidad_ids = request.form.getlist("unidad_id[]")
    if form.validate_on_submit():
        try:
            venta = crear_venta(form.cliente_id.data, form.fecha.data, form.tipo_pago.data, form.abono_inicial.data, form.observaciones.data, unidad_ids, form.fecha_vencimiento.data)
        except ValueError as error:
            flash(str(error), "danger")
        except SQLAlchemyError:
            flash("No fue posible guardar la venta. Intenta nuevamente.", "danger")
        else:
            flash("Venta registrada correctamente.", "success")
            return redirect(url_for("ventas.detalle", venta_id=venta.id))
    return render_template("ventas/formulario.html", form=form, unidades=unidades, unidad_ids=unidad_ids)


@venta_bp.route("/<int:venta_id>")
def detalle(venta_id):
    venta = obtener_venta(venta_id)
    if venta is None:
        return "Venta no encontrada", 404
    return render_template("ventas/detalle.html", venta=venta)


@venta_bp.route("/<int:venta_id>/pagos/nuevo", methods=["GET", "POST"])
def nuevo_pago(venta_id):
    venta = obtener_venta(venta_id)
    if venta is None:
        return "Venta no encontrada", 404
    form = PagoVentaForm()
    if form.validate_on_submit():
        try:
            pago = registrar_pago(venta.id, form.fecha.data, form.valor.data, form.observaciones.data, devolver_pago=True, commit=False)
            registrar_recibo(
                pago.id, form.numero_recibo.data, form.fecha.data,
                form.archivo_recibo.data, commit=False,
            )
            db.session.commit()
        except ValueError as error:
            db.session.rollback()
            flash(str(error), "danger")
        except SQLAlchemyError:
            db.session.rollback()
            flash("No fue posible registrar el abono. Intenta nuevamente.", "danger")
        else:
            flash("Abono registrado correctamente.", "success")
            return redirect(url_for("ventas.detalle", venta_id=venta.id))
    return render_template("ventas/pago_formulario.html", form=form, venta=venta)
