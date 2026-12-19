# Chronos brand kit

The Chronos logos, colours, fonts and ready-made templates, in one place.
Take them from here rather than from old files on your laptop, so everything
we publish matches.

![Chronos](templates/link-preview-1200x630.png)

## Open decisions

These are for the team to settle. Until then, the kit uses what the website
uses.

1. **One logo.** This kit uses the red CHRONOS wordmark with the gear "O" (the
   website's). The amber hourglass on the GitHub organisation was generated
   and isn't the brand; it's being replaced with the gear.
2. **The original vector files.** The SVGs here were traced from the website's
   2170 px PNG (`source/`), as close as a trace gets (98% overlap). If the
   designer has the original SVG, PDF or AI file, it should replace them.

## The name

**Chronos**, written that way everywhere: on the website, on every profile
and in every document (decided 2026-12-07). The logo sets it in capitals;
text doesn't. "Chronos Lab" is only an alternate name that search engines
read on the website. Profiles and listings use the same name and the same
description, word for word, which helps search engines and AI assistants
recognise Chronos.

## The logo

| | File | Use it for |
|---|---|---|
| ![Wordmark](logo/png/chronos-wordmark-red-600w.png) | [`logo/svg/chronos-wordmark-red.svg`](logo/svg/chronos-wordmark-red.svg) | The main logo: documents, slides, the website |
| | `chronos-wordmark-white.svg`, `-black.svg` | On photos or coloured backgrounds; one-colour printing |
| ![Gear](logo/png/chronos-mark-red-64.png) | [`logo/svg/chronos-mark-red.svg`](logo/svg/chronos-mark-red.svg) | Where the full name doesn't fit: icons, stamps, merch |
| | `chronos-mark-white.svg`, `-black.svg` | Same, on colour or in one colour |

PNGs in several sizes are in [`logo/png/`](logo/png). Use the SVG whenever the
app accepts it: it stays sharp at any size.

**Profile pictures and icons** are in [`logo/icons/`](logo/icons):

| File | For |
|---|---|
| `avatar-dark-1024.png` (and `.svg`) | Profile pictures: LinkedIn, X, Instagram, Facebook, YouTube, WhatsApp, GitHub |
| `avatar-light-1024.png` (and `.svg`) | The same, where a light picture fits better |
| `favicon.svg`, `favicon.ico`, `favicon-192.png` | Browser tabs and search results: the gear on a light tile, as on the website, so it reads in light and dark tabs. Google wants the 192 px one |
| `apple-touch-icon.png`, `icon-192.png`, `icon-512.png` | Phone home screens |

**Dos and don'ts**

- Leave space around the logo: at least the height of one gear tooth on every
  side.
- Use the red logo on light backgrounds. On Night and other dark grounds use
  the white one, as the website's navbar does: the red logo reaches only
  2.7:1 contrast there (the palette's note). Use the white or black one on
  photos and colours too.
- Don't stretch, rotate, recolour, outline or add effects to it, and don't
  rebuild the wordmark in another font.
- Smallest sizes: the wordmark 120 px wide on screen (25 mm in print); the
  gear 16 px.

## Colours

The team's palette, **Night** for the dark look and **Day** for the light
one, taken from the printed "Explore your future" posters (agreed December
2026). The website uses exactly these, or one of them with some
transparency.

**In both looks:**

| Name | Hex | Use |
|---|---|---|
| Chronos Red | `#b12129` | The logo and buttons |
| Steel | `#71787d` | 3D renders and icons |

**Night** (dark: the navbar, the homepage film and the footer are Night in
both looks):

| Name | Hex | Use |
|---|---|---|
| Background | `#0b161d` | The page |
| Surface | `#132430` | Cards and panels |
| Surface 2 | `#243b49` | Raised elements |
| Border | `#34505f` | Borders and rules |
| Text | `#e3ecef` | Text (15.3:1 on the background) |
| Muted | `#9db0ba` | Secondary text and labels (8.2:1) |
| Red text | `#ff6f6a` | Red words and links (6.7:1) |
| Red deep | `#9c3231` | Red grounds, such as the headline's box |
| Secondary | `#3c82a2` | The poster blue |
| Accent | `#8fd0ea` | — |
| Success, Warning, Info | `#4fc79a`, `#f2b35b`, `#6db8dd` | Messages |

**Day** (light):

| Name | Hex | Use |
|---|---|---|
| Background | `#eef3f5` | The page |
| Surface | `#ffffff` | Cards and panels |
| Surface 2 | `#e3ecef` | Toned sections; the icon tile |
| Border | `#c4d1d7` | Borders and rules |
| Text | `#243b49` | Text (10.4:1 on the background) |
| Muted | `#56646d` | Secondary text and labels (5.5:1) |
| Red text | `#9c3231` | Red words, links and red grounds (6.4:1) |
| Red deep | `#7a2726` | A red ground under the pointer |
| Secondary | `#3c82a2` | The poster blue |
| Accent | `#2b6f8f` | — |
| Success, Warning, Info | `#1f7a55`, `#8f5c00`, `#2b6f8f` | Messages |

White text on Chronos Red reaches 6.7:1, so buttons pass in both looks. Put
Night's red text on Night's surface, not surface 2, where it falls under
4.5:1. Every colour, with what it's for, is in
[`colours/colours.json`](colours/colours.json), and as CSS variables in
[`colours/colours.css`](colours/colours.css).

## Fonts

The website's type, all free
([SIL Open Font License](fonts/README.md)):

- **Bricolage Grotesque** for headlines: extra bold, set tight, in sentence
  case ("Build it here").
- **Figtree** for text, and for small labels in capitals with wide spacing.
- **Newsreader italic** for one word in a headline, in red ("Put to *work*.").

To install them on your laptop, download them from Google Fonts:
[Bricolage Grotesque](https://fonts.google.com/specimen/Bricolage+Grotesque),
[Figtree](https://fonts.google.com/specimen/Figtree),
[Newsreader](https://fonts.google.com/specimen/Newsreader). The web versions
the website uses are in [`fonts/`](fonts).

Space Grotesk and DM Mono, the first site's fonts, are still in `fonts/`
because the Pre-University Program's rover story uses them. Don't use them
for anything new.

## Templates

In [`templates/`](templates): the PNG is ready to post; open the SVG in Figma
or Inkscape to change the text. Install Bricolage Grotesque and Figtree first.

They take the website's look: the label "Lebanese engineering lab and
startup incubator" and the homepage's headline, "Build it here", white on a
red box. The words are the website's own. Each comes in the website's two
looks:

- **Dark** (`name.png`): Night's background and the white wordmark, as on
  the website's navbar. The default: it stands out on the white pages of
  LinkedIn, X, Facebook, YouTube and GitHub, and matches the homepage's film.
- **Light** (`name-light.png`): Day's background and the red wordmark. For
  dark-mode apps, where the dark version would merge with the page; for
  printed or light documents and slides; or to pair with a light post.

Pick one look per profile and keep the banner, posts and link previews in
it.

| Template (`.png`, `-light.png`) | Size | For |
|---|---|---|
| `link-preview-1200x630` | 1200 × 630 | The picture shown when a link is shared (WhatsApp, LinkedIn, Slack) |
| `social-post-1080x1080` | 1080 × 1080 | Instagram, LinkedIn and X posts |
| `linkedin-page-cover-1584x268` | 1584 × 268 | The Chronos LinkedIn company page's cover: LinkedIn's exact shape (as 1128 × 191) at the largest size it keeps, so its cropper changes nothing |
| `linkedin-banner-1584x396` | 1584 × 396 | A team member's personal LinkedIn profile banner |
| `x-header-1500x500` | 1500 × 500 | The X (Twitter) header: large text right of the round profile picture; X shows it about 600 px wide and may crop 60 px top and bottom |
| `facebook-cover-1702x630` | 1702 × 630 | The Facebook page cover (twice 851 × 315; phones crop the sides) |
| `youtube-banner-2560x1440` | 2560 × 1440 | The YouTube channel banner; the text stays in the middle 1546 × 423 that every device shows |
| `github-banner-1280x400` | 1280 × 400 | The GitHub organisation page |
| `github-social-preview-1280x640` | 1280 × 640 | A repo's preview picture (the repo's Settings > Social preview) |

On every profile the profile picture covers part of the banner (usually the
bottom-left corner): the banners keep that corner empty. The LinkedIn and X
covers have larger text, because both platforms shrink them a lot (to about
790 and 600 px wide). Upload the PNG; for Instagram, use the avatar and the
square post.

### Email signature

Open [`templates/email-signature.html`](templates/email-signature.html) in a
browser (download it, or open your clone's copy), type in your name, role and
contacts, and copy the signature into your mail app. The page has the steps
for Gmail, Outlook, Apple Mail and Thunderbird. Nothing you type leaves your
browser.

| Style | Looks like | Good for |
|---|---|---|
| **Gear** | The red gear beside your name and a red rule; contacts on two lines | New emails: compact, with the logo |
| **Wordmark** | The CHRONOS wordmark first, then your details with spaced capital labels | When you want the logo up front; the tallest |
| **Type only** | CHRONOS in spaced red letters, no pictures | Replies and forwards: nothing to load, the same in every app |

A good pair is **Gear** for new emails and **Type only** for replies (Gmail
and Outlook let you set one for each). The logos load from this repo's
`logo/png/` on GitHub, so keep those files where they are: renaming or moving
them breaks every signature already sent.

### Slides and documents

- **[`templates/slides/`](templates/slides)**: the slide template for
  PowerPoint, Keynote and Google Slides (`chronos-slides.pptx`, twelve
  layouts in both looks), an HTML deck, and `AI-BRIEF.md`, the brief to give
  Claude, ChatGPT or Gemini so the decks they make are on-brand. Claude Code
  in this repo also has the `chronos-slides` skill.
- **[`templates/documents/`](templates/documents)**: the letterhead and
  letter, proposal, report, invoice, certificate, business cards, the
  company profile and one-pager, memo, minutes and a spreadsheet. Fill-in
  pages print to PDF from the browser; the Word files open in Google Docs.

Each folder's README says how to use and rebuild them. Real invoices are made
in the team's invoicing tool (invoices.chronosleb.com), which prints the same
sheet as `templates/documents/invoice.html`.

## Changing the kit

Edit the sources, then rebuild everything else:

```bash
python3 scripts/build.py
```

- **Sources:** the two red SVGs in `logo/svg/`, `colours/colours.json` (the
  team's palette), the fonts, and the template designs in `scripts/build.py`.
- **Generated** (don't edit by hand): the other SVGs and every PNG,
  `colours/colours.css`, and the images in `templates/`.
- **Written by hand:** `templates/email-signature.html` (the three signature
  styles are in its script).
- **Needs:** `rsvg-convert` (`sudo apt install librsvg2-bin`, or
  `brew install librsvg`) and Python 3 with `pip install pillow fonttools brotli`.
  `scripts/check_website.py` needs only Python 3.
  `scripts/trace.py` traced the logos from `source/` (it also needs
  `opencv-python`); it won't be needed once the designer's vectors are here.

## Keeping the kit and the website in step

The website and this kit share the palette, the fonts and the logos, and
neither should drift from the other:

- **A change on one side comes with the same change on the other**, in the
  same week: a new colour in the website's palette (the tokens at the top of
  its `src/styles/redesign/redesign.css`), a new font, or a new logo file
  gets a pull request here too, and the other way round. The website's
  `AGENTS.md` says the same.
- **`scripts/check_website.py` checks it.** It reads the website's
  development branch on GitHub and fails if it uses a colour, in either
  look, that isn't in `colours/colours.json` (or one of them with some
  transparency), or if its logos or fonts differ from the files here:

  ```bash
  python3 scripts/check_website.py               # the website's development branch
  python3 scripts/check_website.py --ref main    # what's live
  python3 scripts/check_website.py --website ../website  # a local checkout
  ```

  GitHub runs it on each pull request here and every Monday
  (`.github/workflows/website-sync.yml`). When it fails, fix whichever side is
  wrong.

Changes go through a pull request, like every chronosleb repo: see the
[contributing guide](https://github.com/chronosleb/.github/blob/main/CONTRIBUTING.md).

## Licence

The Chronos name, logos and templates are not open source: see
[LICENSE](LICENSE). You may use the logo, unchanged, to refer to Chronos.
The fonts are under their own free licence.
