from sqlalchemy import or_
from sqlalchemy.exc import SQLAlchemyError

from app import db
from app.models.cliente import Cliente


def crear_cliente(
    cedula,
    nombre,
    telefono=None,
    direccion=None,
    municipio=None,
    observaciones=None,
    activo=True
):
    cedula = _obtener_cedula(cedula)

    if Cliente.query.filter_by(cedula=cedula).first() is not None:
        raise ValueError("Ya existe un cliente con esta cédula.")

    cliente = Cliente(
        cedula=cedula,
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


def actualizar_cliente(
    cliente,
    cedula,
    nombre,
    telefono=None,
    direccion=None,
    municipio=None,
    observaciones=None,
    activo=True
):
    cedula = _obtener_cedula(cedula)
    existente = Cliente.query.filter_by(cedula=cedula).first()

    if existente is not None and existente.id != cliente.id:
        raise ValueError("Ya existe un cliente con esta cédula.")

    cliente.cedula = cedula
    cliente.nombre = nombre
    cliente.telefono = telefono
    cliente.direccion = direccion
    cliente.municipio = municipio
    cliente.observaciones = observaciones
    cliente.activo = activo

    try:
        db.session.commit()
    except SQLAlchemyError:
        db.session.rollback()
        raise

    return cliente


def obtener_clientes():
    return Cliente.query.order_by(Cliente.nombre.asc()).all()


def obtener_cliente(cliente_id):
    return db.session.get(Cliente, cliente_id)


def buscar_clientes(termino, limite=10):
    termino = (termino or "").strip()
    if not termino:
        return []
    patron = f"%{termino}%"
    return Cliente.query.filter(
        or_(Cliente.nombre.ilike(patron), Cliente.cedula.ilike(patron))
    ).order_by(Cliente.nombre.asc()).limit(limite).all()


def _obtener_cedula(valor):
    cedula = (valor or "").strip()

    if not cedula or not cedula.isdigit() or len(cedula) > 20:
        raise ValueError("La cédula debe contener únicamente números y máximo 20 caracteres.")

    return cedula
