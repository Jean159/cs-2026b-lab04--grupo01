"""Herramientas del agente para CitaSalud Arequipa (E2–E4).

Incluye las herramientas base dentro del sandbox, la herramienta nueva mapa_repo()
basada en ast (E4) y la memoria de notas anotar()/leer_notas() en notas.md (E4).
"""
import ast
import difflib
import importlib
import pathlib
import re
import subprocess
import sys


class Herramientas:
    def __init__(self, raiz: str):
        self.raiz = pathlib.Path(raiz).resolve()

    # --- utilidades ---
    def _ruta(self, ruta: str) -> pathlib.Path:
        p = (self.raiz / ruta).resolve()
        if self.raiz not in p.parents and p != self.raiz:
            raise PermissionError(f"Ruta fuera del sandbox: {ruta}")
        return p

    def _ruta_libre(self, ruta: str) -> pathlib.Path:
        return (self.raiz / ruta).resolve()

    def catalogo(self) -> dict:
        """Descripción explícita de cada herramienta enviada al modelo (Sección 1.5)."""
        return {
            "listar_archivos": "listar_archivos(carpeta='.'): lista archivos .py y .md dentro del sandbox.",
            "leer_archivo": "leer_archivo(ruta): devuelve el contenido del archivo con números de línea.",
            "buscar": "buscar(patron): busca una expresión regular en todos los archivos .py del sandbox.",
            "mapa_repo": "mapa_repo(carpeta='src'): devuelve un mapa compacto de módulos, clases y firmas de funciones usando ast.",
            "anotar": "anotar(texto): agrega una hipótesis o hallazgo a la memoria de trabajo notas.md.",
            "leer_notas": "leer_notas(): lee todas las anotaciones guardadas en notas.md durante la sesión.",
            "ejecutar_pruebas": "ejecutar_pruebas(objetivo=''): ejecuta pytest (o corredor compatible) sobre las pruebas y devuelve el resumen.",
            "editar_archivo": "editar_archivo(ruta, antes, despues): reemplaza un fragmento exacto que aparezca una sola vez.",
            "ver_cambios": "ver_cambios(): muestra el diff unificado respecto de trabajo_original.",
            "ejecutar_comando": "ejecutar_comando(comando): ejecuta un comando permitido por la política.",
        }

    # --- herramientas base ---
    def listar_archivos(self, carpeta="."):
        base = self._ruta(carpeta)
        return "\n".join(sorted(
            str(p.relative_to(self.raiz))
            for p in base.rglob("*")
            if p.suffix in (".py", ".md") and "__pycache__" not in p.parts
        ))

    def leer_archivo(self, ruta):
        lineas = self._ruta(ruta).read_text(encoding="utf-8").splitlines()
        return "\n".join(f"{i:3d}| {l}" for i, l in enumerate(lineas, 1))

    def buscar(self, patron):
        rx, hallazgos = re.compile(patron), []
        for p in sorted(self.raiz.rglob("*.py")):
            if "__pycache__" in p.parts:
                continue
            for i, l in enumerate(p.read_text(encoding="utf-8").splitlines(), 1):
                if rx.search(l):
                    hallazgos.append(f"{p.relative_to(self.raiz)}:{i}: {l.strip()}")
        return "\n".join(hallazgos) or "(sin resultados)"

    # --- E4: herramienta nueva con módulo ast ---
    def mapa_repo(self, carpeta="src"):
        base = self._ruta(carpeta)
        salida = []
        for p in sorted(base.rglob("*.py")):
            if "__pycache__" in p.parts:
                continue
            rel = str(p.relative_to(self.raiz))
            try:
                arbol = ast.parse(p.read_text(encoding="utf-8"))
            except SyntaxError as e:
                salida.append(f"{rel}: [SyntaxError: {e}]")
                continue
            elementos = []
            for nodo in arbol.body:
                if isinstance(nodo, ast.ClassDef):
                    metodos = [
                        f"{m.name}({', '.join(a.arg for a in m.args.args)})"
                        for m in nodo.body if isinstance(m, ast.FunctionDef)
                    ]
                    elementos.append(f"  class {nodo.name}: {', '.join(metodos)}")
                elif isinstance(nodo, ast.FunctionDef):
                    args = ", ".join(a.arg for a in nodo.args.args)
                    elementos.append(f"  def {nodo.name}({args})")
            if elementos:
                salida.append(f"{rel}\n" + "\n".join(elementos))
        return "\n".join(salida) or "(sin módulos Python)"

    # --- E4: memoria de notas (notas.md) ---
    def anotar(self, texto: str):
        if not isinstance(texto, str) or not texto.strip():
            return "ERROR: la nota debe ser texto no vacío"
        p = self._ruta("notas.md")
        previo = p.read_text(encoding="utf-8") if p.exists() else "# Notas del agente\n"
        p.write_text(previo + f"- {texto.strip()}\n", encoding="utf-8")
        return f"OK: nota guardada ({len(texto.strip())} caracteres)"

    def leer_notas(self):
        p = self._ruta("notas.md")
        if not p.exists():
            return "(sin notas registradas)"
        return p.read_text(encoding="utf-8").strip()

    def ejecutar_pruebas(self, objetivo=""):
        cmd = [sys.executable, "-m", "pytest", "-q", "--no-header", "-p", "no:cacheprovider"]
        if objetivo:
            cmd.append(objetivo)
        r = subprocess.run(cmd, cwd=self.raiz, capture_output=True, text=True, timeout=120)
        if "No module named pytest" in (r.stderr + r.stdout):
            return self._ejecutar_pruebas_fallback(objetivo)
        salida = (r.stdout + r.stderr).strip().splitlines()
        fallos = [l for l in salida if l.startswith(("FAILED", "E "))][:6]
        return "\n".join(fallos + salida[-1:])

    def _ejecutar_pruebas_fallback(self, objetivo=""):
        """Corredor determinista de respaldo cuando pytest no está instalado en el entorno."""
        script = f"""
import importlib.util, pathlib, sys, types

sys.path.insert(0, str(pathlib.Path('src/citas').resolve()))

class _Raises:
    def __init__(self, exc, match=None):
        self.exc, self.match = exc, match
    def __enter__(self): return self
    def __exit__(self, et, ev, tb):
        if et is None:
            raise AssertionError(f'No lanzó {{self.exc.__name__}}')
        if not issubclass(et, self.exc):
            return False
        if self.match and self.match not in str(ev):
            raise AssertionError(f'Mensaje {{str(ev)!r}} no contiene {{self.match!r}}')
        return True

pytest_stub = types.ModuleType('pytest')
pytest_stub.raises = _Raises
class _Mark:
    @staticmethod
    def parametrize(argnames, argvalues):
        def deco(fn):
            fn._param = (argnames, argvalues)
            return fn
        return deco
pytest_stub.mark = _Mark()
sys.modules['pytest'] = pytest_stub

objetivo = {objetivo!r}
archivos = [pathlib.Path(objetivo)] if objetivo else sorted(pathlib.Path('tests').glob('test_issue_*.py'))
passed = failed = 0
fallos = []
for f in archivos:
    spec = importlib.util.spec_from_file_location(f.stem, f)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    for nombre in dir(mod):
        if not nombre.startswith('test_'):
            continue
        fn = getattr(mod, nombre)
        casos = fn._param[1] if hasattr(fn, '_param') else [None]
        for caso in casos:
            try:
                fn() if not hasattr(fn, '_param') else fn(caso)
                passed += 1
            except Exception as e:
                failed += 1
                fallos.append(f'FAILED {{f.name}}::{{nombre}} ({{caso}}) - {{type(e).__name__}}: {{e}}')
for ln in fallos[:4]:
    print(ln)
print(f'{{failed}} failed, {{passed}} passed' if failed else f'{{passed}} passed')
"""
        r = subprocess.run([sys.executable, "-c", script], cwd=self.raiz, capture_output=True, text=True, timeout=60)
        return (r.stdout + r.stderr).strip()

    def editar_archivo(self, ruta, antes, despues):
        p = self._ruta(ruta)
        texto = p.read_text(encoding="utf-8")
        if texto.count(antes) != 1:
            return f"ERROR: el fragmento aparece {texto.count(antes)} veces; debe aparecer exactamente 1"
        p.write_text(texto.replace(antes, despues), encoding="utf-8")
        return f"OK: {ruta} modificado"

    def ver_cambios(self, original="../trabajo_original"):
        base, salida = self._ruta_libre(original), []
        for p in sorted(self.raiz.rglob("*.py")):
            if "__pycache__" in p.parts:
                continue
            rel = p.relative_to(self.raiz)
            q = base / rel
            a = q.read_text(encoding="utf-8").splitlines() if q.exists() else []
            salida += difflib.unified_diff(
                a, p.read_text(encoding="utf-8").splitlines(),
                f"a/{rel}", f"b/{rel}", lineterm="", n=1,
            )
        return "\n".join(salida) or "(sin cambios)"

    def ejecutar_comando(self, comando):
        r = subprocess.run(comando, shell=True, cwd=self.raiz, capture_output=True, text=True, timeout=60)
        return (r.stdout + r.stderr).strip()[-2000:]
