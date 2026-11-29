"""State: cada estado define las transiciones válidas de una cita."""
from abc import ABC, abstractmethod


class EstadoCita(ABC):
    nombre = ""

    @abstractmethod
    def confirmar(self, cita) -> None:
        raise NotImplementedError

    @abstractmethod
    def cancelar(self, cita, motivo: str = "") -> None:
        raise NotImplementedError

    def atender(self, cita) -> None:
        raise ValueError(f"No se puede atender una cita {self.nombre}")


class EstadoSolicitada(EstadoCita):
    nombre = "solicitada"

    def confirmar(self, cita) -> None:
        cita.estado = EstadoReservada()

    def cancelar(self, cita, motivo: str = "") -> None:
        cita.estado = EstadoCancelada()


class EstadoReservada(EstadoCita):
    nombre = "reservada"

    def confirmar(self, cita) -> None:
        raise ValueError("La cita ya está reservada")

    def cancelar(self, cita, motivo: str = "") -> None:
        cita.estado = EstadoCancelada()

    def atender(self, cita) -> None:
        cita.estado = EstadoAtendida()


class EstadoCancelada(EstadoCita):
    nombre = "cancelada"

    def confirmar(self, cita) -> None:
        raise ValueError("Una cita cancelada no se puede confirmar")

    def cancelar(self, cita, motivo: str = "") -> None:
        raise ValueError("La cita ya está cancelada")


class EstadoAtendida(EstadoCita):
    nombre = "atendida"

    def confirmar(self, cita) -> None:
        raise ValueError("Una cita atendida no se puede confirmar")

    def cancelar(self, cita, motivo: str = "") -> None:
        raise ValueError("Una cita atendida no se puede cancelar")


# Alias de compatibilidad para el vocabulario de la versión ingenua.
EstadoProgramada = EstadoSolicitada
EstadoConfirmada = EstadoReservada
