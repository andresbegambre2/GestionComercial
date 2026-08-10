from flask import (
    Blueprint,
    render_template,
    redirect,
    url_for,
    flash,
    request
)
from sqlalchemy import or_
from sqlalchemy.orm import selectinload
from sqlalchemy.exc import IntegrityError, SQLAlchemyError

from app.models.categoria import Categoria
from app.models.producto import Producto

from app.services.producto_service import (
    crear_producto,
    actualizar_producto,
    obtener_producto,
    obtener_productos
)

from app.services.unidad_service import crear_unidad

from app.forms.producto_form import ProductoForm
from app.services.pagination_service import obtener_pagina


producto_bp = Blueprint(
    "productos",
    __name__,
    url_prefix="/productos"
)


@producto_bp.route("/")
def lista():
    try:
        busqueda = request.args.get("q", "").strip()
        consulta = Producto.query.options(selectinload(Producto.categoria))
        if busqueda:
            patron = f"%{busqueda}%"
            consulta = consulta.filter(
                or_(Producto.nombre.ilike(patron), Producto.codigo.ilike(patron))
            )
        pagina, por_pagina = obtener_pagina(request.args.get("page"))
        productos_paginados = consulta.order_by(Producto.nombre.asc()).paginate(
            page=pagina, per_page=por_pagina, error_out=False
        )
        productos = productos_paginados.items
    except SQLAlchemyError:
        flash("No fue posible cargar los productos. Intenta nuevamente.", "danger")
        productos = None
        productos_paginados = None

    return render_template(
        "productos/lista.html",
        productos=productos,
        pagination=productos_paginados,
        busqueda=busqueda
    )


@producto_bp.route("/nuevo", methods=["GET", "POST"])
def nuevo():

    form = ProductoForm()

    categorias = Categoria.query.order_by(
        Categoria.nombre.asc()
    ).all()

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

        flash(
            "Producto creado correctamente.",
            "success"
        )

        return redirect(
            url_for("productos.lista")
        )

    return render_template(
        "productos/formulario.html",
        form=form
    )


@producto_bp.route("/<int:producto_id>")
def detalle(producto_id):

    producto = Producto.query.get_or_404(
        producto_id
    )

    return render_template(
        "productos/detalle.html",
        producto=producto
    )


@producto_bp.route("/<int:producto_id>/editar", methods=["GET", "POST"])
def editar(producto_id):
    producto = obtener_producto(producto_id)
    if producto is None:
        return "Producto no encontrado", 404

    form = ProductoForm(obj=producto)
    categorias = Categoria.query.order_by(Categoria.nombre.asc()).all()
    form.categoria_id.choices = [(categoria.id, categoria.nombre) for categoria in categorias]

    if form.validate_on_submit():
        try:
            actualizar_producto(
                producto, form.codigo.data, form.nombre.data, form.descripcion.data,
                form.categoria_id.data, form.costo.data, form.precio_contado.data,
                form.precio_credito.data, form.activo.data
            )
        except ValueError as error:
            flash(str(error), "danger")
        except (IntegrityError, SQLAlchemyError):
            flash("No fue posible actualizar el producto. Intenta nuevamente.", "danger")
        else:
            flash("Producto actualizado correctamente.", "success")
            return redirect(url_for("productos.detalle", producto_id=producto.id))

    return render_template("productos/formulario.html", form=form, producto=producto)


@producto_bp.route(
    "/<int:producto_id>/unidades/nueva",
    methods=["GET", "POST"]

)
def nueva_unidad(producto_id):

    producto = Producto.query.get_or_404(
        producto_id
    )

    if request.method == "POST":

        numero_serie = request.form.get(
            "numero_serie"
        )

        crear_unidad(
            producto_id=producto.id,
            numero_serie=numero_serie or None
        )

        flash(
            "Unidad agregada correctamente.",
            "success"
        )

        return redirect(
            url_for(
                "productos.detalle",
                producto_id=producto.id
            )
        )

    return render_template(
        "productos/nueva_unidad.html",
        producto=producto
    )
