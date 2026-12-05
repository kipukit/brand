"""Builds the Kipukit logo as plain SVG paths.

The logo is a 10-tooth gear with four interlocking pieces sitting in its gaps:
3 prongs on top (gear colour), 3 at the bottom (light blue) and 2 on each side
(coral). Every shape is a single path of straight lines and circular arcs.
"""
import math
from pathlib import Path

BODY = "#2A9BA8"
LIGHT = "#8FD3DA"
CORAL = "#FF6B4A"

CX, CY = 128, 128
R = 68
R1 = 80
W = 22
GAP = 4
T = 9
N = 10
S = 360 / N

TOP_GAPS = [-126, -90, -54]
BOTTOM_GAPS = [54, 90, 126]
RIGHT_GAPS = [-18, 18]
LEFT_GAPS = [162, 198]


def _uv(a):
    a = math.radians(a)
    return math.cos(a), math.sin(a)


def _nv(a):
    a = math.radians(a)
    return -math.sin(a), math.cos(a)


def _f(v):
    return f"{v:.2f}".rstrip("0").rstrip(".")


def _pt(p):
    return f"{_f(p[0])} {_f(p[1])}"


def _arc(r, p, sweep, large=0):
    return f"A{_f(r)} {_f(r)} 0 {large} {sweep} {_pt(p)}"


def gear_path():
    h = W / 2
    t0 = math.sqrt(R * R - h * h)
    d = ""
    teeth = [k * S for k in range(N)]
    for i, a in enumerate(teeth):
        ux, uy = _uv(a)
        nx, ny = _nv(a)
        p1 = (CX + ux * t0 - nx * h, CY + uy * t0 - ny * h)
        p2 = (CX + ux * R1 - nx * h, CY + uy * R1 - ny * h)
        p3 = (CX + ux * R1 + nx * h, CY + uy * R1 + ny * h)
        p4 = (CX + ux * t0 + nx * h, CY + uy * t0 + ny * h)
        d += (f"M{_pt(p1)}" if i == 0 else _arc(R, p1, 1)) + f"L{_pt(p2)}L{_pt(p3)}L{_pt(p4)}"
    ux, uy = _uv(teeth[0])
    nx, ny = _nv(teeth[0])
    d += _arc(R, (CX + ux * t0 - nx * h, CY + uy * t0 - ny * h), 1) + "Z"
    return d


def _edge(g, side, rho):
    a = g + side * S / 2
    ux, uy = _uv(a)
    nx, ny = _nv(a)
    off = -side * (W / 2 + GAP)
    t = math.sqrt(rho * rho - off * off)
    return (CX + ux * t + nx * off, CY + uy * t + ny * off)


def comb_path(gaps):
    r0 = R + GAP
    rb = R1 + GAP
    rt = rb + T
    g = sorted(gaps)
    n = len(g)
    d = f"M{_pt(_edge(g[0], -1, r0))}L{_pt(_edge(g[0], -1, rt))}"
    d += _arc(rt, _edge(g[-1], 1, rt), 1)
    for i in range(n - 1, -1, -1):
        d += f"L{_pt(_edge(g[i], 1, r0))}"
        d += _arc(r0, _edge(g[i], -1, r0), 0)
        if i > 0:
            d += f"L{_pt(_edge(g[i], -1, rb))}"
            d += _arc(rb, _edge(g[i - 1], 1, rb), 0)
    return d + "Z"


def pieces():
    """Named (colour, path) pairs in drawing order."""
    return {
        "top": (BODY, comb_path(TOP_GAPS)),
        "bottom": (LIGHT, comb_path(BOTTOM_GAPS)),
        "right": (CORAL, comb_path(RIGHT_GAPS)),
        "left": (CORAL, comb_path(LEFT_GAPS)),
        "gear": (BODY, gear_path()),
    }


def logo_svg():
    paths = "".join(f'  <path fill="{c}" d="{d}"/>\n' for c, d in pieces().values())
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="256" height="256" viewBox="0 0 256 256">\n{paths}</svg>\n'


if __name__ == "__main__":
    out = Path(__file__).resolve().parent.parent / "logo" / "kipukit_logo.svg"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(logo_svg())
    print(out)
