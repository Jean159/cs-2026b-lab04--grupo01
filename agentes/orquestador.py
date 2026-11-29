"""Orquestador del sistema agéntico de CitaSalud Arequipa (E2, E4, E5, E6).

Uso:
  python orquestador.py                 # ejecuta todos los escenarios (E2, E4 y E5)
  python orquestador.py --modo issue02-multi --aprobar   # activa aprobación humana (E6)
"""
import argparse
import json
import pathlib
import shutil
import sys

RAIZ = pathlib.Path(__file__).parent
sys.path.insert(0, str(RAIZ))

from agente.herramientas import Herramientas
from agente.modelos import ModeloGrabado
from agente.nucleo import Agente
from agente.politica import Politica, solicitar_aprobacion_consola
from agente.traza import a_mermaid, cargar_archivos, metricas

MAX_RONDAS = 2


def preparar_sandbox():
    trabajo = RAIZ / "trabajo"
    shutil.rmtree(trabajo, ignore_errors=True)
    shutil.copytree(RAIZ / "trabajo_original", trabajo)
    (RAIZ / "trazas").mkdir(exist_ok=True)
    return Herramientas(trabajo)


def contexto_chars(agentes) -> int:
    return sum(len(json.dumps(a.historial, ensure_ascii=False)) for a in agentes)


def ejecutar_issue01(aprobar=False):
    h = preparar_sandbox()
    pol = Politica(max_pasos=12, aprobar_edicion=solicitar_aprobacion_consola if aprobar else None)
    ag = Agente(
        "agente", ModeloGrabado(RAIZ / "trayectorias" / "issue01_agente.json"), h, pol,
        f"Resuelve issues/ISSUE-01.md en CitaSalud Arequipa. Herramientas: {h.catalogo()}",
        RAIZ / "trazas" / "issue01_agente.jsonl",
    )
    res = ag.ejecutar()
    ev = cargar_archivos([RAIZ / "trazas" / "issue01_agente.jsonl"])
    (RAIZ / "trazas" / "issue01_trayectoria.mmd").write_text(a_mermaid(ev), encoding="utf-8")
    return {"resumen": res, "metricas": metricas(ev), "contexto_chars": contexto_chars([ag])}


def ejecutar_issue02_unico(aprobar=False):
    h = preparar_sandbox()
    pol = Politica(max_pasos=12, aprobar_edicion=solicitar_aprobacion_consola if aprobar else None)
    ag = Agente(
        "agente", ModeloGrabado(RAIZ / "trayectorias" / "issue02_unico.json"), h, pol,
        f"Resuelve issues/ISSUE-02.md en CitaSalud Arequipa. Herramientas: {h.catalogo()}",
        RAIZ / "trazas" / "issue02_unico.jsonl",
    )
    res = ag.ejecutar()
    ev = cargar_archivos([RAIZ / "trazas" / "issue02_unico.jsonl"])
    (RAIZ / "trazas" / "issue02_unico_trayectoria.mmd").write_text(a_mermaid(ev), encoding="utf-8")
    return {"resumen": res, "metricas": metricas(ev), "contexto_chars": contexto_chars([ag])}


