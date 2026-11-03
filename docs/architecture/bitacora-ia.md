# Bitácora de Uso Responsable de la IA en el Diseño Arquitectónico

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
* **Verificación del equipo:** Se modeló la cola M/G/c en `fitness/rendimiento.py`. La simulación demostró que con un simple índice B-Tree y caché en Redis, 4 workers resuelven 32 req/s con un $p95$ de apenas $92.2	ext{ ms}$.
* **Decisión:** **Rechazada la propuesta de Kubernetes**. Se mantuvo el estilo de monolito modular del ADR-001, ahorrando sobrecostos de infraestructura y meses de reescritura innecesaria.

---

### Interacción 3: "La caché siempre mejora el rendimiento"
* **Propuesta de la IA:** Afirmó que incorporar una capa de caché Redis resolvería el problema de rendimiento sin necesidad de modificar la base de datos relacional.
* **Verificación del equipo:** Se graficó la curva de sensibilidad de aciertos de caché (`docs/diagramas/rendimiento.png`). Si la caché está fría o sufre una caída (aciertos $< 25\%$), sin el índice en base de datos el sistema colapsa con un $p95 > 20	ext{ segundos}$.
* **Decisión:** **Corregida la propuesta**. El índice en base de datos es la garantía estructural indispensable ($p95 = 192.4	ext{ ms}$ en el peor caso), y la caché se adoptó como acelerador complementario.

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
