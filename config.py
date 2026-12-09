import os
from dotenv import load_dotenv

load_dotenv()


def get_environment(app_env, flask_env):
    environments = [
        value.strip().lower()
        for value in (app_env, flask_env)
        if isinstance(value, str) and value.strip()
    ]
    if "production" in environments:
        return "production"
    return environments[0] if environments else "development"


class Config:
    NOMBRE_COMERCIAL = os.getenv("NOMBRE_COMERCIAL", "").strip() or "Gestión Comercial"
    ENVIRONMENT = get_environment(os.getenv("APP_ENV"), os.getenv("FLASK_ENV"))
    SECRET_KEY = os.getenv("SECRET_KEY", "clave-desarrollo")
    ADMIN_USERNAME = os.getenv("ADMIN_USERNAME", "admin")
    ADMIN_PASSWORD = os.getenv("ADMIN_PASSWORD")
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = "Lax"
    SESSION_COOKIE_SECURE = os.getenv("SESSION_COOKIE_SECURE", "false").lower() == "true"
    ENABLE_DB_HEALTHCHECK = ENVIRONMENT != "production"
    DOCUMENT_STORAGE_PATH = os.getenv("DOCUMENT_STORAGE_PATH", os.path.join(os.getcwd(), "instance", "documents"))
    DOCUMENT_MAX_UPLOAD_BYTES = int(os.getenv("DOCUMENT_MAX_UPLOAD_BYTES", str(5 * 1024 * 1024)))
    MAX_CONTENT_LENGTH = DOCUMENT_MAX_UPLOAD_BYTES

    DATABASE_URL = os.getenv("DATABASE_URL")
    if DATABASE_URL and DATABASE_URL.startswith("postgres://"):
        DATABASE_URL = DATABASE_URL.replace("postgres://", "postgresql+psycopg://", 1)
    elif DATABASE_URL and DATABASE_URL.startswith("postgresql://"):
        DATABASE_URL = DATABASE_URL.replace("postgresql://", "postgresql+psycopg://", 1)

    SQLALCHEMY_DATABASE_URI = DATABASE_URL or (
        f"mysql+pymysql://"
        f"{os.getenv('DB_USER')}:"
        f"{os.getenv('DB_PASSWORD')}@"
        f"{os.getenv('DB_HOST')}:"
        f"{os.getenv('DB_PORT')}/"
        f"{os.getenv('DB_NAME')}"
    )

    SQLALCHEMY_TRACK_MODIFICATIONS = False
