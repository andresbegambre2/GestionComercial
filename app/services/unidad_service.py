from app import db
from app.models.unidad import Unidad


def generar_codigo_unidad():
    ultima_unidad = (
        Unidad.query
        .order_by(Unidad.id.desc())
        .first()
    )

    if ultima_unidad is None:
        siguiente = 1
    else:
        siguiente = ultima_unidad.id + 1

    return f"UNI-{siguiente:06d}"


def crear_unidad(producto_id, numero_serie=None):

    unidad = Unidad(
        codigo=generar_codigo_unidad(),
        numero_serie=numero_serie,
        producto_id=producto_id,
        estado="DISPONIBLE"
    )

    db.session.add(unidad)
    db.session.commit()

    return unidad