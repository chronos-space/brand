"""Build every generated file in this repo from its sources.

    python3 scripts/build.py

Sources (edit these):
  logo/svg/chronos-wordmark-red.svg, logo/svg/chronos-mark-red.svg
  colours/colours.json
  fonts/*.woff2
  the template designs, in TEMPLATES below

Generated (don't edit by hand; they're overwritten):
  logo/svg/*-white.svg, *-black.svg; logo/png/; logo/icons/
  colours/colours.css
  templates/*.svg, templates/*.png

Needs: rsvg-convert (librsvg), and Python 3 with Pillow, fontTools and brotli.
"""

import io
import json
import os
import re
import subprocess
import tempfile
from pathlib import Path

from fontTools.ttLib import TTFont
from fontTools.varLib import instancer
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
LOGO = ROOT / "logo"
COLOURS = json.loads((ROOT / "colours" / "colours.json").read_text())
C = {k: v["hex"] for k, v in COLOURS["colours"].items()}
RED = C["logo-red"]


def write(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text)


# Fonts: rsvg-convert can't read WOFF2 or pick weights of a variable font, so
# the previews use static TTF copies in a temporary folder.
def font_env(tmp):
    ttf = Path(tmp) / "fonts"
    ttf.mkdir()
    mono = TTFont(ROOT / "fonts" / "dm-mono-400-latin.woff2")
    mono.flavor = None
    mono.save(ttf / "dm-mono.ttf")
    for weight, style in [(400, "Regular"), (500, "Medium"), (700, "Bold")]:
        font = TTFont(ROOT / "fonts" / "space-grotesk-latin.woff2")
        font.flavor = None
        font = instancer.instantiateVariableFont(font, {"wght": weight})
        name = font["name"]
        for record in list(name.names):
            if record.nameID in (16, 17, 21, 22):
                name.removeNames(nameID=record.nameID)
        name.setName("Space Grotesk", 1, 3, 1, 0x409)
        name.setName(style, 2, 3, 1, 0x409)
        name.setName(f"Space Grotesk {style}", 4, 3, 1, 0x409)
        name.setName(f"SpaceGrotesk-{style}", 6, 3, 1, 0x409)
        font["OS/2"].usWeightClass = weight
        font.save(ttf / f"space-grotesk-{weight}.ttf")
    conf = Path(tmp) / "fonts.conf"
    conf.write_text(
        '<?xml version="1.0"?><!DOCTYPE fontconfig SYSTEM "fonts.dtd"><fontconfig>'
        f"<dir>{ttf}</dir><cachedir>{tmp}/cache</cachedir></fontconfig>"
    )
    return {**os.environ, "FONTCONFIG_FILE": str(conf)}


def render(svg_text, env, width=None, height=None):
    args = ["rsvg-convert"]
    if width:
        args += ["-w", str(width)]
    if height:
        args += ["-h", str(height)]
    png = subprocess.run(args, input=svg_text.encode(), capture_output=True, env=env, check=True)
    return Image.open(io.BytesIO(png.stdout)).convert("RGBA")


def save_png(image, path):
    path.parent.mkdir(parents=True, exist_ok=True)
    image.save(path, optimize=True)


def logo_parts(name):
    """viewBox size and path data of a master logo."""
    svg = (LOGO / "svg" / f"chronos-{name}-red.svg").read_text()
    w, h = map(float, re.search(r'viewBox="0 0 ([\d.]+) ([\d.]+)"', svg).group(1, 2))
    d = re.search(r' d="([^"]+)"', svg).group(1)
    return svg, w, h, d


