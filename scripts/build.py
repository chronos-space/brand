"""Build every generated file in this repo from its sources.

    python3 scripts/build.py

Sources (edit these):
  logo/svg/chronos-wordmark-red.svg, logo/svg/chronos-mark-red.svg
  colours/colours.json (the team's palette)
  fonts/*.woff2
  the template designs, in TEMPLATES below

Generated (don't edit by hand; they're overwritten):
  logo/svg/*-white.svg, *-black.svg; logo/png/; logo/icons/
  colours/colours.css
  templates/*.svg, templates/*.png (each in a dark and a light look)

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
RED = C["red"]  # Chronos Red: the logo and buttons


def write(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text)


# Fonts: rsvg-convert can't read WOFF2 or pick weights of a variable font, so
# the previews use static TTF copies in a temporary folder: the website's
# headline font (Bricolage Grotesque, extra bold, at its display optical
# size) and its text font (Figtree).
FONTS = [
    # (file, family, {axis: value}, weight, style)
    ("bricolage-grotesque-latin.woff2", "Bricolage Grotesque", {"wght": 800, "opsz": 96}, 800, "ExtraBold"),
    ("figtree-latin.woff2", "Figtree", {"wght": 500}, 500, "Medium"),
    ("figtree-latin.woff2", "Figtree", {"wght": 700}, 700, "Bold"),
    ("figtree-latin.woff2", "Figtree", {"wght": 800}, 800, "ExtraBold"),
]
STATIC = {}  # (family, weight) -> the static TTF, for measuring text


def font_env(tmp):
    ttf = Path(tmp) / "fonts"
    ttf.mkdir()
    for file, family, axes, weight, style in FONTS:
        font = TTFont(ROOT / "fonts" / file)
        font.flavor = None
        font = instancer.instantiateVariableFont(font, axes)
        name = font["name"]
        for record in list(name.names):
            if record.nameID in (1, 2, 4, 6, 16, 17, 21, 22):
                name.removeNames(nameID=record.nameID)
        name.setName(family, 1, 3, 1, 0x409)
        name.setName(style, 2, 3, 1, 0x409)
        name.setName(f"{family} {style}", 4, 3, 1, 0x409)
        name.setName(f"{family.replace(' ', '')}-{style}", 6, 3, 1, 0x409)
        font["OS/2"].usWeightClass = weight
        path = ttf / f"{family.replace(' ', '-').lower()}-{weight}.ttf"
        font.save(path)
        STATIC[(family, weight)] = TTFont(path)
    conf = Path(tmp) / "fonts.conf"
    conf.write_text(
        '<?xml version="1.0"?><!DOCTYPE fontconfig SYSTEM "fonts.dtd"><fontconfig>'
        f"<dir>{ttf}</dir><cachedir>{tmp}/cache</cachedir></fontconfig>"
    )
    return {**os.environ, "FONTCONFIG_FILE": str(conf)}


def text_width(text, family, weight, size, spacing=0.0):
    """The advance width of a line of text, in px (kerning left out)."""
    font = STATIC[(family, weight)]
    cmap, hmtx = font.getBestCmap(), font["hmtx"]
    units = sum(hmtx[cmap[ord(ch)]][0] for ch in text)
    return units * size / font["head"].unitsPerEm + spacing * len(text)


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
    # Night's background, and the light tile of the website's favicon (Day's
    # surface 2).
    night, paper = C["night-background"], C["day-surface-2"]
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
    # The same tile at 192 px, which the website declares first for Google
    # (its icons must be a multiple of 48 px, or an SVG).
    save_png(render(favicon, env, width=192), icons_dir / "favicon-192.png")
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
# The website's look (the redesign), in each of its two looks: a label in
# Figtree capitals after a Chronos Red square, and the homepage's headline,
# "Build it here", in Bricolage Grotesque, white on a red box (the website's
# red ground, #9c3231, in both looks). Dark: Night's background and the white
# wordmark, as on the navbar. Light: Day's background and the red wordmark
# (6.0:1 there). The words are the website's own (src/data/identity.js and the
# homepage): templates don't invent taglines.

LOOKS = {
    # name suffix: colours
    "": dict(ground=C["night-background"], text=C["night-text"], muted=C["night-muted"],
             rule=C["night-border"], logo="#ffffff", box=C["night-red-deep"], gear=0.9, faint=0.14),
    "-light": dict(ground=C["day-background"], text=C["day-text"], muted=C["day-muted"],
                   rule=C["day-border"], logo=RED, box=C["day-red-text"], gear=1.0, faint=0.08),
}
LOOK = LOOKS[""]  # the look being drawn; templates() sets it
LABEL = "LEBANESE ENGINEERING LAB AND STARTUP INCUBATOR"
PURPOSE = "Accumulating time and effort into a productive society."
DOMAIN = "chronosleb.com"
HEADLINE = "Build it here"


def wordmark(x, y, width):
    _, w, h, d = logo_parts("wordmark")
    s = width / w
    return f'<path transform="translate({x} {y}) scale({s:.5f})" fill="{LOOK["logo"]}" fill-rule="evenodd" d="{d}"/>'


def mark(cx, cy, height, colour=RED, faint=False):
    """The gear beside a headline (a touch softer on Night), or with
    faint=True a large, faint background shape."""
    _, w, h, d = logo_parts("mark")
    s = height / h
    opacity = LOOK["faint"] if faint else LOOK["gear"]
    return (
        f'<path transform="translate({cx - w * s / 2:.1f} {cy - height / 2:.1f}) scale({s:.5f})" '
        f'fill="{colour}" fill-opacity="{opacity}" fill-rule="evenodd" d="{d}"/>'
    )


def label(x, y, size, text=LABEL):
    """A small red square, then the label in spaced Figtree capitals; y is the baseline."""
    return (
        f'<rect x="{x}" y="{y - size * 0.72:.1f}" width="{size * 0.62:.1f}" height="{size * 0.62:.1f}" fill="{RED}"/>'
        f'<text x="{x + size * 1.25:.1f}" y="{y}" font-family="Figtree" font-weight="800" font-size="{size}" '
        f'letter-spacing="{size * 0.12:.2f}" fill="{LOOK["muted"]}">{text}</text>'
    )


def headline(x, y, size, lines=(HEADLINE,)):
    """The headline as the homepage sets it: each line white on its own red
    box (padding 0.06em 0.34em 0.12em, tracking -0.035em). x, y is the top
    left of the first box; each further line's box sits a little under the
    last one's."""
    out = []
    spacing = -0.035 * size
    pad_x, pad_top, pad_bottom = 0.34 * size, 0.06 * size, 0.12 * size
    # Bricolage's capitals and ascenders reach about 0.78em above the baseline.
    line_h = pad_top + size * 0.98 + pad_bottom
    for i, line in enumerate(lines):
        top = y + i * (line_h + 0.1 * size)
        width = text_width(line, "Bricolage Grotesque", 800, size, spacing) - spacing + 2 * pad_x
        baseline = top + pad_top + size * 0.80
        out.append(
            f'<rect x="{x}" y="{top:.1f}" width="{width:.1f}" height="{line_h:.1f}" fill="{LOOK["box"]}"/>'
            f'<text x="{x + pad_x:.1f}" y="{baseline:.1f}" font-family="Bricolage Grotesque" font-weight="800" '
            f'font-size="{size}" letter-spacing="{spacing:.2f}" fill="#ffffff" xml:space="preserve">{line}</text>'
        )
    return "".join(out)


