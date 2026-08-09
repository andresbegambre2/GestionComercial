from app import db
from app.models.unidad import Unidad


def generar_codigo_unidad():
    ultima_unidad = (
        Unidad.query
        .order_by(Unidad.id.desc())
        .first()
    )

    if ultima_unidad is None:
        siguiente_numero = 1
    else:
        siguiente_numero = ultima_unidad.id + 1

    return f"UNI-{siguiente_numero:06d}"


def crear_unidad(producto_id, numero_serie=None):
    codigo = generar_codigo_unidad()

    unidad = Unidad(
        codigo=codigo,
        numero_serie=numero_serie,
        producto_id=producto_id
    )

    db.session.add(unidad)

    return unidad