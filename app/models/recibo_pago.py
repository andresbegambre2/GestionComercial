from app import db


class ReciboPago(db.Model):
    __tablename__ = "recibos_pago"
    id = db.Column(db.Integer, primary_key=True)
    numero = db.Column(db.String(50), nullable=False, unique=True)
    fecha = db.Column(db.Date, nullable=False)
    valor = db.Column(db.Numeric(12, 2), nullable=False)
    saldo_anterior = db.Column(db.Numeric(12, 2), nullable=False)
    saldo_posterior = db.Column(db.Numeric(12, 2), nullable=False)
    pago_id = db.Column(db.Integer, db.ForeignKey("pagos_venta.id"), nullable=False, unique=True)
    venta_id = db.Column(db.Integer, db.ForeignKey("ventas.id"), nullable=False)
    cliente_id = db.Column(db.Integer, db.ForeignKey("clientes.id"), nullable=False)
    archivo_id = db.Column(db.Integer, db.ForeignKey("documentos_archivo.id"))
    pago = db.relationship("PagoVenta")
    venta = db.relationship("Venta")
    cliente = db.relationship("Cliente")
    archivo = db.relationship("DocumentoArchivo")
