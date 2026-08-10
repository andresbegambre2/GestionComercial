from datetime import datetime
from app import db


class DocumentoArchivo(db.Model):
    __tablename__ = "documentos_archivo"
    id = db.Column(db.Integer, primary_key=True)
    clave = db.Column(db.String(255), nullable=False, unique=True)
    nombre_original = db.Column(db.String(255), nullable=False)
    tipo_mime = db.Column(db.String(100), nullable=False)
    tamano = db.Column(db.Integer, nullable=False)
    creado_en = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
