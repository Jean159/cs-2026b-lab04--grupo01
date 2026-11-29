"""IA opcional aislada mediante Strategy, Decorator y Chain of Responsibility."""
from abc import ABC, abstractmethod


class EstrategiaIA(ABC):
    @abstractmethod
    def sugerir(self, contexto: str) -> str:
        raise NotImplementedError


class IAReglas(EstrategiaIA):
    def sugerir(self, contexto: str) -> str:
        return "Recomendar una consulta de seguimiento." if contexto else "Solicitar más información."


class ProveedorLLM(ABC):
    @abstractmethod
    def clasificar(self, motivo: str) -> str:
        raise NotImplementedError


class MockLLM(ProveedorLLM):
    def clasificar(self, motivo: str) -> str:
        texto = motivo.lower()
        if "dolor" in texto:
            return "medicina general"
        if "diente" in texto:
            return "odontología"
        return "medicina general"


class ClaudeAdapter(ProveedorLLM):
    def __init__(self, cliente) -> None:
        self.cliente = cliente

    def clasificar(self, motivo: str) -> str:
        return self.cliente.completar(f"Clasifica especialidad: {motivo}")


class ConCache(ProveedorLLM):
    def __init__(self, proveedor: ProveedorLLM) -> None:
        self.proveedor, self.cache = proveedor, {}

    def clasificar(self, motivo: str) -> str:
        if motivo not in self.cache:
            self.cache[motivo] = self.proveedor.clasificar(motivo)
        return self.cache[motivo]


class IAConFallback(EstrategiaIA):
    def __init__(self, principal: EstrategiaIA, respaldo: EstrategiaIA) -> None:
        self.principal, self.respaldo = principal, respaldo

    def sugerir(self, contexto: str) -> str:
        try:
            return self.principal.sugerir(contexto)
        except (RuntimeError, ValueError):
            return self.respaldo.sugerir(contexto)


class DecoradorIA(EstrategiaIA):
    def __init__(self, estrategia: EstrategiaIA) -> None:
        self.estrategia = estrategia


class IAConContexto(DecoradorIA):
    def sugerir(self, contexto: str) -> str:
        return f"[Sugerencia IA] {self.estrategia.sugerir(contexto)}"


class Manejador(ABC):
    def __init__(self, siguiente=None) -> None:
        self.siguiente = siguiente

    def continuar(self, contexto: str) -> str:
        if self.siguiente:
            return self.siguiente.manejar(contexto)
        return "No hay una sugerencia disponible."

    @abstractmethod
    def manejar(self, contexto: str) -> str:
        raise NotImplementedError


class ManejadorUrgente(Manejador):
    def manejar(self, contexto: str) -> str:
        if "urgente" in contexto.lower():
            return "Derivar inmediatamente a atención prioritaria."
        return self.continuar(contexto)


class ManejadorVacío(Manejador):
    def manejar(self, contexto: str) -> str:
        if not contexto.strip():
            return "Solicitar síntomas y disponibilidad."
        return self.continuar(contexto)


class ManejadorGuardrail(Manejador):
    PROHIBIDOS = ("diagnóstico", "receta", "medicamento")

    def manejar(self, contexto: str) -> str:
        if any(termino in contexto.lower() for termino in self.PROHIBIDOS):
            return "Respuesta bloqueada por guardrail clínico."
        return self.continuar(contexto)
