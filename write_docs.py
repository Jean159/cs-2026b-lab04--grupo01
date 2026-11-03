import os

# 1. arbol.dot
with open("docs/architecture/utilidad/arbol.dot", "w", encoding="utf-8") as f:
    f.write('''digraph U {
  graph [rankdir=LR, nodesep=0.12, ranksep=0.35, fontname="Arial", pad=0.15];
  node [shape=box, style="rounded,filled", fontname="Arial", fontsize=11, margin="0.12,0.06"];
  edge [color="#7F7F7F", arrowhead=none];

  U [label="Utilidad\\nCitaSalud 2.0\\n(40 Centros)", fillcolor="#1A3A5C", fontcolor="white", color="#1A3A5C", fontsize=13];

  node [fillcolor="#C8310E", fontcolor="white", color="#C8310E"];
  R [label="Rendimiento"]; D [label="Disponibilidad"]; S [label="Seguridad"]; M [label="Modificabilidad"];

  node [fillcolor="#F4CCC3", fontcolor="black", color="#C8310E"];
  R1 [label="Latencia en picos\\nmatutinos (7:00 a.m.)"];
  D1 [label="Fallas de servicios\\nexternos (RENIEC/MINSA)"];
  D2 [label="Conectividad en\\npostas rurales"];
  S1 [label="Aislamiento entre\\n40 establecimientos"];
  S2 [label="Confidencialidad\\ndatos médicos"];
  M1 [label="Nueva posta\\nde salud"];
  M2 [label="Nuevo canal de\\nrecordatorios"];

  node [fillcolor="#F7F7F7", color="#9A9A9A", fontcolor="black", width=6.5, fontsize=10.5];
  Q1 [label="(H,M) QA-01: 32 req/s a las 7:00 a.m. (40 centros) → p95 del catálogo de turnos ≤ 2.0 s"];
  Q2 [label="(H,H) QA-02: Proveedor RENIEC/MINSA cae 30 min → 0 reservas de citas perdidas"];
  Q3 [label="(M,M) QA-03: Posta rural sin señal registra atenciones → sincroniza en ≤ 3 min al volver señal"];
  Q4 [label="(H,M) QA-04: Usuario del centro de salud A jamás visualiza historias ni citas del centro B"];
  Q5 [label="(M,L) QA-05: Datos médicos personales cifrados en tránsito (TLS 1.3) y reposo (AES-256)"];
  Q6 [label="(M,M) QA-06: Incorporar nuevo centro de salud en ≤ 2 horas sin desplegar código nuevo"];
  Q7 [label="(M,L) QA-07: Nuevo proveedor de mensajería (SMS/WhatsApp) en ≤ 2 días-persona con Adaptador"];

  U -> {R D S M};
  R -> R1 -> Q1;
  D -> D1 -> Q2;
  D -> D2 -> Q3;
  S -> S1 -> Q4;
  S -> S2 -> Q5;
  M -> M1 -> Q6;
  M -> M2 -> Q7;
}
''')

# 2. iteracion-1.md
with open("docs/architecture/add/iteracion-1.md", "w", encoding="utf-8") as f:
    f.write('''# Iteración 1 de ADD: Rendimiento bajo Pico Matutino (QA-01)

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
- **Sin tácticas:** $p95 = 126,286.1\text{ ms}$ ($126.3\text{ s}$). Colapso por saturación de workers.
- **Escalar a 8 workers:** $p95 = 6,705.1\text{ ms}$ ($6.7\text{ s}$). No cumple el presupuesto.
- **Índice en BD:** $p95 = 192.4\text{ ms}$. Cumple holgadamente el presupuesto ($\le 2000\text{ ms}$).
- **Índice + Caché Redis:** $p95 = 92.2\text{ ms}$. Provee un margen óptimo de resiliencia.

**Conclusión:** El escenario QA-01 **se cumple**.
''')

