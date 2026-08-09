from sqlalchemy.exc import SQLAlchemyError

from app import db
from app.models.cliente import Cliente


def crear_cliente(
    nombre,
    telefono=None,
    direccion=None,
    municipio=None,
    observaciones=None,
    activo=True
):
    cliente = Cliente(
        nombre=nombre,
        telefono=telefono,
        direccion=direccion,
        municipio=municipio,
        observaciones=observaciones,
        activo=activo
    )

    try:
        db.session.add(cliente)
        db.session.commit()
    except SQLAlchemyError:
        db.session.rollback()
        raise

    return cliente


def obtener_clientes():
    return Cliente.query.order_by(Cliente.nombre.asc()).all()


def obtener_cliente(cliente_id):
    return db.session.get(Cliente, cliente_id)
