# Iteración 2 de ADD: Disponibilidad ante Caídas del Servicio de DNI (QA-02)

## 1. Paso 1: Revisar entradas
- **Escenario:** El servicio externo de validación de identidad (RENIEC / MINSA) se cae con frecuencia y sufre alta latencia durante las mañanas.
- **Patrones previos (Lab 07):** Arquitectura de puertos y adaptadores; patrón Decorator implementado sobre servicios externos (agendas y LLM).

## 2. Paso 2: Elegir el objetivo de la iteración
- **Escenario priorizado:** **QA-02 (H, H)**: *"Durante la jornada matutina de atención (8 horas), si el servicio externo de consulta de DNI sufre timeouts intermitentes (10%) y una caída total prolongada de 30 minutos, se debe garantizar 0 reservas de citas perdidas y reducir las llamadas al proveedor caído en al menos 80%."*

## 3. Paso 3: Elegir partes del sistema a refinar
- Adaptador del servicio externo de DNI (`src/citas/resiliencia.py` y `src/citas/externos.py`).
- Flujo de confirmación de reserva en `src/citas/despues/servicio.py`.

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
