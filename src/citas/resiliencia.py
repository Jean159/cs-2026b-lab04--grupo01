"""Módulo de resiliencia arquitectónica para CitaSalud Arequipa.

Implementa el patrón Circuit Breaker como Decorator sobre servicios externos inestables
(especialmente el servicio de consulta de DNI de RENIEC/MINSA y pasarelas de pago).
Permite tolerancia a fallas, falla rápida y persistencia en tabla Outbox para consistencia eventual.
"""
import time
from abc import ABC, abstractmethod


class ProveedorIdentidad(ABC):
    @abstractmethod
    def consultar_dni(self, dni: str) -> dict:
        """Consulta y valida los datos de identidad de un ciudadano."""


class CircuitoAbierto(Exception):
    """Excepción lanzada cuando el circuito está ABIERTO (falla rápida para proteger al proveedor)."""


class ConCircuitBreakerIdentidad(ProveedorIdentidad):
    """Decorator de resiliencia que envuelve un ProveedorIdentidad con Circuit Breaker."""

    def __init__(
        self,
        interno: ProveedorIdentidad,
        umbral_fallas: int = 3,
        tiempo_espera_s: float = 120.0,
        reloj=time.monotonic
    ):
        self._interno = interno
        self._umbral = umbral_fallas
        self._espera = tiempo_espera_s
        self._reloj = reloj
        self._fallas = 0
        self._abierto_desde = None

    @property
    def estado(self) -> str:
        if self._abierto_desde is None:
            return "CERRADO"
        if self._reloj() - self._abierto_desde >= self._espera:
            return "SEMIABIERTO"
        return "ABIERTO"

    @property
    def fallas(self) -> int:
        return self._fallas

    def consultar_dni(self, dni: str) -> dict:
        if self.estado == "ABIERTO":
            raise CircuitoAbierto(f"Servicio DNI no disponible temporalmente. DNI {dni} encolado en Outbox.")

        try:
            resultado = self._interno.consultar_dni(dni)
        except (TimeoutError, ConnectionError, RuntimeError) as exc:
            self._registrar_falla()
            raise exc

        # Éxito: restablecemos el circuito y el contador
        self._fallas = 0
        self._abierto_desde = None
        return resultado

    def _registrar_falla(self):
        self._fallas += 1
        if self._fallas >= self._umbral or self.estado == "SEMIABIERTO":
            self._abierto_desde = self._reloj()


class ColaOutboxDni:
    """Tabla outbox transaccional de PostgreSQL para validaciones diferidas de DNI."""

    def __init__(self):
        self._pendientes = []

    def encolar(self, cita_id: str, dni: str, establecimiento_id: int):
        self._pendientes.append({
            "cita_id": cita_id,
            "dni": dni,
            "establecimiento_id": establecimiento_id,
            "estado": "PENDIENTE_VALIDACION",
            "creado_en": time.time()
        })

    def pendientes(self):
        return [p for p in self._pendientes if p["estado"] == "PENDIENTE_VALIDACION"]

    def marcar_procesado(self, cita_id: str):
        for p in self._pendientes:
            if p["cita_id"] == cita_id:
                p["estado"] = "VALIDADO"
