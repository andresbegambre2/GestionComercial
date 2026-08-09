from app.models.venta import Venta


def obtener_creditos():
    return (
        Venta.query
        .filter_by(tipo_pago="CREDITO")
        .order_by(Venta.estado.asc(), Venta.fecha.desc(), Venta.id.desc())
        .all()
    )


def obtener_creditos_pendientes():
    return (
        Venta.query
        .filter_by(tipo_pago="CREDITO", estado="PENDIENTE")
        .order_by(Venta.fecha.asc(), Venta.id.asc())
        .all()
    )
