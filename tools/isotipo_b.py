"""Dibuja el isotipo del camino B (la neurona en la Y) a partir de su construcción.

  python3 -I tools/isotipo_b.py

Todo se mide en «palos»: el ancho del palo de la N y de la E del logo. GROSOR es el ancho
del brazo de la Y en palos. Con 1 el brazo es igual al palo, que es como venía del PDF;
al ojo se veía muy pesado, sobre todo por los círculos de los extremos, y por eso
quedó en 0,8. El radio de las curvas cambia junto con el grosor, y la Y conserva su
alto (el de las mayúsculas) alargando los brazos. CIRCULO es el radio de los círculos de
los extremos medido en grosores: en el PDF era 1 (el diámetro, dos brazos), y al
adelgazar el brazo se agrandaron un poco para que la neurona no pierda sus terminaciones.

Reescribe el isotipo, la Y del logo, las dos láminas de construcción y el favicon.
Al final imprime dónde quedan los centros de los círculos, para las animaciones
(IsotipoVivo y DeTresAUno). Ojo: `npm run extraer` vuelve a dejar la Y del PDF, así que
después de extraer hay que correr este script otra vez.
"""
import math
import re
from pathlib import Path

GROSOR = 0.8
CIRCULO = 1.1

RAIZ = Path(__file__).resolve().parent.parent
MARCA = RAIZ / "src" / "marca"

# Medidas de la construcción original (diagramas/b/construccion-isotipo del PDF), en palos.
ALTO = 6.0851  # alto total de la Y: el alto de las mayúsculas
ANGULO = math.radians(32.47)  # inclinación de los brazos de arriba sobre la horizontal
BRAZO_ARRIBA = 2.7685  # del centro al centro de un círculo de arriba, con grosor 1
BRAZO_ABAJO = 2.5984  # del centro al centro del círculo de abajo, con grosor 1
CURVA_SALIDA = 0.8475  # radio de las curvas entre el brazo y el círculo, por grosor
CURVA_CENTRO = 0.6780  # radio de las curvas del centro, por grosor


def suma(*vs):
    return (sum(v[0] for v in vs), sum(v[1] for v in vs))


def por(k, v):
    return (k * v[0], k * v[1])


def punto(v, w):
    return v[0] * w[0] + v[1] * w[1]


def geometria(g=GROSOR, circulo=CIRCULO):
    """Círculos y tangentes de la Y, con el centro en (0, 0) y el eje y hacia abajo."""
    radio = circulo * g
    salida = CURVA_SALIDA * g
    centro = CURVA_CENTRO * g
    medio = g / 2
    # Los brazos crecen para que la Y conserve su alto.
    k = (ALTO - 2 * radio) / (BRAZO_ABAJO + BRAZO_ARRIBA * math.sin(ANGULO))
    c, s = math.cos(ANGULO), math.sin(ANGULO)
    # En orden de ángulo creciente (en pantalla, sentido horario): abajo, izquierda, derecha.
    direcciones = [((0.0, 1.0), BRAZO_ABAJO), ((-c, -s), BRAZO_ARRIBA), ((c, -s), BRAZO_ARRIBA)]
    brazos = []
    for u, largo in direcciones:
        n = (-u[1], u[0])
        p = por(k * largo, u)
        t = math.sqrt((radio + salida) ** 2 - (medio + salida) ** 2)
        curvas = {}
        for lado in (-1, 1):
            f = suma(p, por(-t, u), por(lado * (medio + salida), n))
            curvas[lado] = {
                "centro": f,
                "en_circulo": suma(p, por(radio / (radio + salida), suma(f, por(-1, p)))),
                "en_brazo": suma(p, por(-t, u), por(lado * medio, n)),
            }
        brazos.append({"u": u, "n": n, "p": p, "salida": curvas})
    centros = []
    for i, a in enumerate(brazos):
        b = brazos[(i + 1) % 3]
        bis = suma(a["u"], b["u"])
        largo = math.hypot(*bis)
        bis = por(1 / largo, bis)
        mitad = math.acos(max(-1, min(1, punto(a["u"], b["u"])))) / 2
        gc = por((medio + centro) / math.sin(mitad), bis)
        centros.append({
            "centro": gc,
            "en_a": suma(por(punto(gc, a["u"]), a["u"]), por(medio, a["n"])),
            "en_b": suma(por(punto(gc, b["u"]), b["u"]), por(-medio, b["n"])),
        })
        # El tramo recto del brazo tiene que existir, si no las curvas se pisan.
        for tramo in (punto(gc, a["u"]) - punto(a["salida"][1]["en_brazo"], a["u"]),
                      punto(gc, b["u"]) - punto(b["salida"][-1]["en_brazo"], b["u"])):
            assert tramo < 0, "Las curvas del centro y de salida se cruzan: baja los radios."
    ancho = brazos[2]["p"][0] + radio
    return {
        "g": g, "radio": radio, "salida": salida, "curva_centro": centro, "brazos": brazos, "centros": centros,
        "caja": (-ancho, brazos[1]["p"][1] - radio, ancho, brazos[0]["p"][1] + radio),
    }


