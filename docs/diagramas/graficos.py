import sys, os, pathlib
BASE_DIR = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(BASE_DIR))
sys.path.insert(0, str(BASE_DIR / 'fitness'))

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import Rectangle, FancyBboxPatch

from fitness.rendimiento import simular as sim_rend, bd_sin_indice, bd_con_indice, con_cache, CARGAS
from fitness.disponibilidad import simular as sim_disp

RED = '#C8310E'
NAVY = '#1A3A5C'
GREEN = '#1E7B34'
GRAY = '#8C8C8C'
BLUE = '#2E75B6'
ORG = '#E39B2D'

# 1. RENDIMIENTO
esc = [
    ('Sin tácticas (4 workers)', lambda l: sim_rend(l, 4, bd_sin_indice), RED),
    ('Escalar a 8 workers', lambda l: sim_rend(l, 8, bd_sin_indice), GRAY),
    ('Índice en BD', lambda l: sim_rend(l, 4, bd_con_indice), ORG),
    ('Caché Redis 85 %', lambda l: sim_rend(l, 4, con_cache(bd_sin_indice, 0.85)), BLUE),
    ('Índice + Caché', lambda l: sim_rend(l, 4, con_cache(bd_con_indice, 0.85)), GREEN)
]

fig, axs = plt.subplots(1, 2, figsize=(13.5, 4.8), gridspec_kw={'width_ratios': [1.5, 1]})
ax = axs[0]
x = np.arange(len(CARGAS))
w = 0.16

for i, (nombre, fn, c) in enumerate(esc):
    vals = [fn(lam)['p95'] for _, lam in CARGAS]
    bars = ax.bar(x + (i - 2) * w, vals, w, color=c, label=nombre)
    for b, v in zip(bars, vals):
        texto = f"{v/1000:.1f} s" if v >= 1000 else f"{v:.0f} ms"
        ax.text(b.get_x() + b.get_width() / 2, v * 1.15, texto, ha='center', fontsize=7.2, rotation=90)

ax.set_yscale('log')
ax.set_ylim(8, 300000)
ax.axhline(2000, ls='--', color='#444444', lw=1.2)
ax.text(2.45, 2400, 'QA-01: p95 ≤ 2.0 s (2000 ms)', ha='right', fontsize=9, weight='bold', color='#333333')
ax.set_xticks(x)
ax.set_xticklabels(['Normal\n4 req/s', 'Hora pico regular\n12 req/s', 'Pico matutino 7:00 a.m.\n32 req/s (8x)'], fontsize=9.5)
ax.set_ylabel('p95 del tiempo de respuesta (ms, escala logarítmica)', fontsize=10)
ax.legend(fontsize=8.5, frameon=False, ncol=2, loc='upper left')
ax.set_title('Tácticas de rendimiento frente a la carga (CitaSalud 40 centros)', fontsize=11.5, weight='bold', color=NAVY)
for s in ['top', 'right']: ax.spines[s].set_visible(False)

# Curva de sensibilidad
ax2 = axs[1]
hit_rates = np.linspace(0, 0.95, 20)
p95_solo_cache = [sim_rend(32, 4, con_cache(bd_sin_indice, h))['p95'] for h in hit_rates]
p95_indice_cache = [sim_rend(32, 4, con_cache(bd_con_indice, h))['p95'] for h in hit_rates]

ax2.plot(hit_rates * 100, p95_solo_cache, '-o', color=BLUE, ms=3.5, label='Solo Caché (sin índice)')
ax2.plot(hit_rates * 100, p95_indice_cache, '-o', color=GREEN, ms=3.5, label='Índice + Caché')
ax2.axhline(2000, ls='--', color='#444444', lw=1.2)
ax2.set_yscale('log')
ax2.set_xlabel('Tasa de aciertos de la caché en Redis (%)', fontsize=9.5)
ax2.set_ylabel('p95 (ms, log) a 32 req/s', fontsize=9.5)
ax2.set_title('Punto de sensibilidad: aciertos de la caché', fontsize=11.5, weight='bold', color=NAVY)
ax2.legend(frameon=False, fontsize=9)
for s in ['top', 'right']: ax2.spines[s].set_visible(False)

plt.tight_layout()
os.makedirs(f"{BASE_DIR}/docs/diagramas", exist_ok=True)
os.makedirs(f"{BASE_DIR}/docs/architecture/utilidad", exist_ok=True)
plt.savefig(f"{BASE_DIR}/docs/diagramas/rendimiento.png", dpi=200, bbox_inches='tight')
plt.close()
print("Generated rendimiento.png")

