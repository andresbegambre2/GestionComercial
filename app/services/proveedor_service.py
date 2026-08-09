from sqlalchemy.exc import SQLAlchemyError

from app import db
from app.models.proveedor import Proveedor


def crear_proveedor(
    nombre,
    telefono=None,
    direccion=None,
    municipio=None,
    observaciones=None,
    activo=True
):
    proveedor = Proveedor(
        nombre=nombre,
        telefono=telefono,
        direccion=direccion,
        municipio=municipio,
        observaciones=observaciones,
        activo=activo
    )

    try:
        db.session.add(proveedor)
        db.session.commit()
    except SQLAlchemyError:
        db.session.rollback()
        raise

    return proveedor


def obtener_proveedores():
    return Proveedor.query.order_by(Proveedor.nombre.asc()).all()


def obtener_proveedor(proveedor_id):
    return db.session.get(Proveedor, proveedor_id)
