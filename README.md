# Gestión Comercial

Aplicación web para gestionar las operaciones de un negocio de muebles y electrodomésticos.

Permite llevar el control de clientes, productos, inventario, ventas de contado y crédito, abonos, cartera y documentos físicos como recibos y facturas.

## Demo

🌐 **[Ver aplicación desplegada](https://gestioncomercial.onrender.com/)**

La aplicación requiere autenticación. Las credenciales de demostración están disponibles bajo solicitud.

> Al estar desplegada en un servicio gratuito, el primer acceso puede tardar unos segundos.

## Vista general

![Panel principal](docs/images/dashboard.png)

El panel principal permite consultar rápidamente ventas, saldo pendiente, inventario disponible y estado de la cartera.

## Cliente 360

![Cliente 360](docs/images/cliente360.png)

Cada cliente cuenta con una vista general de sus compras, créditos, abonos, saldo pendiente y documentos.

## Cartera

![Cartera](docs/images/atrasosCartera.png)

Los créditos se clasifican según su estado para identificar próximos vencimientos y atrasos.

## Recibos y facturas

![Documentos](docs/images/registroAbono.png)

Los recibos y facturas continúan manejándose físicamente. El sistema registra su número y permite guardar una foto o PDF como respaldo.

## Asistente

![Asistente](docs/images/chatbot.png)

La aplicación incluye un asistente para realizar consultas rápidas sobre clientes, cartera, ventas e inventario.

## Funcionalidades

- Gestión de clientes
- Productos, categorías e inventario
- Proveedores y compras
- Ventas de contado y crédito
- Registro de abonos
- Control de cartera y vencimientos
- Cliente 360
- Seguimiento de cobranzas
- Recibos y facturas físicas
- Adjuntos en JPG, PNG y PDF
- Panel con indicadores
- Asistente de consultas
- Inicio de sesión

## Tecnologías

- Python
- Flask
- PostgreSQL
- SQLAlchemy
- HTML, CSS y JavaScript
- Bootstrap
- Jinja2
- Render

## Ejecutar localmente

```bash
git clone https://github.com/andresbegambre2/GestionComercial.git
cd GestionComercial

python -m venv .venv
.venv\Scripts\activate

pip install -r requirements.txt
flask --app run.py db upgrade
flask --app run.py run
```

La conexión a PostgreSQL y la clave de Flask deben configurarse mediante variables de entorno.

## Autor

**Andrés Begambre**  
Estudiante de Ingeniería de Sistemas