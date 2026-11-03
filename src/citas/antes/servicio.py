"""Versión inicial, deliberadamente condicional, para caracterización."""
from ..servicio import Cita


class ServicioCitasAntes:
    def __init__(self, whatsapp, notificador) -> None:
        self.whatsapp = whatsapp
        self.notificador = notificador

    def agendar(self, cita, medio_pago: str, medio_aviso: str = "whatsapp") -> str:
        estado = getattr(cita, "estado_nombre", cita.estado)
        if estado not in ("programada", "solicitada"):
            raise ValueError("La cita no está disponible")
        if medio_pago == "tarjeta":
            pago = cita.precio * 1.02
        elif medio_pago == "paypal":
            pago = cita.precio * 1.04
        elif medio_pago == "efectivo":
            pago = cita.precio
        else:
            raise ValueError("Medio de pago no soportado")
        cita.estado = "reservada"
        mensaje = f"Cita reservada para {cita.paciente} por {pago:.2f}"
        if medio_aviso == "whatsapp":
            self.whatsapp.enviar(cita.telefono, mensaje)
        elif medio_aviso == "email":
            self.notificador.enviar(cita.email, mensaje)
        else:
            raise ValueError("Medio de aviso no soportado")
        return mensaje

    def cancelar(self, cita, motivo: str = "") -> None:
        estado = getattr(cita, "estado_nombre", cita.estado)
        if estado == "cancelada":
            raise ValueError("La cita ya está cancelada")
        if estado == "atendida":
            raise ValueError("Una cita atendida no se puede cancelar")
        cita.estado = "cancelada"
        self.notificador.enviar(cita.email, f"Cita cancelada: {motivo}".strip())


ServicioCitas = ServicioCitasAntes