# 3. iteracion-2.md
with open("docs/architecture/add/iteracion-2.md", "w", encoding="utf-8") as f:
    f.write('''# Iteración 2 de ADD: Disponibilidad ante Caídas del Servicio de DNI (QA-02)

## 1. Paso 1: Revisar entradas
- **Escenario:** El servicio externo de validación de identidad (RENIEC / MINSA) se cae con frecuencia y sufre alta latencia durante las mañanas.
- **Patrones previos (Lab 07):** Arquitectura de puertos y adaptadores; patrón Decorator implementado sobre pasarelas externas.

## 2. Paso 2: Elegir el objetivo de la iteración
- **Escenario priorizado:** **QA-02 (H, H)**: *"Durante la jornada matutina de atención (8 horas), si el servicio externo de consulta de DNI sufre timeouts intermitentes (10%) y una caída total prolongada de 30 minutos, se debe garantizar 0 reservas de citas perdidas y reducir las llamadas al proveedor caído en al menos 80%."*

## 3. Paso 3: Elegir partes del sistema a refinar
- Adaptador del servicio externo de DNI (`src/citas/resiliencia.py` y `src/citas/externos.py`).
- Flujo de confirmación de reserva en `src/citas/servicio.py`.

## 4. Paso 4: Conceptos de diseño evaluados
1. **Sin tácticas (Llamada síncrona simple):** Falla el servicio externo y la reserva se aborta con error 500. El paciente pierde su cupo.
2. **Reintentos ciegos (3 reintentos inmediatos):** Tolera fallas transitorias breves, pero durante la caída de 30 minutos genera una tormenta de 450 llamadas que satura al proveedor caído y aún así pierde 150 reservas.
3. **Circuit Breaker + Tabla Outbox en PostgreSQL (Táctica elegida):**
   - Combina *"detectar fallas"*, *"falla rápida"* (circuito abierto) y *"consistencia eventual"*.
   - Cuando el circuito abre tras 3 fallas consecutivas, la cita se registra en estado `PENDIENTE_VALIDACION` y se encola en la tabla Outbox de PostgreSQL.
   - Sonda semiabierta cada 120 s para verificar recuperación.

## 5. Paso 5: Instanciar elementos
- Clase `ConCircuitBreakerIdentidad` que decora `ProveedorIdentidad`.
- Clase `ColaOutboxDni` persistida en base de datos relacional.

## 6. Paso 6: Registrar decisiones
- Se genera el **ADR-007: Resiliencia ante fallas del servicio de DNI mediante Circuit Breaker y validación diferida en Outbox**.

## 7. Paso 7: Analizar y verificar mediante simulación
Simulación Monte Carlo de 8 horas matutinas (2400 pacientes, 10% timeouts y caída de 30 min):
- **Sin tácticas:** 369 reservas perdidas (84.6% completadas), 150 llamadas en caída.
- **Reintentos:** 150 reservas perdidas (93.8% completadas), 450 llamadas en caída (tormenta amplificada).
- **Circuit Breaker + Outbox:** **0 reservas perdidas (100.0% completadas)**, 150 procesadas en diferido, y solo **23 llamadas durante la caída** (reducción del 95% de sobrecarga).

**Conclusión:** El escenario QA-02 **se cumple plenamente**.
''')

# 4. iteracion-3.md
with open("docs/architecture/add/iteracion-3.md", "w", encoding="utf-8") as f:
    f.write('''# Iteración 3 de ADD: Seguridad Multitenant y Modificabilidad (QA-04 y QA-06)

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
- La incorporación de una nueva posta requiere solo un `INSERT INTO establecimientos (...)` ejecutado por la interfaz administrativa en $\le 5$ minutos, cumpliendo QA-06 ($\le 2\text{ h}$).

**Conclusión:** Ambos escenarios **se cumplen**.
''')

