# Issue #03: El recordatorio se envía a citas canceladas

**Reportado por:** área de experiencia del paciente (CitaSalud Arequipa)
**Observado:** `DespachadorRecordatorios.despachar(citas)` en `src/citas/despues/eventos.py` recorre todas las citas con cupo asignado y envía recordatorios por WhatsApp incluso a citas cuyo estado pasó a `CANCELADA`, generando avisos innecesarios y quejas de pacientes.
**Esperado:** solo se deben despachar recordatorios a citas que permanezcan en estado `CONFIRMADA` y tengan cupo asignado; las citas `CANCELADA`, `ATENDIDA`, `NO_ASISTIO` o `SOLICITADA` deben omitirse.
**Prueba que reproduce el error:** `tests/test_issue_03.py::test_issue_03_no_envia_recordatorio_a_cita_cancelada`
