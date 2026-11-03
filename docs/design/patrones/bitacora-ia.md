# Bitácora de IA (E7)

## Interacción 1: Prompt utilizado

> Propón una refactorización de un servicio de citas con Strategy, State,
> Observer y una capa de IA opcional, manteniendo la lógica de negocio testeable.

## Interacción 2: Respuesta adoptada

Se separaron pagos, estados, eventos y sugerencias. La IA quedó detrás de
`EstrategiaIA` y se agregaron Decorator y Chain of Responsibility.

## Interacción 3: Correcciones humanas

1. Se rechazó que la IA cambiara directamente el estado de una cita.
2. Se agregaron errores explícitos para medios desconocidos.
3. Se conservaron mensajes y tarifas de la versión anterior con pruebas de
   caracterización.

## Interacción 4: revisión de E1

Se solicitó una fixture parametrizada para ejecutar la misma red de seguridad
contra `antes.servicio` y `despues.servicio`. Se corrigió el estado inicial
para aceptar la transición `Solicitada -> Reservada`.

## Interacción 5: revisión de E5

Se pidió aislar la clasificación de especialidad. Se añadieron `ProveedorLLM`,
`MockLLM`, `ClaudeAdapter`, `ConCache` y una cadena de guardrails que bloquea
diagnósticos, recetas y medicamentos.
