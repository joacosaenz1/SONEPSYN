"""Genera las exploraciones de isotipo del camino A en src/marca/logos/a/opciones.

Uso:
  python3 tools/opciones_a.py

Todas parten de las mismas tres piezas del isotipo del camino A: la silueta del
cerebro (logos/a/silueta.svg), el triángulo equilátero y el círculo central. Se
usan las proporciones de la lámina «Un solo centro para las tres piezas»: el
centro del círculo está en la mitad del cerebro y sobre el borde del triángulo,
y el alto del triángulo equivale a 7 radios del círculo.
Los colores usan los tokens del camino A, igual que los logos extraídos.
"""
import json
import os
import re

RAIZ = os.path.join(os.path.dirname(__file__), "..", "src", "marca", "logos", "a")
SILUETA = re.search(r' d="([^"]+)"', open(os.path.join(RAIZ, "silueta.svg")).read()).group(1)
TOKENS = {c["id"]: c["hex"] for c in json.load(open(os.path.join(RAIZ, "..", "..", "tokens.json")))["a"]["colores"]}

# Geometría en el sistema de coordenadas de la silueta (x 430–620, y 312–432).
CX, CY = 525.3, 378.9            # centro común
ALTO = 177.5                     # alto del triángulo
R = ALTO / 7                     # radio del círculo
TRI = [(CX, CY - ALTO / 2), (CX + ALTO * 0.866, CY), (CX, CY + ALTO / 2)]


def c(rol, token):
    return f"var(--logo-{rol}, var(--a-{token}, {TOKENS[token]}))"


def relleno(rol, token, radio=10):
    """Relleno con esquinas redondeadas: un trazo del mismo color con unión redonda."""
    col = c(rol, token)
    return f"fill:{col};stroke:{col};stroke-width:{radio};stroke-linejoin:round"


def pts(p):
    return " ".join(f"{x:.1f},{y:.1f}" for x, y in p)


def tri(cx, cy, alto):
    return [(cx, cy - alto / 2), (cx + alto * 0.866, cy), (cx, cy + alto / 2)]


def cerebro(estilo, transform="", attrs=""):
    t = f' transform="{transform}"' if transform else ""
    return f'<path{t}{attrs} style="{estilo}" d="{SILUETA}"/>'


def escala(s, ox, oy):
    """Escala la silueta respecto de su centro (525, 372) y la mueve a (ox, oy)."""
    return f"translate({ox:.1f} {oy:.1f}) scale({s}) translate(-525 -372)"


