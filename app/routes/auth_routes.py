from urllib.parse import urlparse

from flask import Blueprint, current_app, flash, redirect, render_template, request, session, url_for
from werkzeug.security import check_password_hash, generate_password_hash

from app import db
from app.forms.login_form import LoginForm
from app.models.usuario import Usuario


auth_bp = Blueprint("auth", __name__)


@auth_bp.route("/login", methods=["GET", "POST"])
def login():
    if session.get("usuario_id"):
        return redirect(url_for("inicio"))

    _crear_administrador_inicial()
    form = LoginForm()
    if form.validate_on_submit():
        usuario = Usuario.query.filter_by(nombre_usuario=form.nombre_usuario.data.strip()).first()
        if usuario and usuario.activo and check_password_hash(usuario.password_hash, form.password.data):
            session.clear()
            session["usuario_id"] = usuario.id
            session["usuario_nombre"] = usuario.nombre_usuario
            session.permanent = True
            return redirect(_destino_seguro(request.args.get("next")) or url_for("inicio"))
        flash("Usuario o contraseña incorrectos.", "danger")

    return render_template("auth/login.html", form=form)


@auth_bp.post("/logout")
def logout():
    session.clear()
    flash("Sesión cerrada correctamente.", "success")
    return redirect(url_for("auth.login"))


def _crear_administrador_inicial():
    if Usuario.query.first() is not None:
        return

    password = current_app.config.get("ADMIN_PASSWORD")
    if not password:
        return

    usuario = Usuario(
        nombre_usuario=current_app.config["ADMIN_USERNAME"],
        password_hash=generate_password_hash(password),
        activo=True,
    )
    db.session.add(usuario)
    db.session.commit()


def _destino_seguro(destino):
    if not destino:
        return None
    destino_parseado = urlparse(destino)
    if destino_parseado.scheme or destino_parseado.netloc or not destino.startswith("/"):
        return None
    return destino