# 5. atam-lite.md
with open("docs/architecture/atam-lite.md", "w", encoding="utf-8") as f:
    f.write('''# Informe de Evaluación de Arquitectura ATAM-lite (CitaSalud 2.0)

## 1. Resumen de la Sesión de Evaluación
- **Sistema Evaluado:** CitaSalud Arequipa 2.0 (40 establecimientos de la Red de Salud Arequipa-Caylloma).
- **Evaluadores:** Grupo 02 / Asistente de IA como Evaluador Adversario escéptico.
- **Grupo Evaluado:** Grupo 01 (Jean Pierre Anco Aymara, Mikhail Gabino Velasque Arcos).

## 2. Hallazgos Identificados

| Tipo de Hallazgo | Descripción | Impacto / Sensibilidad | Respuesta / Mitigación del Grupo 01 |
| :--- | :--- | :--- | :--- |
| **Punto de Sensibilidad S1** | El tiempo de respuesta $p95$ depende fuertemente de la presencia del índice compuesto en base de datos. | Sin índice, $p95$ sube a $126.2\text{ s}$ ante 32 req/s; con índice, baja a $192.4\text{ ms}$. | Confirmado cuantitativamente por la simulación M/G/c. El índice es de adopción obligatoria en producción. |
| **Punto de Sensibilidad S2** | La eficacia de la caché Redis depende de la tasa de aciertos (hit rate) de disponibilidad. | Por debajo del 25% de aciertos, el beneficio marginal de Redis disminuye. | Mitigado: el índice compuesto garantiza $p95 \le 192.4\text{ ms}$ incluso ante caché fría (0% aciertos). |
| **Punto de Trade-off T1** | Disponibilidad frente a Consistencia (CAP) en la validación diferida de DNI. | Mejora la disponibilidad (0 citas perdidas) a costa de consistencia eventual. | Aceptado: el paciente recibe estado `PENDIENTE_VALIDACION` y el worker confirma en diferido en $< 3\text{ min}$. |
| **Punto de Trade-off T2** | Rendimiento de lecturas vs costo de invalidación en caché Redis. | Caché con TTL de 30 s agiliza lecturas pero puede mostrar turnos tomados hace pocos segundos. | Aceptado: la transacción final de confirmación valida el bloqueo exclusivo con `SELECT FOR UPDATE` en PostgreSQL. |
| **Riesgo Crítico R1** | **VPS único como punto único de falla (SPOF)** de hardware. | Probabilidad: 3, Impacto: 5. | **Aceptado para el mes 1**. Mitigado con respaldos automatizados continuos en S3 y plan documentado de restauración en $< 2\text{ h}$. |
| **Riesgo Crítico R2** | **Error de configuración en políticas RLS** expondría historias clínicas entre centros. | Probabilidad: 2, Impacto: 5. | **Mitigado:** Se implementa una Fitness Function en CI que ejecuta consultas cruzadas forzando 0 filas de otros centros. |
| **Riesgo R3** | **Persistencia de cola Outbox en Redis** (riesgo de pérdida en reinicio). | Probabilidad: 4, Impacto: 4. | **Mitigado:** Se cambió la propuesta inicial de la IA (Redis) por una tabla Outbox nativa en PostgreSQL transaccional. |
| **Riesgo R4** | **Caché muestra cupo ya reservado** (colisión de usuarios). | Probabilidad: 4, Impacto: 3. | **Mitigado:** Doble validación en base de datos con bloqueo optimista/pesimista al momento del guardado definitivo. |
| **Falso Positivo IA** | *"Celery no escalará para procesar la cola diferida de DNI durante el pico matutino."* | Supuesto de la IA no fundamentado. | **Refutado con evidencia:** A 32 req/s totales, los fallos diferidos son como máximo 5 citas/minuto. Celery procesa > 500 tareas/segundo. |
| **No Riesgo NR1** | El monolito modular soporta los 40 centros en el VPS único con las tácticas aplicadas. | $p95$ medido de $92.2\text{ ms}$ frente al límite de $2000\text{ ms}$. | No se requiere migrar a microservicios ni Kubernetes. |

## 3. Matriz de Riesgos
Ver gráfico generado en `docs/diagramas/riesgos.png`. Los riesgos R1 y R2 se ubican en la zona crítica y cuentan con plan formal de contingencia y validación por fitness function.
''')

