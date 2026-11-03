# ADR-006: Índice compuesto en base de datos y caché en Redis para el pico matutino de reservas

## Estado
Aceptado (28/10/2026).

## Contexto
La extensión del servicio a los 40 establecimientos de la red de salud incrementa la tasa de llegada de solicitudes a 32 req/s a las 7:00 a. m. Sin optimización, las consultas de turnos y cupos médicos realizan escaneos completos sobre cientos de miles de registros, elevando el p95 a más de 120 segundos y colapsando el servidor VPS.

## Decisión
1. Crear un índice B-Tree compuesto en PostgreSQL sobre `(establecimiento_id, especialidad_id, fecha, estado)`.
2. Implementar una capa de almacenamiento en caché Redis para las consultas de turnos disponibles con un Time-To-Live (TTL) de 30 segundos.
3. Descartar la migración a microservicios o el escalamiento vertical forzado a un segundo servidor VPS.

## Consecuencias
* (+) Reducción del tiempo de respuesta $p95$ de $126,286	ext{ ms}$ a $92.2	ext{ ms}$ en la simulación cuantitativa.
* (+) Costo financiero nulo en infraestructura adicional.
* (-) Riesgo de visualización de cupos desactualizados durante la ventana de 30 s de la caché; mitigado con validación estricta transaccional (`SELECT FOR UPDATE`) en el momento de la confirmación final.
