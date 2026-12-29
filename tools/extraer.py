"""Extrae los logos y diagramas vectoriales del PDF de la propuesta a src/marca.

Uso:
  python3 tools/extraer.py [ruta al PDF]     (por defecto fuentes/propuesta-identidad.pdf)

Los colores de cada SVG quedan conectados a src/marca/tokens.json:
  - En los logos, cada pieza tiene un rol (texto, acento, cerebro…) y se pinta con
    var(--logo-<rol>, var(--<camino>-<color>, #hex)). Así el componente <Logo> puede
    cambiar la versión (negativo, una tinta…) y un cambio en tokens.json se propaga.
  - En los diagramas, cada color se reemplaza por el token del camino con el mismo hex.
Si el SVG se abre suelto, sin la hoja de estilos, se ve con el hex de respaldo.
"""
import json
import os
import sys

import fitz

sys.path.insert(0, os.path.dirname(__file__))
from pdf2svg import bbox, drawings, parse_idx, to_svg  # noqa: E402

RAIZ = os.path.join(os.path.dirname(__file__), "..", "src", "marca")
TOKENS = json.load(open(os.path.join(RAIZ, "tokens.json")))

# (salida, página, [(índice, rol, color por defecto)])
LOGOS = [
    ("logos/a/horizontal.svg", 13, [(1, "triangulo", "a-amarillo"), (2, "cerebro", "a-azul"), (3, "cruce", "a-petroleo"),
                                    (4, "texto", "a-petroleo"), (5, "acento", "a-amarillo"), (6, "descriptor", "a-petroleo")]),
    ("logos/a/horizontal-sin-descriptor.svg", 13, [(1, "triangulo", "a-amarillo"), (2, "cerebro", "a-azul"), (3, "cruce", "a-petroleo"),
                                                   (4, "texto", "a-petroleo"), (5, "acento", "a-amarillo")]),
    ("logos/a/vertical.svg", 14, [(2, "triangulo", "a-amarillo"), (3, "cerebro", "a-azul"), (4, "cruce", "a-petroleo"),
                                  (5, "texto", "a-petroleo"), (6, "acento", "a-amarillo")]),
    ("logos/a/isotipo.svg", 13, [(1, "triangulo", "a-amarillo"), (2, "cerebro", "a-azul"), (3, "cruce", "a-petroleo")]),
    ("logos/a/sigla.svg", 13, [(4, "texto", "a-petroleo"), (5, "acento", "a-amarillo")]),
    ("logos/a/isotipo-una-tinta.svg", 14, [(25, "texto", "a-petroleo")]),
    ("logos/a/horizontal-una-tinta.svg", 14, [(25, "texto", "a-petroleo"), (26, "texto", "a-petroleo"),
                                             (27, "texto", "a-petroleo"), (28, "descriptor", "a-petroleo")]),
    ("logos/a/silueta.svg", 10, [(3, "cerebro", "a-azul")]),
    ("logos/a/cerebro-circulo.svg", 10, [(5, "cerebro", "a-azul")]),
    ("logos/b/logo.svg", 19, [(1, "texto", "b-indigo"), (2, "acento", "b-amarillo")]),
    ("logos/b/isotipo.svg", 19, [(2, "acento", "b-amarillo")]),
]

# (salida, camino, página, índices, recorte opcional x0,y0,x1,y1)
DIAGRAMAS = [
    ("diagramas/a/geometria.svg", "a", 9, "4-22", (729, 165, 1368, 630)),
    ("diagramas/a/silueta-sobre-actual.svg", "a", 9, "2", (72, 210, 711, 573)),
    ("diagramas/a/centro.svg", "a", 11, "2-11", (72, 150, 882, 742)),
    ("diagramas/a/medidas.svg", "a", 12, "2-8", None),
    ("diagramas/b/construccion-isotipo.svg", "b", 20, "2-17", None),
    ("diagramas/b/construccion-logo.svg", "b", 21, "2-7", None),
]

# Formas para recortar fotos. (salida, camino, página, índice, recorte, ¿es un recorte del PDF?)
# Las que vienen de un recorte (clip) del PDF quedan en negro para usarse como máscara CSS.
FORMAS = [
    ("formas/b/rejilla.svg", "b", 26, 5, None, True),
    ("formas/b/ventana-grupos.svg", "b", 25, 1, (0, 0, 1440, 810), False),
    ("formas/b/ventana-sumate.svg", "b", 29, 9, (726, 165, 1041, 559), False),
]


def token_hex(token):
    camino, _, cid = token.partition("-")
    for c in TOKENS[camino]["colores"]:
        if c["id"] == cid:
            return c["hex"]
    raise KeyError(token)


def var_por_hex(camino, hx):
    for grupo in (camino, "comun"):
        for c in TOKENS[grupo]["colores"]:
            if c["hex"].lower() == hx.lower():
                nombre = c["id"] if grupo == "comun" else f"{camino}-{c['id']}"
                return f"var(--{nombre}, {hx})"
    return hx


def escribir(ruta, svg):
    destino = os.path.join(RAIZ, ruta)
    os.makedirs(os.path.dirname(destino), exist_ok=True)
    open(destino, "w").write(svg)
    print(ruta)


def main():
    pdf = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(__file__), "..", "fuentes", "propuesta-identidad.pdf")
    for salida, pagina, piezas in LOGOS:
        drs = drawings(pdf, pagina)
        sel = [drs[i] for i, _, _ in piezas]

        def pintar(kind, hx, i):
            _, rol, token = piezas[i]
            return f"var(--logo-{rol}, var(--{token}, {token_hex(token)}))"

        escribir(salida, to_svg(sel, bbox(sel), pintar))

    for salida, camino, pagina, idx, recorte in DIAGRAMAS:
        drs = drawings(pdf, pagina)
        sel = [drs[i] for i in parse_idx(idx)]
        box = fitz.Rect(*recorte) if recorte else bbox(sel)
        escribir(salida, to_svg(sel, box, lambda kind, hx, i: var_por_hex(camino, hx)))

    for salida, camino, pagina, i, recorte, es_recorte in FORMAS:
        dr = fitz.open(pdf)[pagina - 1].get_drawings(extended=True)[i] if es_recorte else drawings(pdf, pagina)[i]
        if es_recorte:
            dr = {**dr, "fill": (0, 0, 0), "rect": dr["scissor"], "closePath": True}
        box = fitz.Rect(*recorte) if recorte else bbox([dr])
        pintar = (lambda kind, hx, i: "#000") if es_recorte else (lambda kind, hx, i: var_por_hex(camino, hx))
        escribir(salida, to_svg([dr], box, pintar))


if __name__ == "__main__":
    main()
