"""Guardrails: qué puede hacer el agente, cuántas veces y con qué aprobación humana."""
import re
from dataclasses import dataclass, field


@dataclass
class Decision:
    permitido: bool
    motivo: str = ""


def solicitar_aprobacion_consola(args: dict, entrada_fn=input) -> bool:
    """Patrón humano en el circuito (E6): muestra la edición propuesta y exige respuesta 's' o 'n'."""
    print("\n--- APROBACIÓN HUMANA REQUERIDA (editar_archivo) ---")
    print(f"Archivo: {args.get('ruta', '')}")
    print(f"Antes : {args.get('antes', '')[:160]}")
    print(f"Después: {args.get('despues', '')[:160]}")
    while True:
        resp = entrada_fn("¿Aprobar esta edición? (s/n): ").strip().lower()
        if resp in ("s", "n"):
            return resp == "s"
        print("Respuesta inválida. Ingrese únicamente 's' o 'n'.")


@dataclass
class Politica:
    herramientas_permitidas: set = field(default_factory=lambda: {
        "listar_archivos", "leer_archivo", "buscar", "ejecutar_pruebas",
        "editar_archivo", "ver_cambios", "ejecutar_comando",
        "mapa_repo", "anotar", "leer_notas",
    })
    comandos_permitidos: tuple = (
        r"^python -m pytest\b",
        r"^radon cc\b",
        r"^lint-imports\b",
        r"^git (status|diff)\b",
    )
    rutas_protegidas: tuple = ("tests/",)
    max_pasos: int = 15
    aprobar_edicion: object = None  # función opcional: humano en el circuito (E6)

    def evaluar(self, accion: str, args: dict, paso: int) -> Decision:
        if paso > self.max_pasos:
            return Decision(False, f"Se alcanzó el máximo de {self.max_pasos} pasos")
        if accion not in self.herramientas_permitidas:
            return Decision(False, f"Herramienta no permitida: {accion}")
        if accion == "ejecutar_comando":
            cmd = args.get("comando", "")
            if not any(re.search(p, cmd) for p in self.comandos_permitidos):
                return Decision(False, f"Comando fuera de la lista permitida: {cmd!r}")
        if accion == "editar_archivo":
            ruta = args.get("ruta", "")
            if ruta.startswith(self.rutas_protegidas):
                return Decision(False, f"Ruta protegida: {ruta}")
            if self.aprobar_edicion and not self.aprobar_edicion(args):
                return Decision(False, "El revisor humano rechazó la edición")
        return Decision(True)
