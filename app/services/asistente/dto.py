from dataclasses import dataclass


@dataclass(frozen=True)
class SolicitudConsulta:
    intencion: str
    cliente: str | None = None


@dataclass(frozen=True)
class ResultadoConsulta:
    mensaje: str
    tipo_resultado: str
    datos: dict | list | None = None

    def como_dict(self):
        return {
            "mensaje": self.mensaje,
            "tipo_resultado": self.tipo_resultado,
            "datos": self.datos,
        }
