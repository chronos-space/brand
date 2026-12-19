---
name: chronos-slides
description: Make on-brand Chronos slide decks, as HTML (from templates/slides/chronos-deck.html) or as PowerPoint / Keynote / Google Slides files (from templates/slides/chronos-slides.pptx). Use whenever someone in this repo asks for slides, a deck, a presentation, a pitch or a talk for Chronos, or asks to change the slide templates themselves.
---

# Chronos slides

The rules are in [`templates/slides/AI-BRIEF.md`](../../../templates/slides/AI-BRIEF.md).
Read it first, every time: the palette, the fonts, the twelve layouts, the
design and wording rules, and the checklist. This file adds what you need to
build the files.

## Which file to start from

- **HTML deck** (to present from a browser, or print to PDF):
  `templates/slides/chronos-deck.html`. Copy it, keep its `<style>` and
  `<script>`, replace the `<section>`s. Each section's class is its layout
  (the list is at the top of the file); the script adds the logo, gear,
  footer and slide number. One look per deck: `data-look` on `<html>`.
- **PowerPoint, Keynote or Google Slides:** `templates/slides/chronos-slides.pptx`,
  with python-pptx (below). Every slide comes from a named layout.

Its fonts and logos load from `../../fonts/` and `../../logo/svg/`, so an
HTML deck works next to the template, in `templates/slides/`. Work there,
then print it to PDF to share (Chrome: `--headless --print-to-pdf`; one
16:9 slide per page). Don't commit decks to this repo: it holds templates.
To share the HTML itself, put it in a folder with copies of `fonts/` and
`logo/svg/`, and change `../../` to `./` in it.

## PowerPoint with python-pptx

The layouts are named `"Night · <layout>"` and `"Day · <layout>"`. Start
from the template, drop its example slides, add yours:

```python
import copy
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import PP_PLACEHOLDER

prs = Presentation("templates/slides/chronos-slides.pptx")
for sld in list(prs.slides._sldIdLst):  # drop the 24 example slides
    prs.part.drop_rel(sld.rId)
    prs.slides._sldIdLst.remove(sld)
for ext in prs.part._element.findall("{*}extLst"):  # and their sections
    prs.part._element.remove(ext)
layouts = {l.name: l for m in prs.slide_masters for l in m.slide_layouts}

def add(name):
    """A slide from a layout, with its footer and slide number."""
    layout = layouts[name]
    slide = prs.slides.add_slide(layout)
    for ph in layout.placeholders:
        if ph.placeholder_format.type in (PP_PLACEHOLDER.FOOTER, PP_PLACEHOLDER.SLIDE_NUMBER):
            slide.shapes._spTree.append(copy.deepcopy(ph._element))
    return slide

def red_word(paragraph, word, night=True):
    """The one red word: Newsreader italic, regular weight."""
    run = paragraph.add_run()
    run.text = word
    run.font.name, run.font.italic, run.font.bold = "Newsreader", True, False
    run.font.color.rgb = RGBColor.from_string("FF6F6A" if night else "9C3231")

s = add("Night · Title and text")
s.placeholders[13].text = "THE LAB"          # labels: type them in capitals
p = s.shapes.title.text_frame.paragraphs[0]
p.text = "What we build "
red_word(p, "here")
p.add_run().text = "."
s.placeholders[1].text = "The lab is a working environment for electronics, design, fabrication and assembly."
prs.save("deck.pptx")
```

Placeholders by layout (the same in Night and Day; `placeholders[idx]`):

| Layout | idx |
|---|---|
| Title | 13 label, 0 title, 1 subtitle, 14 presenter and date |
| Section | 14 number (two digits), 0 title, 15 one line |
| Title and text | 13 label, 0 title, 1 text (level 2 paragraphs are list items) |
| Two columns | 13 label, 0 title, 14 and 16 headings, 15 and 17 texts |
| Picture and text | 13 label, 0 title, 1 text, 14 picture (`insert_picture`) |
| Statement | 13 label, 0 the line |
| Three numbers | 13 label, 0 title; column i (0–2): 14+3i number, 15+3i what it counts, 16+3i note |
| Steps | 13 label, 0 title; step i (0–3): 14+3i number, 15+3i title, 16+3i text |
| People | 13 label, 0 title; person i (0–3): 14+3i portrait (`insert_picture`), 15+3i name, 16+3i title |
| Quote | 13 label, 0 the quote, 14 name, 15 title and organisation |
| Title only | 13 label, 0 title; the rest is yours, in the palette |
| Closing | 13 label; the rest is fixed |

Remove the placeholders a slide doesn't use
(`ph._element.getparent().remove(ph._element)`): an empty one shows its
prompt while editing.

## Check before you hand it back

Render it and look at every slide (LibreOffice for the .pptx, Chrome for
the HTML), then go through the checklist at the end of AI-BRIEF.md:

```bash
soffice --headless --convert-to pdf deck.pptx && pdftoppm -r 60 -png deck.pdf page
```

## Changing the templates themselves

The .pptx and its previews are generated: edit `scripts/build_slides.py`,
then run `python3 scripts/build_slides.py --previews` and look at
`templates/slides/preview/`. `chronos-deck.html` is written by hand; keep it
and the .pptx showing the same layouts. The build fails if either uses a
colour that isn't in `colours/colours.json`.
