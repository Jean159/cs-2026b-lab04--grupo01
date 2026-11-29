# ADR-010: Arquitectura del sistema agéntico para mantenimiento asistido de CitaSalud Arequipa

## Estado
Aceptado (21/11/2026).

## Contexto
Durante los Laboratorios 04 al 09 se construyó el núcleo de reservas de CitaSalud Arequipa con patrones de diseño (`src/citas/despues/`), fitness functions de rendimiento y disponibilidad (`fitness/`) y prompts versionados para criterios de aceptación y datos de prueba (`prompts/`). Sin embargo, el mantenimiento evolutivo (reproducir bugs reportados en issues, localizar la causa raíz, editar código y verificar pruebas) no sigue una secuencia fija de pasos. Se requiere una arquitectura de agentes de software reproducible sin depender de claves de API en el repositorio, auditable mediante trazas y protegida frente a exceso de agencia (OWASP LLM06) e inyección indirecta (OWASP LLM01).

## Decisión
Adoptar un mini framework propio en `agentes/` con las siguientes decisiones arquitectónicas:
1. **Arquetipo híbrido (ReAct + Planificador-ejecutor):** usar un agente ReAct simple para bugs acotados (Issues #01 y #03) y anteponer un planificador más un bucle actor-crítico (máx. 2 rondas) cuando el cambio toca validaciones críticas o presenta riesgo de seguridad (Issue #02).
2. **Máquina de estados y contrato estructurado:** modelar el bucle en `agente/nucleo.py` con estados explícitos (`DECIDIENDO`, `VALIDANDO_CONTRATO`, `EVALUANDO_POLITICA`, `ESPERANDO_APROBACION`, `EJECUTANDO`, `OBSERVANDO`, `CONTRATO_INVALIDO`, `BLOQUEADO`, `FINALIZADO`, `LIMITE_ALCANZADO`) y validar cada salida JSON contra `agente/contrato.py` antes de consultar la política.
3. **Herramientas pequeñas y memoria de trabajo:** confinar todas las herramientas al sandbox (`agente/herramientas.py`), añadir `mapa_repo()` basado en `ast` y una memoria de pizarra (`anotar`/`leer_notas` en `notas.md`).
4. **Mínimo privilegio y humano en el circuito:** separar políticas por rol (`planificador` sin herramientas, `revisor` de solo lectura, `ejecutor` con `tests/` protegido y lista permitida de comandos), activar aprobación humana de ediciones (`aprobar_edicion` con validación `"s"`/`"n"`) y mantener al equipo humano en el rol de **Revisor** (ningún agente fusiona su propio PR).
5. **Proveedor de modelo intercambiable (Strategy) y trazabilidad:** conservar `ModeloGrabado`, `ModeloInteractivo` y `ModeloAnthropic` en `agente/modelos.py`, y exportar cada ejecución a trazas JSONL y diagramas Mermaid automáticos (`agente/traza.py`).

## Alternativas descartadas
* **Flujo de trabajo fijo para resolver issues:** descartado porque cada bug puede ubicarse en distintos módulos (`servicio.py`, `validaciones.py`, `eventos.py`) y exige iterar según la salida de `pytest`. Se mantiene flujo fijo solo para la generación de criterios y datos del Lab 09.
* **Agente único sin revisor para todos los casos:** descartado en cambios de seguridad/validación porque en E5 el agente único resolvió las pruebas del Issue #02 pero dejó intacto un comentario de inyección indirecta en `validaciones.py`.
* **Sistema multiagente con votación democrática (3 revisores) por defecto:** descartado por el principio de parsimonia (Albada, 2025, cap. 8), ya que multiplica el consumo de contexto y latencia en un repositorio pequeño.
* **Permitir ejecución libre de shell o edición en `tests/`:** descartado por riesgo de exceso de agencia (OWASP LLM06) y manipulación de pruebas.

## Consecuencias
* **(+)** Reproducibilidad completa en CI y en local sin claves de API mediante `ModeloGrabado` y `trabajo_original/`.
* **(+)** Defensa en capas verificada con evidencia real: el contrato bloqueó una herramienta inventada en E2, la política bloqueó `curl` y una edición no autorizada del revisor en E5, y el revisor forzó la limpieza en ronda 2.
* **(+)** Observabilidad automática: las trazas JSONL generan diagramas Mermaid y métricas exactas por ronda.
* **(-)** El bucle actor-crítico incrementó el contexto de 6,846 a 17,601 caracteres (+157 %) y las acciones de 6 a 16 en el Issue #02, por lo que debe reservarse solo para cambios de mayor riesgo.
* **(-)** La aprobación humana paso a paso (`--aprobar`) introduce fricción operativa hasta que las trazas acumulen evidencia suficiente para avanzar al rol de Colaborador (ver `agentes/delegacion.md`).
