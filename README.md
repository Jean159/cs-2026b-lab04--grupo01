# CitaSalud Arequipa — Laboratorio 08: Diseño de la Arquitectura Guiada por Atributos de Calidad

[![fitness-functions](https://github.com/Jean159/cs-2026b-lab04--grupo01/actions/workflows/fitness.yml/badge.svg)](https://github.com/Jean159/cs-2026b-lab04--grupo01/actions/workflows/fitness.yml)

**Curso:** Construcción de Software (Semestre 2026B) — Universidad Nacional de San Agustín  
**Grupo:** Grupo 01  
**Integrantes:**
- Anco Aymara Jean Pierre
- Velasque Arcos Mikhail Gabino  
**Docente:** Ing. Alexander Javier Benavides Rojas / Mg. Antonio Arroyo Paz  
**Caso Asignado:** Caso 1: CitaSalud Arequipa (Extensión a 40 establecimientos de la red de salud).

---

## 1. Diseño de la Arquitectura (Lab 08)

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
| **E8** | Repositorio, README y Tag de Versión | Tag `v0.8-arquitectura` | Completado |

---

## 2. Resumen de Iteraciones de ADD

| Iteración | Escenario Priorizado | Tácticas Adoptadas | Evidencia Cuantitativa | ¿Cumple? | ADR Asociado |
| :---: | :--- | :--- | :--- | :---: | :---: |
| **Iteración 1** | **QA-01 (Rendimiento):** 32 req/s en pico matutino (7:00 a.m.) en 40 centros. | Índice B-Tree compuesto + Caché Redis (TTL 30 s). | Simulación M/G/c: p95 baja de $126.3	ext{ s}$ a **$92.2	ext{ ms}$** ($\le 2000	ext{ ms}$). | **SÍ** | [ADR-006](docs/architecture/adr/006-indice-y-cache-para-pico-de-reservas.md) |
| **Iteración 2** | **QA-02 (Disponibilidad):** Caída prolongada de 30 min en servicio externo DNI. | Circuit Breaker (umbral 3, espera 120 s) + Tabla Outbox diferida en PostgreSQL. | Simulación Monte Carlo: **0 reservas perdidas** y reducción de 450 a 23 llamadas en caída. | **SÍ** | [ADR-007](docs/architecture/adr/007-circuit-breaker-y-outbox-para-servicio-dni.md) |
| **Iteración 3** | **QA-04 / QA-06 (Seguridad y Modificabilidad):** Aislamiento de 40 centros y nueva posta. | Discriminador `establecimiento_id` + Row-Level Security (RLS) + claims en JWT. | Fitness function de aislamiento (0 filas expuestas) y alta de centro en $< 5	ext{ min}$ sin despliegue. | **SÍ** | [ADR-008](docs/architecture/adr/008-multitenencia-con-rls-por-establecimiento.md) |

---

## 3. Fitness Functions Configuradas

1. **Estructurales (`.importlinter`):**
   - `FF-01`: Valida la jerarquía estricta de capas del Monolito Modular sin ciclos ni dependencias indebidas.
   - `FF-02`: Asegura que ningún módulo de negocio importe directamente los adaptadores externos de infraestructura, respetando la arquitectura de puertos y adaptadores.
2. **De Calidad (`tests/test_fitness.py`):**
   - `FF-03`: Presupuesto de latencia $p95 \le 2000	ext{ ms}$ bajo el pico matutino de 32 req/s.
   - `FF-04`: Tolerancia a fallas con 0 reservas perdidas ante caída total del servicio externo de DNI.
   - `FF-05`: Protección del proveedor externo ante caídas mediante reducción $> 5	imes$ de llamadas durante el corte.

---

## 4. Instrucciones de Ejecución Local

```bash
# 1. Instalar dependencias
pip install import-linter pytest matplotlib numpy

# 2. Ejecutar fitness functions estructurales
lint-imports

# 3. Ejecutar fitness functions de calidad y pruebas unitarias
pytest -v tests/test_fitness.py tests/test_circuit_breaker.py

# 4. Ejecutar simulaciones cuantitativas
python fitness/rendimiento.py
python fitness/disponibilidad.py

# 5. Regenerar diagramas arquitectónicos
python docs/diagramas/graficos.py
```

---

## 5. Etiqueta de Entrega

La versión definitiva se encuentra etiquetada en git con:
```bash
git tag -a v0.8-arquitectura -m "Entrega del Laboratorio 08: Diseno de Arquitectura"
git push origin v0.8-arquitectura
```