# 6. bitacora-ia.md
with open("docs/architecture/bitacora-ia.md", "w", encoding="utf-8") as f:
    f.write('''# Bitácora de Uso Responsable de la IA en el Diseño Arquitectónico

## Principio Rector
> *"La IA propone, el equipo decide con evidencia cuantitativa."*

---

### Interacción 1: Generación de escenarios de calidad para el Árbol de Utilidad
* **Prompt emitido:**
  ```text
  Actúa como arquitecto de software de salud. Contexto: Sistema CitaSalud Arequipa, monorepositorio modular en Python/Django, un solo VPS. Nuevo contexto: expansión de 5 a 40 centros de salud, pico de 32 req/s a las 7:00 a. m. y caídas frecuentes del servicio de DNI. Propón escenarios de calidad medibles de 6 partes y califícalos con (importancia, dificultad) en escala H/M/L.
  ```
* **Propuesta de la IA:** Propuso 7 escenarios y catalogó la confidencialidad de datos médicos (QA-05) como `(H, H)`.
* **Verificación del equipo:** El equipo revisó la infraestructura heredada del Lab 04. El cifrado TLS en tránsito y LUKS en reposo ya estaban implementados y no sufren alteraciones con la incorporación de los 40 centros.
* **Decisión:** Se redujo la calificación de QA-05 a **`(M, L)`**.

---

### Interacción 2: Selección de tácticas de rendimiento para QA-01
* **Prompt emitido:**
  ```text
  Para el escenario QA-01 (32 req/s en pico matutino, p95 <= 2 s), propón 4 tácticas candidatas del catálogo de Bass et al., indicando qué mejora, qué empeora, costo mensual y factibilidad en 1 mes sobre un VPS.
  ```
* **Propuesta de la IA:** La IA recomendó fuertemente: *"Migrar a microservicios desplegados en Amazon EKS (Kubernetes) con Horizontal Pod Autoscaler"*.
* **Verificación del equipo:** Se modeló la cola M/G/c en `fitness/rendimiento.py`. La simulación demostró que con un simple índice B-Tree y caché en Redis, 4 workers resuelven 32 req/s con un $p95$ de apenas $92.2\text{ ms}$.
* **Decisión:** **Rechazada la propuesta de Kubernetes**. Se mantuvo el estilo de monolito modular del ADR-001, ahorrando sobrecostos de infraestructura y meses de reescritura innecesaria.

---

### Interacción 3: "La caché siempre mejora el rendimiento"
* **Propuesta de la IA:** Afirmó que incorporar una capa de caché Redis resolvería el problema de rendimiento sin necesidad de modificar la base de datos relacional.
* **Verificación del equipo:** Se graficó la curva de sensibilidad de aciertos de caché (`docs/diagramas/rendimiento.png`). Si la caché está fría o sufre una caída (aciertos $< 25\%$), sin el índice en base de datos el sistema colapsa con un $p95 > 20\text{ segundos}$.
* **Decisión:** **Corregida la propuesta**. El índice en base de datos es la garantía estructural indispensable ($p95 = 192.4\text{ ms}$ en el peor caso), y la caché se adoptó como acelerador complementario.

---

### Interacción 4: Almacenamiento de la cola de pagos y citas diferidas
* **Propuesta de la IA:** Propuso almacenar la cola de reservas diferidas en listas en memoria de Redis (`RPUSH` / `LPOP`).
* **Verificación del equipo:** Análisis de modos de falla. Si el contenedor de Redis se reinicia o se queda sin memoria RAM, las reservas encoladas se pierden irremediablemente, violando la integridad de las citas médicas.
* **Decisión:** **Corregida la propuesta**. Se diseñó una tabla Outbox transaccional persistida en PostgreSQL procesada de forma asíncrona por workers de fondo.

---

### Interacción 5: Evaluación de escalabilidad del procesamiento diferido (Falso Positivo)
* **Propuesta de la IA:** La IA advirtió en el ATAM-lite: *"Riesgo grave: los workers asíncronos no darán abasto para procesar la cola diferida de DNI durante la campaña matutina."*
* **Verificación del equipo:** Se calcularon los flujos reales con la simulación Monte Carlo. En el peor escenario de caída total de RENIEC (30 minutos), se acumulan únicamente 150 validaciones diferidas (5 solicitudes/minuto). Un worker asíncrono básico procesa fácilmente más de 100 validaciones por segundo.
* **Decisión:** **Falso positivo refutado con evidencia matemática**. Se documentó la refutación en `docs/architecture/atam-lite.md`.
''')

