"""Adaptadores mínimos para servicios externos usados por el dominio."""


class ServicioWhatsApp:
    def __init__(self) -> None:
        self.mensajes: list[tuple[str, str]] = []

    def enviar(self, telefono: str, mensaje: str) -> None:
        self.mensajes.append((telefono, mensaje))


class ServicioNotificaciones:
    def __init__(self) -> None:
        self.notificaciones: list[tuple[str, str]] = []

    def enviar(self, destino: str, mensaje: str) -> None:
        self.notificaciones.append((destino, mensaje))


class APIWhatsApp:
    def __init__(self) -> None:
        self.llamadas: list[dict] = []

    def send_message(self, phone_number: str, text: str) -> None:
        self.llamadas.append({"phone_number": phone_number, "text": text})


class AdaptadorWhatsApp:
    """Convierte la interfaz del proveedor externo a enviar(telefono, mensaje)."""

    def __init__(self, api: APIWhatsApp) -> None:
        self.api = api

    def enviar(self, telefono: str, mensaje: str) -> None:
        self.api.send_message(telefono, mensaje)
