"""Build the Chronos document templates (templates/documents/).

    python3 scripts/build_documents.py                 # everything
    python3 scripts/build_documents.py office          # only the Word and Excel files
    python3 scripts/build_documents.py pdf previews    # only the PDFs, then the previews
    python3 scripts/build_documents.py --website ../website photos
                                                       # refresh the photos from the website

Steps (run in this order when none is named):
  photos    copies the website's photos into templates/documents/assets/,
            cropped and compressed (needs --website, a checkout of
            chronosleb/chronos-website; reads its development branch)
  office    writes the Word files (letterhead, proposal, report, memo,
            minutes) and the spreadsheet, with python-docx and openpyxl
  cards     writes the business card's two SVGs
  pdf       prints the HTML documents to PDF with headless Chrome
            (letterhead, certificate, business cards, profile, one-pager)
  previews  renders the first pages of every document to PNG in
            templates/documents/preview/ (Word files through LibreOffice)

Sources (edit these): the HTML documents, chronos-print.css,
chronos-fill.js and the designs in this script. Generated (don't edit by
hand): the .docx, .xlsx, .pdf and .svg files, assets/ and preview/.

Needs: Python 3 with python-docx, openpyxl, Pillow and fontTools (and brotli);
google-chrome or chromium, LibreOffice (soffice) and pdftoppm (poppler-utils)
for the PDFs and previews.

On a shared machine, set CHRONOS_RENDER_PREFIX to a command that wraps each
heavy step (Chrome, LibreOffice), for example a lock and a memory cap:
    CHRONOS_RENDER_PREFIX="flock /tmp/render.lock systemd-run --user --scope -q -p MemoryMax=2500M"
"""

import argparse
import io
import json
import os
import re
import shlex
import shutil
import subprocess
import sys
import tempfile
import uuid
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DOCS = ROOT / "templates" / "documents"
ASSETS = DOCS / "assets"
PREVIEW = DOCS / "preview"
COLOURS = json.loads((ROOT / "colours" / "colours.json").read_text())
C = {k: v["hex"] for k, v in COLOURS["colours"].items()}

# The words: the website's own (chronos-website, src/data/identity.js and
# services.js, development branch, 2026-12-19). Change them there first.
NAME = "Chronos"
KIND = "Lebanese engineering lab and startup incubator"
PURPOSE = "Accumulating time and effort into a productive society"
ONE_LINE = (
    "Chronos is a Lebanese engineering lab that incubates projects, startups and "
    "initiatives, accumulating time and effort into a productive society."
)
DESCRIPTION = [
    "Chronos is a Lebanese engineering lab and startup incubator in Beirut, with a social "
    "purpose: accumulating time and effort into a productive society. Lebanon does not lack "
    "talent; it lacks institutions that let expertise compound instead of leaving.",
    "Chronos incubates Lebanese projects, startups and initiatives that solve real problems, "
    "starting with Lebanon’s, and develops products made in Lebanon for local and export "
    "markets. It helps students build their projects, from the Pre-University Program for "
    "grades 11–12 to university projects, trains graduates in applied skills, and offers "
    "engineering, software and 3D printing services.",
    "The lab is a working environment for electronics, design, fabrication and assembly.",
]
SERVICES = [
    ("Software development", "Web and mobile apps, internal tools, data and AI."),
    ("Mechanical design", "Machines, jigs and mechanical parts, designed in CAD."),
    ("Electronics & robotics", "Circuits, PCBs, firmware, sensors and robotic systems."),
    ("3D printing", "Parts and prototypes printed in the lab."),
    ("Custom engineering", "Automation and solutions for production lines and factories."),
    ("Product development support", "From idea to working prototype, toward manufacturing."),
]
EMAIL = "team@chronosleb.com"
PHONE = "+961 71 170 226"
STREET = "VFWM+H44, Makdisi"
CITY = "Beirut"
COUNTRY = "Lebanon"
WEB = "chronosleb.com"
CONTACT_LINE = f"{NAME}  ·  {STREET}, {CITY}, {COUNTRY}  ·  {PHONE}  ·  {EMAIL}  ·  {WEB}"

PREFIX = shlex.split(os.environ.get("CHRONOS_RENDER_PREFIX", ""))


def run(cmd, heavy=False, **kw):
    """Run a command; heavy ones (Chrome, LibreOffice) go through the prefix."""
    cmd = [str(c) for c in cmd]
    if heavy:
        cmd = PREFIX + cmd
    return subprocess.run(cmd, check=True, **kw)


# --- Photos ----------------------------------------------------------------
# The website's own pictures (src/assets/), cropped and compressed for print:
# about 200 dpi at the size each document uses them.

WORK_IDS = [
    "ishara", "pre-university", "landmine-robot", "fpv-drone", "emotion-recognition-autism",
    "road-speed-audit", "rotor-fault-recovery", "imu-bench", "star-tracker",
    "thermal-super-resolution", "aerial-super-resolution", "chronos-website", "easypid",
    "pid-light-tracker",
]
STILLS = ["wide-2-commitment", "wide-3-production", "wide-4-society", "wide-0-departure",
          "wide-1-consumption"]
EXHIBITS = {"rover": "#ffffff", "circuit": "#ffffff", "glove": C["night-background"]}


