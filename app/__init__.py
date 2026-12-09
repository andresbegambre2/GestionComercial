from datetime import timedelta

from flask import Flask, flash, jsonify, redirect, render_template, request, session, url_for
from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError

db = SQLAlchemy()
migrate = Migrate()


def create_app(test_config=None):
    app = Flask(__name__)

    @app.errorhandler(413)
    def solicitud_demasiado_grande(error):
        if request.path.startswith("/documentos/"):
            return jsonify({"mensaje": "El archivo no es válido."}), 413
        return "Solicitud demasiado grande", 413

    app.config.from_object("config.Config")

    if test_config:
        app.config.update(test_config)

    app.config["MAX_CONTENT_LENGTH"] = app.config["DOCUMENT_MAX_UPLOAD_BYTES"]

    secret_key = app.config["SECRET_KEY"]
    if app.config["ENVIRONMENT"] == "production" and (
        not isinstance(secret_key, str)
        or not secret_key.strip()
        or secret_key.strip() == "clave-desarrollo"
        or len(secret_key.strip()) < 32
    ):
        raise RuntimeError("SECRET_KEY debe configurarse con un valor seguro en producción.")

    if app.config["ENVIRONMENT"] == "production":
        app.config["ENABLE_DB_HEALTHCHECK"] = False

    db.init_app(app)
    migrate.init_app(app, db)

    from app.models import Categoria, Cliente, Compra, DetalleCompra, DetalleVenta, DocumentoArchivo, FacturaFinal, GestionCobranza, PagoVenta, Producto, ReciboPago, Unidad, Proveedor, Usuario, Venta

    from app.routes.auth_routes import auth_bp
    app.register_blueprint(auth_bp)

    from app.routes.producto_routes import producto_bp
    app.register_blueprint(producto_bp)

    from app.routes.categoria_routes import categoria_bp
    app.register_blueprint(categoria_bp)

    from app.routes.unidad_routes import unidad_bp
    app.register_blueprint(unidad_bp)

    from app.routes.proveedor_routes import proveedor_bp
    app.register_blueprint(proveedor_bp)

    from app.routes.compra_routes import compra_bp
    app.register_blueprint(compra_bp)

    from app.routes.cliente_routes import cliente_bp
    app.register_blueprint(cliente_bp)

    from app.routes.venta_routes import venta_bp
    app.register_blueprint(venta_bp)

    from app.routes.credito_routes import credito_bp
    app.register_blueprint(credito_bp)

    from app.routes.reporte_routes import reporte_bp
    app.register_blueprint(reporte_bp)

    from app.routes.riesgo_routes import riesgo_bp
    app.register_blueprint(riesgo_bp)

    from app.routes.asistente_routes import asistente_bp
    app.register_blueprint(asistente_bp)
    from app.routes.documento_routes import documento_bp
    from app.routes.cobranza_routes import cobranza_bp
    app.register_blueprint(documento_bp)
    app.register_blueprint(cobranza_bp)

    @app.before_request
    def requerir_autenticacion():
        rutas_publicas = {"auth.login", "static"}
        if request.endpoint in rutas_publicas or session.get("usuario_id"):
            return None
        return redirect(url_for("auth.login", next=request.full_path))

    from app.services.inicio_service import fecha_comercial, formato_cop, obtener_inicio

    app.add_template_filter(formato_cop, "cop")

    @app.get("/")
    def inicio():
        hoy = fecha_comercial()
        meses = (
            "enero", "febrero", "marzo", "abril", "mayo", "junio",
            "julio", "agosto", "septiembre", "octubre", "noviembre", "diciembre",
        )
        fecha = f"{hoy.day} de {meses[hoy.month - 1]} de {hoy.year}"
        try:
            resumen = obtener_inicio(hoy)
        except SQLAlchemyError:
            db.session.rollback()
            app.logger.exception("No fue posible cargar el resumen de inicio.")
            flash("No pudimos cargar los cobros de hoy. Intenta recargar la página.", "danger")
            resumen = None
        return render_template(
            "inicio.html", resumen=resumen, hoy=hoy, fecha=fecha, ayer=hoy - timedelta(days=1)
        )

    @app.get("/mas")
    def mas():
        return render_template("mas.html")

    def test_db():
        try:
            db.session.execute(text("SELECT 1"))
            return {"status": "ok"}
        except SQLAlchemyError:
            db.session.rollback()
            app.logger.exception("Falló la verificación de conexión a la base de datos.")
            return {"status": "unavailable"}, 503

    if app.config["ENABLE_DB_HEALTHCHECK"]:
        app.add_url_rule("/test-db", view_func=test_db)

    return app