def logos(env):
    for name in ["wordmark", "mark"]:
        svg, w, h, _ = logo_parts(name)
        variants = {"red": RED, "white": "#ffffff", "black": "#000000"}
        for colour, value in variants.items():
            text = svg.replace(f'fill="{RED}"', f'fill="{value}"')
            if colour != "red":
                write(LOGO / "svg" / f"chronos-{name}-{colour}.svg", text)
            sizes = [600, 1200, 2400] if name == "wordmark" else [64, 256, 1024]
            for size in sizes:
                if name == "wordmark":
                    image = render(text, env, width=size)
                    out = LOGO / "png" / f"chronos-{name}-{colour}-{size}w.png"
                else:
                    image = render(text, env, height=size)
                    square = Image.new("RGBA", (size, size), (0, 0, 0, 0))
                    square.alpha_composite(image, ((size - image.width) // 2, 0))
                    image = square
                    out = LOGO / "png" / f"chronos-{name}-{colour}-{size}.png"
                save_png(image, out)


def icon_svg(background, size=1024, padding=0.18, radius=0.0):
    """The mark centred on a square background."""
    _, w, h, d = logo_parts("mark")
    inner = size * (1 - 2 * padding)
    scale = inner / max(w, h)
    x = (size - w * scale) / 2
    y = (size - h * scale) / 2
    rect = f'<rect width="{size}" height="{size}" rx="{size * radius:.0f}" fill="{background}"/>' if background else ""
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {size} {size}">'
        f"<title>Chronos</title>{rect}"
        f'<path transform="translate({x:.2f} {y:.2f}) scale({scale:.5f})" fill="{RED}" fill-rule="evenodd" d="{d}"/></svg>\n'
    )


def icons(env):
    icons_dir = LOGO / "icons"
    night, paper = C["lab-night"], C["lab-paper"]
    # Profile pictures (GitHub, LinkedIn, WhatsApp...): square, they crop to a circle.
    for name, background in [("dark", night), ("light", paper)]:
        # A bigger gear than before (0.15 padding, was 0.2): platforms show
        # profile pictures as small as 32 px, where a smaller gear blurs.
        svg = icon_svg(background, padding=0.15)
        write(icons_dir / f"avatar-{name}.svg", svg)
        save_png(render(svg, env, width=1024), icons_dir / f"avatar-{name}-1024.png")
    # Browser and phone icons. The favicon is the gear on a light tile, as on
    # the website (approved by the owners, 2026-12-07): it reads in light and
    # dark browser tabs alike.
    favicon = icon_svg(paper, size=64, padding=0.05, radius=0.22)
    write(icons_dir / "favicon.svg", favicon)
    ico = render(favicon, env, width=256)
    ico.save(icons_dir / "favicon.ico", sizes=[(16, 16), (32, 32), (48, 48)])
    save_png(render(icon_svg(night, size=180, padding=0.16), env, width=180), icons_dir / "apple-touch-icon.png")
    for size in [192, 512]:
        save_png(render(icon_svg(night, size=size, padding=0.16), env, width=size), icons_dir / f"icon-{size}.png")


def colours_css():
    lines = ["/* Generated from colours.json by scripts/build.py. Don't edit by hand. */", ":root {"]
    for key, value in COLOURS["colours"].items():
        lines.append(f"  --chronos-{key}: {value['hex']}; /* {value['use']} */")
    lines.append("}")
    write(ROOT / "colours" / "colours.css", "\n".join(lines) + "\n")


# --- Templates -------------------------------------------------------------
# The website's look: night background, a faint grid, the wordmark, a mono
# label with a red marker, and a big Space Grotesk headline with a red line.

LABEL = "INDEPENDENT ENGINEERING LABORATORY / LEBANON"
FOOTER = "PROGRAMS  ·  PROJECTS  ·  SERVICES  ·  THE SPACE"


def grid(w, h, step):
    lines = [f'<path d="M{x} 0V{h}" />' for x in range(step, w, step)]
    lines += [f'<path d="M0 {y}H{w}" />' for y in range(step, h, step)]
    return f'<g stroke="{C["lab-rule"]}" stroke-width="1">{"".join(lines)}</g>'


def wordmark(x, y, width):
    _, w, h, d = logo_parts("wordmark")
    s = width / w
    return f'<path transform="translate({x} {y}) scale({s:.5f})" fill="{RED}" fill-rule="evenodd" d="{d}"/>'


def mark(cx, cy, height, opacity=1.0):
    _, w, h, d = logo_parts("mark")
    s = height / h
    return (
        f'<path transform="translate({cx - w * s / 2:.1f} {cy - height / 2:.1f}) scale({s:.5f})" '
        f'fill="{RED}" fill-opacity="{opacity}" fill-rule="evenodd" d="{d}"/>'
    )


def label(x, y, size, text=LABEL):
    return (
        f'<rect x="{x}" y="{y - size * 0.72}" width="{size * 0.6:.1f}" height="{size * 0.6:.1f}" fill="{RED}"/>'
        f'<text x="{x + size * 1.3:.1f}" y="{y}" font-family="DM Mono" font-size="{size}" '
        f'letter-spacing="{size * 0.08:.1f}" fill="{C["lab-muted"]}">{text}</text>'
    )


def headline(x, y, size, lines):
    """Lines of (text, colour) runs, e.g. [[("WHAT ", paper), ("STAYS.", red)]]."""
    out = []
    for i, runs in enumerate(lines):
        spans = "".join(f'<tspan fill="{colour}">{text}</tspan>' for text, colour in runs)
        out.append(
            f'<text x="{x}" y="{y + i * size * 0.92:.0f}" font-family="Space Grotesk" font-weight="700" '
            f'font-size="{size}" letter-spacing="{-size * 0.04:.1f}" xml:space="preserve">{spans}</text>'
        )
    return "".join(out)


def page(w, h, body, title, with_grid=True):
    """A template. Covers that platforms shrink a lot (LinkedIn, X) go
    without the grid: its 1 px lines turn to shimmer and blur when scaled
    down, which makes the whole picture look low-resolution."""
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">'
        f"<title>{title}</title>"
        f'<rect width="{w}" height="{h}" fill="{C["lab-night"]}"/>'
        f'{grid(w, h, 60) if with_grid else ""}{body}</svg>\n'
    )


