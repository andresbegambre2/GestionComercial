# GestionComercial

Sistema web para la gestión de una tienda de muebles y electrodomésticos.

El proyecto permite llevar el control de clientes, productos, categorías, proveedores y ventas, incluyendo ventas a crédito y registro de abonos.

##  Aplicación desplegada

Puedes probar el sistema directamente desde:

https://gestioncomercial.onrender.com

## ¿Qué permite hacer?

- Gestionar clientes.
- Registrar proveedores.
- Crear y administrar categorías.
- Registrar productos y sus unidades.
- Manejar números de serie de los productos.
- Registrar ventas de contado y crédito.
- Registrar abonos de las ventas a crédito.
- Consultar el saldo pendiente de cada venta.
- Cambiar automáticamente el estado de una venta a `PAGADA` cuando se termina de pagar.
- Consultar las ventas y filtrarlas por estado y tipo de pago.
- Manejar usuarios e inicio de sesión.

## Tecnologías utilizadas

- Python
- Flask
- Flask-SQLAlchemy
- Flask-Migrate
- Flask-WTF
- PostgreSQL
- MySQL (desarrollo local)
- HTML
- CSS
- Bootstrap
- Git y GitHub
- Render

## Estructura principal

```text
GestionComercial/
│
├── app/
│   ├── models/          # Modelos de la base de datos
│   ├── routes/          # Rutas de la aplicación
│   ├── services/        # Lógica principal del sistema
│   ├── forms/           # Formularios
│   ├── templates/       # Plantillas HTML
│   └── __init__.py
│
├── migrations/          # Migraciones de la base de datos
├── tests/               # Pruebas
├── config.py            # Configuración
├── run.py               # Punto de entrada
├── requirements.txt     # Dependencias
└── README.md