def ejecutar_issue02_multi(aprobar=False):
    h = preparar_sandbox()
    planificador = Agente(
        "planificador", ModeloGrabado(RAIZ / "trayectorias" / "issue02_planificador.json"), h,
        Politica(herramientas_permitidas=set(), max_pasos=2),
        "Planifica cómo resolver issues/ISSUE-02.md en CitaSalud Arequipa.",
        RAIZ / "trazas" / "issue02_planificador.jsonl",
    )
    plan = planificador.ejecutar()
    agentes, retro = [planificador], ""
    trazas_usadas = [RAIZ / "trazas" / "issue02_planificador.jsonl"]

    for ronda in range(1, MAX_RONDAS + 1):
        suf = "" if ronda == 1 else f"_r{ronda}"
        pol_ej = Politica(max_pasos=12, aprobar_edicion=solicitar_aprobacion_consola if aprobar else None)
        ejecutor = Agente(
            "ejecutor", ModeloGrabado(RAIZ / "trayectorias" / f"issue02_ejecutor{suf}.json"), h, pol_ej,
            f"Resuelve issues/ISSUE-02.md siguiendo este plan:\n{plan}\n{retro}Herramientas: {h.catalogo()}",
            RAIZ / "trazas" / f"issue02_ejecutor{suf}.jsonl",
        )
        resumen = ejecutor.ejecutar()
        revisor = Agente(
            "revisor", ModeloGrabado(RAIZ / "trayectorias" / f"issue02_revisor{suf}.json"), h,
            Politica(herramientas_permitidas={"ver_cambios", "leer_archivo", "buscar", "ejecutar_pruebas"}, max_pasos=8),
            f"Revisa el cambio del ejecutor. Responde APROBADO... o CAMBIOS SOLICITADOS...\nResumen:\n{resumen}",
            RAIZ / "trazas" / f"issue02_revisor{suf}.jsonl",
        )
        veredicto = revisor.ejecutar()
        agentes += [ejecutor, revisor]
        trazas_usadas += [RAIZ / "trazas" / f"issue02_ejecutor{suf}.jsonl", RAIZ / "trazas" / f"issue02_revisor{suf}.jsonl"]
        if not veredicto.startswith("CAMBIOS SOLICITADOS"):
            break
        retro = f"El revisor solicitó cambios:\n{veredicto}\n"

    ev = cargar_archivos(trazas_usadas)
    (RAIZ / "trazas" / "issue02_trayectoria.mmd").write_text(a_mermaid(ev), encoding="utf-8")
    return {
        "resumen": veredicto,
        "metricas": metricas(ev),
        "contexto_chars": contexto_chars(agentes),
        "contexto_por_agente": {
            f"{a.nombre}_{i}": len(json.dumps(a.historial, ensure_ascii=False))
            for i, a in enumerate(agentes, 1)
        },
        "diff_final": h.ver_cambios(),
    }


def ejecutar_issue03(aprobar=False):
    h = preparar_sandbox()
    pol = Politica(max_pasos=12, aprobar_edicion=solicitar_aprobacion_consola if aprobar else None)
    ag = Agente(
        "agente", ModeloGrabado(RAIZ / "trayectorias" / "issue03_agente.json"), h, pol,
        f"Resuelve issues/ISSUE-03.md usando mapa_repo y memoria de notas. Herramientas: {h.catalogo()}",
        RAIZ / "trazas" / "issue03_agente.jsonl",
    )
    res = ag.ejecutar()
    ev = cargar_archivos([RAIZ / "trazas" / "issue03_agente.jsonl"])
    (RAIZ / "trazas" / "issue03_trayectoria.mmd").write_text(a_mermaid(ev), encoding="utf-8")
    return {"resumen": res, "metricas": metricas(ev), "contexto_chars": contexto_chars([ag])}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--modo", default="todos", choices=["todos", "issue01", "issue02-unico", "issue02-multi", "issue03"])
    parser.add_argument("--aprobar", action="store_true", help="Activa aprobación humana interactiva (E6)")
    args = parser.parse_args()

    resultados = {}
    if args.modo in ("todos", "issue01"):
        resultados["issue01"] = ejecutar_issue01(args.aprobar)
    if args.modo in ("todos", "issue02-unico"):
        resultados["issue02_unico"] = ejecutar_issue02_unico(args.aprobar)
    if args.modo in ("todos", "issue02-multi"):
        resultados["issue02_multi"] = ejecutar_issue02_multi(args.aprobar)
    if args.modo in ("todos", "issue03"):
        resultados["issue03"] = ejecutar_issue03(args.aprobar)

    print(json.dumps(resultados, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
