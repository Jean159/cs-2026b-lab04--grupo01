import importlib
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parents[1]))

from src.citas.externos import ServicioNotificaciones, ServicioWhatsApp


@pytest.fixture(params=["antes.servicio", "despues.servicio"])
def implementacion(request):
    return importlib.import_module(f"src.citas.{request.param}")


@pytest.fixture
def escenario(implementacion):
    cita = implementacion.Cita("Ana", "555-0101", "ana@example.com", 100)
    whatsapp, correo = ServicioWhatsApp(), ServicioNotificaciones()
    return implementacion.ServicioCitas(whatsapp, correo), cita, whatsapp, correo


def test_agendar_tarjeta(escenario):
    servicio, cita, whatsapp, _ = escenario
    assert servicio.agendar(cita, "tarjeta") == "Cita reservada para Ana por 102.00"
    assert cita.estado_nombre == "reservada"
    assert whatsapp.mensajes[0][0] == "555-0101"


def test_agendar_paypal(escenario):
    servicio, cita, _, _ = escenario
    assert servicio.agendar(cita, "paypal") == "Cita reservada para Ana por 104.00"


def test_agendar_efectivo(escenario):
    servicio, cita, _, _ = escenario
    assert servicio.agendar(cita, "efectivo") == "Cita reservada para Ana por 100.00"


def test_rechaza_pago_desconocido(escenario):
    servicio, cita, _, _ = escenario
    with pytest.raises(ValueError):
        servicio.agendar(cita, "cripto")


def test_notifica_por_email(escenario):
    servicio, cita, _, correo = escenario
    servicio.agendar(cita, "efectivo", "email")
    assert correo.notificaciones[0][0] == "ana@example.com"


def test_rechaza_canal_desconocido(escenario):
    servicio, cita, _, _ = escenario
    with pytest.raises(ValueError):
        servicio.agendar(cita, "efectivo", "sms")


def test_cancelar_cita(escenario):
    servicio, cita, _, correo = escenario
    servicio.cancelar(cita, "solicitud del paciente")
    assert cita.estado_nombre == "cancelada"
    assert "solicitud del paciente" in correo.notificaciones[0][1]


def test_no_puede_cancelar_dos_veces(escenario):
    servicio, cita, _, _ = escenario
    servicio.cancelar(cita)
    with pytest.raises(ValueError):
        servicio.cancelar(cita)
