"""Pruebas unitarias del Circuit Breaker para el servicio de DNI de CitaSalud."""
from src.citas.resiliencia import (
    ProveedorIdentidad,
    ConCircuitBreakerIdentidad,
    CircuitoAbierto,
)


class ProveedorDniMock(ProveedorIdentidad):
    def __init__(self, fallar=False, timeout=False):
        self.fallar = fallar
        self.timeout = timeout
        self.llamadas = 0

    def consultar_dni(self, dni: str) -> dict:
        self.llamadas += 1
        if self.timeout:
            raise TimeoutError("Timeout conectando con RENIEC")
        if self.fallar:
            raise RuntimeError("Error 500 en RENIEC")
        return {"dni": dni, "nombres": "Juan Perez", "valido": True}


def test_circuit_breaker_flujo_normal():
    mock = ProveedorDniMock(fallar=False)
    breaker = ConCircuitBreakerIdentidad(mock, umbral_fallas=3, tiempo_espera_s=60)
    res = breaker.consultar_dni("70123456")
    assert res["valido"] is True
    assert breaker.estado == "CERRADO"
    assert mock.llamadas == 1


def test_circuit_breaker_abre_tras_3_fallas():
    mock = ProveedorDniMock(timeout=True)
    reloj_actual = [100.0]
    breaker = ConCircuitBreakerIdentidad(
        mock, umbral_fallas=3, tiempo_espera_s=60, reloj=lambda: reloj_actual[0]
    )

    for _ in range(3):
        try:
            breaker.consultar_dni("70123456")
        except TimeoutError:
            pass

    assert breaker.estado == "ABIERTO"
    assert mock.llamadas == 3

    # Falla rápida: no toca al mock
    lanzo_excepcion = False
    try:
        breaker.consultar_dni("70123456")
    except CircuitoAbierto:
        lanzo_excepcion = True

    assert lanzo_excepcion is True
    assert mock.llamadas == 3


def test_circuit_breaker_transicion_semiabierto_y_recuperacion():
    mock = ProveedorDniMock(timeout=True)
    tiempo_simulado = [100.0]
    breaker = ConCircuitBreakerIdentidad(
        mock, umbral_fallas=3, tiempo_espera_s=60, reloj=lambda: tiempo_simulado[0]
    )

    for _ in range(3):
        try:
            breaker.consultar_dni("70123456")
        except TimeoutError:
            pass

    assert breaker.estado == "ABIERTO"

    tiempo_simulado[0] += 65.0
    assert breaker.estado == "SEMIABIERTO"

    mock.timeout = False
    mock.fallar = False

    res = breaker.consultar_dni("70123456")
    assert res["valido"] is True
    assert breaker.estado == "CERRADO"
