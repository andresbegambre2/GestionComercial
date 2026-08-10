import os
from pathlib import Path
from uuid import uuid4
from io import BytesIO

from flask import current_app
from PIL import Image, UnidentifiedImageError
from pypdf import PdfReader
from werkzeug.utils import secure_filename



def guardar_archivo(archivo):
    if not archivo or not archivo.filename:
        return None
    contenido = archivo.read()
    maximo = current_app.config.get("DOCUMENT_MAX_UPLOAD_BYTES", 5 * 1024 * 1024)
    if not contenido or len(contenido) > maximo:
        raise ValueError("El archivo no es válido.")
    tipo = _validar_contenido(contenido)
    if tipo is None:
        raise ValueError("El archivo no es válido.")
    extension = Path(archivo.filename).suffix.lower()
    extensiones = {"jpg": {".jpg", ".jpeg"}, "png": {".png"}, "pdf": {".pdf"}}
    if extension not in extensiones[tipo[0]]:
        raise ValueError("El archivo no es válido.")
    carpeta = Path(current_app.config["DOCUMENT_STORAGE_PATH"])
    carpeta.mkdir(parents=True, exist_ok=True)
    clave = f"{uuid4().hex}.{tipo[0]}"
    (carpeta / clave).write_bytes(contenido)
    return {"clave": clave, "nombre_original": secure_filename(archivo.filename) or "documento", "tipo_mime": tipo[1], "tamano": len(contenido)}


def _validar_contenido(contenido):
    try:
        imagen = Image.open(BytesIO(contenido))
        formato = imagen.format
        imagen.verify()
        if formato == "JPEG":
            if not contenido.endswith(b"\xff\xd9"):
                formato = None
            else:
                imagen = Image.open(BytesIO(contenido))
                imagen.load()
    except (UnidentifiedImageError, OSError, SyntaxError):
        formato = None
    if formato == "PNG":
        return "png", "image/png"
    if formato == "JPEG":
        return "jpg", "image/jpeg"
    if contenido.startswith(b"%PDF-"):
        try:
            lector = PdfReader(BytesIO(contenido), strict=True)
            len(lector.pages)
            return "pdf", "application/pdf"
        except Exception:
            pass
    return None


def ruta_archivo(clave):
    if not clave or Path(clave).name != clave:
        return None
    ruta = Path(current_app.config["DOCUMENT_STORAGE_PATH"]) / clave
    return ruta if ruta.is_file() else None


def eliminar_archivo(clave):
    ruta = ruta_archivo(clave)
    if ruta:
        ruta.unlink()
