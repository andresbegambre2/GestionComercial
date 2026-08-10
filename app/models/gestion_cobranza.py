from datetime import datetime
from app import db


class GestionCobranza(db.Model):
    __tablename__ = "gestiones_cobranza"
    id = db.Column(db.Integer, primary_key=True)
    venta_id = db.Column(db.Integer, db.ForeignKey("ventas.id"), nullable=False, index=True)
    cliente_id = db.Column(db.Integer, db.ForeignKey("clientes.id"), nullable=False, index=True)
    fecha_hora = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
    tipo = db.Column(db.String(30), nullable=False)
    resultado = db.Column(db.String(30), nullable=False)
    observacion = db.Column(db.Text)
    compromiso = db.Column(db.String(200))
    fecha_prometida = db.Column(db.Date)
    estado = db.Column(db.String(20), nullable=False, default="ABIERTA")
    venta = db.relationship("Venta")
    cliente = db.relationship("Cliente")
