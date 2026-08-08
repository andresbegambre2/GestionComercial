import logging
from logging.config import fileConfig

from flask import current_app

from alembic import context

from app import db
from app.models import Categoria, Producto, Unidad, Proveedor


# Configuración de Alembic
config = context.config

# Configuración de logging
if config.config_file_name is not None:
    fileConfig(config.config_file_name)

logger = logging.getLogger("alembic.env")


def get_engine():
    try:
        # Flask-SQLAlchemy < 3
        return current_app.extensions["migrate"].db.get_engine()
    except (TypeError, AttributeError):
        # Flask-SQLAlchemy >= 3
        return current_app.extensions["migrate"].db.engine


def get_engine_url():
    try:
        return get_engine().url.render_as_string(
            hide_password=False
        ).replace("%", "%%")
    except AttributeError:
        return str(get_engine().url).replace("%", "%%")


# Configuramos la URL de conexión
config.set_main_option(
    "sqlalchemy.url",
    get_engine_url()
)


# Base de datos utilizada por Flask-SQLAlchemy
target_db = current_app.extensions["migrate"].db


def get_metadata():
    """
    Devuelve el metadata de SQLAlchemy.

    Aquí están registradas las tablas de nuestros modelos.
    """
    if hasattr(target_db, "metadatas"):
        return target_db.metadatas[None]

    return target_db.metadata


def run_migrations_offline():
    """
    Ejecuta las migraciones en modo offline.
    """

    url = config.get_main_option("sqlalchemy.url")

    context.configure(
        url=url,
        target_metadata=get_metadata(),
        literal_binds=True
    )

    with context.begin_transaction():
        context.run_migrations()


def run_migrations_online():
    """
    Ejecuta las migraciones conectándose directamente a MySQL.
    """

    def process_revision_directives(
        context,
        revision,
        directives
    ):
        if getattr(config.cmd_opts, "autogenerate", False):
            script = directives[0]

            if script.upgrade_ops.is_empty():
                directives[:] = []

                logger.info(
                    "No changes in schema detected."
                )

    conf_args = current_app.extensions[
        "migrate"
    ].configure_args

    if conf_args.get(
        "process_revision_directives"
    ) is None:
        conf_args[
            "process_revision_directives"
        ] = process_revision_directives

    connectable = get_engine()

    with connectable.connect() as connection:

        context.configure(
            connection=connection,
            target_metadata=get_metadata(),
            **conf_args
        )

        with context.begin_transaction():
            context.run_migrations()


if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()