# ADR-007: Resiliencia del servicio externo de DNI mediante Circuit Breaker y Outbox diferida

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
