from decimal import Decimal

from sqlalchemy import func

from app import db
from app.models.cliente import Cliente
from app.models.unidad import Unidad
from app.models.venta import Venta
from app.services.riesgo_service import obtener_indicadores_riesgo


def obtener_resumen_operativo():
    ventas_totales = db.session.query(func.coalesce(func.sum(Venta.total), 0)).scalar()
    saldo_creditos = (
        db.session.query(func.coalesce(func.sum(Venta.saldo), 0))
        .filter(Venta.tipo_pago == "CREDITO", Venta.estado == "PENDIENTE")
        .scalar()
    )

    resumen = {
        "clientes_activos": Cliente.query.filter_by(activo=True).count(),
        "unidades_disponibles": Unidad.query.filter_by(estado="DISPONIBLE").count(),
        "ventas_registradas": Venta.query.count(),
        "ventas_totales": Decimal(ventas_totales),
        "saldo_creditos": Decimal(saldo_creditos),
        "ultimas_ventas": (
            Venta.query
            .order_by(Venta.fecha.desc(), Venta.id.desc())
            .limit(5)
            .all()
        )
    }
    resumen.update(obtener_indicadores_riesgo())
    return resumen
