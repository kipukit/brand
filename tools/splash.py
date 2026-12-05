"""Generates the "Made with" boot splash that the framework sets as the default Godot boot splash."""
from brandlib import BG_DARK, BG_LIGHT, BRAND, MUTED_ON_DARK, NAME, TAGLINE_WEIGHT, WORDMARK_WEIGHT, LIGHT, cap_height, logo, render, svg, text, wordmark

W, H = 1920, 1080
LOGO_SIZE = 300
WORD_SIZE = 150
LABEL_SIZE = 34
LOGO_TOP = 330


def made_with():
    cap = cap_height(WORDMARK_WEIGHT)
    label, _ = text(TAGLINE_WEIGHT, "M A D E   W I T H", LABEL_SIZE, W / 2, LOGO_TOP - 56, MUTED_ON_DARK, anchor="middle")
    word, _ = wordmark(WORD_SIZE, W / 2, LOGO_TOP + LOGO_SIZE + 70 + cap * WORD_SIZE, BG_LIGHT, anchor="middle", accent=LIGHT)
    return svg(W, H, label + logo(W / 2 - LOGO_SIZE / 2, LOGO_TOP, LOGO_SIZE) + word, BG_DARK)


def main():
    out = BRAND / "splash"
    out.mkdir(parents=True, exist_ok=True)
    name = f"{NAME.lower()}_splash_{W}x{H}"
    (out / f"{name}.svg").write_text(made_with())
    render(out / f"{name}.svg", W, H, out / f"{name}.png")


if __name__ == "__main__":
    main()
