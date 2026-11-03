# Informe de Evaluación de Arquitectura ATAM-lite (CitaSalud 2.0)

## 1. Resumen de la Sesión de Evaluación
- **Sistema Evaluado:** CitaSalud Arequipa 2.0 (40 establecimientos de la Red de Salud Arequipa-Caylloma).
- **Evaluadores:** Grupo 02 / Asistente de IA como Evaluador Adversario escéptico.
- **Grupo Evaluado:** Grupo 01 (Jean Pierre Anco Aymara, Mikhail Gabino Velasque Arcos).

## 2. Hallazgos Identificados

| Tipo de Hallazgo | Descripción | Impacto / Sensibilidad | Respuesta / Mitigación del Grupo 01 |
| :--- | :--- | :--- | :--- |
| **Punto de Sensibilidad S1** | El tiempo de respuesta $p95$ depende fuertemente de la presencia del índice compuesto en base de datos. | Sin índice, $p95$ sube a $126.2	ext{ s}$ ante 32 req/s; con índice, baja a $192.4	ext{ ms}$. | Confirmado cuantitativamente por la simulación M/G/c. El índice es de adopción obligatoria en producción. |
| **Punto de Sensibilidad S2** | La eficacia de la caché Redis depende de la tasa de aciertos (hit rate) de disponibilidad. | Por debajo del 25% de aciertos, el beneficio marginal de Redis disminuye. | Mitigado: el índice compuesto garantiza $p95 \le 192.4	ext{ ms}$ incluso ante caché fría (0% aciertos). |
| **Punto de Trade-off T1** | Disponibilidad frente a Consistencia (CAP) en la validación diferida de DNI. | Mejora la disponibilidad (0 citas perdidas) a costa de consistencia eventual. | Aceptado: el paciente recibe estado `PENDIENTE_VALIDACION` y el worker confirma en diferido en $< 3	ext{ min}$. |
| **Punto de Trade-off T2** | Rendimiento de lecturas vs costo de invalidación en caché Redis. | Caché con TTL de 30 s agiliza lecturas pero puede mostrar turnos tomados hace pocos segundos. | Aceptado: la transacción final de confirmación valida el bloqueo exclusivo con `SELECT FOR UPDATE` en PostgreSQL. |
| **Riesgo Crítico R1** | **VPS único como punto único de falla (SPOF)** de hardware. | Probabilidad: 3, Impacto: 5. | **Aceptado para el mes 1**. Mitigado con respaldos automatizados continuos en S3 y plan documentado de restauración en $< 2	ext{ h}$. |
| **Riesgo Crítico R2** | **Error de configuración en políticas RLS** expondría historias clínicas entre centros. | Probabilidad: 2, Impacto: 5. | **Mitigado:** Se implementa una Fitness Function en CI que ejecuta consultas cruzadas forzando 0 filas de otros centros. |
| **Riesgo R3** | **Persistencia de cola Outbox en Redis** (riesgo de pérdida en reinicio). | Probabilidad: 4, Impacto: 4. | **Mitigado:** Se cambió la propuesta inicial de la IA (Redis) por una tabla Outbox nativa en PostgreSQL transaccional. |
| **Riesgo R4** | **Caché muestra cupo ya reservado** (colisión de usuarios). | Probabilidad: 4, Impacto: 3. | **Mitigado:** Doble validación en base de datos con bloqueo optimista/pesimista al momento del guardado definitivo. |
| **Falso Positivo IA** | *"Celery no escalará para procesar la cola diferida de DNI durante el pico matutino."* | Supuesto de la IA no fundamentado. | **Refutado con evidencia:** A 32 req/s totales, los fallos diferidos son como máximo 5 citas/minuto. Celery procesa > 500 tareas/segundo. |
| **No Riesgo NR1** | El monolito modular soporta los 40 centros en el VPS único con las tácticas aplicadas. | $p95$ medido de $92.2	ext{ ms}$ frente al límite de $2000	ext{ ms}$. | No se requiere migrar a microservicios ni Kubernetes. |

## 3. Matriz de Riesgos
Ver gráfico generado en `docs/diagramas/riesgos.png`. Los riesgos R1 y R2 se ubican en la zona crítica y cuentan con plan formal de contingencia y validación por fitness function.
