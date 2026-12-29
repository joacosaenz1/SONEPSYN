"""Importa un SVG exportado desde Illustrator al formato de src/marca.

  python3 tools/importar_svg.py <archivo.svg> <ruta destino> [opciones]

  <ruta destino>  sin extensión, relativa a src/marca. Ej: logos/a/alternativas/a-cerebro-y

Opciones:
  --roles "#FDC544=triangulo,#565CA6=cerebro"   colores que pasan a ser roles del logo
  --roles-texto "#FDC544=acento,#020203=texto"  lo mismo, pero solo para el texto
  --negativo "cerebro=#c4c1ff,cruce=#565ca6"     colores de esos roles en la versión negativa
  --sin-texto                                    omite los textos (para sacar solo el isotipo)

Qué hace:
  - Pasa las clases de Illustrator (.st0, .st1…) a estilos en línea, para que no
    choquen entre archivos cuando se insertan varios en la misma página.
  - Convierte los textos en trazos con las tipografías del proyecto (Baloo 2, Figtree),
    así el SVG se ve igual en cualquier lado.
  - Recorta el viewBox al dibujo.
  - Conecta cada color con su token de tokens.json (o con el rol indicado).
"""
import json
import os
import re
import sys
import xml.etree.ElementTree as ET

from fontTools.pens.boundsPen import BoundsPen
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.svgLib.path import parse_path
from fontTools.ttLib import TTFont
from fontTools.varLib import instancer

RAIZ = os.path.join(os.path.dirname(__file__), "..")
MARCA = os.path.join(RAIZ, "src", "marca")
TOKENS = json.load(open(os.path.join(MARCA, "tokens.json")))
NS = "{http://www.w3.org/2000/svg}"

FUENTES = {
    "baloo": ("@fontsource-variable/baloo-2/files/baloo-2-latin-wght-normal.woff2", "@fontsource-variable/baloo-2/files/baloo-2-latin-ext-wght-normal.woff2"),
    "figtree": ("@fontsource-variable/figtree/files/figtree-latin-wght-normal.woff2", "@fontsource-variable/figtree/files/figtree-latin-ext-wght-normal.woff2"),
}
PESOS = {"thin": 100, "extralight": 200, "light": 300, "regular": 400, "medium": 500, "semibold": 600, "bold": 700, "extrabold": 800}
_cache = {}


def fuente(familia):
    nombre = familia.lower().replace("'", "").replace('"', "")
    clave = next((k for k in FUENTES if k in nombre), None)
    if not clave:
        raise SystemExit(f"No conozco la tipografía «{familia}». Agrégala a FUENTES en {__file__}.")
    peso = next((v for k, v in sorted(PESOS.items(), key=lambda kv: -len(kv[0])) if k in nombre.replace("-", "")), 400)
    if (clave, peso) not in _cache:
        fuentes = []
        for archivo in FUENTES[clave]:
            f = TTFont(os.path.join(RAIZ, "node_modules", archivo))
            fuentes.append(instancer.instantiateVariableFont(f, {"wght": peso}))
        _cache[(clave, peso)] = fuentes
    return _cache[(clave, peso)]


def glifo(fuentes, caracter):
    for f in fuentes:
        nombre = f.getBestCmap().get(ord(caracter))
        if nombre:
            return f, nombre
    raise SystemExit(f"La tipografía no tiene el carácter «{caracter}».")


def estilos(raiz):
    reglas = {}
    for st in raiz.iter(f"{NS}style"):
        for sel, cuerpo in re.findall(r"\.([\w-]+)\s*\{([^}]*)\}", st.text or ""):
            reglas[sel] = dict(
                (k.strip(), v.strip()) for k, v in (p.split(":", 1) for p in cuerpo.split(";") if ":" in p)
            )
    return reglas


def props(el, reglas, heredado=None):
    p = dict(heredado or {})
    for c in (el.get("class") or "").split():
        p.update(reglas.get(c, {}))
    for k in ("fill", "font-family", "font-size"):
        if el.get(k):
            p[k] = el.get(k)
    if el.get("style"):
        p.update(dict((k.strip(), v.strip()) for k, v in (x.split(":", 1) for x in el.get("style").split(";") if ":" in x)))
    return p


def matriz(t):
    if not t:
        return (1, 0, 0, 1, 0, 0)
    m = re.match(r"matrix\(([^)]+)\)", t)
    if m:
        return tuple(float(v) for v in re.split(r"[\s,]+", m.group(1).strip()))
    m = re.match(r"translate\(([^)]+)\)", t)
    if m:
        v = [float(x) for x in re.split(r"[\s,]+", m.group(1).strip())]
        return (1, 0, 0, 1, v[0], v[1] if len(v) > 1 else 0)
    raise SystemExit(f"Transformación no soportada: {t}")


def componer(a, b):
    """a ∘ b (aplica b y luego a)."""
    return (
        a[0] * b[0] + a[2] * b[1], a[1] * b[0] + a[3] * b[1],
        a[0] * b[2] + a[2] * b[3], a[1] * b[2] + a[3] * b[3],
        a[0] * b[4] + a[2] * b[5] + a[4], a[1] * b[4] + a[3] * b[5] + a[5],
    )


