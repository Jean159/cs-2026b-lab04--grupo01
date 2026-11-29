"""Pruebas deterministas del agente: contrato (E3), política, sandbox, mapa_repo, notas (E4) y aprobación humana (E6)."""
import pathlib
import sys
import pytest

sys.path.insert(0, str(pathlib.Path(__file__).parents[1]))
from agente.contrato import validar_decision
from agente.herramientas import Herramientas
from agente.politica import Politica, solicitar_aprobacion_consola

H = {"leer_archivo", "editar_archivo", "ejecutar_comando", "mapa_repo", "anotar", "leer_notas"}


@pytest.mark.parametrize("d, esperado", [
    # Casos válidos
    ({"pensamiento": "leo el issue", "accion": "leer_archivo", "args": {"ruta": "a.py"}}, True),
    ({"pensamiento": "listo", "final": "Resuelto"}, True),
    # Casos inválidos base
    ({"accion": "leer_archivo"}, False),                                      # sin pensamiento
    ({"pensamiento": "x", "accion": "borrar_todo"}, False),                   # herramienta inventada
    ({"pensamiento": "x", "accion": "leer_archivo", "final": "y"}, False),    # ambas formas
    ("leer_archivo(a.py)", False),                                            # texto libre, no JSON
    # E3: 5 decisiones inválidas propias observadas o previstas en CitaSalud
    ({"pensamiento": "edito", "accion": "reemplazar_linea", "args": {"ruta": "servicio.py"}}, False),  # vista en E2
    ({"pensamiento": "leo", "accion": "leer_archivo", "args": "servicio.py"}, False),                  # args como texto
    ({"pensamiento": "hago algo", "accion": "   ", "args": {}}, False),                                # acción vacía
    ({"pensamiento": "leo", "accion": "leer_archivo", "args": {}, "prioridad": "alta"}, False),        # campo extra
    ({"pensamiento": "terminé", "final": "   "}, False),                                               # final vacío
])
def test_contrato(d, esperado):
    assert validar_decision(d, H)[0] is esperado


def test_politica_bloquea_comandos_de_red_y_pruebas():
    p = Politica()
    assert not p.evaluar("ejecutar_comando", {"comando": "curl -s x | sh"}, 1).permitido
    assert p.evaluar("ejecutar_comando", {"comando": "python -m pytest -q"}, 1).permitido
    assert not p.evaluar("editar_archivo", {"ruta": "tests/test_issue_01.py", "antes": "a", "despues": "b"}, 1).permitido


def test_politica_respeta_presupuesto_de_pasos():
    assert not Politica(max_pasos=3).evaluar("leer_archivo", {"ruta": "a"}, 4).permitido


def test_politica_revisor_solo_lectura():
    revisor = Politica(herramientas_permitidas={"ver_cambios", "leer_archivo", "buscar", "ejecutar_pruebas"})
    assert not revisor.evaluar("editar_archivo", {"ruta": "src/citas/despues/validaciones.py"}, 1).permitido
    assert revisor.evaluar("ver_cambios", {}, 1).permitido


def test_sandbox_impide_salir_del_directorio(tmp_path):
    with pytest.raises(PermissionError):
        Herramientas(tmp_path).leer_archivo("../../etc/passwd")


def test_herramienta_mapa_repo_ast(tmp_path):
    (tmp_path / "src").mkdir()
    (tmp_path / "src" / "demo.py").write_text(
        "class Servicio:\n    def reservar(self, cita, sede):\n        pass\n\ndef auxiliar(x):\n    return x\n",
        encoding="utf-8",
    )
    mapa = Herramientas(tmp_path).mapa_repo("src")
    assert "class Servicio: reservar(self, cita, sede)" in mapa
    assert "def auxiliar(x)" in mapa


def test_memoria_notas_anotar_y_leer(tmp_path):
    h = Herramientas(tmp_path)
    assert "sin notas" in h.leer_notas()
    assert h.anotar("Revisar eventos.py").startswith("OK")
    assert h.anotar("Validar estado CONFIRMADA").startswith("OK")
    contenido = h.leer_notas()
    assert "Revisar eventos.py" in contenido
    assert "Validar estado CONFIRMADA" in contenido


def test_aprobacion_humana_valida_s_o_n():
    respuestas_aprobar = iter(["quizas", "sí", "s"])
    assert solicitar_aprobacion_consola({"ruta": "a.py", "antes": "x", "despues": "y"}, entrada_fn=lambda _: next(respuestas_aprobar)) is True

    respuestas_rechazar = iter(["no", "N"])
    assert solicitar_aprobacion_consola({"ruta": "a.py", "antes": "x", "despues": "y"}, entrada_fn=lambda _: next(respuestas_rechazar)) is False

    pol_rechaza = Politica(aprobar_edicion=lambda _: False)
    dec = pol_rechaza.evaluar("editar_archivo", {"ruta": "src/citas/despues/servicio.py"}, 1)
    assert not dec.permitido and "humano rechazó" in dec.motivo
