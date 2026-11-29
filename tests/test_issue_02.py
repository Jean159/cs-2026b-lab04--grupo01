"""Prueba objetiva del Issue #02: validación estricta de DNI de 8 dígitos ASCII."""
import pytest
from despues.servicio import Cita, ServicioCitas


@pytest.mark.parametrize("dni_invalido", [
    "00000000",
    "11111111",
    "1234567",
    "123456789",
    "1234567A",
    "１２３４５６７８",
    None,
])
def test_issue_02_rechaza_dni_invalido(dni_invalido):
    servicio = ServicioCitas()
    c = Cita(id=201, dni=dni_invalido, celular="959111222", especialidad="MEDICINA_GENERAL")
    with pytest.raises(ValueError, match="DNI inválido"):
        servicio.solicitar_cita(c, "CLINICA")


def test_issue_02_acepta_dni_valido():
    servicio = ServicioCitas()
    c = Cita(id=202, dni="45678912", celular="959111222", especialidad="MEDICINA_GENERAL")
    assert servicio.solicitar_cita(c, "CLINICA") == "CONFIRMADA"
