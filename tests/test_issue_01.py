"""Prueba objetiva del Issue #01: evitar doble reserva en el mismo cupo."""
import pytest
from despues.servicio import Cita, ServicioCitas


def test_issue_01_no_permite_dos_citas_en_mismo_cupo():
    servicio = ServicioCitas()
    c1 = Cita(id=101, dni="45678912", celular="959111222", especialidad="MEDICINA_GENERAL")
    c2 = Cita(id=102, dni="71234568", celular="959333444", especialidad="MEDICINA_GENERAL")

    assert servicio.solicitar_cita(c1, "CLINICA", "PROXIMO") == "CONFIRMADA"
    assert servicio.solicitar_cita(c2, "CLINICA", "PROXIMO") == "CONFIRMADA"
    assert c1.cupo.id != c2.cupo.id


def test_issue_01_sin_cupos_libres_lanza_error():
    servicio = ServicioCitas()
    c1 = Cita(id=103, dni="45678912", celular="959111222", especialidad="PEDIATRIA")
    c2 = Cita(id=104, dni="71234568", celular="959333444", especialidad="PEDIATRIA")

    assert servicio.solicitar_cita(c1, "CLINICA", "PROXIMO") == "CONFIRMADA"
    with pytest.raises(ValueError, match="No hay cupos disponibles"):
        servicio.solicitar_cita(c2, "CLINICA", "PROXIMO")
