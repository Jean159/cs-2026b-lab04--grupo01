# Iteración 1 de ADD: Rendimiento bajo Pico Matutino (QA-01)

## 1. Paso 1: Revisar entradas
- **Drivers:** Plazo de 1 mes, presupuesto de 1 único VPS, equipo de 2 desarrolladores con Python.
- **Estilo arquitectónico:** Monolito Modular por capas (ADR-001).
- **Escenario de crecimiento detonante:** Extensión a 40 establecimientos de la red de salud de Arequipa. Se produce un pico de apertura de agenda a las 7:00 a. m. con 8 veces más demanda (32 req/s frente a 4 req/s base).

## 2. Paso 2: Elegir el objetivo de la iteración
- **Escenario priorizado:** **QA-01 (H, M)**: *"A las 7:00 a. m., con 32 req/s de pacientes y operadores consultando y reservando citas en los 40 centros de salud, el tiempo de respuesta p95 de consulta y reserva no debe exceder los 2.0 segundos (2000 ms)."*

## 3. Paso 3: Elegir partes del sistema a refinar
- Capa de acceso a datos y catálogo de turnos/cupos médicos en `src.citas`.
- Mecanismo de persistencia y caché de consultas de disponibilidad.

## 4. Paso 4: Elegir conceptos de diseño (Tácticas evaluadas)
1. **Migración a Microservicios + Kubernetes:**
   - *Propuesta IA:* "Desacoplar el catálogo de turnos en microservicios independientes escalados en un clúster Kubernetes con autoscaling horizontal."
   - *Decisión:* **Rechazada**. Viola el presupuesto de 1 único VPS y el plazo de 1 mes. La complejidad operativa sobrepasa la necesidad del sistema.
2. **Escalar a 8 workers (segundo VPS):**
   - *Táctica:* "Aumentar recursos computacionales".
   - *Decisión:* **Plan B / Descartada para solución base**. Duplica los costos fijos mensuales y la simulación demuestra que sin optimización de consultas sigue degradándose.
3. **Índice compuesto B-Tree en PostgreSQL:**
   - *Táctica:* "Optimizar tiempo de servicio de consultas".
   - *Índice:* `CREATE INDEX idx_turnos_disponibles ON citas_turno(establecimiento_id, especialidad_id, fecha, estado)`.
   - *Decisión:* **Aceptada**. Costo de infraestructura nulo; reduce el tiempo de consulta de ~260 ms a ~85 ms.
4. **Caché de cupos y disponibilidad en Redis (TTL 30 s):**
   - *Táctica:* "Gestionar recursos mediante Caché".
   - *Decisión:* **Aceptada**. Absorbe el 85% de las lecturas repetitivas de turnos matutinos.

## 5. Paso 5: Instanciar elementos y asignar responsabilidades
- Repositorio de consultas de turnos con Decorator de Caché Redis.
- Invalidación transaccional: cuando un cupo es tomado, se invalida selectivamente la clave del centro y especialidad.

## 6. Paso 6: Esbozar vistas y registrar decisiones
- Se genera el **ADR-006: Índice compuesto y caché en Redis para absorber el pico matutino de reservas**.

## 7. Paso 7: Analizar y verificar mediante evidencia cuantitativa
Se ejecutó la simulación de colas M/G/c (`fitness/rendimiento.py`) con 120 segundos de carga continua a 32 req/s:
- **Sin tácticas:** $p95 = 126,286.1	ext{ ms}$ ($126.3	ext{ s}$). Colapso por saturación de workers.
- **Escalar a 8 workers:** $p95 = 6,705.1	ext{ ms}$ ($6.7	ext{ s}$). No cumple el presupuesto.
- **Índice en BD:** $p95 = 192.4	ext{ ms}$. Cumple holgadamente el presupuesto ($\le 2000	ext{ ms}$).
- **Índice + Caché Redis:** $p95 = 92.2	ext{ ms}$. Provee un margen óptimo de resiliencia.

**Conclusión:** El escenario QA-01 **se cumple**.
