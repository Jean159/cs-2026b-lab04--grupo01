import sys
from pathlib import Path
import pytest

sys.path.insert(0, str(Path(__file__).parents[1]))

from src.citas.estados import EstadoConfirmada
from src.citas.eventos import BusEventos, ObservadorLista
from src.citas.externos import ServicioNotificaciones, ServicioWhatsApp
from src.citas.ia import (ConCache, IAConContexto, IAReglas, ManejadorGuardrail,
                          ManejadorUrgente, ManejadorVacío, MockLLM)
from src.citas.pagos import (AdaptadorPasarela, FabricaAsignaciones, FabricaPagos,
                             PasarelaExterna)
from src.citas.servicio import Cita, ServicioCitas


def test_factory_strategy_y_adapter():
    assert FabricaPagos.crear("paypal").cobrar(100) == 104.0
    assert AdaptadorPasarela(PasarelaExterna()).cobrar(25) == 25


def test_state_restringe_transiciones():
    cita = Cita("Luis", "1", "luis@example.com", 50)
    cita.estado.confirmar(cita)
    assert isinstance(cita.estado, EstadoConfirmada)
    cita.estado.atender(cita)
    with pytest.raises(ValueError):
        cita.estado.cancelar(cita)


def test_observer_y_decoradores_registran_eventos():
    bus, observador = BusEventos(), ObservadorLista()
    bus.suscribir(observador)
    servicio = ServicioCitas(ServicioWhatsApp(), ServicioNotificaciones(), bus)
    servicio.agendar(Cita("Eva", "2", "eva@example.com", 20), "efectivo")
    assert servicio.llamadas == ["agendar"]
    assert {evento[0] for evento in observador.eventos} >= {
        "agendar.completado",
        "cita.reservada",
    }


def test_ia_aislada_con_decorator_y_chain():
    ia = IAConContexto(IAReglas())
    assert ia.sugerir("seguimiento") == "[Sugerencia IA] Recomendar una consulta de seguimiento."
    cadena = ManejadorUrgente(ManejadorVacío())
    assert "prioritaria" in cadena.manejar("Es urgente")
    assert "síntomas" in cadena.manejar("")


def test_asignacion_factory_selecciona_cupo():
    cita = Cita("Eva", "2", "eva@example.com", 20)
    cita.centro = "Centro Norte"
    cupos = [
        {"centro": "Centro Sur", "demora": 1, "disponible": True},
        {"centro": "Centro Norte", "demora": 3, "disponible": True},
    ]
    assert FabricaAsignaciones.crear("centro").asignar(cupos, cita) == cupos[1]


def test_ia_clasifica_y_cachea():
    proveedor = ConCache(MockLLM())
    assert proveedor.clasificar("dolor de cabeza") == "medicina general"
    assert proveedor.cache["dolor de cabeza"] == "medicina general"


def test_guardrail_bloquea_diagnosticos():
    cadena = ManejadorGuardrail(ManejadorUrgente(ManejadorVacío()))
    assert "bloqueada" in cadena.manejar("dame un diagnóstico")
