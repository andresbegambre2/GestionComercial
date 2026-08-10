# GestionComercial

Aplicación web para gestionar clientes, inventario, compras, ventas, cartera y documentación física de una operación comercial.

## Funcionalidades

- Clientes con ficha Cliente 360, historial comercial, cartera y cobranzas.
- Productos, categorías, proveedores, compras, unidades e inventario.
- Ventas de contado y crédito, abonos y seguimiento de riesgos.
- Recibos físicos y facturas finales con adjuntos JPG, PNG o PDF opcionales.
- Consultas internas de cartera, clientes, ventas e inventario.

Los documentos físicos son el respaldo principal. Los archivos digitales son adjuntos opcionales y se almacenan fuera de la base de datos.

## Tecnología

Python, Flask, SQLAlchemy, Flask-Migrate, Flask-WTF, PostgreSQL, Jinja, Bootstrap, Pillow y pypdf.

## Instalación

```bash
python -m venv .venv
.venv\\Scripts\\activate
pip install -r requirements.txt
```

Configure `DATABASE_URL`, `SECRET_KEY`, `ADMIN_USERNAME`, `ADMIN_PASSWORD`, `APP_ENV`, `DOCUMENT_STORAGE_PATH` y `DOCUMENT_MAX_UPLOAD_BYTES`. En producción use una `SECRET_KEY` segura, almacenamiento persistente y un servidor WSGI como Gunicorn.

## Base de datos y ejecución

```bash
flask --app run.py db upgrade
flask --app run.py run
```

La revisión actual es `a1b2c3d4e5f6`. Ejecute las migraciones durante el despliegue.

## Estructura

`app/` contiene rutas, formularios, modelos y servicios; `migrations/` contiene Alembic; `tests/` contiene pruebas automatizadas.

## Estado

Incluye los flujos principales de operación, cartera, trazabilidad documental y consultas internas.
