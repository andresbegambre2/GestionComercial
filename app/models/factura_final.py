from app import db


class FacturaFinal(db.Model):
    __tablename__ = "facturas_finales"
    id = db.Column(db.Integer, primary_key=True)
    numero = db.Column(db.String(50), nullable=False, unique=True)
    fecha = db.Column(db.Date, nullable=False)
    venta_id = db.Column(db.Integer, db.ForeignKey("ventas.id"), nullable=False, unique=True)
    cliente_id = db.Column(db.Integer, db.ForeignKey("clientes.id"), nullable=False)
    archivo_id = db.Column(db.Integer, db.ForeignKey("documentos_archivo.id"))
    venta = db.relationship("Venta")
    cliente = db.relationship("Cliente")
    archivo = db.relationship("DocumentoArchivo")
