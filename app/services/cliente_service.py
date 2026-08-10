import unicodedata

from sqlalchemy import func, or_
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
    patron = f"%{_normalizar_texto(termino)}%"
    return Cliente.query.filter(
        or_(_nombre_normalizado().ilike(patron), Cliente.cedula.ilike(f"%{termino}%"))
    ).order_by(Cliente.nombre.asc()).limit(limite).all()


def _nombre_normalizado():
    nombre = Cliente.nombre
    for caracteres, reemplazo in (
        ("áàäâÁÀÄÂ", "a"), ("éèëêÉÈËÊ", "e"),
        ("íìïîÍÌÏÎ", "i"), ("óòöôÓÒÖÔ", "o"),
        ("úùüûÚÙÜÛ", "u"), ("ñÑ", "n"),
    ):
        for caracter in caracteres:
            nombre = func.replace(nombre, caracter, reemplazo)
    return func.lower(nombre)


def _normalizar_texto(texto):
    texto = unicodedata.normalize("NFKD", texto)
    return "".join(caracter for caracter in texto if not unicodedata.combining(caracter)).lower()


def _obtener_cedula(valor):
    cedula = (valor or "").strip()

    if not cedula or not cedula.isdigit() or len(cedula) > 20:
        raise ValueError("La cédula debe contener únicamente números y máximo 20 caracteres.")

    return cedula