def centro_optico(geo):
    """Altura (fracción del alto, desde arriba) del centro del círculo que pasa por los
    centros de los tres círculos. Sirve para centrar la Y dentro de un círculo o un cuadrado."""
    (bx, by), (lx, ly) = geo["brazos"][0]["p"], geo["brazos"][1]["p"]
    c = (lx ** 2 + ly ** 2 - by ** 2) / (2 * (ly - by))
    x0, y0, x1, y1 = geo["caja"]
    return (c - y0) / (y1 - y0)


def arco(o, r, a, b, horario):
    """Banderas de un arco SVG de a a b sobre el círculo (o, r)."""
    ang = lambda q: math.atan2(q[1] - o[1], q[0] - o[0])
    delta = (ang(b) - ang(a)) % (2 * math.pi) if horario else (ang(a) - ang(b)) % (2 * math.pi)
    return f"{int(delta > math.pi)} {int(horario)}"


class Colocacion:
    """Lleva la Y de palos a las coordenadas de un SVG: arriba, centro en x y alto."""

    def __init__(self, geo, arriba, cx, alto):
        x0, y0, x1, y1 = geo["caja"]
        self.k = alto / (y1 - y0)
        self.dx = cx
        self.dy = arriba - y0 * self.k

    def p(self, q):
        return (q[0] * self.k + self.dx, q[1] * self.k + self.dy)

    def l(self, d):
        return d * self.k

    def f(self, q):
        x, y = self.p(q)
        return f"{x:.2f} {y:.2f}"


def trazado(geo, col):
    r, rs, rc = col.l(geo["radio"]), col.l(geo["salida"]), col.l(geo["curva_centro"])
    partes = []
    brazos, centros = geo["brazos"], geo["centros"]
    for i, b in enumerate(brazos):
        antes = centros[(i - 1) % 3]
        izq, der = b["salida"][-1], b["salida"][1]
        if i == 0:
            partes.append(f"M{col.f(antes['en_b'])}")
        partes.append(f"L{col.f(izq['en_brazo'])}")
        partes.append(f"A{rs:.2f} {rs:.2f} 0 {arco(izq['centro'], 1, izq['en_brazo'], izq['en_circulo'], False)} {col.f(izq['en_circulo'])}")
        partes.append(f"A{r:.2f} {r:.2f} 0 {arco(b['p'], 1, izq['en_circulo'], der['en_circulo'], True)} {col.f(der['en_circulo'])}")
        partes.append(f"A{rs:.2f} {rs:.2f} 0 {arco(der['centro'], 1, der['en_circulo'], der['en_brazo'], False)} {col.f(der['en_brazo'])}")
        c = centros[i]
        partes.append(f"L{col.f(c['en_a'])}")
        partes.append(f"A{rc:.2f} {rc:.2f} 0 {arco(c['centro'], 1, c['en_a'], c['en_b'], False)} {col.f(c['en_b'])}")
    return "".join(partes) + "Z"


def circulo(col, o, r):
    x, y = col.p(o)
    r = col.l(r)
    return f"M{x + r:.2f} {y:.2f}A{r:.2f} {r:.2f} 0 1 1 {x - r:.2f} {y:.2f}A{r:.2f} {r:.2f} 0 1 1 {x + r:.2f} {y:.2f}Z"


def reemplazar_y(texto, d):
    nuevo, n = re.subn(r'(<path style="fill:var\(--(?:logo-acento, var\(--)?b-amarillo[^"]*" d=")[^"]*(")', lambda m: m.group(1) + d + m.group(2), texto)
    assert n == 1, "No encontré la Y amarilla"
    return nuevo


def caja_en(geo, col):
    x0, y0, x1, y1 = geo["caja"]
    a, b = col.p((x0, y0)), col.p((x1, y1))
    return a[0], a[1], b[0] - a[0], b[1] - a[1]


