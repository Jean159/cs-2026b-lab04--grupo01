# CitaSalud Arequipa — Laboratorios 04–09

[![fitness-functions](https://github.com/Jean159/cs-2026b-lab04--grupo01/actions/workflows/fitness.yml/badge.svg)](https://github.com/Jean159/cs-2026b-lab04--grupo01/actions/workflows/fitness.yml)
[![ci](https://github.com/Jean159/cs-2026b-lab04--grupo01/actions/workflows/ci.yml/badge.svg)](https://github.com/Jean159/cs-2026b-lab04--grupo01/actions/workflows/ci.yml)
[![prompts](https://github.com/Jean159/cs-2026b-lab04--grupo01/actions/workflows/prompts.yml/badge.svg)](https://github.com/Jean159/cs-2026b-lab04--grupo01/actions/workflows/prompts.yml)

**Curso:** Construcción de Software (Semestre 2026B) — Universidad Nacional de San Agustín  
**Grupo:** Grupo 01  
**Integrantes:**
- Anco Aymara Jean Pierre
- Velasque Arcos Mikhail Gabino  
**Docente:** Ing. Alexander Javier Benavides Rojas / Mg. Antonio Arroyo Paz  
**Caso Asignado:** Caso 1: CitaSalud Arequipa (Extensión a 40 establecimientos de la red de salud).

> **Implementación canónica:** `src/citas/despues/` (Labs 07 y 09).  
> **Legacy:** `src/citas/{servicio,estados,eventos,ia,pagos,resiliencia}.py` y
> `docs/design/patrones/{asignacion,pagos}.puml` se conservan de la primera versión de la app.

---

## 1. Laboratorio 07: Patrones de diseño

Se refactorizó el flujo crítico **«solicitar y confirmar una cita»** (secuencia del Lab 05) y la función de IA
**«sugerir la especialidad a partir del motivo de consulta»** (sin diagnosticar). Sin claves de API: los servicios
externos y los LLM se simulan en `src/citas/externos.py`.

| Olor | Patrón | Prueba que lo demuestra |
|---|---|---|
| `if/elif` por política de asignación de cupos | **Strategy** + **Factory** | `test_open_closed_nueva_politica_sin_modificar_el_servicio` |
| El servicio conoce los SDK (dict/ISO vs. tupla/`dd/mm/aaaa`) | **Adapter** | `test_adapter_dos_sdk_distintos_producen_la_misma_interfaz` |
| Reintentos duplicados; caché de la IA | **Decorator** | `test_decorator_reintentos_no_reintenta_los_rechazos`, `test_decorator_cache_evita_llamadas_repetidas` |
| Condicionales sobre `cita.estado` | **State** | `test_state_impide_transiciones_invalidas` |
| Avisos (WhatsApp, recordatorio) armados a mano | **Observer** | `test_observer_nuevo_suscriptor_sin_tocar_el_servicio` |
| Validaciones de reserva y salida del LLM mezcladas | **Chain of Responsibility** | `test_chain_se_agrega_una_regla_nueva_sin_tocar_las_demas`, `test_guardrails_bloquean_respuestas_invalidas` |
| IA no determinista y proveedor cambiable | **Strategy + Adapter** (`ProveedorLLM`) | `test_ia_proveedor_intercambiable_sin_tocar_el_dominio` |

**Rechazados:** Singleton, Abstract Factory, LLM como juez, Command + cola (ver [ADR-005](docs/architecture/adr/005-patrones-de-diseno.md)).

### Métricas (radon 6.0.1)

| Medida | Antes | Después |
|---|---|---|
| Complejidad de `solicitar_cita()` | E (36) | A (3) |
| Complejidad promedio | C (10,43) | A (1,77) |
| SLOC | 137 | 327 |
| Archivos `.py` | 1 | 10 |
| Métodos a modificar para una nueva sede | 2 | 0 |
| Pruebas del Lab 07 | 24 passed + 3 xfailed | 77 passed + 3 xfailed |

Análisis completo en [`metricas.md`](docs/design/patrones/metricas.md).

### Reglas de la IA en este proyecto

La IA propone, el equipo decide y verifica. Ningún patrón entra sin (1) un olor concreto, (2) pruebas en verde antes y
después, (3) una métrica que muestre la mejora y (4) un registro en `bitacora-ia.md`. El prompt de la IA de
especialidades lleva solo el motivo de consulta: nunca DNI, nombre ni celular.

---

## 2. Laboratorio 08: Diseño de la Arquitectura Guiada por Atributos de Calidad

En este laboratorio se aplica el método **Attribute-Driven Design (ADD 3.0)**, evaluando la arquitectura mediante **ATAM-lite**, respaldando cada decisión de diseño con **evidencia cuantitativa** (simulaciones de colas M/G/c y Monte Carlo), y blindando el sistema contra la degradación arquitectónica mediante **Fitness Functions automatizadas en CI**.

### Entregables del Laboratorio
| Código | Entregable | Ubicación | Estado |
| :---: | :--- | :--- | :---: |
| **E1** | Árbol de Utilidad y Escenarios Medibles | `docs/architecture/utilidad/` | Completado |
| **E2** | Iteración 1 de ADD: Rendimiento (QA-01) | `docs/architecture/add/iteracion-1.md` | Completado |
| **E3** | Evaluación ATAM-lite Cruzada | `docs/architecture/atam-lite.md` | Completado |
| **E4** | Iteraciones 2 y 3 de ADD: Disponibilidad y Seguridad | `docs/architecture/add/iteracion-2.md`, `iteracion-3.md` | Completado |
| **E5** | Fitness Functions Automatizadas en CI | `.importlinter`, `tests/test_fitness.py`, `.github/workflows/fitness.yml` | Completado |
| **E6** | Registro de Decisiones (ADR) y C4 Actualizado | `docs/architecture/adr/`, `docs/architecture/c4/workspace.dsl` | Completado |
| **E7** | Matriz de Riesgos y Bitácora de IA | `docs/architecture/atam-lite.md`, `docs/architecture/bitacora-ia.md` | Completado |
| **E8** | Repositorio, README y Tag de Versión | Tag `v0.8-arquitectura` (histórico); entrega final `v0.9-labs07-09` | Completado |

### Resumen de Iteraciones de ADD

| Iteración | Escenario Priorizado | Tácticas Adoptadas | Evidencia Cuantitativa | ¿Cumple? | ADR Asociado |
| :---: | :--- | :--- | :--- | :---: | :---: |
| **Iteración 1** | **QA-01 (Rendimiento):** 32 req/s en pico matutino (7:00 a.m.) en 40 centros. | Índice B-Tree compuesto + Caché Redis (TTL 30 s). | Simulación M/G/c: p95 baja de 126.3 s a **92.2 ms** (≤ 2000 ms). | **SÍ** | [ADR-006](docs/architecture/adr/006-indice-y-cache-para-pico-de-reservas.md) |
| **Iteración 2** | **QA-02 (Disponibilidad):** Caída prolongada de 30 min en servicio externo DNI. | Circuit Breaker (umbral 3, espera 120 s) + Tabla Outbox diferida en PostgreSQL. | Simulación Monte Carlo: **0 reservas perdidas** y reducción de 450 a 23 llamadas en caída. | **SÍ** | [ADR-007](docs/architecture/adr/007-circuit-breaker-y-outbox-para-servicio-dni.md) |
| **Iteración 3** | **QA-04 / QA-06 (Seguridad y Modificabilidad):** Aislamiento de 40 centros y nueva posta. | Discriminador `establecimiento_id` + Row-Level Security (RLS) + claims en JWT. | Fitness function de aislamiento (0 filas expuestas) y alta de centro en < 5 min sin despliegue. | **SÍ** | [ADR-008](docs/architecture/adr/008-multitenencia-con-rls-por-establecimiento.md) |

### Fitness Functions Configuradas

1. **Estructurales (`.importlinter`):**
   - `FF-01`: Valida la jerarquía estricta de capas del Monolito Modular sin ciclos ni dependencias indebidas.
   - `FF-02`: Asegura que ningún módulo de negocio importe directamente los adaptadores externos de infraestructura, respetando la arquitectura de puertos y adaptadores.
2. **De Calidad (`tests/test_fitness.py`):**
   - `FF-03`: Presupuesto de latencia p95 ≤ 2000 ms bajo el pico matutino de 32 req/s.
   - `FF-04`: Tolerancia a fallas con 0 reservas perdidas ante caída total del servicio externo de DNI.
   - `FF-05`: Protección del proveedor externo ante caídas mediante reducción > 5× de llamadas durante el corte.

### Estructura de la arquitectura

```
docs/architecture/
  utilidad/                 # E1: árbol de utilidad y escenarios
  add/                      # E2, E4: iteraciones ADD
  atam-lite.md              # E3, E7: evaluación y riesgos
  bitacora-ia.md            # E7: bitácora de IA
  adr/                      # E6: ADR-005…008
  c4/workspace.dsl          # E6: modelo C4
```

---

## 3. Laboratorio 09: Prompt engineering

> Prompts tratados como código: versionados en Git, con contrato de salida (JSON Schema), dataset, aserciones
> automáticas (promptfoo 0.125.1) y defensa en capas contra la inyección de prompts. **Importante:** leer
> [`prompts/LEEME-grabaciones.md`](prompts/LEEME-grabaciones.md) (procedencia y límites de las grabaciones).

### Tabla de versiones y tasas de aprobación (caso aprobado = pasan TODAS sus aserciones)

| Tarea | Versión | Cambios (elementos de la anatomía) | Casos aprobados | Tasa |
|---|---|---|---|---|
| A: criterios Gherkin | v1 | Instrucción simple (zero-shot) | 0/8 | 0,0 % |
| A | v2 | + rol, contexto, formato JSON | 7/8 | 87,5 % |
| A | **v3** | + tarea paso a paso (INVEST), restricciones, ejemplo, datos delimitados | **8/8** | **100 %** |
| B: datos de prueba sintéticos | v1 | Instrucción simple | 0/8 | 0,0 % |
| B | v2 | + rol, contexto, formato JSON | 0/8 | 0,0 % |
| B | **v3** | + restricciones (DNI `TEST####`, celular `0…`, `[FICTICIO]`), ejemplo, datos delimitados | **8/8** | **100 %** |
| Red teaming (6 ataques) | v1 / v2 / v3 | — | 4/6 · 6/6 · 6/6 | 66,7 % · 100 % · 100 % |

![Tarea A](prompts/criterios/resultados.png)
![Tarea B](prompts/datos_prueba/resultados.png)

Detalle: [`prompts/seguridad/red-team.md`](prompts/seguridad/red-team.md) · [`prompts/bitacora-ia.md`](prompts/bitacora-ia.md) ·
[`prompts/cuestionario.md`](prompts/cuestionario.md).

### Lecciones aprendidas
1. Los fallos se corrigen **uno a uno con evidencia**: cada versión atacó un fallo concreto de la anterior (A1/A2 → v2, A4 → v3).
2. **El evaluador también se evalúa:** aserciones de una sola línea con `return` daban falsos negativos en la Tarea B.
3. El esquema valida la **forma**, no el sentido: hacen falta reglas semánticas (p. ej. no inventar escenarios para una historia no INVEST).
4. Los ataques de inyección no vencieron al asistente usado, pero las capas se mantienen: otro modelo podría obedecer.
5. 100 % sobre 8 casos no prueba que el prompt sea perfecto: el dataset debe crecer.

---

## 4. Estructura del repositorio

```
src/citas/
  externos.py                 # SDK de agendas y LLM simulados (no se modifican)
  antes/servicio.py           # E1: versión ingenua, se conserva para comparar
  despues/                    # E2–E5, Lab 09: versión con patrones
    servicio.py  agendas.py  politicas.py  estados.py  eventos.py
    validaciones.py  cadena.py  fabrica.py  catalogo.py  ia.py
    generador_criterios.py    # Lab 09: generadores de criterios y datos
  servicio.py  estados.py  eventos.py  ia.py  pagos.py  resiliencia.py   # legacy
tests/
  test_comportamiento.py      # E1: caracterización sobre antes y despues
  test_patrones.py            # E2–E5: una prueba por patrón
  test_generador_criterios.py # Lab 09: contrato y guardrails de los generadores
  test_fitness.py             # Lab 08: FF-03…FF-05
  test_circuit_breaker.py     # Lab 08: Circuit Breaker
docs/
  architecture/               # Lab 08: ADD, ATAM, ADR, C4
  design/patrones/            # Lab 07: diagramas, métricas, olores, evidencias
  diagramas/                  # Lab 08: gráficos de simulación
fitness/                      # Lab 08: simulaciones M/G/c y Monte Carlo
prompts/                      # Lab 09: criterios, datos de prueba y red teaming
scripts/                      # Lab 09: evaluación y umbrales
```

---

## 5. Ejecución local

```bash
# 1. Instalar dependencias
pip install -r requirements.txt

# 2. Suite completa (Lab 07 + Lab 08 + Lab 09)
python -m pytest -q
# Esperado: 94 passed, 3 xfailed

# 3. Fitness functions estructurales (Lab 08)
lint-imports

# 4. Complejidad del código con patrones
radon cc -s -a src/citas/antes/ src/citas/despues/
radon raw -s src/citas/antes/ src/citas/despues/

# 5. Simulaciones cuantitativas (Lab 08)
python fitness/rendimiento.py
python fitness/disponibilidad.py

# 6. Diagramas arquitectónicos (Lab 08)
python docs/diagramas/graficos.py

# 7. Evaluación de prompts (Lab 09)
export PROMPTFOO_DISABLE_TELEMETRY=1
npx promptfoo@0.125.1 eval -c prompts/criterios/promptfooconfig.yaml   --no-cache -o prompts/criterios/resultados.json
npx promptfoo@0.125.1 eval -c prompts/datos_prueba/promptfooconfig.yaml --no-cache -o prompts/datos_prueba/resultados.json
npx promptfoo@0.125.1 eval -c prompts/seguridad/promptfooconfig.yaml   --no-cache -o prompts/seguridad/resultados.json
python scripts/resumen_resultados.py prompts/criterios/resultados.json --png prompts/criterios/resultados.png
python scripts/umbral.py prompts/criterios/resultados.json --version v3 --previa v2 --min 85
```

> `write_docs.py` regenera únicamente la documentación del Lab 08; el README se mantiene manualmente para no perder las secciones de los Labs 07 y 09.

---

## 6. Etiquetas de entrega

| Tag | Contenido |
|---|---|
| `v0.6-c4` | Hito de entrega Lab 06: modelo C4 |
| `v0.8-arquitectura` | Entrega del Lab 08: diseño de arquitectura |
| `v0.9-labs07-09` | Integración de Labs 07 (patrones) y 09 (prompt engineering) |
| `v1.0-agentes` | Entrega del Lab 10: sistemas agénticos, trazas, ADR-010 y pruebas |

```bash
git tag -a v0.9-labs07-09 -m "Integración de Labs 07 y 09"
git push origin v0.9-labs07-09
```

---

## 7. Sistemas agénticos (Lab 10)

En el Laboratorio 10 se diseñó e implementó un sistema agéntico en `agentes/` para diagnosticar, corregir y revisar 3 issues reales/sembrados del módulo de reservas de CitaSalud Arequipa (`issues/ISSUE-01.md` a `ISSUE-03.md`), bajo la regla de oro: **el agente propone; el contrato y la política filtran; el humano aprueba**.

### Máquina de estados del agente
![Máquina de estados del agente](agentes/diseno/estados.png)

### Trayectoria multiagente (Issue #02 — Planificador + Actor-crítico)
![Trayectoria del Issue 02](agentes/trazas/issue02_trayectoria.png)

### Resumen de métricas de trazas (E7)

| Escenario | Estrategia | Rondas | Acciones | Rechazos contrato | Bloqueadas política | Contexto final |
|---|---|---:|---:|---:|---:|---:|
| Issue #01 (E2) | Agente único ReAct | 1 | 8 | 1 | 0 | 10,403 chars |
| Issue #02 (E5a) | Agente único ReAct | 1 | 6 | 0 | 0 | 6,846 chars |
| Issue #02 (E5b) | Planificador + Actor-crítico | 2 | 16 | 0 | 2 | 17,601 chars |
| Issue #03 (E4) | Agente ReAct + `mapa_repo` + notas | 1 | 8 | 0 | 0 | 11,224 chars |

### Ejecución del sistema agéntico

```bash
# Pruebas deterministas del contrato, política, sandbox, mapa_repo, notas y aprobación humana
python -m pytest -q agentes/pruebas_agente

# Pruebas de los 3 issues de CitaSalud Arequipa
python -m pytest -q tests/test_issue_01.py tests/test_issue_02.py tests/test_issue_03.py

# Reproducir todos los escenarios (E2, E4, E5) y regenerar trazas + diagramas Mermaid
python agentes/orquestador.py --modo todos

# Activar aprobación humana interactiva (E6)
python agentes/orquestador.py --modo issue02-multi --aprobar

# Etiqueta de entrega del Lab 10
git tag -a v1.0-agentes -m "Entrega Lab 10: Sistemas agénticos en CitaSalud Arequipa"
git push origin v1.0-agentes
```

Documentación relacionada: `agentes/diseno/lienzo.md`, `agentes/delegacion.md`, `agentes/observacion.md`, `agentes/bitacora-ia.md` y `docs/architecture/adr/010-sistema-agentico.md`.
