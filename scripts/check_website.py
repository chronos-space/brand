"""Check the website still matches this kit, and say where it doesn't.

    python3 scripts/check_website.py                     # the website's development branch, from GitHub
    python3 scripts/check_website.py --ref main          # what's live
    python3 scripts/check_website.py --website ../website  # a local checkout, as it is on disk

It checks three things, and exits with 1 if any differs:

1. Colours: every colour the website's stylesheets set (the redesign's
   tokens and rules, and the rover story's mapping) is one of the colours in
   colours/colours.json, or one of them with some transparency.
2. Logos: every brand mark the website has (each SVG in src/assets/brand/)
   is in logo/svg/ here, the same file.
3. Fonts: every font the website's stylesheets load is in fonts/ here, the
   same file.

When it fails, change whichever side is wrong: the website, or this kit
(then run scripts/build.py). Standard library only.
"""

import argparse
import json
import os
import re
import sys
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
REPO = "chronos-space/chronos-website"

# The website's files that set colours and load fonts, and where its logos are.
STYLESHEETS = ["src/styles/redesign/redesign.css", "src/styles/redesign/rover.css"]
FONT_RULES = ["src/styles/redesign/fonts.css", "src/styles/fonts.css"]
LOGOS = "src/assets/brand"
NAMED = {"white": "#ffffff", "black": "#000000"}
# Properties where black only darkens or masks what's under it.
SHADE = re.compile(r"shadow|mask|filter")


def reader(args):
    """A function that reads one of the website's files, and one that lists a folder's files."""
    if args.website:
        base = Path(args.website)
        return (lambda path: (base / path).read_bytes()), (lambda path: sorted(p.name for p in (base / path).iterdir()))

    def get(url):
        request = urllib.request.Request(url)
        if os.environ.get("GITHUB_TOKEN") and url.startswith("https://api.github.com/"):
            request.add_header("Authorization", f"Bearer {os.environ['GITHUB_TOKEN']}")
        with urllib.request.urlopen(request, timeout=30) as response:
            return response.read()

    def fetch(path):
        return get(f"https://raw.githubusercontent.com/{REPO}/{args.ref}/{path}")

    def listing(path):
        entries = json.loads(get(f"https://api.github.com/repos/{REPO}/contents/{path}?ref={args.ref}"))
        return sorted(e["name"] for e in entries if e["type"] == "file")

    return fetch, listing


def six(hex_colour):
    """#rgb, #rgba, #rrggbb or #rrggbbaa as #rrggbb (the transparency dropped)."""
    h = hex_colour.lstrip("#").lower()
    if len(h) in (3, 4):
        h = "".join(c * 2 for c in h[:3])
    return "#" + h[:6]


def colours_in(css):
    """Each colour a stylesheet sets: (the colour as #rrggbb, how it's written, line)."""
    css = re.sub(r"/\*.*?\*/", lambda m: "\n" * m.group().count("\n"), css, flags=re.S)
    found = []
    prop = ""
    for number, line in enumerate(css.splitlines(), 1):
        # A selector (a line that opens a rule) can hold an id that looks like
        # a colour; values can run over several lines, so every other line counts.
        if line.rstrip().endswith("{"):
            continue
        start = re.match(r"\s*([-\w]+)\s*:", line)
        if start:
            prop = start.group(1)
        value = re.sub(r"url\([^)]*\)", "", line)
        if SHADE.search(prop):
            # Black in a shadow or a mask is a shade, not a colour of its own.
            value = re.sub(r"rgba?\(\s*0[\s,]+0[\s,]+0\b[^)]*\)|#000(000)?\b|\bblack\b", "", value)
        if ";" in line:
            prop = ""
        for m in re.finditer(r"#[0-9a-fA-F]{3,8}\b", value):
            if len(m.group()) - 1 in (3, 4, 6, 8):
                found.append((six(m.group()), m.group(), number))
        for m in re.finditer(r"rgba?\(\s*(\d+)[\s,]+(\d+)[\s,]+(\d+)", value):
            r, g, b = (int(x) for x in m.groups())
            found.append((f"#{r:02x}{g:02x}{b:02x}", m.group() + "…)", number))
        for word in re.findall(r"(?<![\w-])(white|black)(?![\w-])", value):
            found.append((NAMED[word], word, number))
    return found


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--ref", default="development", help="the website's branch or tag on GitHub (default: development)")
    parser.add_argument("--website", help="a local checkout of the website, read as it is on disk")
    args = parser.parse_args()
    read, listing = reader(args)
    where = args.website or f"{REPO}@{args.ref}"

    palette = {v["hex"].lower(): k for k, v in json.loads((ROOT / "colours" / "colours.json").read_text())["colours"].items()}
    problems = []

    # 1. Colours
    for sheet in STYLESHEETS:
        for colour, written, line in colours_in(read(sheet).decode()):
            if colour not in palette:
                problems.append(f"colour  {sheet}:{line}  {written} is not in colours/colours.json")

    # 2. Logos: every SVG in the website's brand folder, under the same name here.
    for name in listing(LOGOS):
        if not name.endswith(".svg"):
            continue
        kit_logo = ROOT / "logo" / "svg" / name
        if not kit_logo.exists():
            problems.append(f"logo    {LOGOS}/{name} isn't in logo/svg/")
        elif read(f"{LOGOS}/{name}") != kit_logo.read_bytes():
            problems.append(f"logo    {LOGOS}/{name} differs from logo/svg/{name}")

    # 3. Fonts
    for rules in FONT_RULES:
        try:
            css = read(rules).decode()
        except Exception:
            continue
        for name in sorted(set(re.findall(r"fonts/([\w.-]+\.woff2)", css))):
            kit_font = ROOT / "fonts" / name
            if not kit_font.exists():
                problems.append(f"font    {rules} loads {name}, which isn't in fonts/")
            elif read(f"src/assets/fonts/{name}") != kit_font.read_bytes():
                problems.append(f"font    {name} differs between the website and fonts/")

    if problems:
        print(f"The brand kit and the website ({where}) differ:\n")
        print("\n".join(problems))
        print("\nFix whichever side is wrong; for the kit, edit its sources and run scripts/build.py.")
        return 1
    print(f"The website ({where}) uses only the kit's colours, logos and fonts.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
