# Métricas antes/después (E6)

Las métricas se obtienen con `radon cc -s src` y `radon raw src`. Ejecutar
los comandos en la raíz del proyecto después de instalar `radon`.

| Medición | Antes (`antes/servicio.py`) | Después (`servicio.py`) |
|---|---:|---:|
| Complejidad ciclomática del método principal | 7 (B) | 1 (A) |
| SLOC del módulo | 35 | 49 |

La SLOC aumenta por la separación explícita de responsabilidades; la
complejidad del flujo principal disminuye y las variaciones son extensibles.
El umbral objetivo del método crítico refactorizado es `<= 3`; el resultado
observado es 1. La medición se realizó con radon 6.0.1.
