from datetime import date, timedelta
from decimal import Decimal
from io import BytesIO
import unittest
from unittest.mock import patch

from sqlalchemy.exc import SQLAlchemyError

from app import create_app, db
from config import get_environment
from app.models.categoria import Categoria
from app.models.cliente import Cliente
from app.models.producto import Producto
from app.models.proveedor import Proveedor
from app.models.venta import Venta
from app.services.compra_service import crear_compra
from app.services.cartera_service import (
    consultar_creditos,
    obtener_clientes_para_cobranza,
    obtener_mayores_carteras,
    obtener_resumen_cartera,
)
from app.services.cliente_360_service import obtener_cliente_360
from app.services.riesgo_service import calcular_estado_riesgo
from app.services.riesgo_service import obtener_indicadores_riesgo, obtener_riesgos
from app.services.pagination_service import obtener_pagina
from app.services.venta_service import crear_venta, registrar_pago
from app.services.documento_service import creditos_pagados_sin_factura, registrar_factura, registrar_recibo
from app.services.cobranza_service import compromisos_hoy, registrar_gestion
from app.services.asistente.consultas import ejecutar_consulta
from app.services.asistente.dto import SolicitudConsulta
from app.services.asistente import catalogo as catalogo_asistente


class FlujosPrincipalesTestCase(unittest.TestCase):
    def setUp(self):
        self.app = create_app({"TESTING": True, "WTF_CSRF_ENABLED": False, "SQLALCHEMY_DATABASE_URI": "sqlite:///:memory:", "ADMIN_USERNAME": "admin", "ADMIN_PASSWORD": "clave-prueba-segura"})
        self.context = self.app.app_context()
        self.context.push()
        db.create_all()
        self.categoria = Categoria(nombre="Televisores", activo=True)
        self.proveedor = Proveedor(nombre="Proveedor", activo=True)
        self.cliente = Cliente(cedula="123456", nombre="Cliente", activo=True)
        db.session.add_all([self.categoria, self.proveedor, self.cliente])
        db.session.flush()
        self.producto = Producto(codigo="TV-40", nombre="TV 40 pulgadas", categoria_id=self.categoria.id, costo=Decimal("500.00"), precio_contado=Decimal("700.00"), precio_credito=Decimal("800.00"), activo=True)
        db.session.add(self.producto)
        db.session.commit()

    def tearDown(self):
        db.session.remove()
        db.drop_all()
        self.context.pop()

    def test_compra_ingreso_venta_y_pago(self):
        compra = crear_compra(self.proveedor.id, date.today(), None, [{"producto_id": self.producto.id, "cantidad": 3, "costo_unitario": "500.00"}])
        unidades = compra.unidades
        self.assertEqual(len(unidades), 3)
        self.assertTrue(all(unidad.estado == "DISPONIBLE" for unidad in unidades))
        unidad = unidades[0]
        venta = crear_venta(self.cliente.id, date.today(), "CREDITO", "300.00", None, [unidad.id], date.today() + timedelta(days=10))
        self.assertEqual(venta.total, Decimal("800.00"))
        self.assertEqual(venta.saldo, Decimal("500.00"))
        self.assertEqual(unidad.estado, "VENDIDA")
        self.assertEqual(sum(unidad.estado == "DISPONIBLE" for unidad in compra.unidades), 2)
        with self.assertRaisesRegex(ValueError, "disponibles"):
            crear_venta(self.cliente.id, date.today(), "CONTADO", "700.00", None, [unidad.id])
        venta = registrar_pago(venta.id, date.today(), "500.00")
        self.assertEqual(venta.saldo, Decimal("0.00"))
        self.assertEqual(venta.estado, "PAGADA")
        cliente_web = self._cliente_autenticado()
        respuesta = cliente_web.get("/creditos/?estado=PAGADA")
        self.assertEqual(respuesta.status_code, 200)
        self.assertIn(venta.numero.encode(), respuesta.data)

    def test_no_permite_compra_de_producto_inactivo(self):
        self.producto.activo = False
        db.session.commit()
        with self.assertRaisesRegex(ValueError, "disponible"):
            crear_compra(self.proveedor.id, date.today(), None, [{"producto_id": self.producto.id, "cantidad": 1, "costo_unitario": "500"}])

    def test_estados_de_riesgo_se_calculan_por_saldo_y_vencimiento(self):
        hoy = date.today()
        venta = Venta(total=Decimal("800"), saldo=Decimal("500"), fecha_vencimiento=hoy + timedelta(days=10))
        self.assertEqual(calcular_estado_riesgo(venta, hoy)[0], "AL_DIA")
        venta.fecha_vencimiento = hoy + timedelta(days=3)
        self.assertEqual(calcular_estado_riesgo(venta, hoy)[0], "PROXIMA_A_VENCER")
        venta.fecha_vencimiento = hoy - timedelta(days=4)
        estado, dias = calcular_estado_riesgo(venta, hoy)
        self.assertEqual(estado, "ATRASADA")
        self.assertEqual(dias, 4)
        venta.saldo = Decimal("0")
        self.assertEqual(calcular_estado_riesgo(venta, hoy)[0], "PAGADA")

    def test_riesgos_filtran_en_consulta_y_calculan_indicadores(self):
        hoy = date.today()
        atrasada = Venta(
            numero="V-RIESGO-001", fecha=hoy, cliente_id=self.cliente.id,
            tipo_pago="CREDITO", total=Decimal("800"), saldo=Decimal("500"),
            estado="PENDIENTE", fecha_vencimiento=hoy - timedelta(days=2),
        )
        proxima = Venta(
            numero="V-RIESGO-002", fecha=hoy, cliente_id=self.cliente.id,
            tipo_pago="CREDITO", total=Decimal("600"), saldo=Decimal("600"),
            estado="PENDIENTE", fecha_vencimiento=hoy + timedelta(days=3),
        )
        db.session.add_all([atrasada, proxima])
        db.session.commit()

        riesgos, paginacion = obtener_riesgos(
            "ATRASADA", "123456", pagina=1, por_pagina=20, hoy=hoy
        )
        indicadores = obtener_indicadores_riesgo(hoy)

        self.assertEqual(paginacion.total, 1)
        self.assertEqual([riesgo["venta"].id for riesgo in riesgos], [atrasada.id])
        self.assertEqual(indicadores["clientes_atrasados"], 1)
        self.assertEqual(indicadores["ventas_atrasadas"], 1)
        self.assertEqual(indicadores["cartera_vencida"], Decimal("500"))
        self.assertEqual(indicadores["pagos_proximos"], 1)

    def test_cartera_y_cliente_360_exponen_datos_reutilizables(self):
        hoy = date.today()
        self.cliente.telefono = "3001234567"
        compra = crear_compra(
            self.proveedor.id, hoy, None,
            [{"producto_id": self.producto.id, "cantidad": 1, "costo_unitario": "500"}],
        )
        venta = crear_venta(
            self.cliente.id, hoy - timedelta(days=3), "CREDITO", "100", None,
            [compra.unidades[0].id], hoy - timedelta(days=2),
        )
        registrar_pago(venta.id, hoy, "50", "Abono adicional")

        creditos, paginacion = consultar_creditos(
            cliente_id=self.cliente.id, estado="ATRASADA", pagina=1,
            por_pagina=20, hoy=hoy,
        )
        resumen = obtener_resumen_cartera(hoy)
        cliente_360 = obtener_cliente_360(self.cliente.id, hoy=hoy)

        self.assertEqual(paginacion.total, 1)
        self.assertEqual(creditos[0]["saldo"], Decimal("650"))
        self.assertEqual(creditos[0]["total_abonado"], Decimal("150"))
        self.assertEqual(creditos[0]["ultimo_abono"]["valor"], Decimal("50"))
        self.assertEqual(creditos[0]["dias_atraso"], 2)
        self.assertEqual(resumen["saldo_pendiente"], Decimal("650"))
        self.assertEqual(resumen["creditos_vencidos"], 1)
        self.assertEqual(obtener_clientes_para_cobranza(hoy=hoy)[0]["telefono"], "3001234567")
        self.assertEqual(obtener_mayores_carteras()[0]["cliente"].id, self.cliente.id)
        self.assertEqual(cliente_360["resumen"]["total_abonado"], Decimal("150"))
        self.assertEqual(cliente_360["resumen"]["unidades_adquiridas"], 1)
        self.assertEqual(len(cliente_360["abonos_recientes"]), 2)
        self.assertEqual(cliente_360["atrasos"][0]["venta"].id, venta.id)

    def test_cliente_360_muestra_resumen_y_cliente_inexistente(self):
        compra = crear_compra(
            self.proveedor.id, date.today(), None,
            [{"producto_id": self.producto.id, "cantidad": 1, "costo_unitario": "500"}],
        )
        venta = crear_venta(
            self.cliente.id, date.today(), "CREDITO", "100", None,
            [compra.unidades[0].id], date.today() + timedelta(days=5),
        )
        cliente_web = self._cliente_autenticado()

        respuesta = cliente_web.get(f"/clientes/{self.cliente.id}/")

        self.assertEqual(respuesta.status_code, 200)
        self.assertIn(b"CLIENTE 360", respuesta.data)
        self.assertIn(venta.numero.encode(), respuesta.data)
        self.assertIn(b"Saldo pendiente", respuesta.data)
        self.assertEqual(cliente_web.get("/clientes/999999/").status_code, 404)

    def test_creditos_y_riesgos_exponen_cartera_enriquecida(self):
        hoy = date.today()
        compra = crear_compra(
            self.proveedor.id, hoy, None,
            [{"producto_id": self.producto.id, "cantidad": 1, "costo_unitario": "500"}],
        )
        venta = crear_venta(
            self.cliente.id, hoy - timedelta(days=3), "CREDITO", "100", None,
            [compra.unidades[0].id], hoy - timedelta(days=1),
        )
        registrar_pago(venta.id, hoy, "50")
        cliente_web = self._cliente_autenticado()

        creditos = cliente_web.get(
            f"/creditos/?q={self.cliente.cedula}&estado=PENDIENTE"
            f"&riesgo=ATRASADA&vencimiento_desde={(hoy - timedelta(days=2)).isoformat()}"
            f"&vencimiento_hasta={hoy.isoformat()}&page=1"
        )
        riesgos = cliente_web.get(
            f"/riesgos/?q={self.cliente.cedula}&estado=ATRASADA&page=1"
        )

        self.assertEqual(creditos.status_code, 200)
        self.assertIn(b"Abonado", creditos.data)
        self.assertIn(venta.numero.encode(), creditos.data)
        self.assertIn(b"150", creditos.data)
        self.assertEqual(riesgos.status_code, 200)
        self.assertIn(venta.numero.encode(), riesgos.data)

    def test_asistente_consulta_catalogo_y_no_modifica_datos(self):
        hoy = date.today()
        cliente_juan = Cliente(cedula="987654", nombre="Juan Pérez", activo=True)
        db.session.add(cliente_juan)
        db.session.commit()
        compra = crear_compra(
            self.proveedor.id, hoy, None,
            [{"producto_id": self.producto.id, "cantidad": 3, "costo_unitario": "500"}],
        )
        vencida = crear_venta(
            cliente_juan.id, hoy - timedelta(days=3), "CREDITO", "100", None,
            [compra.unidades[0].id], hoy - timedelta(days=1),
        )
        proxima = crear_venta(
            cliente_juan.id, hoy, "CREDITO", "0", None,
            [compra.unidades[1].id], hoy + timedelta(days=3),
        )
        registrar_pago(vencida.id, hoy, "50")
        cliente_web = self._cliente_autenticado()
        vista_asistente = cliente_web.get("/asistente/")
        ventas_antes = Venta.query.count()
        saldo_antes = vencida.saldo + proxima.saldo

        self.assertEqual(vista_asistente.status_code, 200)
        self.assertIn(b"data-assistant", vista_asistente.data)

        consultas = [
            ("Cuánto dinero me deben", "resumen_cartera"),
            ("Cartera vencida", "resumen_cartera"),
            ("Quiénes están vencidos", "clientes_cartera"),
            ("Qué créditos vencen esta semana", "clientes_cartera"),
            ("Créditos con mayor saldo", "creditos"),
            ("Cuánto debe Juan Perez", "cliente_cartera"),
            ("Cuánto ha abonado Juan Perez", "cliente_cartera"),
            ("Créditos activos de Juan Perez", "creditos"),
            ("Qué compró Juan Perez", "adquisiciones"),
            ("Qué compró Juan Pérez", "adquisiciones"),
            ("Ventas recientes", "ventas"),
            ("Cuántas unidades tengo disponibles", "inventario"),
            ("Buscar cliente 987654", "clientes"),
            ("Dame un resumen del negocio", "resumen_negocio"),
        ]
        for texto, tipo_resultado in consultas:
            respuesta = cliente_web.post("/asistente/consulta", json={"consulta": texto})
            self.assertEqual(respuesta.status_code, 200, texto)
            cuerpo = respuesta.get_json()
            self.assertEqual(cuerpo["tipo_resultado"], tipo_resultado, texto)
            self.assertIn("mensaje", cuerpo)
            self.assertIn("datos", cuerpo)

        self.assertEqual(Venta.query.count(), ventas_antes)
        self.assertEqual(vencida.saldo + proxima.saldo, saldo_antes)

    def test_asistente_controla_clientes_no_encontrados_y_consultas_invalidas(self):
        cliente_web = self._cliente_autenticado()

        inexistente = cliente_web.post(
            "/asistente/consulta", json={"consulta": "Cuánto debe Cliente ausente"}
        )
        no_reconocida = cliente_web.post(
            "/asistente/consulta", json={"consulta": "Haz una venta nueva"}
        )

        self.assertEqual(inexistente.status_code, 200)
        self.assertEqual(inexistente.get_json()["tipo_resultado"], "cliente_no_encontrado")
        self.assertEqual(no_reconocida.status_code, 400)
        self.assertEqual(no_reconocida.get_json()["tipo_resultado"], "error")

    def test_asistente_requiere_autenticacion_y_no_filtra_errores(self):
        anonimo = self.app.test_client()
        self.assertEqual(anonimo.post(
            "/asistente/consulta", json={"consulta": "Cartera vencida"}
        ).status_code, 302)

        cliente_web = self._cliente_autenticado()
        with patch(
            "app.services.asistente.consultas.obtener_resumen_cartera",
            side_effect=SQLAlchemyError("detalle confidencial"),
        ):
            respuesta = cliente_web.post(
                "/asistente/consulta", json={"consulta": "Cartera vencida"}
            )

        self.assertEqual(respuesta.status_code, 503)
        self.assertEqual(respuesta.get_json()["tipo_resultado"], "error")
        self.assertNotIn(b"detalle confidencial", respuesta.data)

    def test_asistente_reutiliza_servicio_de_cartera(self):
        with patch(
            "app.services.asistente.consultas.obtener_resumen_cartera",
            return_value={"saldo_pendiente": Decimal("123.45")},
        ) as resumen:
            resultado = ejecutar_consulta(
                SolicitudConsulta(catalogo_asistente.SALDO_PENDIENTE)
            )

        resumen.assert_called_once_with()
        self.assertEqual(resultado.datos["saldo_pendiente"], "123.45")

    def test_documentos_y_cobranzas_registran_trazabilidad(self):
        compra = crear_compra(self.proveedor.id, date.today(), None, [{"producto_id": self.producto.id, "cantidad": 1, "costo_unitario": "500"}])
        venta = crear_venta(self.cliente.id, date.today(), "CREDITO", "0", None, [compra.unidades[0].id], date.today() + timedelta(days=2))
        pago = registrar_pago(venta.id, date.today(), "100")
        recibo = registrar_recibo(pago.pagos[-1].id, "REC-1832", date.today())
        gestion = registrar_gestion(venta.id, "LLAMADA", "COMPROMISO", compromiso="Pagar saldo", fecha_prometida=date.today())
        self.assertEqual(recibo.saldo_anterior, Decimal("800"))
        self.assertEqual(compromisos_hoy()[0].id, gestion.id)
        registrar_pago(venta.id, date.today(), "700")
        self.assertEqual(creditos_pagados_sin_factura()[0].id, venta.id)
        factura = registrar_factura(venta.id, "FAC-1", date.today())
        self.assertEqual(factura.venta_id, venta.id)

    def test_recibo_tardio_conserva_saldo_historico(self):
        compra = crear_compra(self.proveedor.id, date.today(), None, [{"producto_id": self.producto.id, "cantidad": 1, "costo_unitario": "500"}])
        venta = crear_venta(self.cliente.id, date.today(), "CREDITO", "0", None, [compra.unidades[0].id], date.today() + timedelta(days=5))
        registrar_pago(venta.id, date.today(), "100")
        primer_pago = venta.pagos[-1]
        registrar_pago(venta.id, date.today(), "100")
        recibo = registrar_recibo(primer_pago.id, "REC-HIST", date.today())
        self.assertEqual((recibo.saldo_anterior, recibo.saldo_posterior), (Decimal("800"), Decimal("700")))
        self.assertEqual(venta.saldo, Decimal("600"))

    def test_limite_documentos_se_sincroniza_y_rechaza_request_grande(self):
        app = create_app({"TESTING": True, "SQLALCHEMY_DATABASE_URI": "sqlite:///:memory:", "DOCUMENT_MAX_UPLOAD_BYTES": 20})
        self.assertEqual(app.config["MAX_CONTENT_LENGTH"], 20)
        cliente = app.test_client()
        with cliente.session_transaction() as sesion: sesion["usuario_id"] = 1
        respuesta = cliente.post("/documentos/recibos/1", data={"archivo": (BytesIO(b"x" * 100), "archivo.pdf")})
        self.assertEqual(respuesta.status_code, 413)
        self.assertNotIn(b"Traceback", respuesta.data)

    def test_listados_admiten_busquedas_y_filtros(self):
        compra = crear_compra(
            self.proveedor.id, date.today(), None,
            [{"producto_id": self.producto.id, "cantidad": 1, "costo_unitario": "500"}]
        )
        compra.unidades[0].numero_serie = "SERIE-001"
        db.session.commit()
        venta = crear_venta(
            self.cliente.id, date.today(), "CREDITO", "100", None,
            [compra.unidades[0].id], date.today() + timedelta(days=2)
        )
        cliente = self._cliente_autenticado()
        casos = [
            ("/clientes/?q=Clien", b"Cliente"),
            ("/clientes/?q=123456", b"Cliente"),
            ("/productos/?q=TV-40", b"TV 40 pulgadas"),
            ("/productos/?q=pulgadas", b"TV 40 pulgadas"),
            ("/unidades/?q=SERIE-001", b"Disponible"),
            ("/unidades/?estado=VENDIDA", b"Vendida"),
            (f"/compras/?q={compra.numero}", compra.numero.encode()),
            ("/compras/?q=Proveedor", b"Proveedor"),
            (f"/compras/?fecha_desde={date.today().isoformat()}&fecha_hasta={date.today().isoformat()}", compra.numero.encode()),
            (f"/ventas/?q={venta.numero}", venta.numero.encode()),
            ("/ventas/?q=Cliente&tipo_pago=CREDITO&estado=PENDIENTE", venta.numero.encode()),
            ("/creditos/?q=Cliente&estado=PENDIENTE", venta.numero.encode()),
            ("/riesgos/?q=123456&estado=PROXIMA_A_VENCER", venta.numero.encode()),
        ]
        for url, contenido in casos:
            respuesta = cliente.get(url)
            self.assertEqual(respuesta.status_code, 200, url)
            self.assertIn(contenido, respuesta.data, url)

        for url in [
            "/clientes/", "/productos/", "/unidades/", "/compras/", "/ventas/",
            "/creditos/", "/riesgos/",
        ]:
            self.assertEqual(cliente.get(url).status_code, 200, url)

        for url in [
            "/clientes/?q=ausente", "/productos/?q=ausente", "/unidades/?q=ausente",
            "/compras/?q=ausente", "/ventas/?q=ausente", "/creditos/?q=ausente",
            "/riesgos/?q=ausente",
        ]:
            respuesta = cliente.get(url)
            self.assertEqual(respuesta.status_code, 200, url)
            self.assertNotIn(venta.numero.encode(), respuesta.data, url)

    def test_listado_clientes_pagina_y_conserva_la_busqueda(self):
        clientes = [
            Cliente(
                cedula=f"9{indice:05d}",
                nombre=f"Cliente paginado {indice:02d}",
                activo=True,
            )
            for indice in range(1, 22)
        ]
        db.session.add_all(clientes)
        db.session.commit()

        respuesta = self._cliente_autenticado().get("/clientes/?q=paginado&page=2")

        self.assertEqual(respuesta.status_code, 200)
        self.assertIn(b"Cliente paginado 21", respuesta.data)
        self.assertNotIn(b"Cliente paginado 01", respuesta.data)
        self.assertIn(b"page=1", respuesta.data)

    def test_paginacion_normaliza_parametros_invalidos(self):
        self.assertEqual(obtener_pagina("invalida"), (1, 20))
        self.assertEqual(obtener_pagina("0"), (1, 20))
        self.assertEqual(obtener_pagina("3", 500), (3, 100))

    def test_autenticacion_protege_las_rutas_internas(self):
        cliente = self.app.test_client()
        respuesta = cliente.get("/clientes/")
        self.assertEqual(respuesta.status_code, 302)
        self.assertIn("/login?next=/clientes/", respuesta.location)

        respuesta = cliente.post("/login", data={"nombre_usuario": "admin", "password": "incorrecta"})
        self.assertEqual(respuesta.status_code, 200)
        self.assertIn(b"incorrectos", respuesta.data)

        respuesta = cliente.post("/login", data={"nombre_usuario": "admin", "password": "clave-prueba-segura"}, follow_redirects=True)
        self.assertEqual(respuesta.status_code, 200)
        self.assertIn(b"Dinero recibido hoy", respuesta.data)
        self.assertNotIn(b"data-assistant-root", respuesta.data)
        self.assertIn(b'data-assistant-root', cliente.get("/asistente/").data)

        respuesta = cliente.post("/logout", follow_redirects=True)
        self.assertEqual(respuesta.status_code, 200)
        self.assertIn(b"Iniciar sesi", respuesta.data)

    def test_requiere_secret_key_segura_en_produccion(self):
        for secret_key in (None, "", "   ", " clave-desarrollo ", "corta"):
            with self.subTest(secret_key=secret_key):
                with self.assertRaisesRegex(RuntimeError, "SECRET_KEY"):
                    create_app({
                        "ENVIRONMENT": "production",
                        "SECRET_KEY": secret_key,
                        "SQLALCHEMY_DATABASE_URI": "sqlite:///:memory:",
                    })

    def test_produccion_tiene_precedencia_sobre_otros_entornos(self):
        self.assertEqual(get_environment(" staging ", " PRODUCTION "), "production")
        self.assertEqual(get_environment(" production ", "development"), "production")
        self.assertEqual(get_environment(" development ", " staging "), "development")

    def test_test_db_no_se_registra_en_produccion(self):
        app_produccion = create_app({
            "ENVIRONMENT": "production",
            "SECRET_KEY": "clave-segura-de-prueba-con-longitud-suficiente",
            "SQLALCHEMY_DATABASE_URI": "sqlite:///:memory:",
        })
        reglas = {regla.rule for regla in app_produccion.url_map.iter_rules()}
        self.assertNotIn("/test-db", reglas)

    def test_test_db_devuelve_estado_generico_en_desarrollo(self):
        cliente = self.app.test_client()
        with cliente.session_transaction() as sesion:
            sesion["usuario_id"] = 1

        respuesta = cliente.get("/test-db")

        self.assertEqual(respuesta.status_code, 200)
        self.assertEqual(respuesta.get_json(), {"status": "ok"})

    def test_test_db_no_filtra_errores_de_conexion(self):
        cliente = self.app.test_client()
        with cliente.session_transaction() as sesion:
            sesion["usuario_id"] = 1

        with patch.object(db.session, "execute", side_effect=SQLAlchemyError("detalle confidencial")):
            respuesta = cliente.get("/test-db")

        self.assertEqual(respuesta.status_code, 503)
        self.assertEqual(respuesta.get_json(), {"status": "unavailable"})
        self.assertNotIn(b"detalle confidencial", respuesta.data)

    def _cliente_autenticado(self):
        cliente = self.app.test_client()
        cliente.post("/login", data={"nombre_usuario": "admin", "password": "clave-prueba-segura"})
        return cliente
