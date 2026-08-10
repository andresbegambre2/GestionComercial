import os
from pathlib import Path
from uuid import uuid4

from flask import current_app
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
    carpeta = Path(current_app.config["DOCUMENT_STORAGE_PATH"])
    carpeta.mkdir(parents=True, exist_ok=True)
    clave = f"{uuid4().hex}.{tipo[0]}"
    (carpeta / clave).write_bytes(contenido)
    return {"clave": clave, "nombre_original": secure_filename(archivo.filename) or "documento", "tipo_mime": tipo[1], "tamano": len(contenido)}


def _validar_contenido(contenido):
    if contenido.startswith(b"\x89PNG\r\n\x1a\n") and len(contenido) >= 45 and contenido[12:16] == b"IHDR" and contenido.endswith(b"IEND\xaeB`\x82"):
        return "png", "image/png"
    if contenido.startswith(b"\xff\xd8\xff") and contenido.endswith(b"\xff\xd9") and b"\xff\xc0" in contenido or contenido.startswith(b"\xff\xd8\xff") and contenido.endswith(b"\xff\xd9") and b"\xff\xc2" in contenido:
        return "jpg", "image/jpeg"
    if contenido.startswith(b"%PDF-") and b"%%EOF" in contenido[-2048:] and b"xref" in contenido and b"trailer" in contenido:
        return "pdf", "application/pdf"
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
