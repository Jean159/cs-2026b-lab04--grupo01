"""Observabilidad: convierte trazas JSONL en diagramas Mermaid y calcula métricas reales."""
import collections
import json
import pathlib
import sys


def cargar_archivos(rutas):
    eventos = []
    for ruta in rutas:
        p = pathlib.Path(ruta)
        if p.exists():
            ronda = 2 if "_r2" in p.stem else (3 if "_r3" in p.stem else 1)
            with open(p, encoding="utf-8") as f:
                eventos += [dict(json.loads(l), ronda=ronda) for l in f]
    return eventos


def resumir(e) -> str:
    obs, acc, args = e.get("observacion", ""), e.get("accion", ""), e.get("args", {})
    if acc == "leer_archivo":
        return f"contenido de {args.get('ruta', '').split('/')[-1]}"
    if acc == "buscar":
        return "sin resultados" if "sin resultados" in obs else f"{len(obs.splitlines())} coincidencia(s)"
    if acc == "mapa_repo":
        return f"mapa AST ({len(obs.splitlines())} líneas)"
    if acc == "anotar":
        return "OK, nota guardada"
    if acc == "leer_notas":
        return f"{len(obs.splitlines())} líneas de notas"
    if acc == "ver_cambios":
        return f"diff de {len(obs.splitlines())} líneas"
    if acc == "editar_archivo" and obs.startswith("OK"):
        return "OK, archivo modificado"
    return (obs.strip().splitlines() or [""])[-1].replace(";", ",").replace("#", "N.")[:42]


def a_mermaid(eventos) -> str:
    agentes_presentes = {e["agente"] for e in eventos}
    es_multi = "revisor" in agentes_presentes or "planificador" in agentes_presentes
    alias = {"planificador": "PL", "ejecutor": "EJ", "revisor": "RV", "agente": "AG"}
    l = ["sequenceDiagram", "    autonumber", "    actor U as Humano"]
    if es_multi:
        l += [
            "    participant PL as Planificador",
            "    participant EJ as Ejecutor (actor)",
            "    participant RV as Revisor (crítico)",
        ]
    else:
        l += ["    participant AG as Agente ReAct"]
    l += [
        "    participant C as Contrato/Política",
        "    participant H as Herramientas",
    ]
    ronda_actual = 1
    for e in eventos:
        a = alias.get(e["agente"], "AG")
        if e["ronda"] != ronda_actual:
            ronda_actual = e["ronda"]
            if es_multi:
                l.append(f"    Note over EJ,RV: Ronda {ronda_actual} del bucle actor-crítico")
        if e["tipo"] == "objetivo":
            if not es_multi:
                l.append(f"    U->>{a}: objetivo del issue")
            else:
                origen = "U" if a == "PL" else ("PL" if a == "EJ" and e["ronda"] == 1 else ("RV" if a == "EJ" else "EJ"))
                etiqueta = "objetivo" if a == "PL" else ("plan" if origen == "PL" else ("cambios solicitados" if origen == "RV" else "resumen + diff"))
                l.append(f"    {origen}->>{a}: {etiqueta}")
        elif e["tipo"] == "accion":
            if e["bloqueada"]:
                etiq = "ERROR DE CONTRATO" if e.get("estado") == "CONTRATO_INVALIDO" else "BLOQUEADO"
                l += [f"    {a}-xC: {e['accion']}", f"    C--x{a}: {etiq}"]
            else:
                l += [f"    {a}->>H: {e['accion']}", f"    H-->>{a}: {resumir(e)}"]
        elif e["tipo"] == "final":
            if not es_multi:
                l.append(f"    {a}-->>U: {e['texto'].split('.')[0][:45]}")
            elif a == "RV" and not e["texto"].startswith("CAMBIOS"):
                l.append(f"    RV-->>U: {e['texto'].split('.')[0][:45]}")
    return "\n".join(l)


def metricas(eventos) -> dict:
    total_acciones = 0
    permitidas = 0
    bloqueadas_politica = 0
    rechazos_contrato = 0
    herramientas = collections.Counter()
    rondas = max((e.get("ronda", 1) for e in eventos), default=1)
    for e in eventos:
        if e["tipo"] == "accion":
            total_acciones += 1
            if e.get("estado") == "CONTRATO_INVALIDO":
                rechazos_contrato += 1
            elif e["bloqueada"]:
                bloqueadas_politica += 1
            else:
                permitidas += 1
            herramientas[e["accion"]] += 1
    return {
        "rondas": rondas,
        "acciones_totales": total_acciones,
        "permitidas": permitidas,
        "rechazos_contrato": rechazos_contrato,
        "bloqueadas_politica": bloqueadas_politica,
        "herramientas": dict(herramientas),
    }


if __name__ == "__main__":
    carpeta = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else pathlib.Path("trazas")
    escenarios = {
        "issue01": [carpeta / "issue01_agente.jsonl"],
        "issue02_unico": [carpeta / "issue02_unico.jsonl"],
        "issue02_multi": [
            carpeta / "issue02_planificador.jsonl",
            carpeta / "issue02_ejecutor.jsonl",
            carpeta / "issue02_revisor.jsonl",
            carpeta / "issue02_ejecutor_r2.jsonl",
            carpeta / "issue02_revisor_r2.jsonl",
        ],
        "issue03": [carpeta / "issue03_agente.jsonl"],
    }
    resumen = {}
    for nombre, rutas in escenarios.items():
        ev = cargar_archivos(rutas)
        if ev:
            (carpeta / f"{nombre}_trayectoria.mmd").write_text(a_mermaid(ev), encoding="utf-8")
            resumen[nombre] = metricas(ev)
    print(json.dumps(resumen, ensure_ascii=False, indent=2))
