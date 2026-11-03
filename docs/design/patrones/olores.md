# Olores detectados y decisiones (E1)

## Olores detectados con `radon cc`

1. **Condicionales anidados según el estado de la cita**: State encapsula
   transiciones y prohíbe las inválidas.
2. **Variabilidad de canales de notificación, horarios y asignación**:
   Strategy/Adapter permiten intercambiar criterios y proveedores.
3. **Auditoría y WhatsApp mezclados directamente**: Observer desacopla
   consumidores de los eventos de reserva y cancelación.
4. **Fábrica propuesta como Singleton**: se rechazó porque introduce estado
   global no testeable; la Factory actual es stateless y crea instancias.

## Decisiones

Se conservaron los mensajes y resultados de la versión ingenua mediante
pruebas de caracterización. Los cambios se limitaron a separar variaciones
con Strategy/Factory, aislar proveedores con Adapter y representar el ciclo
de vida con State.
