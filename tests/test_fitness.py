"""Funciones de aptitud (fitness functions) de calidad arquitectónica para CitaSalud Arequipa.

Convierten los escenarios de calidad priorizados en pruebas automatizadas ejecutables en CI:
- FF-03: Presupuesto de latencia p95 <= 2000 ms durante el pico matutino de las 7:00 a.m. (32 req/s) [QA-01].
- FF-04: Cero reservas de citas perdidas ante caídas del servicio externo de DNI (RENIEC / MINSA) [QA-02].
- FF-05: Protección del proveedor de DNI mediante Circuit Breaker reduciendo > 5x las llamadas en caída [QA-02].
"""
from fitness.rendimiento import simular as simular_rendimiento, con_cache, bd_con_indice
from fitness.disponibilidad import simular as simular_disponibilidad

PRESUPUESTO_P95_MS = 2000      # QA-01: p95 <= 2 s


def test_ff03_rendimiento_pico_matutino():
    """Verifica que con índice compuesto y caché Redis, el p95 no supere los 2000 ms a 32 req/s."""
    resultado = simular_rendimiento(lam=32, workers=4, servicio=con_cache(bd_con_indice, 0.85))
    assert resultado["p95"] <= PRESUPUESTO_P95_MS, (
        f"p95={resultado['p95']:.1f} ms excede el presupuesto de {PRESUPUESTO_P95_MS} ms"
    )


def test_ff04_cero_reservas_perdidas_ante_caida_dni():
    """Verifica que la combinación de Circuit Breaker + Outbox garantiza 0 reservas perdidas."""
    resultado = simular_disponibilidad("breaker")
    assert resultado["perdidos"] == 0, f"Se perdieron {resultado['perdidos']} reservas durante la jornada"


def test_ff05_breaker_protege_al_servicio_dni_caido():
    """Verifica que el Circuit Breaker reduce más de 5 veces las llamadas hacia el proveedor caído."""
    res_breaker = simular_disponibilidad("breaker")
    res_reintentos = simular_disponibilidad("reintentos")
    assert res_breaker["llamadas_en_caida"] < res_reintentos["llamadas_en_caida"] / 5, (
        f"Llamadas breaker={res_breaker['llamadas_en_caida']} vs reintentos={res_reintentos['llamadas_en_caida']}"
    )
