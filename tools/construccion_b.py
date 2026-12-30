"""Diagramas de construcción del camino B, a partir de logos/b/logo.svg.

  python3 tools/construccion_b.py

- diagramas/b/construccion-isotipo.svg: la Y con sus tres círculos, los ejes y
  las curvas de Bézier con sus manillas (naranja: unen círculo y brazo; verde:
  suavizan la unión central).
- diagramas/b/construccion-logo.svg: el logo entre la altura de mayúsculas y la
  línea base, con el palo de la E, el de la N y el de la Y marcados.
"""
import math
import re
from pathlib import Path

MARCA = Path(__file__).resolve().parent.parent / "src/marca"
LOGO = (MARCA / "logos/b/logo.svg").read_text()

AMARILLO = "var(--b-amarillo, #fec544)"
INDIGO = "var(--b-indigo, #1e2460)"
LILA = "var(--b-neurologia, #6660ec)"
NARANJA = "var(--guia, #e0533a)"
VERDE = "var(--guia-verde, #17967f)"

caminos = re.findall(r' d="([^"]+)"', LOGO)
estilos = re.findall(r'<path style="([^"]+)"', LOGO)
Y = next(d for d, e in zip(caminos, estilos) if "logo-acento" in e)


def f(n):
    return f"{n:.2f}".rstrip("0").rstrip(".")


def segmentos(d):
    """La Y es un M seguido solo de C absolutos: [(p0, c1, c2, p1), ...]."""
    m = re.match(r"M([-\d.]+) ([-\d.]+)", d)
    actual = (float(m[1]), float(m[2]))
    salida = []
    for grupo in re.findall(r"C([^CZ]+)", d):
        n = list(map(float, grupo.split()))
        c1, c2, p1 = (n[0], n[1]), (n[2], n[3]), (n[4], n[5])
        salida.append((actual, c1, c2, p1))
        actual = p1
    return salida


def circulo(puntos):
    """Círculo por mínimos cuadrados (Kåsa)."""
    import numpy as np

    a = np.array([[x, y, 1] for x, y in puntos])
    b = np.array([-(x * x + y * y) for x, y in puntos])
    d, e, ff = np.linalg.lstsq(a, b, rcond=None)[0]
    cx, cy = -d / 2, -e / 2
    return cx, cy, math.sqrt(cx * cx + cy * cy - ff)


segs = segmentos(Y)

# Arcos de los círculos: tramos que no tocan la unión. Se agrupan en tres
# círculos por cercanía de sus puntos.
xs = [p[0] for s in segs for p in (s[0], s[3])]
ys = [p[1] for s in segs for p in (s[0], s[3])]
x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys)
# Primera pasada: los puntos extremos de la Y quedan sobre los círculos.
semillas = [(x0 + 50, y0 + 50), (x1 - 50, y0 + 50), ((x0 + x1) / 2, y1 - 50)]
grupos = [[] for _ in semillas]
for s in segs:
    for p in (s[0], s[3]):
        i = min(range(3), key=lambda k: math.dist(p, semillas[k]))
        if math.dist(p, semillas[i]) < 60:
            grupos[i].append(p)
circulos = [circulo(g) for g in grupos]
radio = sum(c[2] for c in circulos) / 3


def en_circulo(p):
    return any(abs(math.dist(p, c[:2]) - c[2]) < 1.5 for c in circulos)


arcos, naranjas, verdes = [], [], []
for s in segs:
    a, b = en_circulo(s[0]), en_circulo(s[3])
    (arcos if a and b else naranjas if a or b else verdes).append(s)
assert (len(naranjas), len(verdes)) == (6, 3), (len(naranjas), len(verdes))

# Centro de los ejes: donde la línea que va del círculo de arriba a la
# izquierda al medio de su brazo corta el eje vertical.
cx_eje = circulos[2][0]
# Las dos anclas verdes del brazo izquierdo: la de arriba y la de abajo.
verdes_izq = [p for s in verdes for p in (s[0], s[3]) if p[0] < cx_eje - 20]
medio = (sum(p[0] for p in verdes_izq) / len(verdes_izq), sum(p[1] for p in verdes_izq) / len(verdes_izq))
c0 = circulos[0]
t = (cx_eje - c0[0]) / (medio[0] - c0[0])
centro = (cx_eje, c0[1] + t * (medio[1] - c0[1]))

# --- Isotipo -----------------------------------------------------------------
m = 14
vb = (x0 - m, y0 - m, (x1 - x0) + 2 * m, (y1 - y0) + 2 * m)
lineas = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{" ".join(f(v) for v in vb)}">']
lineas.append(f'  <path style="fill:{AMARILLO}" d="{Y}"/>')
for cx, cy, _ in circulos:
    lineas.append(
        f'  <circle cx="{f(cx)}" cy="{f(cy)}" r="{f(radio)}" style="fill:none;stroke:{LILA};stroke-width:1.8"/>'
    )
