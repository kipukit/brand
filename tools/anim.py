"""Generates the gear animation: an animated SVG, an MP4 for social posts and a GIF.

One loop (2.4 s): the four pieces slide out, the gear turns two teeth (72 degrees)
with a small overshoot, and the pieces slide back into the gaps.
"""
import shutil
import subprocess
import tempfile
from pathlib import Path

import imageio_ffmpeg
from PIL import Image

from brandlib import BRAND, NAME, PIECES, TAGLINE_WEIGHT, THEMES, WORDMARK_WEIGHT, cap_height, grid, render, svg, tagline, wordmark

OUT = BRAND / "animation"
SLIDE = 12
DURATION = 2.4
FPS = 30
DIRS = {"top": (0, -1), "bottom": (0, 1), "right": (1, 0), "left": (-1, 0)}
CAP = cap_height(WORDMARK_WEIGHT)


def _ease_out(x):
    return 1 - (1 - x) ** 4


def _ease_in_out(x):
    return 4 * x ** 3 if x < 0.5 else 1 - (-2 * x + 2) ** 3 / 2


def _ease_back(x, s=1.4):
    return 1 + (s + 1) * (x - 1) ** 3 + s * (x - 1) ** 2


def _seg(t, a, b):
    return min(1, max(0, (t - a) / (b - a)))


def state(t):
    if t < 0.16:
        d = SLIDE * _ease_out(_seg(t, 0, 0.16))
    elif t < 0.60:
        d = SLIDE
    elif t < 0.80:
        d = SLIDE * (1 - _ease_in_out(_seg(t, 0.60, 0.80)))
    else:
        d = 0
    r = 72 * _ease_back(_seg(t, 0.16, 0.58)) if t >= 0.16 else 0
    return d, r


def frame(t, x, y, size):
    d, r = state(t)
    out = f'<g transform="translate({x:.2f} {y:.2f}) scale({size / 256:.5f})">'
    for name, (dx, dy) in DIRS.items():
        c, p = PIECES[name]
        out += f'<path fill="{c}" transform="translate({dx * d:.2f} {dy * d:.2f})" d="{p}"/>'
    c, p = PIECES["gear"]
    out += f'<path fill="{c}" transform="rotate({r:.3f} 128 128)" d="{p}"/>'
    return out + "</g>"


def animated_svg():
    def kf(name, dx, dy):
        return (f"@keyframes {name}{{0%{{transform:translate(0,0);animation-timing-function:cubic-bezier(.25,1,.5,1)}}"
                f"16%,60%{{transform:translate({dx}px,{dy}px);animation-timing-function:cubic-bezier(.65,0,.35,1)}}"
                f"80%,100%{{transform:translate(0,0)}}}}")
    css = ("<style>.k{transform-box:view-box;transform-origin:128px 128px}"
           + "".join(f".{n}{{animation:{n}_k {DURATION}s infinite}}" for n in ("gear", "top", "bottom", "right", "left"))
           + "@keyframes gear_k{0%,16%{transform:rotate(0deg);animation-timing-function:cubic-bezier(.6,-.45,.3,1.5)}58%,100%{transform:rotate(72deg)}}"
           + "".join(kf(f"{n}_k", dx * SLIDE, dy * SLIDE) for n, (dx, dy) in DIRS.items())
           + "@media (prefers-reduced-motion:reduce){.k{animation:none}}</style>")
    body = css + "".join(f'<path class="k {n}" fill="{c}" d="{p}"/>' for n, (c, p) in PIECES.items())
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="256" height="256" viewBox="0 0 256 256">{body}</svg>\n'


def post(t, size):
    th = THEMES["dark"]
    ls = size * 0.50
    sw = size * 0.13
    base = size * 0.12 + ls + size * 0.07 + CAP * sw
    word, _ = wordmark(sw, size / 2, base, th["text"], anchor="middle", accent=th["accent"])
    tag, _ = tagline(sw * 0.26, size / 2, base + sw * 0.50, th["muted"], anchor="middle")
    return svg(size, size, grid(size, size, max(16, size // 30), th["grid"], th["grid_opacity"]) + frame(t, (size - ls) / 2, size * 0.12, ls) + word + tag, th["bg"])


def main():
    slug = NAME.lower()
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / f"{slug}_logo_animated.svg").write_text(animated_svg())
    frames = int(DURATION * FPS)
    tmp = Path(tempfile.mkdtemp(prefix="brand_frames_"))
    try:
        for i in range(frames):
            p = tmp / f"post_{i:03d}.svg"
            p.write_text(post(i / frames, 1080))
            render(p, 1080, 1080, tmp / f"post_{i:03d}.png")
            q = tmp / f"gif_{i:03d}.svg"
            ls = 480 * 0.86
            q.write_text(svg(480, 480, frame(i / frames, (480 - ls) / 2, (480 - ls) / 2, ls), THEMES["dark"]["bg"]))
            render(q, 480, 480, tmp / f"gif_{i:03d}.png")
        subprocess.run([imageio_ffmpeg.get_ffmpeg_exe(), "-y", "-loglevel", "error", "-stream_loop", "2", "-framerate", str(FPS),
                        "-i", str(tmp / "post_%03d.png"), "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "18",
                        "-movflags", "+faststart", str(OUT / f"{slug}_post_1080.mp4")], check=True)
        imgs = [Image.open(tmp / f"gif_{i:03d}.png").convert("RGB") for i in range(frames)]
        pal = imgs[0].quantize(colors=32, method=Image.Quantize.MEDIANCUT)
        q = [im.quantize(palette=pal, dither=Image.Dither.NONE) for im in imgs]
        q[0].save(OUT / f"{slug}_logo_480.gif", save_all=True, append_images=q[1:], duration=int(1000 / FPS), loop=0, optimize=True, disposal=1)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


if __name__ == "__main__":
    main()