OPCIONES = [
    {
        "id": "a1-contorno",
        "nombre": "Contorno",
        "idea": "Las tres piezas en un solo trazo. Liviano, técnico y fácil de bordar o grabar.",
        "viewBox": "418 282 274 194",
        "svg": [
            f'<polygon points="{pts(TRI)}" style="fill:none;stroke:{c("triangulo", "amarillo")};stroke-width:9;stroke-linejoin:round"/>',
            cerebro(f'fill:none;stroke:{c("cerebro", "azul")};stroke-width:9;stroke-linejoin:round'),
            f'<circle cx="{CX}" cy="{CY}" r="{R:.1f}" style="fill:none;stroke:{c("cruce", "petroleo")};stroke-width:9"/>',
        ],
    },
    {
        "id": "a2-medio-cerebro",
        "nombre": "Medio cerebro, media flecha",
        "idea": "La mitad izquierda es cerebro y la derecha es dirección. Se lee de izquierda a derecha, como el nombre.",
        "viewBox": "422 286 266 186",
        "defs": f'<clipPath id="a2-mitad"><rect x="400" y="250" width="{CX - 400:.1f}" height="260"/></clipPath>',
        "svg": [
            cerebro(f'fill:{c("cerebro", "azul")}', attrs=' clip-path="url(#a2-mitad)"'),
            f'<polygon points="{pts(TRI)}" style="{relleno("triangulo", "amarillo")}"/>',
            f'<circle cx="{CX}" cy="{CY}" r="{R:.1f}" style="fill:{c("cruce", "petroleo")}"/>',
        ],
    },
    {
        "id": "a3-flecha-recortada",
        "nombre": "Flecha recortada",
        "idea": "El triángulo deja de ser una pieza aparte y se vuelve un vacío dentro del cerebro. Funciona a una tinta sin perder nada.",
        "viewBox": "424 306 202 132",
        "defs": (
            '<mask id="a3-hueco" maskUnits="userSpaceOnUse" x="400" y="280" width="260" height="180">'
            '<rect x="400" y="280" width="260" height="180" fill="#fff"/>'
            f'<polygon points="{pts(tri(497, 372, 86))}" fill="#000"/></mask>'
        ),
        "svg": [
            cerebro(f'fill:{c("cerebro", "azul")}', attrs=' mask="url(#a3-hueco)"'),
        ],
    },
    {
        "id": "a4-cerebro-en-triangulo",
        "nombre": "Cerebro dentro de la flecha",
        "idea": "El triángulo pasa a ser el contenedor. El amarillo domina y la forma es más compacta para íconos y avatares.",
        "viewBox": "432 242 276 316",
        "svg": [
            f'<polygon points="{pts(tri(440, 400, 300))}" style="{relleno("triangulo", "amarillo")}"/>',
            cerebro(f'fill:{c("cerebro", "petroleo")}', escala(0.9, 527, 402)),
            f'<circle cx="527" cy="{402 + 0.9 * (CY - 372):.1f}" r="{R * 0.9:.1f}" style="fill:{c("triangulo", "amarillo")}"/>',
        ],
    },
    {
        "id": "a5-mirada",
        "nombre": "Mirada",
        "idea": "Sin el cerebro: solo el triángulo y el círculo. Es la versión más reducida y se reconoce incluso en 16 px.",
        "viewBox": "468 282 224 194",
        "svg": [
            f'<polygon points="{pts(TRI)}" style="{relleno("triangulo", "amarillo")}"/>',
            f'<circle cx="{CX}" cy="{CY}" r="{R * 2:.1f}" style="fill:{c("cerebro", "azul")}"/>',
            f'<circle cx="{CX}" cy="{CY}" r="{R * 0.8:.1f}" style="fill:{c("cruce", "petroleo")}"/>',
        ],
    },
    {
        "id": "a6-tres-capas",
        "nombre": "Tres especialidades",
        "idea": "Tres cerebros superpuestos, uno por especialidad, que avanzan juntos en la misma dirección.",
        "viewBox": "404 282 290 212",
        "svg": [
            f'<polygon points="{pts(TRI)}" style="{relleno("triangulo", "amarillo")}"/>',
            cerebro(f'fill:{c("neurocirugia", "neurocirugia")};stroke:var(--logo-filete, #fff);stroke-width:5', "translate(18 12)"),
            cerebro(f'fill:{c("psiquiatria", "psiquiatria")};stroke:var(--logo-filete, #fff);stroke-width:5', "translate(0 0)"),
            cerebro(f'fill:{c("neurologia", "neurologia")};stroke:var(--logo-filete, #fff);stroke-width:5', "translate(-18 -12)"),
        ],
    },
    {
        "id": "a7-sello",
        "nombre": "Sello",
        "idea": "El isotipo dentro de un círculo, con el cerebro en blanco. Pensado para perfiles, credenciales y certificados.",
        "viewBox": "390 237 300 300",
        "defs": '<clipPath id="a7-circulo"><circle cx="540" cy="387" r="150"/></clipPath>',
        "svg": [
            f'<circle cx="540" cy="387" r="150" style="fill:{c("fondo", "petroleo")}"/>',
            f'<g clip-path="url(#a7-circulo)"><polygon points="{pts(tri(525, 387, 230))}" style="{relleno("triangulo", "amarillo")}"/></g>',
            cerebro("fill:var(--logo-cerebro, #ffffff)", escala(0.92, 500, 380)),
            f'<circle cx="500" cy="{380 + 0.92 * (CY - 372):.1f}" r="{R * 0.92:.1f}" style="fill:{c("cruce", "petroleo")}"/>',
        ],
    },
    {
        "id": "a8-neuroimagen",
        "nombre": "Neuroimagen",
        "idea": "El cerebro dibujado con líneas, como un corte de resonancia. Habla de ciencia y tecnología.",
        "viewBox": "422 282 270 194",
        "defs": f'<clipPath id="a8-cerebro"><path d="{SILUETA}"/></clipPath>',
        "svg": [
            f'<polygon points="{pts(TRI)}" style="{relleno("triangulo", "amarillo")}"/>',
            '<g clip-path="url(#a8-cerebro)">'
            + "".join(
                f'<rect x="420" y="{y}" width="210" height="7" style="fill:{c("cerebro", "azul")}"/>'
                for y in range(310, 436, 12)
            )
            + "</g>",
            f'<circle cx="{CX}" cy="{CY}" r="{R:.1f}" style="fill:{c("cruce", "petroleo")}"/>',
        ],
    },
]


def main():
    destino = os.path.join(RAIZ, "opciones")
    os.makedirs(destino, exist_ok=True)
    indice = []
    for op in OPCIONES:
        defs = f"<defs>{op['defs']}</defs>\n  " if op.get("defs") else ""
        svg = (
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{op["viewBox"]}">\n  {defs}'
            + "\n  ".join(op["svg"])
            + "\n</svg>\n"
        )
        open(os.path.join(destino, f"{op['id']}.svg"), "w").write(svg)
        indice.append({k: op[k] for k in ("id", "nombre", "idea")})
        print(op["id"])
    json.dump(indice, open(os.path.join(destino, "opciones.json"), "w"), ensure_ascii=False, indent=2)


if __name__ == "__main__":
    main()