# 2. DISPONIBILIDAD
fig, axs = plt.subplots(1, 2, figsize=(12.5, 4.2))
nombres = ['Sin tácticas', 'Reintentos (3)', 'Reintentos + Breaker\n+ Outbox diferida']
res = [sim_disp(t) for t in ['ninguna', 'reintentos', 'breaker']]
completados = [r['completados'] / r['total'] * 100 for r in res]
perdidos = [r['perdidos'] for r in res]
llamadas_caida = [r['llamadas_en_caida'] for r in res]
colores = [RED, ORG, GREEN]

ax = axs[0]
bars = ax.bar(nombres, perdidos, color=colores, width=0.55)
for b, v, c in zip(bars, perdidos, completados):
    ax.text(b.get_x() + b.get_width() / 2, v + 8, f'{v} perdidos\n({c:.1f}% exitosos)', ha='center', fontsize=9, weight='bold')
ax.set_title('Reservas perdidas en jornada matutina (2400 solicitudes)', fontsize=11, weight='bold', color=NAVY)
ax.set_ylim(0, 420)
ax.set_ylabel('Cantidad de reservas perdidas', fontsize=9.5)
for s in ['top', 'right']: ax.spines[s].set_visible(False)

ax2 = axs[1]
bars2 = ax2.bar(nombres, llamadas_caida, color=colores, width=0.55)
for b, v in zip(bars2, llamadas_caida):
    ax2.text(b.get_x() + b.get_width() / 2, v + 8, str(v), ha='center', fontsize=10, weight='bold')
ax2.set_title('Llamadas al proveedor DNI durante su caída de 30 min', fontsize=11, weight='bold', color=NAVY)
ax2.set_ylim(0, 520)
ax2.set_ylabel('Llamadas enviadas a RENIEC caído', fontsize=9.5)
for s in ['top', 'right']: ax2.spines[s].set_visible(False)

plt.tight_layout()
plt.savefig(f"{BASE_DIR}/docs/diagramas/disponibilidad.png", dpi=200, bbox_inches='tight')
plt.close()
print("Generated disponibilidad.png")

# 3. MATRIZ DE RIESGOS (ATAM-lite)
fig, ax = plt.subplots(figsize=(8.8, 5.4))
ax.add_patch(Rectangle((2.5, 2.5), 3.4, 3.0, color='#F4CCC3', alpha=0.6, zorder=0))
ax.add_patch(Rectangle((-0.6, 0.5), 3.1, 2.0, color='#E8F5E9', alpha=0.8, zorder=0))
ax.text(5.85, 5.4, 'Zona crítica', ha='right', va='top', fontsize=9.5, color=RED, style='italic', weight='bold')
ax.text(-0.5, 0.6, 'Zona aceptable', fontsize=9.5, color=GREEN, style='italic', weight='bold')

riesgos = [
    ('R1', 'VPS único: punto único\nde falla de hardware', 3, 5),
    ('R2', 'Falla de RLS expone datos\nmédicos de otro centro', 2, 5),
    ('R3', 'Cola outbox en Redis\nsin persistencia en disco', 4, 4),
    ('R4', 'Caché muestra cupo médico\nya tomado (colisión)', 4, 3),
    ('R5', 'Proveedor externo de DNI\ncambia contrato o formato', 3, 2)
]

for cod, texto, p, i in riesgos:
    color = RED if (p * i >= 12 or i == 5) else ORG
    ax.scatter(p, i, s=950, color=color, edgecolor='white', lw=1.5, zorder=3)
    ax.text(p, i, cod, ha='center', va='center', color='white', weight='bold', fontsize=10, zorder=4)
    if cod in ['R2']:
        ax.text(p - 0.28, i, texto, va='center', ha='right', fontsize=8.5, weight='bold')
    else:
        ax.text(p + 0.28, i, texto, va='center', fontsize=8.5, weight='bold')

ax.set_xlim(-0.6, 5.9)
ax.set_ylim(0.5, 5.5)
ax.set_xticks(range(1, 6))
ax.set_yticks(range(1, 6))
ax.set_xlabel('Probabilidad (1 = muy baja … 5 = muy alta)', fontsize=10)
ax.set_ylabel('Impacto en los escenarios de calidad', fontsize=10)
ax.set_title('Matriz de probabilidad e impacto de riesgos ATAM-lite (CitaSalud)', fontsize=12, weight='bold', color=NAVY)
ax.grid(alpha=0.25, ls=':')
for s in ['top', 'right']: ax.spines[s].set_visible(False)