PAPER = C["lab-paper"]
BUILD = [("BUILD", PAPER)]
WHAT_STAYS = [("WHAT ", PAPER), ("STAYS.", RED)]
ONE_LINE = [[("BUILD WHAT ", PAPER), ("STAYS.", RED)]]


def footer(x, y, size, w):
    return (
        f'<path d="M{x} {y - size * 2.2:.0f}H{w - x}" stroke="{C["lab-midnight"]}" stroke-width="2"/>'
        f'<text x="{x}" y="{y}" font-family="DM Mono" font-size="{size}" letter-spacing="{size * 0.08:.1f}" '
        f'fill="{C["lab-muted"]}">{FOOTER}</text>'
    )


TEMPLATES = {
    # Link previews (Open Graph): websites, WhatsApp, LinkedIn, Slack.
    "link-preview-1200x630": lambda: page(
        1200, 630,
        mark(960, 300, 380) + wordmark(72, 64, 220) + label(72, 200, 18)
        + headline(66, 330, 120, [BUILD, WHAT_STAYS])
        + footer(72, 580, 16, 1200),
        "Chronos link preview",
    ),
    # Square posts: Instagram, LinkedIn, X.
    "social-post-1080x1080": lambda: page(
        1080, 1080,
        wordmark(80, 80, 260) + label(80, 300, 20)
        + headline(72, 520, 200, [BUILD, [("WHAT", PAPER)], [("STAYS.", RED)]])
        + footer(80, 1000, 18, 1080),
        "Chronos social post",
    ),
    # LinkedIn page banner. The profile picture covers the bottom-left corner,
    # and already shows the logo.
    "linkedin-banner-1584x396": lambda: page(
        1584, 396,
        label(560, 170, 18) + headline(554, 280, 96, ONE_LINE),
        "Chronos LinkedIn banner",
    ),
    # GitHub: the org profile banner, and repos' social preview (Settings > Social preview).
    # The banner is shown as small as 450 px wide (a tablet in portrait, a
    # phone), so its text is large.
    "github-banner-1280x400": lambda: page(
        1280, 400,
        mark(1080, 200, 280) + wordmark(72, 60, 440) + label(72, 238, 24)
        + headline(64, 340, 96, ONE_LINE),
        "Chronos on GitHub",
    ),
    "github-social-preview-1280x640": lambda: page(
        1280, 640,
        mark(1030, 300, 400) + wordmark(80, 80, 300) + label(80, 240, 20)
        + headline(72, 380, 120, [BUILD, WHAT_STAYS])
        + footer(80, 590, 18, 1280),
        "Chronos social preview",
    ),
    # LinkedIn company page cover, at the largest size LinkedIn keeps
    # (1584 wide) and exactly its shape (5.9 : 1, as 1128 x 191), so its
    # cropper changes nothing. Shown about 790 px wide on a desktop, with the
    # page's logo over the bottom-left quarter: the text sits to the right of
    # it, large, with no grid. (linkedin-banner-1584x396 is for personal
    # profiles.)
    "linkedin-page-cover-1584x268": lambda: page(
        1584, 268,
        label(440, 96, 24) + headline(432, 206, 104, ONE_LINE),
        "Chronos LinkedIn page cover",
        with_grid=False,
    ),
    # X (Twitter) header, at X's size. X shows it about 600 px wide (2.5
    # times smaller), with the round profile picture over the bottom-left,
    # and may crop 60 px off the top and bottom: large text on two lines, to
    # the right of the picture, no grid.
    "x-header-1500x500": lambda: page(
        1500, 500,
        label(468, 168, 30) + headline(460, 300, 128, [BUILD, WHAT_STAYS]),
        "Chronos X header",
        with_grid=False,
    ),
    # Facebook page cover, at twice 851 x 315. Phones crop the sides, so
    # everything sits in the middle.
    "facebook-cover-1702x630": lambda: page(
        1702, 630,
        label(476, 200, 22) + headline(468, 330, 124, [BUILD, WHAT_STAYS]),
        "Chronos Facebook cover",
    ),
    # YouTube channel banner. Only the middle 1546 x 423 shows on every
    # device; TVs show it all, where the large faint gear appears.
    "youtube-banner-2560x1440": lambda: page(
        2560, 1440,
        mark(2300, 720, 980, opacity=0.14)
        + label(560, 650, 28) + headline(550, 820, 140, ONE_LINE),
        "Chronos YouTube banner",
    ),
}


def templates(env):
    for name, make in TEMPLATES.items():
        svg = make()
        write(ROOT / "templates" / f"{name}.svg", svg)
        save_png(render(svg, env), ROOT / "templates" / f"{name}.png")


def main():
    with tempfile.TemporaryDirectory() as tmp:
        env = font_env(tmp)
        logos(env)
        icons(env)
        colours_css()
        templates(env)
    print("Built logo/, colours/colours.css and templates/.")


if __name__ == "__main__":
    main()
