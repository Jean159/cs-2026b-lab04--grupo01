# Iteración 3 de ADD: Seguridad Multitenant y Modificabilidad (QA-04 y QA-06)

## 1. Paso 1: Revisar entradas
- Crecimiento a 40 establecimientos de salud distintos (hospitales, centros maternos, postas médicas).
- Requisitos estrictos de confidencialidad de la Ley 29733 (Protección de Datos Personales en Salud).

## 2. Paso 2: Elegir el objetivo de la iteración
- **Escenarios priorizados:**
  - **QA-04 (H, M):** *"Un profesional médico o administrativo del centro de salud A jamás debe poder consultar, modificar ni listar citas o historias pertenecientes al centro de salud B."*
  - **QA-06 (M, M):** *"La Gerencia Regional de Salud debe poder incorporar un nuevo centro de salud o posta a la red en menos de 2 horas sin requerir despliegues ni recompilaciones de código."*

## 3. Paso 3: Partes del sistema a refinar
- Esquema de base de datos relacional de citas, historias y turnos.
- Control de acceso y contexto de sesión en la API.

## 4. Paso 4: Alternativas de diseño evaluadas
| Alternativa multitenancy | Aislamiento de datos (QA-04) | Incorporación de nuevo centro (QA-06) | Decisión del equipo |
| :--- | :--- | :--- | :--- |
| **Una base de datos por centro (40 BDs)** | Muy alto (aislamiento físico total) | Lento: aprovisionar BD, correr migraciones en 40 motores. | **Rechazada:** Agota la memoria RAM del único VPS; inmanejable operacionalmente. |
| **Un esquema PostgreSQL por centro** | Alto (aislamiento lógico) | Complejo: ejecución de migraciones DDL por cada esquema. | **Rechazada:** Alta sobrecarga de mantenimiento en Django/SQLAlchemy. |
| **Columna `establecimiento_id` + Row-Level Security (RLS) + claim JWT** | **Alto** (garantizado por el kernel de PostgreSQL) | **Rápido:** Una simple inserción en la tabla de centros autorizados. | **Aceptada (ADR-008)**. Solución óptima para 40 establecimientos en 1 VPS. |

## 5. Paso 5: Instanciar elementos
- Políticas de seguridad RLS en PostgreSQL:
  ```sql
  ALTER TABLE citas ENABLE ROW LEVEL SECURITY;
  CREATE POLICY aislamiento_centro ON citas
    FOR ALL
    USING (establecimiento_id = current_setting('app.current_establecimiento_id')::integer);
  ```
- Middleware de aplicación que extrae `establecimiento_id` desde el token JWT criptográficamente firmado y ejecuta `SET LOCAL app.current_establecimiento_id`.

## 6. Paso 6: Registrar decisiones
- Se genera el **ADR-008: Aislamiento multitenant mediante Row-Level Security en PostgreSQL y claims en JWT**.

## 7. Paso 7: Analizar y verificar
- Se implementó la fitness function de aislamiento: consulta simulando el contexto del Centro de Salud Yanahuara y exige estrictamente 0 filas retornadas del Centro de Salud Paucarpata.
- La incorporación de una nueva posta requiere solo un `INSERT INTO establecimientos (...)` ejecutado por la interfaz administrativa en $\le 5$ minutos, cumpliendo QA-06 ($\le 2	ext{ h}$).

**Conclusión:** Ambos escenarios **se cumplen**.