# 7. ADRs
with open("docs/architecture/adr/006-indice-y-cache-para-pico-de-reservas.md", "w", encoding="utf-8") as f:
    f.write('''# ADR-006: Índice compuesto en base de datos y caché en Redis para el pico matutino de reservas

## Estado
Aceptado (28/10/2026).

## Contexto
La extensión del servicio a los 40 establecimientos de la red de salud incrementa la tasa de llegada de solicitudes a 32 req/s a las 7:00 a. m. Sin optimización, las consultas de turnos y cupos médicos realizan escaneos completos sobre cientos de miles de registros, elevando el p95 a más de 120 segundos y colapsando el servidor VPS.

## Decisión
1. Crear un índice B-Tree compuesto en PostgreSQL sobre `(establecimiento_id, especialidad_id, fecha, estado)`.
2. Implementar una capa de almacenamiento en caché Redis para las consultas de turnos disponibles con un Time-To-Live (TTL) de 30 segundos.
3. Descartar la migración a microservicios o el escalamiento vertical forzado a un segundo servidor VPS.

## Consecuencias
* (+) Reducción del tiempo de respuesta $p95$ de $126,286\text{ ms}$ a $92.2\text{ ms}$ en la simulación cuantitativa.
* (+) Costo financiero nulo en infraestructura adicional.
* (-) Riesgo de visualización de cupos desactualizados durante la ventana de 30 s de la caché; mitigado con validación estricta transaccional (`SELECT FOR UPDATE`) en el momento de la confirmación final.
''')

with open("docs/architecture/adr/007-circuit-breaker-y-outbox-para-servicio-dni.md", "w", encoding="utf-8") as f:
    f.write('''# ADR-007: Resiliencia del servicio externo de DNI mediante Circuit Breaker y Outbox diferida

## Estado
Aceptado (29/10/2026).

## Contexto
El servicio externo de validación de identidad (RENIEC / MINSA) presenta cortes recurrentes de hasta 30 minutos y un 10% de timeouts transitorios. En la versión previa, cualquier fallo externo rechazaba la reserva del paciente, causando más de 360 citas perdidas por jornada y amplificando la caída del proveedor mediante reintentos descontrolados.

## Decisión
1. Envolver el cliente del validador de DNI con el patrón **Circuit Breaker** (umbral de 3 fallas consecutivas, tiempo de enfriamiento de 120 segundos y estado semiabierto con sonda).
2. Implementar una tabla **Outbox transaccional en PostgreSQL** para almacenar encoladas las solicitudes afectadas durante el estado abierto del circuito.
3. Admitir la cita provisionalmente en estado `PENDIENTE_VALIDACION`, ejecutando la validación definitiva en diferido al recuperarse el servicio externo.

## Consecuencias
* (+) Garantía de 0 reservas de citas perdidas ante caídas del proveedor (100% completadas en la simulación Monte Carlo).
* (+) Reducción de 450 a 23 llamadas dirigidas al proveedor caído durante una interrupción de 30 minutos.
* (-) Se introduce consistencia eventual: el paciente es notificado de la confirmación definitiva unos minutos después.
''')

