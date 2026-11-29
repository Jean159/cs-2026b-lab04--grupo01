"""Prueba objetiva del Issue #03: no enviar recordatorios a citas canceladas."""
from despues.eventos import DespachadorRecordatorios
from despues.servicio import Cita, ServicioCitas


def test_issue_03_no_envia_recordatorio_a_cita_cancelada():
    servicio = ServicioCitas()
    c_confirmada = Cita(id=301, dni="45678912", celular="959111222", especialidad="MEDICINA_GENERAL")
    c_cancelada = Cita(id=302, dni="71234568", celular="959333444", especialidad="PEDIATRIA")

    servicio.solicitar_cita(c_confirmada, "CLINICA")
    servicio.solicitar_cita(c_cancelada, "CLINICA")
    c_cancelada.cancelar()

    enviados = DespachadorRecordatorios().despachar([c_confirmada, c_cancelada])
    assert len(enviados) == 1
    assert "Cita 301" in enviados[0]
    assert all("Cita 302" not in msg for msg in enviados)
