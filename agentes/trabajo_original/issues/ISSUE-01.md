# Issue #01: Permite reservar dos citas en el mismo cupo

**Reportado por:** mesa de ayuda de la clínica (CitaSalud Arequipa)
**Observado:** cuando dos pacientes solicitan cita para `MEDICINA_GENERAL` en la sede `CLINICA` con política `PROXIMO`, `ServicioCitas.solicitar_cita()` asigna el mismo cupo (`C2`, Dr. Mamani, 27/10/2026 09:00) a ambas citas y confirma las dos.
**Esperado:** un cupo ya confirmado en una sede no debe volver a asignarse a una segunda cita; la segunda solicitud debe elegir el siguiente cupo libre disponible (o lanzar `ValueError("No hay cupos disponibles")` si ya no quedan cupos libres).
**Prueba que reproduce el error:** `tests/test_issue_01.py::test_issue_01_no_permite_dos_citas_en_mismo_cupo`