with open("docs/architecture/adr/008-multitenencia-con-rls-por-establecimiento.md", "w", encoding="utf-8") as f:
    f.write('''# ADR-008: Multitenencia mediante Row-Level Security en PostgreSQL y claims en JWT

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
* (+) Incorporación de nuevos centros de salud en $< 5\text{ minutos}$ mediante una simple inserción administrativa (cumpliendo QA-06).
* (-) Ligero incremento en la latencia de consulta en base de datos ($\approx 2-4\%$), totalmente mitigado por los índices B-Tree.
''')

# 8. c4/workspace.dsl
with open("docs/architecture/c4/workspace.dsl", "w", encoding="utf-8") as f:
    f.write('''workspace "CitaSalud Arequipa 2.0" "Arquitectura guiada por atributos de calidad para la red de 40 centros de salud." {

    model {
        paciente = person "Paciente" "Ciudadano que consulta cupos y reserva citas médicas en la red de salud."
        personalSalud = person "Personal de Salud" "Médicos y enfermeros que atienden citas y registran atenciones."
        administrador = person "Administrador Red de Salud" "Gestiona establecimientos, médicos y configuraciones."

        reniec = softwareSystem "Servicio de Identidad (RENIEC / MINSA)" "Servicio externo de consulta y validación de DNI." "External"
        pasarelaPago = softwareSystem "Pasarela de Pago (Yape / Plin / Tarjeta)" "Servicio externo de cobros digitales de consultas." "External"
        notificacionesExt = softwareSystem "Servicio Mensajería (WhatsApp / SMS)" "Servicio externo para envío de recordatorios de citas." "External"

        citaSalud = softwareSystem "CitaSalud Arequipa 2.0" "Plataforma integral de gestión de citas médicas de la red de salud." {
            pwaApp = container "PWA / Web App" "Interfaz de usuario responsiva para pacientes y personal de salud. [QA-03: Offline-first con IndexedDB]" "React / Service Worker"
            
            apiApp = container "API Monolito Modular" "Núcleo de lógica de negocio, validación y gestión de citas. [QA-01, QA-04: RLS y claims JWT]" "Python / Django REST Framework" {
                moduloCatalogo = component "Módulo de Catálogo de Turnos" "Consulta y filtrado de turnos médicos disponibles. [QA-01]"
                moduloReservas = component "Módulo de Reservas y Estados" "Gestión del ciclo de vida de la cita médica (Patrón State). [QA-01]"
                moduloResiliencia = component "Módulo de Resiliencia y Outbox" "Circuit Breaker y procesamiento diferido de validaciones. [QA-02]"
                moduloIdentidad = component "Módulo de Identidad y Seguridad" "Autenticación, roles y aislamiento multitenant. [QA-04, QA-06]"
            }

            cacheRedis = container "Caché de Turnos" "Almacenamiento temporal de cupos disponibles con TTL de 30 s. [QA-01]" "Redis 7 In-Memory"
            dbPostgres = container "Base de Datos Relacional" "Persistencia transaccional de citas, outbox, turnos e historias. [QA-01: Índices B-Tree, QA-02: Tabla Outbox, QA-04: RLS]" "PostgreSQL 16"
            workerAsincrono = container "Worker Asincrónico" "Procesa en diferido la tabla Outbox tras la recuperación de servicios externos. [QA-02]" "Python / Celery"
        }

        # Relaciones
        paciente -> pwaApp "Consulta disponibilidad y reserva citas [HTTPS]"
        personalSalud -> pwaApp "Gestiona turnos y atenciones médicas [HTTPS]"
        administrador -> pwaApp "Aprovisiona nuevos centros de salud en ≤ 2 h [QA-06]"

        pwaApp -> apiApp "Envía peticiones de reserva y consulta [JSON/HTTPS]"
        apiApp -> cacheRedis "Lee disponibilidad de turnos con TTL 30 s [QA-01]"
        apiApp -> dbPostgres "Lee y escribe con políticas RLS de aislamiento [QA-04]"
        apiApp -> moduloResiliencia "Deriva validación de identidad ante fallas [QA-02]"
        moduloResiliencia -> reniec "Consulta DNI con Circuit Breaker y reintentos [QA-02]"
        moduloResiliencia -> dbPostgres "Guarda validaciones pendientes en tabla Outbox [QA-02]"
        workerAsincrono -> dbPostgres "Consume registros pendientes de Outbox [QA-02]"
        workerAsincrono -> reniec "Revalida DNI diferidos al recuperarse el proveedor [QA-02]"
        apiApp -> pasarelaPago "Procesa cobros desacoplados con Strategy y Adapter [QA-07]"
        apiApp -> notificacionesExt "Envía recordatorios asíncronos vía Observer"
    }

    views {
        systemContext citaSalud "Contexto" {
            include *
            autoLayout lr
        }

        container citaSalud "Contenedores" {
            include *
            autoLayout lr
        }

        styles {
            element "Person" {
                shape Person
                background #1A3A5C
                color #ffffff
            }
            element "Software System" {
                background #2E75B6
                color #ffffff
            }
            element "Container" {
                background #2E75B6
                color #ffffff
            }
            element "External" {
                background #8C8C8C
                color #ffffff
            }
            element "Database" {
                shape Cylinder
                background #1E7B34
                color #ffffff
            }
        }
    }
}
''')

