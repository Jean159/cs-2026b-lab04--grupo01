"""Strategy, Adapter y Factory para cobros."""
from abc import ABC, abstractmethod


class EstrategiaPago(ABC):
    @abstractmethod
    def cobrar(self, monto: float) -> float:
        """Cobra y devuelve el importe final."""


class PagoTarjeta(EstrategiaPago):
    def cobrar(self, monto: float) -> float:
        return round(monto * 1.02, 2)


class PagoPayPal(EstrategiaPago):
    def cobrar(self, monto: float) -> float:
        return round(monto * 1.04, 2)


class PagoEfectivo(EstrategiaPago):
    def cobrar(self, monto: float) -> float:
        return round(monto, 2)


class PasarelaExterna:
    def procesar(self, cantidad: float) -> dict:
        return {"ok": True, "cantidad": cantidad}


class AdaptadorPasarela(EstrategiaPago):
    def __init__(self, pasarela: PasarelaExterna) -> None:
        self.pasarela = pasarela

    def cobrar(self, monto: float) -> float:
        respuesta = self.pasarela.procesar(round(monto, 2))
        if not respuesta.get("ok"):
            raise RuntimeError("La pasarela rechazó el pago")
        return float(respuesta["cantidad"])


class FabricaPagos:
    _estrategias = {
        "tarjeta": PagoTarjeta,
        "paypal": PagoPayPal,
        "efectivo": PagoEfectivo,
    }

    @classmethod
    def crear(cls, medio: str) -> EstrategiaPago:
        try:
            return cls._estrategias[medio.lower()]()
        except KeyError as exc:
            raise ValueError(f"Medio de pago no soportado: {medio}") from exc


class EstrategiaAsignacion(ABC):
    @abstractmethod
    def asignar(self, cupos: list[dict], cita) -> dict:
        raise NotImplementedError


class AsignacionDisponibilidad(EstrategiaAsignacion):
    def asignar(self, cupos: list[dict], cita) -> dict:
        disponibles = [c for c in cupos if c.get("disponible", False)]
        if not disponibles:
            raise ValueError("No hay cupos disponibles")
        return min(disponibles, key=lambda cupo: cupo.get("demora", 0))


class AsignacionCentro(EstrategiaAsignacion):
    def asignar(self, cupos: list[dict], cita) -> dict:
        candidatos = [c for c in cupos if c.get("centro") == getattr(cita, "centro", None)]
        if not candidatos:
            raise ValueError("No hay cupos en el centro solicitado")
        return candidatos[0]


class AsignacionEspecialidad(EstrategiaAsignacion):
    def asignar(self, cupos: list[dict], cita) -> dict:
        candidatos = [c for c in cupos if c.get("especialidad") == getattr(cita, "especialidad", None)]
        if not candidatos:
            raise ValueError("No hay cupos para la especialidad solicitada")
        return candidatos[0]


class FabricaAsignaciones:
    _estrategias = {
        "rapida": AsignacionDisponibilidad,
        "centro": AsignacionCentro,
        "especialidad": AsignacionEspecialidad,
    }

    @classmethod
    def crear(cls, criterio: str) -> EstrategiaAsignacion:
        try:
            return cls._estrategias[criterio.lower()]()
        except KeyError as exc:
            raise ValueError(f"Criterio de asignación no soportado: {criterio}") from exc
