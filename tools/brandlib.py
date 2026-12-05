"""Shared settings and helpers for the brand asset generators."""
import os
import shutil
import subprocess
from pathlib import Path

from fontTools.pens.recordingPen import DecomposingRecordingPen
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont
from fontTools.varLib import instancer

import logo as LOGO

NAME = "Kipukit"
TAGLINE = "Monster-taming RPG framework for Godot"

TOOLS = Path(__file__).resolve().parent
BRAND = TOOLS.parent
FONT = str(TOOLS / "fonts" / "sora_variable.ttf")
WORDMARK_WEIGHT = 800
TAGLINE_WEIGHT = 500

TEAL = LOGO.BODY
LIGHT = LOGO.LIGHT
CORAL = LOGO.CORAL
BG_DARK = "#0E2A30"
BG_LIGHT = "#F5EFE3"
INK = "#12343A"
MUTED_ON_DARK = "#8FD3DA"
MUTED_ON_LIGHT = "#2A6F78"

THEMES = {
    "dark": dict(bg=BG_DARK, text=BG_LIGHT, accent=LIGHT, muted=MUTED_ON_DARK, grid=LIGHT, grid_opacity=0.05, faint=TEAL, faint_opacity=0.10),
    "light": dict(bg=BG_LIGHT, text=INK, accent=TEAL, muted=MUTED_ON_LIGHT, grid=TEAL, grid_opacity=0.07, faint=TEAL, faint_opacity=0.10),
}

PIECES = LOGO.pieces()


def chrome():
    exe = os.environ.get("CHROME") or shutil.which("chrome-headless-shell") or shutil.which("google-chrome") or shutil.which("chromium")
    if not exe:
        raise SystemExit("Set CHROME to a headless Chrome or chrome-headless-shell binary.")
    return exe


def render(svg_file, w, h, png, transparent=False):
    args = [chrome(), "--headless", "--no-sandbox", "--disable-gpu", "--hide-scrollbars", f"--screenshot={png}", f"--window-size={w},{h}"]
    if transparent:
        args.append("--default-background-color=00000000")
    subprocess.run(args + [Path(svg_file).resolve().as_uri()], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=True)


def svg(w, h, body, bg=None):
    rect = f'<rect width="{w}" height="{h}" fill="{bg}"/>' if bg else ""
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">{rect}{body}</svg>'


def logo(x, y, size):
    s = size / 256
    paths = "".join(f'<path fill="{c}" d="{d}"/>' for c, d in PIECES.values())
    return f'<g transform="translate({x:.2f} {y:.2f}) scale({s:.5f})">{paths}</g>'


def logo_mono(x, y, size, color, opacity=1.0):
    s = size / 256
    paths = "".join(f'<path fill="{color}" d="{d}"/>' for _, d in PIECES.values())
    return f'<g transform="translate({x:.2f} {y:.2f}) scale({s:.5f})" opacity="{opacity}">{paths}</g>'


def grid(w, h, step, color, opacity):
    lines = "".join(f'<path d="M{x} 0V{h}"/>' for x in range(0, w + 1, step))
    lines += "".join(f'<path d="M0 {y}H{w}"/>' for y in range(0, h + 1, step))
    return f'<g stroke="{color}" stroke-width="1" opacity="{opacity}">{lines}</g>'


_fonts = {}


def _font(weight):
    if weight not in _fonts:
        f = TTFont(FONT)
        if "fvar" in f:
            f = instancer.instantiateVariableFont(f, {"wght": weight})
        _fonts[weight] = f
    return _fonts[weight]


def cap_height(weight):
    f = _font(weight)
    return getattr(f["OS/2"], "sCapHeight", 0.7 * f["head"].unitsPerEm) / f["head"].unitsPerEm


def _layout(weight, text, size, x, y, tracking, coral_tittle, colors=None):
    f = _font(weight)
    gs = f.getGlyphSet()
    cmap = f.getBestCmap()
    upm = f["head"].unitsPerEm
    s = size / upm
    cx = 0.0
    parts = []
    extra = ""
    for ch in text:
        gname = cmap[ord(ch)]
        use = gname
        if coral_tittle and ch == "i" and 0x131 in cmap:
            use = cmap[0x131]
            rec = DecomposingRecordingPen(gs)
            gs[gname].draw(rec)
            contours, cur = [], []
            for op, args in rec.value:
                cur.append((op, args))
                if op in ("closePath", "endPath"):
                    contours.append(cur)
                    cur = []
            boxes = []
            for c in contours:
                pts = [p for _, a in c for p in a]
                xs = [p[0] for p in pts]
                ys = [p[1] for p in pts]
                boxes.append((min(xs), min(ys), max(xs), max(ys)))
            dot = max(boxes, key=lambda b: b[1])
            side = max(dot[2] - dot[0], dot[3] - dot[1]) * 1.05
            mx = (dot[0] + dot[2]) / 2
            my = (dot[1] + dot[3]) / 2
            extra += f'<rect x="{x + (cx + mx - side / 2) * s:.2f}" y="{y - (my + side / 2) * s:.2f}" width="{side * s:.2f}" height="{side * s:.2f}" fill="{CORAL}"/>'
        pen = SVGPathPen(gs)
        gs[use].draw(TransformPen(pen, (s, 0, 0, -s, x + cx * s, y)))
        parts.append(((colors or {}).get(ch), pen.getCommands()))
        cx += f["hmtx"][gname][0] + tracking * upm
    return parts, extra, (cx - tracking * upm) * s


def text(weight, value, size, x, y, color, tracking=0.0, coral_tittle=False, anchor="start", colors=None):
    """Text as SVG paths (no font needed to view it). Returns (svg, width); y is the baseline.

    `colors` maps a character to the fill used for every occurrence of it instead of `color`."""
    _, _, w = _layout(weight, value, size, 0, 0, tracking, coral_tittle, colors)
    if anchor == "middle":
        x -= w / 2
    elif anchor == "end":
        x -= w
    parts, extra, w = _layout(weight, value, size, x, y, tracking, coral_tittle, colors)
    out = f'<path fill="{color}" d="{" ".join(d for c, d in parts if c is None)}"/>'
    for fill in dict.fromkeys(c for c, _ in parts if c is not None):
        out += f'<path fill="{fill}" d="{" ".join(d for c, d in parts if c == fill)}"/>'
    return out + extra, w


def wordmark(size, x, y, color, anchor="start", accent=LIGHT):
    """The name with every i in coral (square tittle included) and the u in `accent`."""
    return text(WORDMARK_WEIGHT, NAME, size, x, y, color, -0.01, True, anchor, {"i": CORAL, "u": accent})


def tagline(size, x, y, color, anchor="start"):
    return text(TAGLINE_WEIGHT, TAGLINE, size, x, y, color, 0.0, False, anchor)
