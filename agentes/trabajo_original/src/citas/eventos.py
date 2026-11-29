"""Observer y decoradores para eventos del servicio."""
from abc import ABC, abstractmethod
from functools import wraps


class Observador(ABC):
    @abstractmethod
    def actualizar(self, evento: str, datos: dict) -> None:
        raise NotImplementedError


class BusEventos:
    def __init__(self) -> None:
        self._observadores: list[Observador] = []

    def suscribir(self, observador: Observador) -> None:
        self._observadores.append(observador)

    def publicar(self, evento: str, datos: dict) -> None:
        for observador in self._observadores:
            observador.actualizar(evento, datos)


class ObservadorLista(Observador):
    def __init__(self) -> None:
        self.eventos: list[tuple[str, dict]] = []

    def actualizar(self, evento: str, datos: dict) -> None:
        self.eventos.append((evento, datos))


class NotificadorWhatsApp(Observador):
    def __init__(self, servicio) -> None:
        self.servicio = servicio

    def actualizar(self, evento: str, datos: dict) -> None:
        if evento in ("cita.reservada", "cita.cancelada"):
            self.servicio.enviar(datos["telefono"], datos["mensaje"])


class Auditoria(Observador):
    def __init__(self) -> None:
        self.registros: list[tuple[str, dict]] = []

    def actualizar(self, evento: str, datos: dict) -> None:
        self.registros.append((evento, datos))


def auditar(funcion):
    @wraps(funcion)
    def envuelta(self, *args, **kwargs):
        resultado = funcion(self, *args, **kwargs)
        self.bus.publicar(f"{funcion.__name__}.completado", {"resultado": resultado})
        return resultado

    return envuelta


def registrar_llamada(funcion):
    @wraps(funcion)
    def envuelta(self, *args, **kwargs):
        self.llamadas.append(funcion.__name__)
        return funcion(self, *args, **kwargs)

    return envuelta
