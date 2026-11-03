# ADR-008: Multitenencia mediante Row-Level Security en PostgreSQL y claims en JWT

## Estado
Aceptado (30/10/2026).

## Contexto
La red de salud agrupa 40 establecimientos con personal médico y administrativo independiente. Se requiere aislamiento estricto de historias clínicas y citas según la Ley 29733 de Protección de Datos Personales, permitiendo a la vez la adhesión rápida de nuevas postas médicas sin desplegar código nuevo.

## Decisión
1. Adoptar un modelo de base de datos compartida con columna discriminadora `establecimiento_id`.
2. Activar **Row-Level Security (RLS)** a nivel de motor en PostgreSQL para las tablas críticas (`citas`, `pacientes`, `historias`).
3. Inyectar el identificador del establecimiento y roles en el token de autenticación JWT, configurando la variable de sesión de la conexión con `SET LOCAL app.current_establecimiento_id`.

## Consecuencias
* (+) Aislamiento estricto garantizado por el motor relacional, inmune a olvidos de cláusulas `WHERE` en las consultas de la aplicación.
* (+) Incorporación de nuevos centros de salud en $< 5	ext{ minutos}$ mediante una simple inserción administrativa (cumpliendo QA-06).
* (-) Ligero incremento en la latencia de consulta en base de datos ($pprox 2-4\%$), totalmente mitigado por los índices B-Tree.
