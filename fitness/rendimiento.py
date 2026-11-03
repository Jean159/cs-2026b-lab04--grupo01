"""Simulación de eventos discretos de reserva de citas en CitaSalud Arequipa.

Escenario de crecimiento (Lab 08):
Extensión a 40 establecimientos de salud de la red de Arequipa.
Pico matutino (7:00 a. m.): 8x más reservas (hasta 32 req/s).
Cola M/G/c: solicitudes de reserva atendidas por c workers en un VPS.
Compara el tiempo de respuesta (p50, p95) con distintas tácticas de rendimiento.
"""
import heapq
import random
import statistics

def simular(lam, workers, servicio, segundos=120, semilla=42):
    rnd = random.Random(semilla)
    t, llegadas = 0.0, []
    while t < segundos:
        t += rnd.expovariate(lam)
        llegadas.append(t)
    libres = [0.0] * workers
    heapq.heapify(libres)
    respuestas = []
    for a in llegadas:
        libre = heapq.heappop(libres)
        inicio = max(a, libre)
        fin = inicio + servicio(rnd)
        heapq.heappush(libres, fin)
        respuestas.append((fin - a) * 1000)
    respuestas.sort()
    p = lambda q: respuestas[int(q * (len(respuestas) - 1))]
    return {"n": len(respuestas), "p50": p(0.50), "p95": p(0.95), "media": statistics.mean(respuestas)}

def bd_sin_indice(r):
    return r.lognormvariate(-1.40, 0.40)   # ~260 ms por consulta (Full table scan en cupos)

def bd_con_indice(r):
    return r.lognormvariate(-2.50, 0.35)   # ~85 ms por consulta (B-Tree en centro, especialidad, fecha)

def con_cache(base, acierto=0.85):
    return lambda r: r.lognormvariate(-4.6, 0.3) if r.random() < acierto else base(r)

CARGAS = [
    ("normal (4 req/s)", 4),
    ("hora pico regular (12 req/s)", 12),
    ("pico matutino 7:00 a.m. (32 req/s)", 32)
]

ESCENARIOS = {
    "Sin tácticas (4 workers)":         lambda l: simular(l, 4, bd_sin_indice),
    "Escalar a 8 workers":              lambda l: simular(l, 8, bd_sin_indice),
    "Índice en BD (4 workers)":         lambda l: simular(l, 4, bd_con_indice),
    "Caché Redis 85% (4 workers)":      lambda l: simular(l, 4, con_cache(bd_sin_indice, 0.85)),
    "Índice + Caché (4 workers)":       lambda l: simular(l, 4, con_cache(bd_con_indice, 0.85)),
}

if __name__ == "__main__":
    for carga_nombre, lam in CARGAS:
        print(f"\n=== Carga: {carga_nombre} ===")
        for nombre, fn in ESCENARIOS.items():
            r = fn(lam)
            print(f"  {nombre:32s} | p50={r['p50']:7.1f} ms | p95={r['p95']:7.1f} ms | media={r['media']:7.1f} ms")