def photos(website):
    from PIL import Image

    def show(path):
        out = subprocess.run(["git", "-C", website, "show", f"origin/development:{path}"],
                             check=True, capture_output=True).stdout
        return Image.open(io.BytesIO(out))

    def listing(folder):
        out = subprocess.run(["git", "-C", website, "ls-tree", "--name-only",
                              "origin/development", folder + "/"],
                             check=True, capture_output=True, text=True).stdout
        return out.split()

    def save_jpeg(image, path, quality=80):
        path.parent.mkdir(parents=True, exist_ok=True)
        image.convert("RGB").save(path, "JPEG", quality=quality, optimize=True, progressive=True)

    # Work: the site's cards carry a Night band with the logo along the
    # bottom (from y = 860 of 1000); the documents set their own captions.
    for wid in WORK_IDS:
        image = show(f"src/assets/work/{wid}.jpg")
        w, h = image.size
        image = image.crop((0, 0, w, round(h * 0.86)))
        image.thumbnail((1400, 1400))
        save_jpeg(image, ASSETS / "work" / f"{wid}.jpg", 78)

    # Portraits, 4:5: only the people who have one (no placeholders).
    for path in listing("src/assets/people"):
        if not re.search(r"\.(jpe?g|png|webp|avif)$", path):
            continue
        image = show(path)
        w, h = image.size
        if w / h > 0.8:
            cw = round(h * 0.8)
            image = image.crop(((w - cw) // 2, 0, (w - cw) // 2 + cw, h))
        image = image.resize((720, 900), Image.LANCZOS)
        save_jpeg(image, ASSETS / "people" / (Path(path).stem + ".jpg"), 80)

    # The homepage film's stills (the journey) and the 3D exhibits.
    for still in STILLS:
        image = show(f"src/assets/journey/stills/{still}.webp")
        save_jpeg(image, ASSETS / "film" / f"{still[5:]}.jpg", 82)
    # The renders are transparent; each is laid on the ground of the page it
    # sits on and saved as JPEG (PDFs keep JPEGs as they are, but re-encode
    # transparent pictures losslessly, which triples their size).
    for name, ground in EXHIBITS.items():
        image = show(f"src/assets/exhibits/stills/{name}.webp").convert("RGBA")
        image.thumbnail((1200, 1200))
        flat = Image.new("RGB", image.size, ground)
        flat.paste(image, mask=image.getchannel("A"))
        save_jpeg(flat, ASSETS / "renders" / f"{name}.jpg", 88)
    print("photos: assets/ refreshed from", website)

# --- Word ------------------------------------------------------------------
# Every Word file shares one setup: A4, the brand's fonts and colours as named
# styles (so typing stays on brand), the letterhead in the header and the
# contact line and page numbers in the footer. The fonts are embedded, so
# the files look right in Word even where the fonts aren't installed; Google
# Docs has all three fonts itself (Drive > Upload > Open with Google Docs).

INK, MUTED, RED_TEXT, RULE, TONE = "243B49", "56646D", "9C3231", "C4D1D7", "EEF3F5"
DISPLAY, TEXT, SERIF = "Bricolage Grotesque", "Figtree", "Newsreader"
WORDMARK_PNG = ROOT / "logo" / "png" / "chronos-wordmark-red-1200w.png"


def _docx():
    """python-docx and its helpers, imported only when the Word step runs."""
    import docx
    from docx.enum.section import WD_SECTION
    from docx.enum.style import WD_STYLE_TYPE
    from docx.enum.table import WD_TABLE_ALIGNMENT, WD_CELL_VERTICAL_ALIGNMENT
    from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK, WD_TAB_ALIGNMENT, WD_LINE_SPACING
    from docx.oxml import OxmlElement
    from docx.oxml.ns import qn
    from docx.shared import Mm, Pt, RGBColor, Emu
    return locals()


def _el(tag, **attrs):
    from docx.oxml import OxmlElement
    from docx.oxml.ns import qn
    el = OxmlElement(tag)
    for k, v in attrs.items():
        el.set(qn(f"w:{k}") if ":" not in k else qn(k), str(v))
    return el


def _xml(obj):
    """The XML element behind a paragraph, run, style or element."""
    for attr in ("_p", "_r", "element"):
        if hasattr(obj, attr):
            return getattr(obj, attr)
    return obj


def _font(rpr_owner, name):
    """Set every font slot of a style or run to `name`, dropping theme fonts."""
    from docx.oxml.ns import qn
    rpr = _xml(rpr_owner).get_or_add_rPr()
    fonts = rpr.find(qn("w:rFonts"))
    if fonts is None:
        fonts = _el("w:rFonts")
        rpr.insert(0, fonts)
    for attr in list(fonts.attrib):
        if "Theme" in attr or "theme" in attr:
            del fonts.attrib[attr]
    for slot in ("ascii", "hAnsi", "cs", "eastAsia"):
        fonts.set(qn(f"w:{slot}"), name)


def _tracking(rpr_owner, points):
    """Letter-spacing, in points (negative tightens)."""
    from docx.oxml.ns import qn
    rpr = _xml(rpr_owner).get_or_add_rPr()
    for old in rpr.findall(qn("w:spacing")):
        rpr.remove(old)
    rpr.append(_el("w:spacing", val=round(points * 20)))


def _colour(rpr_owner, hex_):
    from docx.oxml.ns import qn
    rpr = _xml(rpr_owner).get_or_add_rPr()
    for old in rpr.findall(qn("w:color")):
        rpr.remove(old)
    rpr.append(_el("w:color", val=hex_))


def _borders(ppr_owner, **sides):
    """Paragraph borders: side=(colour, size in eighths of a point, space in pt)."""
    from docx.oxml.ns import qn
    ppr = _xml(ppr_owner).get_or_add_pPr()
    for old in ppr.findall(qn("w:pBdr")):
        ppr.remove(old)
    bdr = _el("w:pBdr")
    for side in ("top", "left", "bottom", "right"):
        if side in sides:
            colour, size, space = sides[side]
            bdr.append(_el(f"w:{side}", val="single", sz=size, space=space, color=colour))
    ppr.append(bdr)


def _shade(ppr_owner, fill):
    from docx.oxml.ns import qn
    ppr = _xml(ppr_owner).get_or_add_pPr()
    for old in ppr.findall(qn("w:shd")):
        ppr.remove(old)
    ppr.append(_el("w:shd", val="clear", color="auto", fill=fill))


def _cell(cell, fill=None, borders=None, margins=None, valign=None):
    """Cell shading, borders (side=(colour, eighths of a point) or None) and margins (mm)."""
    from docx.oxml.ns import qn
    tcpr = cell._tc.get_or_add_tcPr()
    if borders is not None:
        for old in tcpr.findall(qn("w:tcBorders")):
            tcpr.remove(old)
        b = _el("w:tcBorders")
        for side in ("top", "left", "bottom", "right"):
            spec = borders.get(side)
            if spec:
                b.append(_el(f"w:{side}", val="single", sz=spec[1], space=0, color=spec[0]))
            else:
                b.append(_el(f"w:{side}", val="nil"))
        tcpr.append(b)
    if fill:
        for old in tcpr.findall(qn("w:shd")):
            tcpr.remove(old)
        tcpr.append(_el("w:shd", val="clear", color="auto", fill=fill))
    if margins:
        for old in tcpr.findall(qn("w:tcMar")):
            tcpr.remove(old)
        m = _el("w:tcMar")
        for side, mm in margins.items():
            m.append(_el(f"w:{side}", w=round(mm * 56.7), type="dxa"))
        tcpr.append(m)
    if valign:
        for old in tcpr.findall(qn("w:vAlign")):
            tcpr.remove(old)
        tcpr.append(_el("w:vAlign", val=valign))


def _table_borders_off(table):
    """No borders, and no cell padding on the left: the text lines up with
    the paragraphs around the table."""
    from docx.oxml.ns import qn
    tblpr = table._tbl.tblPr
    for tag in ("w:tblBorders", "w:tblCellMar"):
        for old in tblpr.findall(qn(tag)):
            tblpr.remove(old)
    b = _el("w:tblBorders")
    for side in ("top", "left", "bottom", "right", "insideH", "insideV"):
        b.append(_el(f"w:{side}", val="nil"))
    tblpr.append(b)
    m = _el("w:tblCellMar")
    m.append(_el("w:left", w=0, type="dxa"))
    m.append(_el("w:right", w=113, type="dxa"))
    tblpr.append(m)


def _field(paragraph, instr, placeholder="1", bold=None, colour=None):
    """A Word field (PAGE, NUMPAGES, TOC, SEQ...) as a simple field."""
    fld = _el("w:fldSimple", instr=f" {instr} ")
    run = _el("w:r")
    rpr = _el("w:rPr")
    if bold:
        rpr.append(_el("w:b"))
    if colour:
        rpr.append(_el("w:color", val=colour))
    run.append(rpr)
    t = _el("w:t")
    t.text = placeholder
    run.append(t)
    fld.append(run)
    paragraph._p.append(fld)


STYLE_SPECS = {
    # name: (font, size pt, bold, colour, tracking pt, caps, before, after, line, keep_next)
    "Normal": (TEXT, 10, False, INK, 0, False, 0, 6, 1.4, False),
    "Title": (DISPLAY, 30, True, INK, -0.9, False, 0, 8, 0.98, True),
    "Subtitle": (TEXT, 13, False, MUTED, 0, False, 0, 14, 1.35, False),
    "Heading 1": (DISPLAY, 17, True, INK, -0.4, False, 20, 6, 1.08, True),
    "Heading 2": (DISPLAY, 12.5, True, INK, -0.15, False, 14, 4, 1.15, True),
    "Heading 3": (TEXT, 7.5, True, RED_TEXT, 1.2, True, 12, 3, 1.3, True),
    "Caption": (TEXT, 8, False, MUTED, 0, False, 4, 12, 1.35, False),
    "Header": (TEXT, 7, False, MUTED, 0, False, 0, 0, 1.2, False),
    "Footer": (TEXT, 7, False, MUTED, 0, False, 0, 0, 1.3, False),
    "Body Text": (TEXT, 10, False, INK, 0, False, 0, 6, 1.4, False),
}
CUSTOM_STYLES = {
    "Label": (TEXT, 7, True, MUTED, 1.1, True, 0, 3, 1.25, True),
    "Callout": (TEXT, 10, False, INK, 0, False, 8, 14, 1.4, False),
    "Small": (TEXT, 8.5, False, MUTED, 0, False, 0, 4, 1.4, False),
    "Lead": (TEXT, 12.5, False, MUTED, 0, False, 0, 12, 1.4, False),
}


def _style_paragraph(style, spec):
    from docx.shared import Pt, RGBColor
    from docx.oxml.ns import qn
    font_name, size, bold, colour, tracking, caps, before, after, line, keep = spec
    _font(style.element, font_name)
    style.font.size = Pt(size)
    style.font.bold = bold
    style.font.italic = False
    style.font.all_caps = caps
    style.font.color.rgb = RGBColor.from_string(colour)
    # Drop theme colours, which would win over the colour above.
    rpr = style.element.get_or_add_rPr()
    for c in rpr.findall(qn("w:color")):
        for attr in list(c.attrib):
            if "theme" in attr:
                del c.attrib[attr]
    if tracking:
        _tracking(style.element, tracking)
    pf = style.paragraph_format
    pf.space_before = Pt(before)
    pf.space_after = Pt(after)
    pf.line_spacing = line
    pf.keep_with_next = keep
    # The default template's Title has a blue rule under it: remove it.
    ppr = style.element.get_or_add_pPr()
    for old in ppr.findall(qn("w:pBdr")):
        ppr.remove(old)


TABLE_STYLE = f"""
<w:style xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main" w:type="table" w:customStyle="1" w:styleId="ChronosTable">
  <w:name w:val="Chronos Table"/><w:basedOn w:val="TableNormal"/><w:uiPriority w:val="40"/><w:qFormat/>
  <w:pPr><w:spacing w:before="0" w:after="0" w:line="276" w:lineRule="auto"/></w:pPr>
  <w:rPr><w:sz w:val="18"/><w:szCs w:val="18"/></w:rPr>
  <w:tblPr>
    <w:tblBorders>
      <w:top w:val="nil"/><w:left w:val="nil"/><w:bottom w:val="single" w:sz="4" w:space="0" w:color="{RULE}"/>
      <w:right w:val="nil"/><w:insideH w:val="single" w:sz="4" w:space="0" w:color="{RULE}"/><w:insideV w:val="nil"/>
    </w:tblBorders>
    <w:tblCellMar><w:top w:w="96" w:type="dxa"/><w:left w:w="0" w:type="dxa"/><w:bottom w:w="96" w:type="dxa"/><w:right w:w="170" w:type="dxa"/></w:tblCellMar>
  </w:tblPr>
  <w:tblStylePr w:type="firstRow">
    <w:rPr><w:b/><w:caps/><w:color w:val="{MUTED}"/><w:spacing w:val="20"/><w:sz w:val="14"/><w:szCs w:val="14"/></w:rPr>
    <w:tcPr><w:tcBorders><w:bottom w:val="single" w:sz="8" w:space="0" w:color="{INK}"/></w:tcBorders></w:tcPr>
  </w:tblStylePr>
  <w:tblStylePr w:type="lastRow">
    <w:rPr><w:b/></w:rPr>
    <w:tcPr><w:tcBorders><w:top w:val="single" w:sz="8" w:space="0" w:color="{INK}"/><w:bottom w:val="nil"/></w:tcBorders></w:tcPr>
  </w:tblStylePr>
</w:style>
"""


def _static_font(file, axes, family, style, weight, bold=False, italic=False):
    """A static TTF instance of one of the kit's variable fonts, named for Word."""
    from fontTools.ttLib import TTFont
    from fontTools.varLib import instancer
    font = TTFont(ROOT / "fonts" / file)
    font.flavor = None
    font = instancer.instantiateVariableFont(font, axes)
    name = font["name"]
    for record in list(name.names):
        if record.nameID in (1, 2, 4, 6, 16, 17, 21, 22, 25):
            name.removeNames(nameID=record.nameID)
    name.setName(family, 1, 3, 1, 0x409)
    name.setName(style, 2, 3, 1, 0x409)
    name.setName(f"{family} {style}", 4, 3, 1, 0x409)
    name.setName(f"{family.replace(' ', '')}-{style.replace(' ', '')}", 6, 3, 1, 0x409)
    os2 = font["OS/2"]
    os2.usWeightClass = weight
    os2.fsType = 0  # installable embedding (the fonts are SIL OFL)
    sel = os2.fsSelection & ~0b1100001  # clear italic, bold, regular
    sel |= (1 << 5 if bold else 0) | (1 << 0 if italic else 0) | (0 if bold or italic else 1 << 6)
    os2.fsSelection = sel
    font["head"].macStyle = (1 if bold else 0) | (2 if italic else 0)
    buf = io.BytesIO()
    font.save(buf)
    return buf.getvalue()


# (font name in Word, slot, file, axes, style, weight, bold, italic)
EMBEDDED = [
    (TEXT, "Regular", "figtree-latin.woff2", {"wght": 400}, "Regular", 400, False, False),
    (TEXT, "Bold", "figtree-latin.woff2", {"wght": 700}, "Bold", 700, True, False),
    (DISPLAY, "Regular", "bricolage-grotesque-latin.woff2", {"wght": 600, "opsz": 24}, "Regular", 400, False, False),
    (DISPLAY, "Bold", "bricolage-grotesque-latin.woff2", {"wght": 800, "opsz": 48}, "Bold", 700, True, False),
    (SERIF, "Italic", "newsreader-italic-latin.woff2", {"wght": 400}, "Italic", 400, False, True),
]
_FONT_CACHE = {}


# Word reads its XML strictly: the children of these elements must come in the
# schema's order (ECMA-376), or Word reports the file as damaged. The helpers
# above add elements where convenient; this puts them in order before saving.
_ORDER = {
    "rPr": "rStyle rFonts b bCs i iCs caps smallCaps strike dstrike outline shadow emboss imprint "
           "noProof snapToGrid vanish webHidden color spacing w kern position sz szCs highlight u "
           "effect bdr shd fitText vertAlign rtl cs em lang eastAsianLayout specVanish oMath",
    "pPr": "pStyle keepNext keepLines pageBreakBefore framePr widowControl numPr suppressLineNumbers "
           "pBdr shd tabs suppressAutoHyphens kinsoku wordWrap overflowPunct topLinePunct autoSpaceDE "
           "autoSpaceDN bidi adjustRightInd snapToGrid spacing ind contextualSpacing mirrorIndents "
           "suppressOverlap jc textDirection textAlignment textboxTightWrap outlineLvl divId cnfStyle "
           "rPr sectPr pPrChange",
    "tcPr": "cnfStyle tcW gridSpan hMerge vMerge tcBorders shd noWrap tcMar textDirection tcFitText "
            "vAlign hideMark headers cellIns cellDel cellMerge tcPrChange",
    "tblPr": "tblStyle tblpPr tblOverlap bidiVisual tblStyleRowBandSize tblStyleColBandSize tblW jc "
             "tblCellSpacing tblInd tblBorders shd tblLayout tblCellMar tblLook tblCaption tblDescription",
    "settings": "writeProtection view zoom removePersonalInformation removeDateAndTime "
                "doNotDisplayPageBoundaries displayBackgroundShape printPostScriptOverText "
                "printFractionalCharacterWidth printFormsData embedTrueTypeFonts embedSystemFonts "
                "saveSubsetFonts saveFormsData mirrorMargins alignBordersAndEdges "
                "bordersDoNotSurroundHeader bordersDoNotSurroundFooter gutterAtTop hideSpellingErrors "
                "hideGrammaticalErrors activeWritingStyle proofState formsDesign attachedTemplate "
                "linkStyles stylePaneFormatFilter stylePaneSortMethod documentType mailMerge revisionView "
                "trackRevisions doNotTrackMoves doNotTrackFormatting documentProtection "
                "autoFormatOverride styleLockTheme styleLockQFSet defaultTabStop autoHyphenation "
                "consecutiveHyphenLimit hyphenationZone doNotHyphenateCaps showEnvelope summaryLength "
                "clickAndTypeStyle defaultTableStyle evenAndOddHeaders bookFoldRevPrinting "
                "bookFoldPrinting bookFoldPrintingSheets drawingGridHorizontalSpacing "
                "drawingGridVerticalSpacing displayHorizontalDrawingGridEvery "
                "displayVerticalDrawingGridEvery doNotUseMarginsForDrawingGridOrigin "
                "drawingGridHorizontalOrigin drawingGridVerticalOrigin doNotShadeFormData "
                "noPunctuationKerning characterSpacingControl printTwoOnOne strictFirstAndLastChars "
                "noLineBreaksAfter noLineBreaksBefore savePreviewPicture doNotValidateAgainstSchema "
                "saveInvalidXml ignoreMixedContent alwaysShowPlaceholderText doNotDemarcateInvalidXml "
                "saveXmlDataOnly useXSLTWhenSaving saveThroughXslt showXMLTags "
                "alwaysMergeEmptyNamespace updateFields hdrShapeDefaults footnotePr endnotePr compat "
                "docVars rsids mathPr attachedSchema themeFontLang clrSchemeMapping "
                "doNotIncludeSubdocsInStats doNotAutoCompressPictures forceUpgrade captions "
                "readModeInkLockDown smartTagType schemaLibrary shapeDefaults doNotEmbedSmartTags "
                "decimalSymbol listSeparator",
}
_ORDER = {k: {name: i for i, name in enumerate(v.split())} for k, v in _ORDER.items()}
_W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"


def _reorder(xml):
    """The XML of one part, with the children of rPr, pPr, tcPr, tblPr and
    settings in the schema's order (and duplicates of a property dropped)."""
    from lxml import etree
    root = etree.fromstring(xml)
    for local, order in _ORDER.items():
        for el in root.iter(_W + local):
            children = list(el)
            seen, keep = set(), []
            for child in reversed(children):  # the last one set wins
                name = etree.QName(child).localname if isinstance(child.tag, str) else None
                if local != "settings" and name in order and name != "rPr" and name in seen:
                    continue
                seen.add(name)
                keep.append(child)
            keep.reverse()
            for child in children:
                el.remove(child)
            keep.sort(key=lambda c: order.get(etree.QName(c).localname if isinstance(c.tag, str) else "", 999))
            for child in keep:
                el.append(child)
    return etree.tostring(root, xml_declaration=True, encoding="UTF-8", standalone=True)


def _embed_fonts(path):
    """Embed the brand fonts in a saved .docx (obfuscated, as Word does)."""
    files = {}
    with zipfile.ZipFile(path) as z:
        for info in z.infolist():
            files[info.filename] = z.read(info.filename)
    fonts = files["word/fontTable.xml"].decode()
    rels = []
    by_font = {}
    for i, (family, slot, file, axes, style, weight, bold, italic) in enumerate(EMBEDDED, 1):
        cache_key = (file, tuple(sorted(axes.items())), family, style)
        if cache_key not in _FONT_CACHE:
            _FONT_CACHE[cache_key] = _static_font(file, axes, family, style, weight, bold, italic)
        data = bytearray(_FONT_CACHE[cache_key])
        # A fixed key per font keeps rebuilds byte-stable.
        guid = str(uuid.uuid5(uuid.NAMESPACE_URL, f"chronosleb.com/fonts/{family}/{slot}")).upper()
        key = bytes.fromhex(guid.replace("-", ""))[::-1]
        for j in range(32):
            data[j] ^= key[j % 16]
        files[f"word/fonts/font{i}.odttf"] = bytes(data)
        rels.append(f'<Relationship Id="rIdFont{i}" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/font" Target="fonts/font{i}.odttf"/>')
        by_font.setdefault(family, []).append(f'<w:embed{slot} r:id="rIdFont{i}" w:fontKey="{{{guid}}}"/>')
    # Replace any existing entries for our fonts with full ones.
    for family, embeds in by_font.items():
        fonts = re.sub(rf'<w:font w:name="{re.escape(family)}">.*?</w:font>', "", fonts, flags=re.S)
        entry = (f'<w:font w:name="{family}"><w:charset w:val="00"/><w:family w:val="swiss"/>'
                 f'<w:pitch w:val="variable"/>{"".join(embeds)}</w:font>')
        fonts = fonts.replace("</w:fonts>", entry + "</w:fonts>")
    if 'xmlns:r="' not in fonts.split(">", 2)[1]:
        fonts = fonts.replace("<w:fonts ", '<w:fonts xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships" ', 1)
    files["word/fontTable.xml"] = fonts.encode()
    files["word/_rels/fontTable.xml.rels"] = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
        + "".join(rels) + "</Relationships>").encode()
    types = files["[Content_Types].xml"].decode()
    if 'Extension="odttf"' not in types:
        types = types.replace("</Types>", '<Default Extension="odttf" ContentType="application/vnd.openxmlformats-officedocument.obfuscatedFont"/></Types>')
    files["[Content_Types].xml"] = types.encode()
    settings = files["word/settings.xml"].decode()
    if "embedTrueTypeFonts" not in settings:
        settings = re.sub(r"(<w:settings[^>]*>)", r"\1<w:embedTrueTypeFonts/>", settings, count=1)
    files["word/settings.xml"] = settings.encode()
    for name in list(files):
        if re.fullmatch(r"word/(document|styles|settings|header\d*|footer\d*)\.xml", name):
            files[name] = _reorder(files[name])
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as z:
        for name in sorted(files, key=lambda n: (n != "[Content_Types].xml", n)):
            info = zipfile.ZipInfo(name, date_time=(2026, 12, 1, 0, 0, 0))
            info.compress_type = zipfile.ZIP_DEFLATED
            z.writestr(info, files[name])


def _theme_fonts(doc):
    """The theme's heading and body fonts, so Word's font menu offers them."""
    for rel in doc.part.rels.values():
        if rel.reltype.endswith("/theme"):
            xml = rel.target_part.blob.decode()
            xml = re.sub(r'(<a:majorFont>\s*<a:latin typeface=")[^"]*', rf"\g<1>{DISPLAY}", xml)
            xml = re.sub(r'(<a:minorFont>\s*<a:latin typeface=")[^"]*', rf"\g<1>{TEXT}", xml)
            rel.target_part._blob = xml.encode()


def new_document(running_title, first_page="letterhead"):
    """A Word document on the Chronos letterhead.

    first_page: "letterhead" (the wordmark and the label on page 1, a small
    wordmark from page 2), or "cover" (nothing on page 1: the document draws
    its own cover)."""
    d = _docx()
    Mm, Pt, RGBColor = d["Mm"], d["Pt"], d["RGBColor"]
    WD_TAB_ALIGNMENT, WD_ALIGN_PARAGRAPH = d["WD_TAB_ALIGNMENT"], d["WD_ALIGN_PARAGRAPH"]
    WD_STYLE_TYPE = d["WD_STYLE_TYPE"]
    qn = d["qn"]
    doc = d["docx"].Document()
    core = doc.core_properties
    core.author = NAME
    core.title = running_title
    core.comments = "Chronos brand kit: templates/documents (scripts/build_documents.py)"
    _theme_fonts(doc)

    # Defaults: the brand's text font everywhere, no theme fonts or colours.
    styles = doc.styles
    defaults = styles.element.find(qn("w:docDefaults"))
    rpr_default = defaults.find(qn("w:rPrDefault")).find(qn("w:rPr"))
    fonts = rpr_default.find(qn("w:rFonts"))
    for attr in list(fonts.attrib):
        del fonts.attrib[attr]
    for slot in ("ascii", "hAnsi", "cs", "eastAsia"):
        fonts.set(qn(f"w:{slot}"), TEXT)
    lang = rpr_default.find(qn("w:lang"))
    if lang is not None:
        lang.set(qn("w:val"), "en-GB")
    for name, spec in STYLE_SPECS.items():
        _style_paragraph(styles[name], spec)
    # The template's Header and Footer styles carry centre and right tabs:
    # drop them, so each line's own right tab at the margin is the one used.
    for name in ("Header", "Footer"):
        ppr = styles[name].element.get_or_add_pPr()
        for tabs in ppr.findall(qn("w:tabs")):
            ppr.remove(tabs)
    for name, spec in CUSTOM_STYLES.items():
        style = styles.add_style(name, WD_STYLE_TYPE.PARAGRAPH)
        style.base_style = styles["Normal"]
        style.quick_style = True
        _style_paragraph(style, spec)
    callout = styles["Callout"]
    _shade(callout.element, TONE)
    _borders(callout.element, top=(TONE, 4, 8), left=(TONE, 4, 9), bottom=(TONE, 4, 8), right=(TONE, 4, 9))
    callout.paragraph_format.left_indent = Mm(3.3)
    callout.paragraph_format.right_indent = Mm(3.3)
    for name in ("List Bullet", "List Number"):
        st = styles[name]
        st.paragraph_format.space_after = Pt(3)
        st.paragraph_format.line_spacing = 1.4
    # One red word in a headline: Newsreader italic, the red text colour.
    accent = styles.add_style("Accent word", WD_STYLE_TYPE.CHARACTER)
    _font(accent.element, SERIF)
    accent.font.italic = True
    accent.font.bold = False
    accent.font.color.rgb = RGBColor.from_string(RED_TEXT)
    accent.quick_style = True
    link = styles["Hyperlink"] if "Hyperlink" in [s.name for s in styles] else None
    if link is not None:
        link.font.color.rgb = RGBColor.from_string(RED_TEXT)
    # TOC entries.
    for level, (size, bold) in {1: (10, True), 2: (9.5, False)}.items():
        name = f"TOC {level}"
        try:
            st = styles[name]
        except KeyError:
            st = styles.add_style(name, WD_STYLE_TYPE.PARAGRAPH)
            st.base_style = styles["Normal"]
        st.font.size = Pt(size)
        st.font.bold = bold
        st.paragraph_format.space_before = Pt(6 if level == 1 else 0)
        st.paragraph_format.space_after = Pt(3)
        st.paragraph_format.left_indent = Mm(0 if level == 1 else 6)
        st.paragraph_format.tab_stops.add_tab_stop(Mm(170), WD_TAB_ALIGNMENT.RIGHT)
    from lxml import etree
    styles.element.append(etree.fromstring(TABLE_STYLE))

    # The page.
    section = doc.sections[0]
    section.page_width, section.page_height = Mm(210), Mm(297)
    section.left_margin = section.right_margin = Mm(20)
    section.top_margin, section.bottom_margin = Mm(24), Mm(24)
    section.header_distance, section.footer_distance = Mm(11), Mm(10)
    section.different_first_page_header_footer = True

    # Footer, every page but a cover: the contact line, the page number.
    def footer(target):
        p = target.paragraphs[0]
        p.style = styles["Footer"]
        p.paragraph_format.tab_stops.add_tab_stop(Mm(170), WD_TAB_ALIGNMENT.RIGHT)
        _borders(p, top=(RULE, 4, 7))
        p.add_run(CONTACT_LINE.replace("  ", " "))
        p.add_run("\t")
        _field(p, "PAGE", "1", bold=True, colour=INK)
        r = p.add_run(" / ")
        r.font.color.rgb = RGBColor.from_string(INK)
        r.bold = True
        _field(p, "NUMPAGES", "1", bold=True, colour=INK)

    footer(section.footer)

    # Pages 2+: a small wordmark and the document's name.
    p = section.header.paragraphs[0]
    p.style = styles["Header"]
    p.paragraph_format.tab_stops.add_tab_stop(Mm(170), WD_TAB_ALIGNMENT.RIGHT)
    p.add_run().add_picture(str(WORDMARK_PNG), width=Mm(22))
    r = p.add_run("\t" + running_title.upper())
    r.bold = True
    r.font.size = Pt(6.5)
    _tracking(r._r, 1.1)

    if first_page == "cover":
        # A cover has neither: make both, empty, so nothing falls back to page 2's.
        section.first_page_header.is_linked_to_previous = False
        section.first_page_footer.is_linked_to_previous = False
    if first_page == "letterhead":
        footer(section.first_page_footer)
        header = section.first_page_header
        table = header.add_table(rows=1, cols=2, width=Mm(170))
        _table_borders_off(table)
        left, right = table.rows[0].cells
        left.width, right.width = Mm(100), Mm(70)
        for c in (left, right):
            _cell(c, borders={"bottom": (RULE, 4)}, margins={"left": 0, "right": 0, "bottom": 4.5}, valign="bottom")
        left.paragraphs[0].add_run().add_picture(str(WORDMARK_PNG), width=Mm(38))
        kp = right.paragraphs[0]
        kp.alignment = WD_ALIGN_PARAGRAPH.RIGHT
        kp.paragraph_format.space_after = Pt(1)
        kr = kp.add_run("Lebanese engineering lab\nand startup incubator".upper())
        kr.bold = True
        kr.font.size = Pt(6.5)
        kr.font.color.rgb = RGBColor.from_string(MUTED)
        _tracking(kr._r, 1.1)
        # Drop the empty paragraph Word puts before a header table.
        first = header.paragraphs[0]
        if not first.text and first._p.getnext() is not None:
            first._p.getparent().remove(first._p)
        spacer = header.add_paragraph()
        spacer.paragraph_format.space_after = Pt(18)
        spacer.style = styles["Header"]
        section.top_margin = Mm(24)
    return doc


def para(doc, text="", style=None, accent=None, bold_lead=None, after=None, before=None, keep=None):
    """A paragraph. accent: one word of a headline set as the red accent word.
    bold_lead: a bold first phrase."""
    from docx.shared import Pt
    p = doc.add_paragraph(style=style)
    if bold_lead:
        p.add_run(bold_lead).bold = True
    if accent and accent in text:
        before_t, after_t = text.split(accent, 1)
        p.add_run(before_t)
        p.add_run(accent, style="Accent word")
        p.add_run(after_t)
    elif text:
        p.add_run(text)
    if after is not None:
        p.paragraph_format.space_after = Pt(after)
    if before is not None:
        p.paragraph_format.space_before = Pt(before)
    if keep is not None:
        p.paragraph_format.keep_with_next = keep
    return p


def data_table(doc, header, rows, widths, numeric=(), total=None, style_header=True):
    """A table in the brand's style: labels for the header, quiet rules,
    figures on the right; total: a last row in bold over a dark rule."""
    from docx.shared import Mm, Pt, RGBColor
    from docx.enum.text import WD_ALIGN_PARAGRAPH
    all_rows = [header] + rows + ([total] if total else [])
    table = doc.add_table(rows=len(all_rows), cols=len(header))
    table.style = doc.styles["Chronos Table"]
    table.autofit = False
    for j, w in enumerate(widths):
        table.columns[j].width = Mm(w)
    for i, row in enumerate(all_rows):
        is_head, is_total = i == 0, total is not None and i == len(all_rows) - 1
        for j, value in enumerate(row):
            cell = table.rows[i].cells[j]
            cell.width = Mm(widths[j])
            p = cell.paragraphs[0]
            p.paragraph_format.space_after = Pt(0)
            p.paragraph_format.line_spacing = 1.3
            # Short tables stay on one page: every row keeps with the next.
            p.paragraph_format.keep_with_next = i < len(all_rows) - 1
            run = p.add_run(value)
            if j in numeric:
                p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
            if is_head:
                run.bold = True
                run.font.all_caps = True
                run.font.size = Pt(6.8)
                run.font.color.rgb = RGBColor.from_string(MUTED)
                _tracking(run._r, 1.0)
                _cell(cell, borders={"bottom": (INK, 8)}, margins={"top": 0, "bottom": 2, "left": 0, "right": 3})
            elif is_total:
                run.bold = True
                run.font.size = Pt(10.5)
                _cell(cell, borders={"top": (INK, 8)}, margins={"top": 2.4, "bottom": 1.6, "left": 0, "right": 3})
            else:
                run.font.size = Pt(9.5)
                _cell(cell, borders={"bottom": (RULE, 4)}, margins={"top": 2, "bottom": 2, "left": 0, "right": 3})
    # Header row repeats on a new page; rows don't split.
    from docx.oxml.ns import qn
    trpr = table.rows[0]._tr.get_or_add_trPr()
    trpr.append(_el("w:tblHeader"))
    for row in table.rows:
        row._tr.get_or_add_trPr().append(_el("w:cantSplit"))
    after = doc.add_paragraph()
    after.paragraph_format.space_after = Pt(2)
    return table


def facts_table(doc, pairs, cols=2, widths=None):
    """Label-over-value pairs in a grid (no rules): a cover's or memo's details."""
    from docx.shared import Mm, Pt, RGBColor
    rows = (len(pairs) + cols - 1) // cols
    table = doc.add_table(rows=rows, cols=cols)
    _table_borders_off(table)
    table.autofit = False
    widths = widths or [170 / cols] * cols
    for j, w in enumerate(widths):
        table.columns[j].width = Mm(w)
    for i, (label, value) in enumerate(pairs):
        cell = table.rows[i // cols].cells[i % cols]
        cell.width = Mm(widths[i % cols])
        _cell(cell, margins={"top": 0, "bottom": 3.2, "left": 0, "right": 4})
        p = cell.paragraphs[0]
        p.style = doc.styles["Label"]
        p.paragraph_format.space_after = Pt(1.5)
        p.add_run(label)
        v = cell.add_paragraph(value)
        v.paragraph_format.space_after = Pt(0)
        v.runs[0].bold = True
    return table


def signature_table(doc, parties):
    """Signature lines side by side: (heading, name, title) for each party."""
    from docx.shared import Mm, Pt, RGBColor
    table = doc.add_table(rows=1, cols=len(parties))
    _table_borders_off(table)
    width = (170 - 12 * (len(parties) - 1)) / len(parties)
    for j in range(len(parties)):
        table.columns[j].width = Mm(width + 12)
    for cell, (head, name, title) in zip(table.rows[0].cells, parties):
        cell.width = Mm(width + 12)
        _cell(cell, margins={"left": 0, "right": 12, "top": 0, "bottom": 0})
        p = cell.paragraphs[0]
        p.style = doc.styles["Label"]
        p.add_run(head)
        line = cell.add_paragraph()
        line.paragraph_format.keep_with_next = True
        line.paragraph_format.space_before = Pt(30)
        line.paragraph_format.space_after = Pt(4)
        _borders(line, bottom=(INK, 6, 1))
        n = cell.add_paragraph()
        n.paragraph_format.space_after = Pt(0)
        n.add_run(name).bold = True
        t = cell.add_paragraph(title, style="Small")
        d = cell.add_paragraph("Date: ", style="Small")
    table.rows[0]._tr.get_or_add_trPr().append(_el("w:cantSplit"))
    return table


def anchored_picture(doc, run, path, width_mm, x_mm, y_mm, behind=True):
    """A picture placed on the page (not in the text), e.g. a cover's gear."""
    from docx.shared import Mm
    from docx.oxml.ns import qn
    from lxml import etree
    run.add_picture(str(path), width=Mm(width_mm))
    inline = run._r.find(".//" + qn("wp:inline"))
    cx, cy = inline.find(qn("wp:extent")).get("cx"), inline.find(qn("wp:extent")).get("cy")
    graphic = inline.find(qn("a:graphic"))
    docpr = inline.find(qn("wp:docPr"))
    wp = "http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing"
    anchor = etree.SubElement(inline.getparent(), f"{{{wp}}}anchor", {
        "distT": "0", "distB": "0", "distL": "0", "distR": "0", "simplePos": "0",
        "relativeHeight": "251658240", "behindDoc": "1" if behind else "0", "locked": "1",
        "layoutInCell": "1", "allowOverlap": "1"})
    etree.SubElement(anchor, f"{{{wp}}}simplePos", {"x": "0", "y": "0"})
    for axis, value in (("H", x_mm), ("V", y_mm)):
        pos = etree.SubElement(anchor, f"{{{wp}}}position{axis}", {"relativeFrom": "page"})
        etree.SubElement(pos, f"{{{wp}}}posOffset").text = str(round(value * 36000))
    etree.SubElement(anchor, f"{{{wp}}}extent", {"cx": cx, "cy": cy})
    etree.SubElement(anchor, f"{{{wp}}}effectExtent", {"l": "0", "t": "0", "r": "0", "b": "0"})
    etree.SubElement(anchor, f"{{{wp}}}wrapNone")
    anchor.append(docpr)
    etree.SubElement(anchor, f"{{{wp}}}cNvGraphicFramePr")
    anchor.append(graphic)
    inline.getparent().remove(inline)


def faint_gear():
    """The gear in Day's toned grey, for covers: a PNG made from the mark."""
    from PIL import Image
    path = Path(tempfile.gettempdir()) / "chronos-gear-tone.png"
    mark = Image.open(ROOT / "logo" / "png" / "chronos-mark-black-1024.png").convert("RGBA")
    tone = Image.new("RGBA", mark.size, (0xE6, 0xEE, 0xF1, 255))
    tone.putalpha(mark.getchannel("A"))
    tone.save(path)
    return path


def save_docx(doc, name, update_fields=False):
    path = DOCS / name
    if update_fields:
        # Word refreshes the contents when the file opens (it asks first).
        doc.settings.element.append(_el("w:updateFields", val="true"))
    doc.save(path)
    _embed_fonts(path)
    print("wrote", path.relative_to(ROOT))


def cover(doc, label, title, accent, subtitle, details, widths=None):
    """A cover page: the wordmark, a label, a big title, its details, the gear."""
    from docx.shared import Mm, Pt
    from docx.enum.text import WD_BREAK
    p = doc.add_paragraph()
    p.add_run().add_picture(str(WORDMARK_PNG), width=Mm(44))
    p.paragraph_format.space_after = Pt(0)
    anchored_picture(doc, p.add_run(), faint_gear(), 150, 118, 150)
    para(doc, label, "Label", before=150, after=8)
    t = para(doc, title, "Title", accent=accent, after=10)
    for run in t.runs:
        run.font.size = Pt(38)
    if subtitle:
        para(doc, subtitle, "Lead", after=26)
    facts_table(doc, details, cols=len(details) if len(details) <= 4 else 3, widths=widths)
    doc.add_paragraph().add_run().add_break(WD_BREAK.PAGE)


def toc(doc, entries):
    """A table of contents field, with its entries already filled in (Word
    refreshes them when the file opens, or with F9)."""
    def run(paragraph, **kw):
        r = _el("w:r")
        for tag, attrs in kw.items():
            if tag == "text":
                t = _el("w:t")
                t.text = attrs
                t.set("{http://www.w3.org/XML/1998/namespace}space", "preserve")
                r.append(t)
            elif tag == "instr":
                t = _el("w:instrText")
                t.text = attrs
                t.set("{http://www.w3.org/XML/1998/namespace}space", "preserve")
                r.append(t)
            elif tag == "fld":
                r.append(_el("w:fldChar", fldCharType=attrs))
            elif tag == "tab":
                r.append(_el("w:tab"))
        paragraph._p.append(r)

    for i, (level, text, page) in enumerate(entries):
        p = doc.add_paragraph(style=f"TOC {level}")
        if i == 0:
            run(p, fld="begin")
            run(p, instr=' TOC \\o "1-2" \\h \\z \\u ')
            run(p, fld="separate")
        run(p, text=text)
        run(p, tab=True)
        run(p, text=str(page))
        if i == len(entries) - 1:
            run(p, fld="end")


def letterhead_docx():
    doc = new_document("Letter")
    para(doc, "Recipient name", bold_lead=None, after=0).runs[0].bold = True
    for line in ["Title", "Organisation", "Street and building", "City, Country"]:
        para(doc, line, after=0)
    para(doc, "", after=14)
    p = para(doc, "", after=22)
    p.add_run("19 December 2026").bold = True
    from docx.shared import RGBColor
    p.add_run("     Our reference: CHR-L-0000     Your reference: —").font.color.rgb = RGBColor.from_string(MUTED)
    para(doc, "Subject of the letter, in one line", "Heading 2", before=0, after=12)
    para(doc, "Dear Recipient name,")
    para(doc, ("Thank you for your interest in Chronos. " + ONE_LINE))
    para(doc, "Write the purpose of your letter here, in a few short paragraphs. The styles "
              "keep it on brand: Normal for text, Heading 2 for a subject, Label for small "
              "capitals, Callout for a toned box. Page 2 onwards carries a small wordmark at "
              "the top, and every page the contact line and the page number.")
    para(doc, f"We would be glad to hear from you at {EMAIL}, or on {PHONE}.")
    para(doc, "Kind regards,", before=6, after=40)
    para(doc, "Your name", after=0).runs[0].bold = True
    para(doc, "Your title, Chronos", "Small")
    save_docx(doc, "letterhead.docx")


def proposal_docx():
    doc = new_document("Proposal", first_page="cover")
    cover(doc, "Proposal for Client name", "Project title, in a few words", "words",
          "One sentence on what this proposal offers the client.",
          [("Client", "Client name"), ("Prepared by", "Chronos"), ("Date", "19 December 2026"),
           ("Reference", "CHR-P-0000"), ("Valid until", "[Date]"), ("Contact", EMAIL)])

    para(doc, "Summary", "Heading 1", before=0)
    para(doc, "What the client needs, in two or three sentences: the problem, the context, and "
              "what a good result looks like.")
    para(doc, "What Chronos proposes, in two or three sentences: the approach, what will be "
              "delivered, and when.")

    para(doc, "About Chronos", "Heading 1")
    for text in DESCRIPTION:
        para(doc, text)
    para(doc, "What we do", "Heading 3")
    for name, note in SERVICES:
        p = doc.add_paragraph(style="List Bullet")
        p.add_run(name + ". ").bold = True
        p.add_run(note)

    para(doc, "Scope", "Heading 1")
    para(doc, "Included", "Heading 3")
    for item in ["What is included, item by item.", "Be specific: quantities, versions, places.",
                 "Each item should map to a deliverable below."]:
        doc.add_paragraph(item, style="List Bullet")
    para(doc, "Not included", "Heading 3")
    for item in ["What is out of scope, so there are no surprises.", "Anything the client provides (data, access, parts)."]:
        doc.add_paragraph(item, style="List Bullet")

    para(doc, "Deliverables", "Heading 1")
    data_table(doc, ["Deliverable", "Description", "Format"],
               [["Deliverable 1", "What it is and what it does.", "Files, hardware, report"],
                ["Deliverable 2", "What it is and what it does.", "Files, hardware, report"],
                ["Deliverable 3", "What it is and what it does.", "Files, hardware, report"]],
               [45, 85, 40])

    para(doc, "Timeline", "Heading 1")
    data_table(doc, ["Phase", "What happens", "When"],
               [["Kick-off", "Requirements agreed, access and materials in place.", "Week 1"],
                ["Design", "Concept, design and review with the client.", "Weeks [x–y]"],
                ["Build and test", "Building, testing and fixing.", "Weeks [x–y]"],
                ["Delivery", "Handover, documentation and training.", "Week [x]"]],
               [35, 100, 35])

    para(doc, "Price", "Heading 1")
    data_table(doc, ["Item", "Qty", "Unit price", "Total"],
               [["Item or phase", "1", "—", "—"], ["Item or phase", "1", "—", "—"],
                ["Item or phase", "1", "—", "—"]],
               [92, 18, 30, 30], numeric=(1, 2, 3), total=["Total (USD)", "", "", "—"])
    para(doc, "Prices are in US dollars (USD). [Say whether VAT applies.]", "Small")

    para(doc, "Terms", "Heading 1")
    for lead, text in [
        ("Scope, timing and cost ", "are agreed before work starts; changes are agreed in writing."),
        ("Payment: ", "[for example, a share on acceptance and the rest on delivery]."),
        ("Validity: ", "this proposal is valid until the date on its cover."),
        ("Confidentiality: ", "Chronos signs an NDA when you ask."),
        ("Ownership: ", "[who owns the designs, code and files on final payment]."),
    ]:
        p = doc.add_paragraph(style="List Bullet")
        p.add_run(lead).bold = True
        p.add_run(text)

    para(doc, "Acceptance", "Heading 1")
    para(doc, f"To accept this proposal, sign below and send a copy to {EMAIL}.", keep=True)
    signature_table(doc, [("For Chronos", "Name Surname", "Title"), ("For the client", "Name Surname", "Title, Client name")])
    save_docx(doc, "proposal.docx")


def report_docx():
    from docx.shared import Mm, Pt
    from docx.enum.text import WD_BREAK, WD_ALIGN_PARAGRAPH
    doc = new_document("Report", first_page="cover")
    cover(doc, "Project report", "Report title, in a few words", "words",
          "A subtitle: what the report covers, for whom.",
          [("Prepared by", "Name Surname, Name Surname"), ("For", "Client, course or program"),
           ("Date", "19 December 2026"), ("Version", "1.0")], widths=[58, 52, 38, 22])

    para(doc, "Contents", "Heading 1", before=0, after=14)
    toc(doc, [(1, "Introduction", 3), (1, "Method", 3), (2, "Setup", 3), (2, "Equipment", 3),
              (1, "Results", 4), (1, "Conclusion", 4), (1, "References", 4)])
    doc.add_paragraph().add_run().add_break(WD_BREAK.PAGE)

    para(doc, "Introduction", "Heading 1", before=0)
    para(doc, "The context and the question this report answers, in a short paragraph. Use "
              "Heading 1 for chapters and Heading 2 for sections: the contents page lists them.")
    p = para(doc, "Key result", "Callout", after=0)
    p.runs[0].bold = True
    para(doc, "A callout holds the one finding a reader must not miss: the result, a warning, or a decision.",
         "Callout")
    para(doc, "Method", "Heading 1")
    para(doc, "Setup", "Heading 2")
    para(doc, "What was built or measured, with what, and how. Keep one idea per paragraph.")
    for item in ["A list for steps or parts.", "Each item a short sentence.", "Numbers with their units: 20 mm, 5 V."]:
        doc.add_paragraph(item, style="List Bullet")
    para(doc, "Equipment", "Heading 2")
    para(doc, "Figures and tables have captions below them, numbered automatically.")

    fig = doc.add_paragraph()
    fig.alignment = WD_ALIGN_PARAGRAPH.CENTER
    fig.paragraph_format.keep_with_next = True
    fig.paragraph_format.space_before = Pt(8)
    fig.add_run().add_picture(str(ASSETS / "renders" / "rover.jpg"), width=Mm(120))
    cap = doc.add_paragraph(style="Caption")
    cap.add_run("Figure ").bold = True
    _field(cap, "SEQ Figure \\* ARABIC", "1", bold=True)
    cap.add_run(". The rover students build in the Pre-University Program (rendering).")

    cap = doc.add_paragraph(style="Caption")
    cap.paragraph_format.keep_with_next = True
    cap.paragraph_format.space_before = Pt(10)
    cap.add_run("Table ").bold = True
    _field(cap, "SEQ Table \\* ARABIC", "1", bold=True)
    cap.add_run(". The lab's equipment (from The space, chronosleb.com).")
    data_table(doc, ["Category", "Equipment", "Count"],
               [["Fabrication", "Bambu Lab A1 Combo 3D printers", "3"],
                ["Electronics", "Soldering stations", "7"],
                ["Electronics", "Electronics tools & components", "—"],
                ["Robotics", "Educational rovers", "—"]],
               [40, 100, 30], numeric=(2,))

    para(doc, "Results", "Heading 1")
    para(doc, "What happened, with the figures and tables that show it.")
    para(doc, "Conclusion", "Heading 1")
    para(doc, "What the results mean, what was learned, and what comes next.")
    para(doc, "References", "Heading 1")
    para(doc, "[1] Author, Title, Publisher, Year.", "Small")
    save_docx(doc, "report.docx", update_fields=True)


def memo_docx():
    from docx.shared import Pt
    doc = new_document("Memo")
    para(doc, "Internal memo", "Label", after=6)
    para(doc, "Memo title, in a few words", "Title", after=16)
    facts_table(doc, [("To", "Name, or the team"), ("From", "Name"), ("Date", "19 December 2026"),
                      ("Subject", "What it is about")], cols=4)
    p = doc.add_paragraph()
    _borders(p, bottom=(RULE, 4, 1))
    p.paragraph_format.space_after = Pt(14)
    para(doc, "The point first: what this memo asks or tells, in one or two sentences.")
    para(doc, "Then the background, in short paragraphs. Use Heading 2 to split it if it runs long.")
    para(doc, "Next steps", "Heading 2")
    for item in ["Who does what, by when.", "One line each."]:
        doc.add_paragraph(item, style="List Bullet")
    save_docx(doc, "memo.docx")


def minutes_docx():
    from docx.shared import Pt
    doc = new_document("Meeting minutes")
    para(doc, "Meeting minutes", "Label", after=6)
    para(doc, "Meeting name", "Title", after=16)
    facts_table(doc, [("Date", "19 December 2026"), ("Time", "10:00–11:00"), ("Place", "The lab, Beirut / online"),
                      ("Chair", "Name"), ("Notes by", "Name"), ("Present", "Names"),
                      ("Apologies", "Names")], cols=4)
    p = doc.add_paragraph()
    _borders(p, bottom=(RULE, 4, 1))
    p.paragraph_format.space_after = Pt(10)
    para(doc, "Agenda", "Heading 2", before=4)
    for item in ["First topic", "Second topic", "Any other business"]:
        doc.add_paragraph(item, style="List Number")
    para(doc, "Notes and decisions", "Heading 2")
    para(doc, "1. First topic", "Heading 3")
    para(doc, "What was said, briefly.")
    p = para(doc, "", after=8)
    p.add_run("Decision: ").bold = True
    p.add_run("what was decided.")
    para(doc, "2. Second topic", "Heading 3")
    para(doc, "What was said, briefly.")
    para(doc, "Actions", "Heading 2")
    data_table(doc, ["Action", "Owner", "Due"],
               [["What needs doing", "Name", "Date"], ["What needs doing", "Name", "Date"],
                ["What needs doing", "Name", "Date"]], [100, 40, 30])
    p = para(doc, "", before=6)
    p.add_run("Next meeting: ").bold = True
    p.add_run("date, time and place.")
    save_docx(doc, "minutes.docx")


# --- Excel -----------------------------------------------------------------

def spreadsheet():
    """spreadsheet.xlsx: a branded table to copy for internal lists, a sample
    (the lab's equipment, from the website), and named cell styles."""
    from openpyxl import Workbook
    from openpyxl.drawing.image import Image as XLImage
    from openpyxl.styles import Alignment, Border, Font, NamedStyle, PatternFill, Side
    from openpyxl.worksheet.datavalidation import DataValidation
    from openpyxl.worksheet.table import Table, TableStyleInfo

    wb = Workbook()
    wb.properties.creator = NAME
    wb.properties.title = "Chronos spreadsheet"
    thin = Side(style="thin", color=RULE)
    dark = Side(style="medium", color=INK)
    styles = {}

    def named(name, **kw):
        style = NamedStyle(name=name, **kw)
        wb.add_named_style(style)
        styles[name] = name
        return name

    # Text sits one step in from the left, figures one step in from the right,
    # so neighbouring columns never touch.
    left = Alignment(horizontal="left", vertical="center", indent=1)
    right = Alignment(horizontal="right", vertical="center", indent=1)
    base = dict(font=Font(name=TEXT, size=10, color=INK), border=Border(bottom=thin))
    named("Chronos text", alignment=left, **base)
    named("Chronos number", number_format="#,##0", alignment=right, **base)
    named("Chronos USD", number_format='"$"#,##0.00', alignment=right, **base)
    named("Chronos LBP", number_format='#,##0" LBP"', alignment=right, **base)
    named("Chronos date", number_format="d mmm yyyy", alignment=left, **base)
    named("Chronos percent", number_format="0.0%", alignment=right, **base)
    named("Chronos header", font=Font(name=TEXT, size=9, bold=True, color="FFFFFF"),
          fill=PatternFill("solid", fgColor=INK), border=Border(bottom=dark),
          alignment=Alignment(horizontal="left", vertical="center", wrap_text=True, indent=1))
    named("Chronos total", number_format='"$"#,##0.00', font=Font(name=TEXT, size=10, bold=True, color=INK),
          border=Border(top=dark), alignment=right)
    named("Chronos title", font=Font(name=DISPLAY, size=18, bold=True, color=INK))
    named("Chronos label", font=Font(name=TEXT, size=8, bold=True, color=MUTED))
    named("Chronos input", font=Font(name=TEXT, size=10, bold=True, color=RED_TEXT),
          fill=PatternFill("solid", fgColor=TONE), border=Border(bottom=thin),
          number_format="#,##0", alignment=right)

    def sheet_head(ws, title, note, width_cols):
        ws.sheet_view.showGridLines = False
        ws.row_dimensions[1].height = 30
        logo = XLImage(str(ROOT / "logo" / "png" / "chronos-wordmark-red-600w.png"))
        logo.width, logo.height = 110, round(110 * 511.75 / 1919)
        ws.add_image(logo, "A1")
        ws["A3"] = title
        ws["A3"].style = "Chronos title"
        ws.row_dimensions[3].height = 28
        ws["A4"] = note
        ws["A4"].style = "Chronos label"
        ws.page_setup.paperSize = ws.PAPERSIZE_A4
        ws.page_setup.orientation = "landscape"
        ws.page_setup.fitToWidth = 1
        ws.page_setup.fitToHeight = 0
        ws.sheet_properties.pageSetUpPr.fitToPage = True
        ws.page_margins.left = ws.page_margins.right = 0.6
        ws.page_margins.top, ws.page_margins.bottom = 0.7, 0.7
        ws.oddFooter.left.text = f"{NAME} · &A"
        ws.oddFooter.left.size = 8
        ws.oddFooter.left.color = MUTED
        ws.oddFooter.right.text = "&P / &N"
        ws.oddFooter.right.size = 8
        ws.oddFooter.right.color = INK
        ws.sheet_properties.tabColor = INK

    # The table to copy: dates, words, amounts in dollars and pounds.
    ws = wb.active
    ws.title = "Table"
    sheet_head(ws, "Table title", "INTERNAL  ·  WHAT THIS TABLE IS FOR  ·  UPDATED 19 DECEMBER 2026", 8)
    ws["F4"] = "LBP per USD"
    ws["F4"].style = "Chronos label"
    ws["F4"].alignment = Alignment(horizontal="right")
    ws["G4"].style = "Chronos input"
    ws["H4"] = "← type today’s rate"
    ws["H4"].style = "Chronos label"
    head = ["Date", "Description", "Category", "Qty", "Unit price (USD)", "Total (USD)", "Total (LBP)", "Notes"]
    widths = [14, 38, 18, 8, 16, 16, 18, 30]
    first, last = 6, 6 + 40
    for col, (name, width) in enumerate(zip(head, widths), 1):
        cell = ws.cell(row=first, column=col, value=name)
        cell.style = "Chronos header"
        if 4 <= col <= 7:
            cell.alignment = Alignment(horizontal="right", vertical="center", wrap_text=True, indent=1)
        ws.column_dimensions[cell.column_letter].width = width
    ws.row_dimensions[first].height = 24
    for row in range(first + 1, last + 1):
        ws.cell(row=row, column=1).style = "Chronos date"
        ws.cell(row=row, column=2).style = "Chronos text"
        ws.cell(row=row, column=3).style = "Chronos text"
        ws.cell(row=row, column=4).style = "Chronos number"
        ws.cell(row=row, column=5).style = "Chronos USD"
        total = ws.cell(row=row, column=6, value=f'=IF(OR(D{row}="",E{row}=""),"",D{row}*E{row})')
        total.style = "Chronos USD"
        lbp = ws.cell(row=row, column=7, value=f'=IF(OR(F{row}="",$G$4=""),"",F{row}*$G$4)')
        lbp.style = "Chronos LBP"
        ws.cell(row=row, column=8).style = "Chronos text"
        ws.row_dimensions[row].height = 20
    ws.cell(row=last + 1, column=5, value="Total").style = "Chronos total"
    ws.cell(row=last + 1, column=5).number_format = "General"
    ws.cell(row=last + 1, column=6, value=f"=SUM(F{first + 1}:F{last})").style = "Chronos total"
    t = ws.cell(row=last + 1, column=7, value=f"=SUM(G{first + 1}:G{last})")
    t.style = "Chronos total"
    t.number_format = '#,##0" LBP"'
    ws.freeze_panes = ws.cell(row=first + 1, column=1)
    ws.auto_filter.ref = f"A{first}:H{last}"
    ws.print_title_rows = f"{first}:{first}"
    valid = DataValidation(type="whole", operator="greaterThanOrEqual", formula1="0", allow_blank=True)
    ws.add_data_validation(valid)
    valid.add(f"D{first + 1}:D{last}")
    dates = DataValidation(type="date", operator="greaterThan", formula1="36526", allow_blank=True,
                           error="Type a date, for example 19/12/2026.")
    ws.add_data_validation(dates)
    dates.add(f"A{first + 1}:A{last}")

    # A sample: the lab's equipment, as The space lists it (counts where known).
    ws = wb.create_sheet("Sample")
    sheet_head(ws, "The lab’s equipment", "SAMPLE  ·  FROM THE SPACE, CHRONOSLEB.COM", 4)
    head = ["Category", "Equipment", "Count", "Where"]
    rows = [("Fabrication", "Bambu Lab A1 Combo 3D printers", 3), ("Fabrication", "Hand tools & mechanical assembly", None),
            ("Electronics", "Soldering stations", 7), ("Electronics", "Electronics tools & components", None),
            ("Robotics", "Educational rovers", None), ("Digital", "Design & programming", None)]
    for col, (name, width) in enumerate(zip(head, [18, 40, 10, 30]), 1):
        cell = ws.cell(row=6, column=col, value=name)
        cell.style = "Chronos header"
        if col == 3:
            cell.alignment = Alignment(horizontal="right", vertical="center", indent=1)
        ws.column_dimensions[cell.column_letter].width = width
    ws.row_dimensions[6].height = 24
    for i, (cat, item, count) in enumerate(rows, 7):
        ws.cell(row=i, column=1, value=cat).style = "Chronos text"
        ws.cell(row=i, column=2, value=item).style = "Chronos text"
        ws.cell(row=i, column=3, value=count).style = "Chronos number"
        ws.cell(row=i, column=4, value="The lab, Makdisi, Beirut").style = "Chronos text"
        ws.row_dimensions[i].height = 20
    ws.freeze_panes = "A7"

    # The formats, side by side, for reference.
    ws = wb.create_sheet("Formats")
    sheet_head(ws, "Formats", "THE CELL STYLES IN THIS FILE: HOME > CELL STYLES", 3)
    ws.column_dimensions["A"].width = 22
    ws.column_dimensions["B"].width = 24
    ws.column_dimensions["C"].width = 50
    for col, name in enumerate(["Style", "Example", "Use it for"], 1):
        ws.cell(row=6, column=col, value=name).style = "Chronos header"
    examples = [
        ("Chronos text", "Words", "Names, descriptions, notes"),
        ("Chronos number", 1250, "Counts and quantities"),
        ("Chronos USD", 1250.5, "Amounts in US dollars"),
        ("Chronos LBP", 1250000, "Amounts in Lebanese pounds (no decimals)"),
        ("Chronos date", "=DATE(2026,12,19)", "Dates: 19 Dec 2026"),
        ("Chronos percent", 0.125, "Shares and rates"),
        ("Chronos input", 89500, "A value to type in, such as an exchange rate"),
        ("Chronos total", 1250.5, "A total row, over a dark rule"),
    ]
    for i, (style, value, use) in enumerate(examples, 7):
        ws.cell(row=i, column=1, value=style).style = "Chronos text"
        c = ws.cell(row=i, column=2, value=value)
        c.style = style
        ws.cell(row=i, column=3, value=use).style = "Chronos text"
        ws.row_dimensions[i].height = 20
    wb.active = 0
    path = DOCS / "spreadsheet.xlsx"
    wb.save(path)
    print("wrote", path.relative_to(ROOT))


def office():
    letterhead_docx()
    proposal_docx()
    report_docx()
    memo_docx()
    minutes_docx()
    spreadsheet()


# --- Business card SVGs ------------------------------------------------------
# The card's two sides as SVG, 91 × 61 mm with the bleed, for print shops and
# design apps (Figma, Inkscape, Illustrator). The same design as
# business-card.html: change both together. Text is live (install the fonts),
# with the example details of the HTML page.

CARD_W, CARD_H = 91, 61


def _logo_path(name, x, y, width, colour):
    svg = (ROOT / "logo" / "svg" / f"chronos-{name}-red.svg").read_text()
    w, h = map(float, re.search(r'viewBox="0 0 ([\d.]+) ([\d.]+)"', svg).group(1, 2))
    d = re.search(r' d="([^"]+)"', svg).group(1)
    s = width / w
    return (f'<path transform="translate({x:.3f} {y:.3f}) scale({s:.6f})" fill="{colour}" '
            f'fill-rule="evenodd" d="{d}"/>'), h * s


def _card_svg(title, body):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{CARD_W}mm" height="{CARD_H}mm" '
            f'viewBox="0 0 {CARD_W} {CARD_H}">\n<title>{title}</title>\n'
            "<!-- 85 x 55 mm card with 3 mm bleed: trim at 3 mm, keep text 7 mm in. -->\n"
            f"{body}</svg>\n")


def cards():
    pt = 25.4 / 72  # mm per point
    ink, muted, rule = "#" + INK.lower(), "#" + MUTED.lower(), "#" + RULE.lower()
    wordmark, _ = _logo_path("wordmark", 7.5, 8, 27, C["red"])
    text = (f'font-family="Figtree, sans-serif" font-size="{6.1 * pt:.3f}" font-weight="600" fill="{ink}"')
    quiet = (f'font-family="Figtree, sans-serif" font-size="{6.1 * pt:.3f}" font-weight="500" fill="{muted}"')
    front = (
        f'<rect width="{CARD_W}" height="{CARD_H}" fill="#ffffff"/>\n{wordmark}\n'
        f'<text x="7.5" y="32.6" font-family="Bricolage Grotesque, sans-serif" font-weight="800" '
        f'font-size="{12 * pt:.3f}" letter-spacing="{-0.025 * 12 * pt:.3f}" fill="{ink}">Name Surname</text>\n'
        f'<text x="7.5" y="36.8" font-family="Figtree, sans-serif" font-weight="500" font-size="{6.6 * pt:.3f}" '
        f'fill="{muted}">Title</text>\n'
        f'<path d="M7.5 43.7H83.5" stroke="{rule}" stroke-width="{0.35 * pt:.3f}"/>\n'
        f'<text x="7.5" y="48.45" {text}>{PHONE}</text>\n'
        f'<text x="46.1" y="48.45" {text}>{EMAIL}</text>\n'
        f'<text x="7.5" y="52.15" {quiet}>{WEB}</text>\n'
        f'<text x="46.1" y="52.15" {quiet}>{STREET}, {CITY}</text>\n'
    )
    gear_w = 15.6
    gear_h = gear_w * 511.75 / 497
    gear, _ = _logo_path("mark", CARD_W / 2 - gear_w / 2, 26.4 - gear_h / 2, gear_w, "#ffffff")
    spacing = 0.22 * 5.2 * pt
    back = (
        f'<rect width="{CARD_W}" height="{CARD_H}" fill="{C["night-background"]}"/>\n{gear}\n'
        f'<text x="{CARD_W / 2 + spacing / 2:.3f}" y="47.8" text-anchor="middle" font-family="Figtree, sans-serif" '
        f'font-weight="800" font-size="{5.2 * pt:.3f}" letter-spacing="{spacing:.3f}" '
        f'fill="{C["night-muted"]}">CHRONOSLEB.COM</text>\n'
    )
    for side, body in (("front", front), ("back", back)):
        path = DOCS / f"business-card-{side}.svg"
        path.write_text(_card_svg(f"Chronos business card, {side}", body))
        print("wrote", path.relative_to(ROOT))


# --- PDFs ----------------------------------------------------------------------
# The HTML documents, printed by headless Chrome. The samples fill the fields
# from the address (chronos-fill.js reads them).

PRINTS = [
    ("letter.html?blank=1", "letterhead.pdf"),
    ("certificate.html?name=Maya%20Haddad&code=CHR-PU-2026-SAMPLE", "certificate-sample.pdf"),
    ("business-card.html?name=Rami%20Kronbi&title=Robotics%20%26%20Perception%20Engineer",
     "business-card-sample.pdf"),
    ("business-card.html?name=Rami%20Kronbi&title=Robotics%20%26%20Perception%20Engineer&marks=1",
     "business-card-sample-crop-marks.pdf"),
    ("company-profile.html", "company-profile.pdf"),
    ("one-pager.html", "one-pager.pdf"),
]


def chrome():
    for name in ("google-chrome", "google-chrome-stable", "chromium", "chromium-browser"):
        if shutil.which(name):
            return name
    sys.exit("needs Google Chrome or Chromium for the PDFs")


def print_html(page, out, profile):
    run([chrome(), "--headless=new", "--disable-gpu", "--no-pdf-header-footer",
         "--run-all-compositor-stages-before-draw", "--virtual-time-budget=5000",
         f"--user-data-dir={profile}", f"--print-to-pdf={out}", (DOCS / page.split("?")[0]).as_uri()
         + ("?" + page.split("?", 1)[1] if "?" in page else "")],
        heavy=True, capture_output=True)


def pdf():
    with tempfile.TemporaryDirectory() as tmp:
        for page, name in PRINTS:
            print_html(page, DOCS / name, Path(tmp) / "chrome")
            print("wrote", (DOCS / name).relative_to(ROOT))


# --- Previews ------------------------------------------------------------------
# The first page or two of each document, side by side on Day's toned ground,
# about 1000 px wide, for the README and pull requests.

PREVIEWS = [
    # (preview name, source file, pages, width of each page in px, share of
    # the page's height kept)
    ("letter", "letter.html", [1], 640, 1),
    ("letterhead-word", "letterhead.docx", [1], 640, 1),
    ("proposal", "proposal.html", [1, 2], 464, 1),
    ("proposal-word", "proposal.docx", [1, 2], 464, 1),
    ("report-word", "report.docx", [1, 3], 464, 1),
    ("memo-word", "memo.docx", [1], 640, 1),
    ("minutes-word", "minutes.docx", [1], 640, 1),
    ("certificate", "certificate-sample.pdf", [1], 952, 1),
    ("business-card", "business-card-sample.pdf", [1, 2], 464, 1),
    ("company-profile", "company-profile.pdf", [1, 2], 464, 1),
    ("company-profile-pages", "company-profile.pdf", list(range(1, 13)), 300, 1),
    ("one-pager", "one-pager.pdf", [1], 640, 1),
    ("spreadsheet", "spreadsheet.xlsx", [3], 952, 0.5),
]


def previews():
    from PIL import Image, ImageDraw

    PREVIEW.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        office_files = sorted({src for _, src, *_ in PREVIEWS if src.endswith((".docx", ".xlsx"))})
        run(["soffice", "--headless", f"-env:UserInstallation={(tmp / 'lo').as_uri()}",
             "--convert-to", "pdf", "--outdir", tmp] + [DOCS / f for f in office_files],
            heavy=True, capture_output=True)
        pdfs = {f: tmp / (Path(f).stem + ".pdf") for f in office_files}
        for _, src, *_ in PREVIEWS:
            if src.endswith(".html") and src not in pdfs:
                pdfs[src] = tmp / (Path(src).stem + "-screen.pdf")
                print_html(src, pdfs[src], tmp / "chrome")
            elif src.endswith(".pdf"):
                pdfs[src] = DOCS / src

        for name, src, pages, width, keep in PREVIEWS:
            grid = len(pages) > 2
            images = []
            for n in pages:
                stem = tmp / f"{name}-{n}"
                run(["pdftoppm", "-png", "-f", n, "-l", n, "-scale-to-x", width, "-scale-to-y", -1,
                     "-singlefile", pdfs[src], stem])
                image = Image.open(f"{stem}.png").convert("RGB")
                if keep < 1:
                    image = image.crop((0, 0, image.width, round(image.height * keep)))
                images.append(image)
            gap, pad = (16, 24) if grid else (24, 24)
            cols = 6 if grid else len(images)
            rows = (len(images) + cols - 1) // cols
            cell_w = max(im.width for im in images)
            cell_h = max(im.height for im in images)
            canvas = Image.new("RGB", (pad * 2 + cols * cell_w + (cols - 1) * gap,
                                       pad * 2 + rows * cell_h + (rows - 1) * gap), "#e3ecef")
            draw = ImageDraw.Draw(canvas)
            for i, im in enumerate(images):
                x = pad + (i % cols) * (cell_w + gap)
                y = pad + (i // cols) * (cell_h + gap)
                draw.rectangle([x - 1, y - 1, x + im.width, y + im.height], outline="#c4d1d7")
                canvas.paste(im, (x, y))
            if canvas.width > 1100:
                canvas = canvas.resize((1000, round(1000 * canvas.height / canvas.width)), Image.LANCZOS)
            out = PREVIEW / f"{name}.png"
            canvas.save(out, optimize=True)
            print("wrote", out.relative_to(ROOT), canvas.size)


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("steps", nargs="*", help="photos, office, cards, pdf, previews")
    parser.add_argument("--website", help="a chronos-website checkout, for the photos step")
    args = parser.parse_args()
    steps = args.steps or (["photos"] if args.website else []) + ["office", "cards", "pdf", "previews"]
    for step in steps:
        if step == "photos":
            if not args.website:
                sys.exit("photos needs --website <checkout of chronos-website>")
            photos(args.website)
        else:
            globals()[step]()


if __name__ == "__main__":
    main()