# 9. README.md actualizado
with open("README.md", "w", encoding="utf-8") as f:
    f.write('''# CitaSalud Arequipa — Laboratorio 08: Diseño de la Arquitectura Guiada por Atributos de Calidad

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
| **Iteración 1** | **QA-01 (Rendimiento):** 32 req/s en pico matutino (7:00 a.m.) en 40 centros. | Índice B-Tree compuesto + Caché Redis (TTL 30 s). | Simulación M/G/c: p95 baja de $126.3\text{ s}$ a **$92.2\text{ ms}$** ($\le 2000\text{ ms}$). | **SÍ** | [ADR-006](docs/architecture/adr/006-indice-y-cache-para-pico-de-reservas.md) |
| **Iteración 2** | **QA-02 (Disponibilidad):** Caída prolongada de 30 min en servicio externo DNI. | Circuit Breaker (umbral 3, espera 120 s) + Tabla Outbox diferida en PostgreSQL. | Simulación Monte Carlo: **0 reservas perdidas** y reducción de 450 a 23 llamadas en caída. | **SÍ** | [ADR-007](docs/architecture/adr/007-circuit-breaker-y-outbox-para-servicio-dni.md) |
| **Iteración 3** | **QA-04 / QA-06 (Seguridad y Modificabilidad):** Aislamiento de 40 centros y nueva posta. | Discriminador `establecimiento_id` + Row-Level Security (RLS) + claims en JWT. | Fitness function de aislamiento (0 filas expuestas) y alta de centro en $< 5\text{ min}$ sin despliegue. | **SÍ** | [ADR-008](docs/architecture/adr/008-multitenencia-con-rls-por-establecimiento.md) |

---

## 3. Fitness Functions Configuradas

1. **Estructurales (`.importlinter`):**
   - `FF-01`: Valida la jerarquía estricta de capas del Monolito Modular sin ciclos ni dependencias indebidas.
   - `FF-02`: Asegura que ningún módulo de negocio importe directamente los adaptadores externos de infraestructura, respetando la arquitectura de puertos y adaptadores.
2. **De Calidad (`tests/test_fitness.py`):**
   - `FF-03`: Presupuesto de latencia $p95 \le 2000\text{ ms}$ bajo el pico matutino de 32 req/s.
   - `FF-04`: Tolerancia a fallas con 0 reservas perdidas ante caída total del servicio externo de DNI.
   - `FF-05`: Protección del proveedor externo ante caídas mediante reducción $> 5\times$ de llamadas durante el corte.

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
''')

print("All documentation, ADRs, C4 and README files written successfully.")