plt.tight_layout()
plt.savefig(f"{BASE_DIR}/docs/diagramas/riesgos.png", dpi=200, bbox_inches='tight')
plt.close()
print("Generated riesgos.png")

# 4. ARBOL DE UTILIDAD (Render gráfico con Matplotlib)
fig, ax = plt.subplots(figsize=(13.0, 7.0))
ax.axis('off')

# Dibujar nodos del árbol
def draw_node(x, y, text, bg, fg, w=0.18, h=0.08, fontsize=9.5, bold=False):
    rect = FancyBboxPatch((x - w/2, y - h/2), w, h, boxstyle="round,pad=0.015",
                          fc=bg, ec='#555555', lw=1.2, zorder=2)
    ax.add_patch(rect)
    ax.text(x, y, text, ha='center', va='center', color=fg, fontsize=fontsize,
            weight='bold' if bold else 'normal', zorder=3)

# Raiz
draw_node(0.08, 0.50, "Utilidad\nCitaSalud 2.0\n(40 Centros)", NAVY, 'white', w=0.14, h=0.12, fontsize=10, bold=True)

# Atributos
atributos = [
    (0.28, 0.83, "Rendimiento", RED),
    (0.28, 0.57, "Disponibilidad", RED),
    (0.28, 0.33, "Seguridad", RED),
    (0.28, 0.12, "Modificabilidad", RED),
]
for x, y, name, color in atributos:
    draw_node(x, y, name, color, 'white', w=0.15, h=0.07, fontsize=10, bold=True)
    ax.plot([0.15, 0.205], [0.50, y], color='#888888', lw=1.5, zorder=1)

# Refinamientos
refinamientos = [
    (0.50, 0.83, "Latencia en pico\nmatutino (7:00 a.m.)", '#F4CCC3', 'black', 0.83),
    (0.50, 0.65, "Falla del validador\nDNI externo (RENIEC)", '#F4CCC3', 'black', 0.57),
    (0.50, 0.49, "Conectividad en\npostas rurales", '#F4CCC3', 'black', 0.57),
    (0.50, 0.37, "Aislamiento entre\n40 establecimientos", '#F4CCC3', 'black', 0.33),
    (0.50, 0.25, "Confidencialidad datos\nmédicos (Ley 29733)", '#F4CCC3', 'black', 0.33),
    (0.50, 0.12, "Incorporación de\nnueva posta de salud", '#F4CCC3', 'black', 0.12),
]
for x, y, name, bg, fg, y_parent in refinamientos:
    draw_node(x, y, name, bg, fg, w=0.19, h=0.07, fontsize=8.5, bold=True)
    ax.plot([0.355, 0.405], [y_parent, y], color='#888888', lw=1.2, zorder=1)

# Hojas (Escenarios)
escenarios = [
    (0.79, 0.83, "(H,M) QA-01: 32 req/s a las 7:00 a.m. → p95 del catálogo ≤ 2.0 s", 0.83),
    (0.79, 0.65, "(H,H) QA-02: RENIEC cae 30 min → 0 reservas perdidas (outbox)", 0.65),
    (0.79, 0.49, "(M,M) QA-03: Posta rural sin señal → registro local y sincro ≤ 3 min", 0.49),
    (0.79, 0.37, "(H,M) QA-04: Usuario de centro A jamás ve citas de centro B (RLS)", 0.37),
    (0.79, 0.25, "(M,L) QA-05: Datos médicos cifrados en tránsito y reposo (Base)", 0.25),
    (0.79, 0.12, "(M,M) QA-06: Incorporar nueva posta en ≤ 2 h sin desplegar código", 0.12),
]
for x, y, name, y_parent in escenarios:
    draw_node(x, y, name, '#F7F7F7', '#222222', w=0.36, h=0.065, fontsize=8.2, bold=False)
    ax.plot([0.595, 0.61], [y_parent, y], color='#888888', lw=1.2, zorder=1)

ax.set_xlim(0, 1)
ax.set_ylim(0.02, 0.95)
ax.set_title("Árbol de Utilidad de CitaSalud Arequipa 2.0 (Escenarios Calificados)", fontsize=13, weight='bold', color=NAVY, pad=15)
plt.tight_layout()
plt.savefig(f"{BASE_DIR}/docs/diagramas/arbol.png", dpi=200, bbox_inches='tight')
plt.savefig(f"{BASE_DIR}/docs/architecture/utilidad/arbol.png", dpi=200, bbox_inches='tight')
plt.close()
print("Generated arbol.png")
