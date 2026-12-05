# Kipukit brand

![Kipukit](social/github_readme_banner_dark_1280x320.png)

Logo, lockups, social images and the logo animation of [Kipukit](https://github.com/kipukit), a monster-taming RPG framework for Godot, plus the scripts that generate them. Everything here is generated: change the scripts, not the images.

## Logo

A 10-tooth gear with four interlocking pieces in its gaps: 3 prongs on top in the gear colour, 3 at the bottom in light blue and 2 on each side in coral. Every shape is a single path of lines and circular arcs, so it stays sharp down to 16 px.

The Godot project icon of the framework repository is a copy of `logo/kipukit_logo.svg`.

## Colours

| Use | Colour |
|---|---|
| Gear and top prongs, the u of the name on light | `#2A9BA8` |
| Bottom prongs, the u of the name on dark, secondary text on dark | `#8FD3DA` |
| Side prongs, both i of the name | `#FF6B4A` |
| Dark background | `#0E2A30` |
| Light background, text on dark | `#F5EFE3` |
| Text on light | `#12343A` |
| Secondary text on light | `#2A6F78` |

## Type

[Sora](https://github.com/sora-xor/sora-font) (SIL Open Font License 1.1, see `tools/fonts/ofl.txt`): weight 800 for the name and 500 for the tagline. Each i of the name is coral, with a square dot, and the u takes the light blue of the bottom prongs (the gear blue on light backgrounds, where the light blue is too faint), so the name repeats the three colours of the logo. All text is converted to paths, so the SVGs render the same without the font installed.

## Files

| Folder | Contents |
|---|---|
| `logo/` | Logo SVG, transparent PNGs from 16 to 1024 px, `favicon.ico` |
| `lockups/` | Logo with the name: horizontal (with and without tagline), stacked and name only, for dark (`on_dark`) and light (`on_light`) backgrounds, transparent |
| `social/` | GitHub social preview (1280x640) and README banners (1280x320, dark and light), GitHub avatar (500), X header (1500x500, content kept right of the profile picture) and profile picture (400), itch.io cover (630x500) and banner (1920x480), Obsidian vault banner (1500x600) |
| `splash/` | "Made with Kipukit" boot splash (1920x1080) on the dark background. The framework sets it as the default Godot boot splash, with `application/boot_splash/bg_color` set to the same `#0E2A30`; games replace it in their project settings. |
| `animation/` | Animated SVG of the logo (CSS, respects `prefers-reduced-motion`), 1080x1080 MP4 for social posts (three 2.4 s loops) and a 480x480 GIF |

The animation: the four pieces slide out, the gear turns two teeth (72 degrees) with a small overshoot, and the pieces slide back into the gaps.

## Regenerating

Requirements: Python 3.10+, the packages in `tools/requirements.txt` (`imageio-ffmpeg` ships its own ffmpeg) and a headless Chrome (`chrome-headless-shell`, Chrome or Chromium), which renders the SVGs to PNG.

```sh
cd tools
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
export CHROME=/path/to/chrome-headless-shell
.venv/bin/python logo.py    # logo/kipukit_logo.svg
.venv/bin/python brand.py   # logo PNGs, lockups, social images (a few seconds)
.venv/bin/python anim.py    # animated SVG, MP4 and GIF (under a minute)
.venv/bin/python splash.py  # boot splash
```

After changing the logo, copy `logo/kipukit_logo.svg` over the project icon in the framework repository. After changing the splash, copy `splash/kipukit_splash_1920x1080.png` over the boot splash there.

| To change | Edit |
|---|---|
| Name or tagline | `NAME` and `TAGLINE` in `tools/brandlib.py`. File names follow the name in lower case. The letter colours are in `wordmark()` and the `accent` of each theme. |
| Colours | Logo colours at the top of `tools/logo.py`, backgrounds and text in `tools/brandlib.py` |
| Font | `FONT` and the two weights in `tools/brandlib.py` |
| Logo proportions | Radius, tooth height and width, gap and prong thickness at the top of `tools/logo.py` |
| Sizes and layouts | `main()` in `tools/brand.py` |
| Splash layout | Constants at the top of `tools/splash.py` |
| Animation timing | `SLIDE`, `DURATION`, `FPS` and `state()` in `tools/anim.py`, plus the CSS keyframes in `animated_svg()` |
