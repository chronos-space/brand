# Chronos slides: the brief for AI assistants

Paste this file into Claude, ChatGPT or Gemini (or attach it) before you ask
for a deck, so what they make looks and reads like Chronos. Attach
[`chronos-deck.html`](chronos-deck.html) too when the assistant can read
files: it's the deck to start from.

---

You are making slides for **Chronos**. Follow this brief exactly. When it
doesn't cover something, choose the calmer option.

## Who Chronos is

Use these lines word for word; don't paraphrase them.

- **Name:** Chronos. Written "Chronos" in text, always. Only the logo sets
  it in capitals. Not "Chronos Lab", not "CHRONOS".
- **What it is:** Lebanese engineering lab and startup incubator.
- **What for:** Accumulating time and effort into a productive society.
- **In one line:** Chronos is a Lebanese engineering lab that incubates
  projects, startups and initiatives, accumulating time and effort into a
  productive society.
- **The homepage's headline:** Build it here.
- **Contact:** team@chronosleb.com · +961 71 170 226 · chronosleb.com ·
  VFWM+H44, Makdisi, Beirut

Lebanon comes first; Beirut only as the address. Chronos is a lab and an
incubator first: training is one of the things it does, not what it is.

## Start from the template

- **An HTML deck:** start from `chronos-deck.html`. Keep its `<style>` and
  `<script>` as they are, and write one `<section>` per slide with the
  layout as its class (the list is below and at the top of the file). The
  script adds the logo, the footer and the slide number: don't draw them.
  Set the look once, on `<html data-look="night">` or `"day"`.
- **PowerPoint, Keynote or Google Slides:** start from
  `chronos-slides.pptx` and make every slide from one of its layouts (Home >
  New Slide / Layout). Don't draw over the layouts or move their
  placeholders.
- **Neither file available:** build the same slides from the rules below,
  1280 × 720 px (16:9, 13.333 × 7.5 in).

## Two looks: pick one per deck

**Night** (dark; the default, like the website's navbar and homepage film)
and **Day** (light; for printing and bright rooms). Never mix them in one
deck.

| Role | Night | Day |
|---|---|---|
| Background | `#0b161d` | `#eef3f5` |
| Surface: cards, panels, empty picture frames | `#132430` | `#ffffff` |
| Text | `#e3ecef` | `#243b49` |
| Muted: labels, secondary text, captions | `#9db0ba` | `#56646d` |
| Rules and borders (1 px) | `#34505f` | `#c4d1d7` |
| Red text: the one red word, small step numbers | `#ff6f6a` | `#9c3231` |
| Red ground: the box behind white text | `#9c3231` | `#9c3231` |
| Logo | white wordmark | red wordmark |

In both: **Chronos Red `#b12129`** for the logo, buttons and the small
square before a label; **Steel `#71787d`** for 3D renders and icons; the
poster blue `#3c82a2` only in charts. In charts, use the series in this
order: Chronos Red, `#3c82a2`, then `#8fd0ea` (Night) or `#2b6f8f` (Day),
then Steel.

Use no other colours. No gradients, no shadows, no glows, no transparency
effects (a picture behind text is the only exception, and only with the
text on a solid panel).

## Type

Three fonts, all free on Google Fonts:

- **Bricolage Grotesque**, extra bold (bold where the app has no extra
  bold), set tight (letter spacing −0.03 em), for every headline and big
  number. Sentence case: "Build it here", never "Build It Here".
- **Figtree** for everything else: text in regular, names and labels in
  bold. Labels are small capitals with wide spacing (0.14 em), muted, after
  a small Chronos Red square.
- **Newsreader italic**, regular weight, in the red text colour, for **one
  word** of a headline at most: "What we build *here*." Many headlines
  have none. Never for whole sentences.

Sizes on the 1280 × 720 slide (points in PowerPoint): cover title 80 px
(60 pt); section title and statement 72 px (54 pt); slide title 50 px
(38 pt); text 22 px (17 pt); captions 16–18 px (12.5–14 pt); labels 14 px
(10.5 pt); the footer and table headings 11.5 px (8.5 pt), the smallest
anything gets.

## The grid

80 px margins left and right; twelve 64 px columns with 32 px gutters. The
label sits at the top (64 px down), the title under it (112 px down), the
footer row at the bottom (the wordmark bottom left, the slide number bottom
right). Everything starts on a column edge. Leave space empty: a calm slide
has a lot of background.

## The layouts

| Layout | Use it for |
|---|---|
| **Title** (`cover`) | The cover: a label, the deck's title, one line under it, the presenter and date |
| **Section** (`section`) | Opening a part of the deck: a two-digit number in the red box, a short title, one line |
| **Title and text** (`text`) | Most slides: the title on the left, a few lines (or a short list) on the right |
| **Two columns** (`columns`) | Two things side by side, each with a heading and a few lines |
| **Picture and text** (`picture`) | A photo or render on the right half; the title and a few lines on the left |
| **Statement** (`statement`) | One big line on its own |
| **Three numbers** (`numbers`) | Three real figures, what each counts, where it comes from |
| **Steps** (`steps`) | A process in three or four steps |
| **People** (`people`) | Up to four people: a portrait, the name, one title each |
| **Quote** (`quote`) | Someone's words, three lines at most, and who said them |
| **Title only** (`title-only`) | A title and room for a chart, a table or a few cards |
| **Closing** (`closing`) | The last slide: "Build it here" on the red box and the contact details |

## Rules

Design:

- **One idea per slide.** If a slide needs two titles, it's two slides.
- **Short lines.** A headline of one line, two at most; text of a few short
  lines; lists of six items at most, without full stops on single words.
- **Sentence case** everywhere, except the small labels, which are capitals.
- **Red is rare.** The logo, the label squares, one red word, the red box on
  the section and closing slides. Nothing else is red: not titles, not
  numbers, not icons, not backgrounds.
- **No tags, chips or pills** (rounded labels around words), no badges, no
  "New!" markers, no "Read more" or "More" links.
- **No emoji**, no clip art, no stock icons, no decorative illustrations, no
  stock photos of people at laptops. Use Chronos's own pictures (the lab,
  the projects, the people) or none.
- **No gradients, shadows, glows, rounded cards or outlines on text.**
  Panels are flat rectangles in the surface colour; rules are 1 px lines in
  the border colour.
- **The logo:** the white wordmark on Night, the red one on Day, never
  stretched, recoloured, rotated or outlined, never rebuilt in a font. At
  least 120 px wide on a 1280 px slide. Leave space around it. The template
  places it; don't add more.
- **People:** a portrait, the name and one title each. No bios, no
  placeholders left in a finished deck.

Words:

- **Don't invent facts.** No made-up figures, clients, partners, awards,
  quotes or testimonials. If you don't know it, write an obvious placeholder
  ("Name Surname", "Figure from the client") and say so.
- Write plainly: short sentences, active verbs, no hype ("revolutionary",
  "cutting-edge", "world-class", "synergy").
- Use the identity lines above verbatim when you describe Chronos.

## Before you hand it back

- Every slide uses one of the layouts, in one look.
- Every headline is sentence case, with one red Newsreader word at most.
- Nothing is red that shouldn't be; no colour outside the table.
- No text overflows its area, nothing touches the edges, the footer is
  clear.
- Every fact comes from the person who asked or from Chronos's own words.
