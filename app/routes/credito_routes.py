from flask import Blueprint, flash, render_template
from sqlalchemy.exc import SQLAlchemyError

from app.services.credito_service import obtener_creditos


credito_bp = Blueprint("creditos", __name__, url_prefix="/creditos")


@credito_bp.route("/")
def lista():
    try:
        creditos = obtener_creditos()
    except SQLAlchemyError:
        flash("No fue posible cargar los créditos. Intenta nuevamente.", "danger")
        creditos = []

    return render_template("creditos/lista.html", creditos=creditos)
