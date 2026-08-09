from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate
from sqlalchemy import text

db = SQLAlchemy()
migrate = Migrate()


def create_app(test_config=None):
    app = Flask(__name__)

    app.config.from_object("config.Config")

    if test_config:
        app.config.update(test_config)

    db.init_app(app)
    migrate.init_app(app, db)

    from app.models import Categoria, Cliente, Compra, DetalleCompra, DetalleVenta, PagoVenta, Producto, Unidad, Proveedor, Venta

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

    @app.route("/")
    def inicio():
        return "GestionComercial funcionando correctamente"

    @app.route("/test-db")
    def test_db():
        try:
            db.session.execute(text("SELECT 1"))
            return "Conexión con MySQL funcionando correctamente"
        except Exception as e:
            return f"Error de conexión: {e}"

    return app
