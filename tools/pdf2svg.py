"""Extrae dibujos vectoriales de una página de PDF a un SVG recortado.

Uso como herramienta para explorar un PDF:
  python3 tools/pdf2svg.py <pdf> <página> --list
  python3 tools/pdf2svg.py <pdf> <página> <índices> <salida.svg> [--pad N]

<índices> es una lista separada por comas de los dibujos de la página (ver --list),
admite rangos: 0-3,5. Para extraer los elementos de marca usa tools/extraer.py.
"""
import sys
import fitz


def fmt(v):
    return f"{v:.2f}".rstrip("0").rstrip(".")


def hexcolor(c):
    return "#%02x%02x%02x" % tuple(round(x * 255) for x in c)


def path_d(items, close):
    d, last = [], None
    for it in items:
        kind = it[0]
        if kind == "re":
            r = it[1]
            d.append(f"M{fmt(r.x0)} {fmt(r.y0)}H{fmt(r.x1)}V{fmt(r.y1)}H{fmt(r.x0)}Z")
            last = None
            continue
        if kind == "qu":
            q = it[1]
            pts = [q.ul, q.ur, q.lr, q.ll]
            d.append("M" + "L".join(f"{fmt(p.x)} {fmt(p.y)}" for p in pts) + "Z")
            last = None
            continue
        start = it[1]
        if last is None or abs(start.x - last.x) > 0.01 or abs(start.y - last.y) > 0.01:
            if d and close:
                d.append("Z")
            d.append(f"M{fmt(start.x)} {fmt(start.y)}")
        if kind == "l":
            p = it[2]
            d.append(f"L{fmt(p.x)} {fmt(p.y)}")
            last = p
        elif kind == "c":
            c1, c2, p = it[2], it[3], it[4]
            d.append(f"C{fmt(c1.x)} {fmt(c1.y)} {fmt(c2.x)} {fmt(c2.y)} {fmt(p.x)} {fmt(p.y)}")
            last = p
    if close:
        d.append("Z")
    return "".join(d)


def parse_idx(spec):
    out = []
    for part in str(spec).split(","):
        if "-" in part:
            a, b = part.split("-")
            out.extend(range(int(a), int(b) + 1))
        else:
            out.append(int(part))
    return out


def drawings(pdf, page):
    return fitz.open(pdf)[page - 1].get_drawings()


def bbox(sel, pad=0):
    box = fitz.Rect(sel[0]["rect"])
    for dr in sel[1:]:
        box |= dr["rect"]
    return fitz.Rect(box.x0 - pad, box.y0 - pad, box.x1 + pad, box.y1 + pad)


def to_svg(sel, box, paint=None):
    """paint(kind, hex, índice) devuelve el valor CSS para fill o stroke."""
    paint = paint or (lambda kind, hx, i: hx)
    paths = []
    for i, dr in enumerate(sel):
        d = path_d(dr["items"], dr.get("closePath", True) if dr.get("fill") else False)
        if dr.get("fill"):
            rule = ' fill-rule="evenodd"' if dr.get("even_odd") else ""
            paths.append(f'  <path{rule} style="fill:{paint("fill", hexcolor(dr["fill"]), i)}" d="{d}"/>')
        elif dr.get("color"):
            w = fmt(dr.get("width") or 1)
            paths.append(
                f'  <path style="fill:none;stroke:{paint("stroke", hexcolor(dr["color"]), i)};stroke-width:{w}" d="{d}"/>'
            )
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{fmt(box.x0)} {fmt(box.y0)} {fmt(box.width)} {fmt(box.height)}">\n'
        + "\n".join(paths)
        + "\n</svg>\n"
    )


def main():
    pdf, page = sys.argv[1], int(sys.argv[2])
    drs = drawings(pdf, page)
    if sys.argv[3] == "--list":
        for i, dr in enumerate(drs):
            r = dr["rect"]
            fill = hexcolor(dr["fill"]) if dr.get("fill") else "-"
            print(i, [round(v) for v in (r.x0, r.y0, r.x1, r.y1)], fill, len(dr["items"]))
        return
    sel = [drs[i] for i in parse_idx(sys.argv[3])]
    pad = float(sys.argv[sys.argv.index("--pad") + 1]) if "--pad" in sys.argv else 0
    box = bbox(sel, pad)
    open(sys.argv[4], "w").write(to_svg(sel, box))
    print(sys.argv[4], f"{box.width:.0f}x{box.height:.0f}")


if __name__ == "__main__":
    main()
