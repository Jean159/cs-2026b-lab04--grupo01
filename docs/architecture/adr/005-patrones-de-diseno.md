# ADR-005: Patrones de diseño para citas

## Estado

Aceptado.

## Contexto

La primera implementación concentraba pagos, notificaciones y transiciones
en condicionales. Eso dificultaba probar proveedores y agregar nuevos estados.

## Decisión

- **Strategy + Factory** seleccionan el cálculo de pago.
- **Adapter** encapsula la forma de una pasarela externa.
- **State** modela las transiciones válidas de `Cita`.
- **Observer** publica eventos sin acoplar auditoría a la operación.
- **Decorators** agregan auditoría y trazabilidad sin duplicar el servicio.
- **Chain of Responsibility** organiza sugerencias de IA por prioridad.

La IA es una capacidad opcional y aislada; nunca decide pagos, estados ni
notificaciones.

## Consecuencias

Se reducen los condicionales y cada variación tiene una unidad testeable.
A cambio, existen más clases pequeñas y se requiere conocer sus contratos.
