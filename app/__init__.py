from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy import text

db = SQLAlchemy()


def create_app():
    app = Flask(__name__)

    app.config.from_object("config.Config")

    db.init_app(app)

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