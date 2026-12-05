"""Generates the static brand assets: logo PNGs, lockups and social banners."""
import os

from PIL import Image

from brandlib import (BRAND, NAME, TAGLINE_WEIGHT, THEMES, WORDMARK_WEIGHT, cap_height, grid, logo, logo_mono, render, svg, tagline, wordmark)
import logo as LOGO

CAP = cap_height(WORDMARK_WEIGHT)
CAPT = cap_height(TAGLINE_WEIGHT)


def save(name, w, h, body, bg=None, transparent=False):
    p = BRAND / f"{name}.svg"
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(svg(w, h, body, bg))
    render(p, w, h, BRAND / f"{name}.png", transparent)


def decoration(w, h, theme, gear_x=None, gear_y=None, gear_size=None):
    th = THEMES[theme]
    gs = gear_size or h * 1.5
    gx = gear_x if gear_x is not None else w - gs * 0.55
    gy = gear_y if gear_y is not None else (h - gs) / 2
    return grid(w, h, 32, th["grid"], th["grid_opacity"]) + logo_mono(gx, gy, gs, th["faint"], th["faint_opacity"])


def lockup_horizontal(x, cy, h, theme, with_tagline=True):
    th = THEMES[theme]
    sw, st = h * 0.50, h * 0.13
    gap = h * 0.16 if with_tagline else 0
    block = CAP * sw + (gap + CAPT * st if with_tagline else 0)
    top = cy - block / 2
    base_w = top + CAP * sw
    base_t = base_w + gap + CAPT * st
    tx = x + h * 1.12
    word, ww = wordmark(sw, tx, base_w, th["text"], accent=th["accent"])
    out = logo(x, cy - h / 2, h) + word
    tw = 0
    if with_tagline:
        tag, tw = tagline(st, tx + sw * 0.02, base_t, th["muted"])
        out += tag
    return out, h * 1.12 + max(ww, tw)


def lockup_horizontal_centered(cx, cy, h, theme, with_tagline=True):
    _, w = lockup_horizontal(0, cy, h, theme, with_tagline)
    return lockup_horizontal(cx - w / 2, cy, h, theme, with_tagline)[0]


def lockup_stacked(cx, top, h, theme, word_size, with_tagline=True):
    th = THEMES[theme]
    st = word_size * 0.26
    out = logo(cx - h / 2, top, h)
    base_w = top + h + h * 0.16 + CAP * word_size
    word, _ = wordmark(word_size, cx, base_w, th["text"], anchor="middle", accent=th["accent"])
    out += word
    if with_tagline:
        tag, _ = tagline(st, cx, base_w + word_size * 0.42 + CAPT * st * 0.2, th["muted"], anchor="middle")
        out += tag
    return out


def banner(name, w, h, theme, size, cx=None, cy=None, **deco):
    body = decoration(w, h, theme, **deco) + lockup_horizontal_centered(cx if cx is not None else w / 2, cy if cy is not None else h / 2, size, theme)
    save(name, w, h, body, THEMES[theme]["bg"])


def avatar(name, size, theme, fraction=0.74):
    th = THEMES[theme]
    ls = size * fraction
    save(name, size, size, grid(size, size, max(16, size // 16), th["grid"], th["grid_opacity"]) + logo((size - ls) / 2, (size - ls) / 2, ls), th["bg"])


def main():
    slug = NAME.lower()
    (BRAND / "logo").mkdir(parents=True, exist_ok=True)
    (BRAND / "logo" / f"{slug}_logo.svg").write_text(LOGO.logo_svg())
    for s in (16, 32, 48, 64, 128, 256, 512, 1024):
        tmp = BRAND / "logo" / "_tmp.svg"
        tmp.write_text(svg(s, s, logo(0, 0, s)))
        render(tmp, s, s, BRAND / "logo" / f"{slug}_logo_{s}.png", True)
        tmp.unlink()
    Image.open(BRAND / "logo" / f"{slug}_logo_256.png").save(BRAND / "logo" / "favicon.ico", sizes=[(16, 16), (32, 32), (48, 48), (64, 64), (128, 128), (256, 256)])

    for theme in ("dark", "light"):
        on = f"on_{theme}"
        body, w = lockup_horizontal(20, 110, 180, theme, False)
        save(f"lockups/{slug}_horizontal_{on}", int(w + 40), 220, body, transparent=True)
        body, w = lockup_horizontal(20, 130, 200, theme, True)
        save(f"lockups/{slug}_horizontal_tagline_{on}", int(w + 40), 260, body, transparent=True)
        save(f"lockups/{slug}_stacked_{on}", 680, 440, lockup_stacked(340, 20, 240, theme, 110), transparent=True)
        word, ww = wordmark(160, 20, 20 + CAP * 160, THEMES[theme]["text"], accent=THEMES[theme]["accent"])
        save(f"lockups/{slug}_wordmark_{on}", int(ww + 40), int(CAP * 160 + 80), word, transparent=True)

    banner("social/github_social_preview_1280x640", 1280, 640, "dark", 250)
    banner("social/github_readme_banner_dark_1280x320", 1280, 320, "dark", 170)
    banner("social/github_readme_banner_light_1280x320", 1280, 320, "light", 170)
    banner("social/twitter_header_1500x500", 1500, 500, "dark", 190, cx=850, cy=220)
    banner("social/itch_banner_1920x480", 1920, 480, "dark", 250)
    banner("social/vault_banner_1500x600", 1500, 600, "dark", 220)
    avatar("social/github_avatar_500", 500, "dark")
    avatar("social/github_avatar_light_500", 500, "light")
    avatar("social/twitter_profile_400", 400, "dark", 0.70)
    save("social/itch_cover_630x500", 630, 500, decoration(630, 500, "dark", gear_x=400, gear_y=290, gear_size=440) + lockup_stacked(315, 48, 250, "dark", 84), THEMES["dark"]["bg"])


if __name__ == "__main__":
    main()