def forma_a_d(el):
    tag = el.tag.replace(NS, "")
    g = lambda k: float(el.get(k, 0))
    if tag == "path":
        return el.get("d")
    if tag in ("polygon", "polyline"):
        pts = re.split(r"[\s,]+", el.get("points").strip())
        pares = [f"{pts[i]} {pts[i + 1]}" for i in range(0, len(pts) - 1, 2)]
        return "M" + "L".join(pares) + ("Z" if tag == "polygon" else "")
    if tag == "rect":
        x, y, w, h = g("x"), g("y"), g("width"), g("height")
        return f"M{x} {y}H{x + w}V{y + h}H{x}Z"
    if tag in ("circle", "ellipse"):
        cx, cy = g("cx"), g("cy")
        rx = g("r") if tag == "circle" else g("rx")
        ry = g("r") if tag == "circle" else g("ry")
        return f"M{cx - rx} {cy}A{rx} {ry} 0 1 0 {cx + rx} {cy}A{rx} {ry} 0 1 0 {cx - rx} {cy}Z"
    return None


def pintar(hx, rol):
    hx = hx.lower()
    token = None
    for camino in ("a", "b", "actual"):
        for c in TOKENS[camino]["colores"]:
            if c["hex"].lower() == hx:
                token = f"--{camino}-{c['id']}"
                break
        if token:
            break
    base = f"var({token}, {hx})" if token else hx
    return f"var(--logo-{rol}, {base})" if rol else base


def lista(arg):
    return dict(p.split("=") for p in arg.split(",")) if arg else {}


def main():
    args = sys.argv[1:]
    opcion = lambda n: args[args.index(n) + 1] if n in args else ""
    entrada, destino = args[0], args[1]
    roles = {k.lower(): v for k, v in lista(opcion("--roles")).items()}
    roles_texto = {k.lower(): v for k, v in lista(opcion("--roles-texto")).items()}
    negativo = lista(opcion("--negativo"))

    raiz = ET.parse(entrada).getroot()
    reglas = estilos(raiz)
    salida, limites = [], BoundsPen(None)

    def agregar(d, fill, rol_por_hex, transform=(1, 0, 0, 1, 0, 0)):
        if not fill or fill == "none":
            return
        parse_path(d, TransformPen(limites, transform))
        rol = rol_por_hex.get(fill.lower())
        salida.append(f'  <path style="fill:{pintar(fill, rol)}" d="{" ".join(d.split())}"/>')

    def recorrer(el, heredado, t):
        tag = el.tag.replace(NS, "")
        if tag in ("style", "defs", "title", "desc"):
            return
        p = props(el, reglas, heredado)
        t = componer(t, matriz(el.get("transform")))
        if tag == "text":
            if "--sin-texto" not in args:
                texto(el, p, t)
            return
        d = forma_a_d(el)
        if d:
            if t != (1, 0, 0, 1, 0, 0):
                pen = SVGPathPen(None)
                parse_path(d, TransformPen(pen, t))
                d = pen.getCommands()
            agregar(d, p.get("fill", "#000"), roles)
        for hijo in el:
            recorrer(hijo, p, t)

    def texto(el, p_texto, t):
        x = y = 0.0
        partes = [(el, p_texto)] if (el.text or "").strip() else []
        partes += [(ts, props(ts, reglas, p_texto)) for ts in el.iter(f"{NS}tspan")]
        for nodo, p in partes:
            if nodo.get("x") is not None:
                x = float(nodo.get("x"))
            if nodo.get("y") is not None:
                y = float(nodo.get("y"))
            fuentes = fuente(p.get("font-family", ""))
            tam = float(re.sub(r"[^\d.]", "", p.get("font-size", "16")))
            for car in nodo.text or "":
                f, nombre = glifo(fuentes, car)
                escala = tam / f["head"].unitsPerEm
                pen = SVGPathPen(f.getGlyphSet())
                tg = componer(t, (escala, 0, 0, -escala, x, y))
                f.getGlyphSet()[nombre].draw(TransformPen(pen, tg))
                d = pen.getCommands()
                if d:
                    agregar(d, p.get("fill", "#000"), {**roles, **roles_texto})
                x += f["hmtx"][nombre][0] * escala

    recorrer(raiz, {}, (1, 0, 0, 1, 0, 0))
    x0, y0, x1, y1 = limites.bounds
    estilo_raiz = ";".join(f"--neg-{k}:{v}" for k, v in negativo.items())
    estilo_raiz = f' style="{estilo_raiz}"' if estilo_raiz else ""
    svg = (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{x0:.2f} {y0:.2f} {x1 - x0:.2f} {y1 - y0:.2f}"{estilo_raiz}>\n'
        + "\n".join(salida)
        + "\n</svg>\n"
    )
    ruta = os.path.join(MARCA, destino + ".svg")
    os.makedirs(os.path.dirname(ruta), exist_ok=True)
    open(ruta, "w").write(svg)
    print(f"{destino}.svg  {x1 - x0:.0f} × {y1 - y0:.0f}  {len(salida)} trazos")


if __name__ == "__main__":
    main()