def main():
    geo = geometria()

    # Isotipo solo. Su caja es la de la Y del logo, para que coincidan.
    col = Colocacion(geo, arriba=340.47, cx=1024.275, alto=130.13)
    x, y, w, h = caja_en(geo, col)
    acento = "fill:var(--logo-acento, var(--b-amarillo, #fec544))"
    (MARCA / "logos/b/isotipo.svg").write_text(
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{x:.2f} {y:.2f} {w:.2f} {h:.2f}">\n'
        f'  <path style="{acento}" d="{trazado(geo, col)}"/>\n</svg>\n'
    )

    # La Y dentro del logo.
    ruta = MARCA / "logos/b/logo.svg"
    ruta.write_text(reemplazar_y(ruta.read_text(), trazado(geo, col)))

    # Construcción del isotipo: la Y, sus círculos y los ejes.
    col = Colocacion(geo, arriba=216.0, cx=440.13, alto=477.31)
    trazo = 2.92
    circulos = [("--b-neurologia, #6660ec", b["p"], geo["radio"]) for b in geo["brazos"]]
    for b in geo["brazos"]:
        circulos += [("--guia, #e0533a", b["salida"][lado]["centro"], geo["salida"]) for lado in (-1, 1)]
    circulos += [("--guia-verde, #17967f", c["centro"], geo["curva_centro"]) for c in geo["centros"]]
    extremos = [(col.p(o), col.l(r)) for _, o, r in circulos]
    x0 = min(p[0] - r for p, r in extremos)
    y0 = min(p[1] - r for p, r in extremos)
    x1 = max(p[0] + r for p, r in extremos)
    y1 = max(p[1] + r for p, r in extremos)
    lineas = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{x0:.2f} {y0:.2f} {x1 - x0:.2f} {y1 - y0:.2f}">',
              f'  <path style="fill:var(--b-amarillo, #fec544)" d="{trazado(geo, col)}"/>']
    for color, o, r in circulos:
        lineas.append(f'  <path style="fill:none;stroke:var({color});stroke-width:{trazo}" d="{circulo(col, o, r)}"/>')
    cx, cy = col.p((0, 0))
    for b in geo["brazos"]:
        px, py = col.p(b["p"])
        lineas.append(f'  <path style="fill:none;stroke:var(--b-indigo, #1e2460);stroke-width:2.13;stroke-dasharray:9.3 6.2" '
                      f'd="M{cx:.2f} {cy:.2f}L{px:.2f} {py:.2f}"/>')
    (MARCA / "diagramas/b/construccion-isotipo.svg").write_text("\n".join(lineas) + "\n</svg>\n")

    # Construcción del logo: la Y y la marca roja del grosor en su brazo de abajo.
    col = Colocacion(geo, arriba=302.36, cx=1066.075, alto=147.84)
    ruta = MARCA / "diagramas/b/construccion-logo.svg"
    texto = reemplazar_y(ruta.read_text(), trazado(geo, col))
    abajo = geo["brazos"][0]
    # Cubre el tramo recto: de donde termina la curva del centro a donde empieza la de salida.
    xa, ya = col.p(abajo["salida"][1]["en_brazo"])
    xb, yb = col.p(geo["centros"][0]["en_a"])
    xb = 2 * col.p((0, 0))[0] - xa
    marca = f'<path style="fill:var(--guia, #e0533a)" d="M{min(xa, xb):.2f} {yb:.2f}H{max(xa, xb):.2f}V{ya:.2f}H{min(xa, xb):.2f}Z"/>'
    texto, n = re.subn(r'<path style="fill:var\(--guia, #e0533a\)" d="M10[0-9.]+ [0-9.]+H[^"]*"/>', marca, texto)
    assert n == 1, "No encontré la marca roja del brazo de la Y"
    ruta.write_text(texto)

    # Favicon: la Y en amarillo sobre índigo.
    # Centrada por el centro de sus tres círculos (centro_optico), no por su caja.
    alto = 40
    col = Colocacion(geo, arriba=32 - centro_optico(geo) * alto, cx=32, alto=alto)
    (RAIZ / "public/favicon.svg").write_text(
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64"><rect width="64" height="64" rx="14" fill="#1e2460"/>'
        f'<path fill="#fec544" d="{trazado(geo, col)}"/></svg>\n'
    )

    # Para las animaciones: centros y diámetro de los círculos, con la Y de alto 1 y su
    # caja empezando en (0, 0).
    x0, y0, x1, y1 = geo["caja"]
    alto = y1 - y0
    print(f"centro óptico al {centro_optico(geo):.3f} del alto: para centrar, bajar {0.5 - centro_optico(geo):.3f} del alto")
    print(f"grosor {GROSOR}, círculo {CIRCULO}: ancho/alto {(x1 - x0) / alto:.4f}, diámetro del círculo {2 * geo['radio'] / alto:.4f} del alto")
    for nombre, b in zip(("psiquiatria", "neurologia", "neurocirugia"), geo["brazos"]):
        print(f"  {nombre}: x {(b['p'][0] - x0) / alto:.4f}  y {(b['p'][1] - y0) / alto:.4f}")


if __name__ == "__main__":
    main()
