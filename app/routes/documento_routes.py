from datetime import datetime
from flask import Blueprint, abort, flash, redirect, request, send_file, url_for
from sqlalchemy.exc import SQLAlchemyError
from app.models.documento_archivo import DocumentoArchivo
from app.services.almacenamiento_documentos_service import ruta_archivo
from app.services.documento_service import adjuntar_factura, adjuntar_recibo, registrar_factura, registrar_recibo

documento_bp=Blueprint("documentos", __name__, url_prefix="/documentos")

@documento_bp.post("/recibos/<int:pago_id>")
def nuevo_recibo(pago_id):
    try: registrar_recibo(pago_id, request.form.get("numero"), _fecha(request.form.get("fecha")), request.files.get("archivo"))
    except (ValueError, SQLAlchemyError): flash("No fue posible registrar el recibo.", "danger")
    else: flash("Recibo registrado correctamente.", "success")
    return redirect(request.referrer or url_for("ventas.lista"))

@documento_bp.post("/facturas/<int:venta_id>")
def nueva_factura(venta_id):
    try: registrar_factura(venta_id, request.form.get("numero"), _fecha(request.form.get("fecha")), request.files.get("archivo"))
    except (ValueError, SQLAlchemyError): flash("No fue posible registrar la factura.", "danger")
    else: flash("Factura registrada correctamente.", "success")
    return redirect(request.referrer or url_for("ventas.detalle", venta_id=venta_id))

@documento_bp.post("/recibos/<int:recibo_id>/archivo")
def reemplazar_recibo(recibo_id):
    try: adjuntar_recibo(recibo_id, request.files.get("archivo"))
    except (ValueError, SQLAlchemyError): flash("No fue posible actualizar el archivo.", "danger")
    else: flash("Archivo actualizado correctamente.", "success")
    return redirect(request.referrer or url_for("ventas.lista"))

@documento_bp.post("/facturas/<int:factura_id>/archivo")
def reemplazar_factura(factura_id):
    try: adjuntar_factura(factura_id, request.files.get("archivo"))
    except (ValueError, SQLAlchemyError): flash("No fue posible actualizar el archivo.", "danger")
    else: flash("Archivo actualizado correctamente.", "success")
    return redirect(request.referrer or url_for("ventas.lista"))

@documento_bp.get("/archivos/<int:archivo_id>")
def descargar(archivo_id):
    archivo=db_archivo=DocumentoArchivo.query.get_or_404(archivo_id)
    ruta=ruta_archivo(archivo.clave)
    if ruta is None: abort(404)
    return send_file(ruta, mimetype=archivo.tipo_mime, download_name=archivo.nombre_original)

def _fecha(valor):
    return datetime.strptime(valor, "%Y-%m-%d").date()
