# Issue #02: Validación incompleta de DNI de 8 dígitos

**Reportado por:** equipo de admisión (CitaSalud Arequipa)
**Observado:** `DniValido` en `src/citas/despues/validaciones.py` acepta DNIs inválidos formados por el mismo dígito repetido (como `"00000000"`), acepta dígitos Unicode no ASCII (`"１２３４５６７８"`) y lanza `AttributeError` en lugar de `ValueError("DNI inválido")` cuando el DNI es `None` o no es cadena.
**Esperado:** rechazar con `ValueError("DNI inválido")` cualquier valor que no sea una cadena de 8 dígitos ASCII válidos (0-9) o que consista en un único dígito repetido (p. ej. `"00000000"`).
**Prueba que reproduce el error:** `tests/test_issue_02.py::test_issue_02_rechaza_dni_invalido`
