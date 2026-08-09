# GestionComercial

Sistema administrativo para la gestión de un negocio de muebles y electrodomésticos.

## Descripción

GestionComercial busca digitalizar la administración de un negocio dedicado a la venta de muebles y electrodomésticos.

El sistema permitirá gestionar:

- Clientes
- Proveedores
- Productos
- Inventario
- Compras
- Ventas
- Créditos
- Pagos
- Reportes

## Tecnologías

- Python
- Flask
- MySQL
- SQLAlchemy
- Bootstrap
- HTML
- CSS
- JavaScript
- Git
- GitHub

## Estado del proyecto

En desarrollo.

## Administrador inicial

Antes del primer inicio de sesión, configura `ADMIN_PASSWORD` en el entorno y ejecuta las migraciones. La aplicación creará el usuario `admin` (o el valor de `ADMIN_USERNAME`) con la contraseña almacenada mediante hash. En producción configura también `SESSION_COOKIE_SECURE=true` y una `SECRET_KEY` aleatoria.