def page(w, h, body, title):
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">'
        f"<title>{title}</title>"
        f'<rect width="{w}" height="{h}" fill="{LOOK["ground"]}"/>{body}</svg>\n'
    )


def footer(x, y, size, w):
    """A rule, the address on the left and the purpose on the right; y is the baseline."""
    return (
        f'<path d="M{x} {y - size * 2.1:.0f}H{w - x}" stroke="{LOOK["rule"]}" stroke-width="2"/>'
        f'<text x="{x}" y="{y}" font-family="Figtree" font-weight="700" font-size="{size}" fill="{LOOK["text"]}">{DOMAIN}</text>'
        f'<text x="{w - x}" y="{y}" text-anchor="end" font-family="Figtree" font-weight="500" font-size="{size}" '
        f'fill="{LOOK["muted"]}">{PURPOSE}</text>'
    )


TEMPLATES = {
    # Link previews (Open Graph): websites, WhatsApp, LinkedIn, Slack.
    "link-preview-1200x630": lambda: page(
        1200, 630,
        mark(1010, 250, 300) + wordmark(72, 64, 220) + label(72, 236, 18)
        + headline(72, 300, 118)
        + footer(72, 572, 20, 1200),
        "Chronos link preview",
    ),
    # Square posts: Instagram, LinkedIn, X.
    "social-post-1080x1080": lambda: page(
        1080, 1080,
        mark(1010, 690, 520, faint=True) + wordmark(80, 80, 280) + label(80, 420, 24)
        + headline(80, 460, 150)
        + footer(80, 1000, 22, 1080),
        "Chronos social post",
    ),
    # A team member's personal LinkedIn banner. The profile picture covers
    # the bottom-left corner, and already shows the logo.
    "linkedin-banner-1584x396": lambda: page(
        1584, 396,
        label(560, 150, 20) + headline(560, 190, 104),
        "Chronos LinkedIn banner",
    ),
    # GitHub: the org profile banner, and repos' social preview (Settings > Social preview).
    # The banner is shown as small as 450 px wide (a tablet in portrait, a
    # phone), so its text is large.
    "github-banner-1280x400": lambda: page(
        1280, 400,
        mark(1100, 200, 250) + wordmark(72, 56, 380) + label(72, 214, 22)
        + headline(72, 248, 100),
        "Chronos on GitHub",
    ),
    "github-social-preview-1280x640": lambda: page(
        1280, 640,
        mark(1060, 260, 330) + wordmark(80, 72, 300) + label(80, 250, 20)
        + headline(80, 300, 128)
        + footer(80, 590, 20, 1280),
        "Chronos social preview",
    ),
    # LinkedIn company page cover, at the largest size LinkedIn keeps
    # (1584 wide) and exactly its shape (5.9 : 1, as 1128 x 191), so its
    # cropper changes nothing. Shown about 790 px wide on a desktop, with the
    # page's logo over the bottom-left quarter: the text sits to the right of
    # it, large. (linkedin-banner-1584x396 is for personal profiles.)
    "linkedin-page-cover-1584x268": lambda: page(
        1584, 268,
        label(440, 70, 24) + headline(440, 96, 112),
        "Chronos LinkedIn page cover",
    ),
    # X (Twitter) header, at X's size. X shows it about 600 px wide (2.5
    # times smaller), with the round profile picture over the bottom-left,
    # and may crop 60 px off the top and bottom: large text, to the right of
    # the picture, inside the middle 380 px.
    "x-header-1500x500": lambda: page(
        1500, 500,
        label(468, 154, 26) + headline(468, 190, 148),
        "Chronos X header",
    ),
    # Facebook page cover, at twice 851 x 315. Phones crop the sides, so
    # everything sits in the middle.
    "facebook-cover-1702x630": lambda: page(
        1702, 630,
        label(476, 210, 24) + headline(476, 250, 136),
        "Chronos Facebook cover",
    ),
    # YouTube channel banner. Only the middle 1546 x 423 shows on every
    # device; TVs show it all, where the large faint gear appears.
    "youtube-banner-2560x1440": lambda: page(
        2560, 1440,
        mark(2280, 720, 980, faint=True)
        + label(560, 616, 30) + headline(560, 660, 150),
        "Chronos YouTube banner",
    ),
}


def templates(env):
    """Each template in both looks: name.svg/png (dark), name-light.svg/png."""
    global LOOK
    for suffix, look in LOOKS.items():
        LOOK = look
        for name, make in TEMPLATES.items():
            svg = make()
            if suffix:
                svg = svg.replace("</title>", " (light)</title>", 1)
            write(ROOT / "templates" / f"{name}{suffix}.svg", svg)
            save_png(render(svg, env), ROOT / "templates" / f"{name}{suffix}.png")
    LOOK = LOOKS[""]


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
