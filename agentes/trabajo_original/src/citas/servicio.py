"""Servicio de citas refactorizado con responsabilidades separadas."""
from dataclasses import dataclass
from .estados import EstadoSolicitada, EstadoCita
from .eventos import auditar, registrar_llamada, BusEventos
from .pagos import FabricaPagos, EstrategiaPago


@dataclass
class Cita:
    paciente: str
    telefono: str
    email: str
    precio: float
    estado: EstadoCita | str = None

    def __post_init__(self) -> None:
        if self.estado is None:
            self.estado = EstadoSolicitada()

    @property
    def estado_nombre(self) -> str:
        return self.estado.nombre if isinstance(self.estado, EstadoCita) else self.estado


class ServicioCitas:
    def __init__(self, whatsapp, notificador, bus: BusEventos | None = None) -> None:
        self.whatsapp = whatsapp
        self.notificador = notificador
        self.bus = bus or BusEventos()
        self.llamadas: list[str] = []

    @auditar
    @registrar_llamada
    def agendar(self, cita: Cita, medio_pago: str, medio_aviso: str = "whatsapp") -> str:
        pago: EstrategiaPago = FabricaPagos.crear(medio_pago)
        total = pago.cobrar(cita.precio)
        cita.estado.confirmar(cita)
        mensaje = f"Cita reservada para {cita.paciente} por {total:.2f}"
        self._avisar(cita, mensaje, medio_aviso)
        self.bus.publicar("cita.reservada", {"telefono": cita.telefono, "mensaje": mensaje})
        return mensaje

    @auditar
    @registrar_llamada
    def cancelar(self, cita: Cita, motivo: str = "") -> None:
        cita.estado.cancelar(cita, motivo)
        mensaje = f"Cita cancelada: {motivo}".strip()
        self.notificador.enviar(cita.email, mensaje)
        self.bus.publicar("cita.cancelada", {"telefono": cita.telefono, "mensaje": mensaje})

    def atender(self, cita: Cita) -> None:
        cita.estado.atender(cita)

    def _avisar(self, cita: Cita, mensaje: str, medio: str) -> None:
        if medio == "whatsapp":
            self.whatsapp.enviar(cita.telefono, mensaje)
        elif medio == "email":
            self.notificador.enviar(cita.email, mensaje)
        else:
            raise ValueError(f"Medio de aviso no soportado: {medio}")
