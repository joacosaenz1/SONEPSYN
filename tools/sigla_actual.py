"""Redibuja en vector la sigla del logo actual de SONEPSYN.

  python3 tools/sigla_actual.py

El logo actual solo existe en PNG de baja resolución. Su sigla está compuesta en
Arial Black (una grotesca muy gruesa), con la Y en amarillo. Este script la arma
con los contornos de Arial Black y ajusta el espaciado entre letras para que la
proporción ancho/alto calce con el original (8,4 : 1). Escribe
src/marca/logos/actual/sigla.svg con los roles «texto» y «acento», y la Y sola en
src/marca/logos/actual/y.svg.
"""
import os

from fontTools.pens.boundsPen import BoundsPen
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont

FUENTE = "/System/Library/Fonts/Supplemental/Arial Black.ttf"
SALIDA = os.path.join(os.path.dirname(__file__), "..", "src", "marca", "logos", "actual", "sigla.svg")
TEXTO = "SONEPSYN"
PROPORCION = 8.40  # ancho / alto medido en el logo actual

f = TTFont(FUENTE)
cmap, gs, hmtx = f.getBestCmap(), f.getGlyphSet(), f["hmtx"]


def componer(tracking):
    x, letras, limites = 0.0, [], BoundsPen(gs)
    for car in TEXTO:
        nombre = cmap[ord(car)]
        letras.append((car, nombre, x))
        gs[nombre].draw(TransformPen(limites, (1, 0, 0, -1, x, 0)))
        x += hmtx[nombre][0] + tracking
    return letras, limites.bounds


# Busca el espaciado que da la proporción del original.
bajo, alto = -200.0, 400.0
for _ in range(40):
    medio = (bajo + alto) / 2
    _, (x0, y0, x1, y1) = componer(medio)
    if (x1 - x0) / (y1 - y0) < PROPORCION:
        bajo = medio
    else:
        alto = medio
letras, (x0, y0, x1, y1) = componer(medio)

trazos = []
for car, nombre, x in letras:
    pen = SVGPathPen(gs)
    gs[nombre].draw(TransformPen(pen, (1, 0, 0, -1, x, 0)))
    rol, color = ("acento", "var(--actual-amarillo-logo, #fede00)") if car == "Y" else ("texto", "var(--actual-tinta, #181e21)")
    trazos.append(f'  <path style="fill:var(--logo-{rol}, {color})" d="{pen.getCommands()}"/>')

svg = (
    f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{x0:.0f} {y0:.0f} {x1 - x0:.0f} {y1 - y0:.0f}">\n'
    + "\n".join(trazos)
    + "\n</svg>\n"
)
open(SALIDA, "w").write(svg)

# La Y sola, para usarla como detalle.
pen, limites = SVGPathPen(gs), BoundsPen(gs)
gs[cmap[ord("Y")]].draw(TransformPen(pen, (1, 0, 0, -1, 0, 0)))
gs[cmap[ord("Y")]].draw(TransformPen(limites, (1, 0, 0, -1, 0, 0)))
a0, b0, a1, b1 = limites.bounds
open(SALIDA.replace("sigla.svg", "y.svg"), "w").write(
    f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{a0:.0f} {b0:.0f} {a1 - a0:.0f} {b1 - b0:.0f}">\n'
    f'  <path style="fill:var(--logo-acento, var(--actual-amarillo-logo, #fede00))" d="{pen.getCommands()}"/>\n</svg>\n'
)
print(f"logos/actual/sigla.svg  espaciado {medio:.0f}/{f['head'].unitsPerEm}  proporción {(x1 - x0) / (y1 - y0):.2f}")
