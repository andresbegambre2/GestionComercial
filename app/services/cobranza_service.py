from datetime import date, datetime
from app import db
from app.models.gestion_cobranza import GestionCobranza
from app.models.venta import Venta

TIPOS={"LLAMADA","MENSAJE","VISITA","ACUERDO","SIN_RESPUESTA","OTRO"}
RESULTADOS={"PENDIENTE","CONTACTADO","COMPROMISO","SIN_RESPUESTA","CERRADO"}

def registrar_gestion(venta_id, tipo, resultado, observacion=None, compromiso=None, fecha_prometida=None):
    venta=db.session.get(Venta, venta_id)
    if venta is None or venta.tipo_pago != "CREDITO" or tipo not in TIPOS or resultado not in RESULTADOS: raise ValueError("La gestión no es válida.")
    if fecha_prometida and not compromiso: raise ValueError("El compromiso es obligatorio para indicar una fecha.")
    gestion=GestionCobranza(venta_id=venta.id, cliente_id=venta.cliente_id, tipo=tipo, resultado=resultado, observacion=(observacion or "").strip() or None, compromiso=(compromiso or "").strip() or None, fecha_prometida=fecha_prometida, estado="ABIERTA")
    db.session.add(gestion); db.session.commit(); return gestion

def gestiones_cliente(cliente_id, limite=5):
    return GestionCobranza.query.filter_by(cliente_id=cliente_id).order_by(GestionCobranza.fecha_hora.desc()).limit(limite).all()

def compromisos_pendientes(cliente_id=None, hoy=None):
    consulta=GestionCobranza.query.filter(GestionCobranza.estado=="ABIERTA", GestionCobranza.fecha_prometida.is_not(None))
    if cliente_id: consulta=consulta.filter_by(cliente_id=cliente_id)
    return consulta.order_by(GestionCobranza.fecha_prometida.asc()).all()

def compromisos_hoy(hoy=None): return [g for g in compromisos_pendientes(hoy=hoy) if g.fecha_prometida == (hoy or date.today())]
def compromisos_incumplidos(hoy=None): return [g for g in compromisos_pendientes(hoy=hoy) if g.fecha_prometida < (hoy or date.today())]