for cx, cy, _ in circulos:
    lineas.append(
        f'  <line x1="{f(centro[0])}" y1="{f(centro[1])}" x2="{f(cx)}" y2="{f(cy)}" '
        f'style="stroke:{INDIGO};stroke-width:0.9;stroke-dasharray:4 3"/>'
    )
for x, y in [centro] + [c[:2] for c in circulos]:
    lineas.append(f'  <circle cx="{f(x)}" cy="{f(y)}" r="1.7" style="fill:{INDIGO}"/>')

for color, lista in ((NARANJA, naranjas), (VERDE, verdes)):
    for p0, c1, c2, p1 in lista:
        lineas.append(
            f'  <path d="M{f(p0[0])} {f(p0[1])}L{f(c1[0])} {f(c1[1])}M{f(p1[0])} {f(p1[1])}L{f(c2[0])} {f(c2[1])}" '
            f'style="fill:none;stroke:{color};stroke-width:0.45"/>'
        )
    for p0, c1, c2, p1 in lista:
        lineas.append(
            f'  <path d="M{f(p0[0])} {f(p0[1])}C{f(c1[0])} {f(c1[1])} {f(c2[0])} {f(c2[1])} {f(p1[0])} {f(p1[1])}" '
            f'style="fill:none;stroke:{color};stroke-width:1.6"/>'
        )
    for p0, c1, c2, p1 in lista:
        for x, y in (c1, c2):
            lineas.append(f'  <circle cx="{f(x)}" cy="{f(y)}" r="1.15" style="fill:#fff;stroke:{color};stroke-width:0.6"/>')
# Las anclas encima de todo; las que comparten curva naranja y verde, en verde.
anclas = {}
for color, lista in ((NARANJA, naranjas), (VERDE, verdes)):
    for s in lista:
        for p in (s[0], s[3]):
            anclas[(round(p[0], 2), round(p[1], 2))] = color
for (x, y), color in anclas.items():
    lineas.append(f'  <circle cx="{f(x)}" cy="{f(y)}" r="1.9" style="fill:#fff;stroke:{color};stroke-width:0.9"/>')
(MARCA / "diagramas/b/construccion-isotipo.svg").write_text("\n".join(lineas) + "\n</svg>\n")

# --- Logo --------------------------------------------------------------------
# Palos verticales: la E y la segunda N empiezan con su palo izquierdo.
palo_e = re.search(r"M([\d.]+) [\d.]+H([\d.]+)V", next(d for d in caminos if d.startswith("M896")))
x_e, x_e2 = float(palo_e[1]), float(palo_e[2])
ancho_palo = x_e2 - x_e
x_n = float(re.match(r"M([\d.]+)", caminos[-1])[1])
mayuscula = 80.992  # tope del palo de la E
base = 340.426  # pie del palo de la E

# Tramo recto del palo de la Y: entre las dos curvas verdes de abajo y las naranjas.
palo_y = sorted(p[0] for s in verdes for p in (s[0], s[3]) if p[1] > centro[1] + 10)
x_y, x_y2 = palo_y[0], palo_y[-1]
y_palo = max(p[1] for s in verdes for p in (s[0], s[3]))

lx0, lx1 = 73.0 - 60, 73.0 + 2073.57 + 60
vb = (lx0, 60, lx1 - lx0, 300)
lineas = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{" ".join(f(v) for v in vb)}">']
for d, e in zip(caminos, estilos):
    lineas.append(f'  <path style="fill:{AMARILLO if "logo-acento" in e else INDIGO}" d="{d}"/>')
for x in (x_e, x_n):
    lineas.append(
        f'  <rect x="{f(x)}" y="{f(mayuscula)}" width="{f(ancho_palo)}" height="{f(base - mayuscula)}" style="fill:{NARANJA}"/>'
    )
lineas.append(
    f'  <rect x="{f(x_y)}" y="{f(y_palo - 20)}" width="{f(x_y2 - x_y)}" height="40" style="fill:{NARANJA}"/>'
)
for y in (mayuscula, base):
    lineas.append(
        f'  <line x1="{f(lx0)}" y1="{f(y)}" x2="{f(lx1)}" y2="{f(y)}" style="stroke:{LILA};stroke-width:1.6;stroke-dasharray:7 5"/>'
    )
(MARCA / "diagramas/b/construccion-logo.svg").write_text("\n".join(lineas) + "\n</svg>\n")

print(f"radio {radio:.2f}, centro {centro[0]:.2f} {centro[1]:.2f}")
print(f"palo E/N {ancho_palo:.3f}, palo Y {x_y2 - x_y:.3f} ({(x_y2 - x_y) / ancho_palo:.0%})")
