"""Interfaz intercambiable Modelo (patrón Strategy del Lab 07)."""
import json


class ModeloGrabado:
    """Reproduce decisiones grabadas en JSON; las herramientas se ejecutan de verdad."""
    def __init__(self, archivo):
        with open(archivo, encoding="utf-8") as f:
            self._decisiones = json.load(f)
        self._i = 0

    def decidir(self, historial: list) -> dict:
        d = self._decisiones[self._i]
        self._i += 1
        return d


class ModeloAnthropic:
    """Proveedor real opcional (requiere ANTHROPIC_API_KEY en variable de entorno)."""
    def __init__(self, modelo="claude-sonnet-4-5", sistema=""):
        import anthropic
        self._cliente, self._modelo, self._sistema = anthropic.Anthropic(), modelo, sistema

    def decidir(self, historial: list) -> dict:
        r = self._cliente.messages.create(
            model=self._modelo, max_tokens=1024, system=self._sistema,
            messages=historial, temperature=0,
        )
        return json.loads(r.content[0].text)


class ModeloInteractivo:
    """Sin clave de API: copia el contexto al asistente web y graba cada decisión JSON."""
    def __init__(self, grabar_en):
        self._archivo, self._decisiones = grabar_en, []

    def decidir(self, historial: list) -> dict:
        print("\n===== COPIE ESTO EN SU ASISTENTE DE IA =====")
        print(historial[0]["content"] if len(historial) == 1 else historial[-1]["content"])
        print("===== PEGUE LA RESPUESTA JSON (una línea) =====")
        bruto = input("> ")
        try:
            d = json.loads(bruto)
        except json.JSONDecodeError:
            d = bruto  # se pasa tal cual para que el contrato lo rechace (E2)
        self._decisiones.append(d)
        with open(self._archivo, "w", encoding="utf-8") as f:
            json.dump(self._decisiones, f, ensure_ascii=False, indent=2)
        return d
