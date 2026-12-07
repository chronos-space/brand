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
2. **The logo red.** The designer's gear file is `#b12129`; the wordmark on the
   website is a slightly darker `#a40f16`; the website's accent red is
   `#9c3231`. The kit uses `#b12129` for the logo. Confirm it, or send the
   designer's exact value.
3. **The original vector files.** The SVGs here were traced from the website's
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
| `favicon.svg`, `favicon.ico` | Browser tabs: the gear on a light tile, as on the website, so it reads in light and dark tabs |
| `apple-touch-icon.png`, `icon-192.png`, `icon-512.png` | Phone home screens |

**Dos and don'ts**

- Leave space around the logo: at least the height of one gear tooth on every
  side.
- Use the red logo on dark or light backgrounds, and the white or black one on
  photos and colours.
- Don't stretch, rotate, recolour, outline or add effects to it, and don't
  rebuild the wordmark in another font.
- Smallest sizes: the wordmark 120 px wide on screen (25 mm in print); the
  gear 16 px.

## Colours

| Name | Hex | Use |
|---|---|---|
| Logo red | `#b12129` | The logo only |
| Lab red | `#9c3231` | Accent: buttons, highlights, the red word in a headline |
| Lab blue | `#3c82a2` | Second accent: links, diagrams |
| Lab night | `#08151e` | Main background |
| Lab surface | `#0d202c` | Cards and panels on the dark background |
| Lab midnight | `#243b49` | Borders on dark |
| Lab paper | `#e3ecef` | Text on dark; light background |
| Lab muted | `#98b0bd` | Secondary text and labels on dark |

The website is mostly dark: night background, paper text, red accents. The
rover story pages use a light set. Every colour, with what it's for, is in
[`colours/colours.json`](colours/colours.json), and as CSS variables in
[`colours/colours.css`](colours/colours.css).

## Fonts

- **Space Grotesk** for headlines and text. Headlines are bold, in capitals,
  and set tight.
- **DM Mono** for small labels, in capitals with wide spacing.

Both are free ([SIL Open Font License](fonts/README.md)). To install them on
your laptop, download them from Google Fonts:
[Space Grotesk](https://fonts.google.com/specimen/Space+Grotesk),
[DM Mono](https://fonts.google.com/specimen/DM+Mono). The web versions the
website uses are in [`fonts/`](fonts).

## Templates

In [`templates/`](templates): the PNG is ready to post; open the SVG in Figma
or Inkscape to change the text. Install the two fonts first.

| Template | Size | For |
|---|---|---|
| `link-preview-1200x630` | 1200 × 630 | The picture shown when a link is shared (WhatsApp, LinkedIn, Slack) |
| `social-post-1080x1080` | 1080 × 1080 | Instagram, LinkedIn and X posts |
| `linkedin-page-cover-1584x268` | 1584 × 268 | The Chronos LinkedIn company page's cover: LinkedIn's exact shape (as 1128 × 191) at the largest size it keeps, so its cropper changes nothing |
| `linkedin-banner-1584x396` | 1584 × 396 | A team member's personal LinkedIn profile banner |
| `x-header-1500x500` | 1500 × 500 | The X (Twitter) header: large two-line text right of the round profile picture; X shows it about 600 px wide and may crop 60 px top and bottom |
| `facebook-cover-1702x630` | 1702 × 630 | The Facebook page cover (twice 851 × 315; phones crop the sides) |
| `youtube-banner-2560x1440` | 2560 × 1440 | The YouTube channel banner; the text stays in the middle 1546 × 423 that every device shows |
| `github-banner-1280x400` | 1280 × 400 | The GitHub organisation page |
| `github-social-preview-1280x640` | 1280 × 640 | A repo's preview picture (the repo's Settings > Social preview) |

On every profile the profile picture covers part of the banner (usually the
bottom-left corner): the banners keep that corner empty. The LinkedIn and X
covers have no grid and larger text, because both platforms shrink them a
lot (to about 790 and 600 px wide) and fine lines blur when shrunk. Upload the PNG; for
Instagram, use the avatar and the square post.

### Email signature

Open [`templates/email-signature.html`](templates/email-signature.html) in a
browser (download it, or open your clone's copy), type in your name, role and
contacts, and copy the signature into your mail app. The page has the steps
for Gmail, Outlook, Apple Mail and Thunderbird. Nothing you type leaves your
browser.

| Style | Looks like | Good for |
|---|---|---|
| **Gear** | The red gear beside your name and a red rule; contacts on two lines | New emails: compact, with the logo |
| **Wordmark** | The CHRONOS wordmark first, then your details with mono labels | When you want the logo up front; the tallest |
| **Type only** | CHRONOS in spaced red letters, no pictures | Replies and forwards: nothing to load, the same in every app |

A good pair is **Gear** for new emails and **Type only** for replies (Gmail
and Outlook let you set one for each). The logos load from this repo's
`logo/png/` on GitHub, so keep those files where they are: renaming or moving
them breaks every signature already sent.

Coming once the name and logo are settled: slides and a letterhead.

## Changing the kit

Edit the sources, then rebuild everything else:

```bash
python3 scripts/build.py
```

- **Sources:** the two red SVGs in `logo/svg/`, `colours/colours.json`, the
  fonts, and the template designs in `scripts/build.py`.
- **Generated** (don't edit by hand): the other SVGs and every PNG,
  `colours/colours.css`, and the images in `templates/`.
- **Written by hand:** `templates/email-signature.html` (the three signature
  styles are in its script).
- **Needs:** `rsvg-convert` (`sudo apt install librsvg2-bin`, or
  `brew install librsvg`) and Python 3 with `pip install pillow fonttools brotli`.
  `scripts/trace.py` traced the logos from `source/` (it also needs
  `opencv-python`); it won't be needed once the designer's vectors are here.

Changes go through a pull request, like every chronos-space repo: see the
[contributing guide](https://github.com/chronos-space/.github/blob/main/CONTRIBUTING.md).

## Licence

The Chronos name, logos and templates are not open source: see
[LICENSE](LICENSE). You may use the logo, unchanged, to refer to Chronos.
The fonts are under their own free licence.
