# Chronos documents

Templates for every document Chronos sends or keeps: letters, proposals,
reports, certificates, business cards, the company profile, memos, minutes
and spreadsheets. They share one look: white paper in the Day palette, the
red wordmark on top, Bricolage Grotesque for headlines, Figtree for text, and
the contact line and page numbers in the footer. Night (dark) is only for
covers and the back of the business card.

Every fact in them is the website's own (chronosleb.com: `src/data/` and the
page headlines of chronosleb/chronos-website). What isn't known yet is in
`[brackets]`, for the team to fill in.

![The company profile, all twelve pages](preview/company-profile-pages.png)

## What's here

| File | What it's for | Use it in |
|---|---|---|
| [`letter.html`](letter.html) | A letter on the letterhead: click to type the recipient, date, subject and text | Chrome or Edge, then print to PDF |
| [`letterhead.docx`](letterhead.docx) | The same letter in Word, with the letterhead in the header and the brand's styles | Word, Google Docs |
| [`letterhead.pdf`](letterhead.pdf) | The blank letterhead, to print on | Any printer |
| [`proposal.html`](proposal.html) | A proposal or quotation: cover, summary, about Chronos, scope, deliverables, timeline, price (totals add up as you type), terms, signatures | Chrome or Edge |
| [`proposal.docx`](proposal.docx) | The same proposal in Word | Word, Google Docs |
| [`invoice.html`](invoice.html) | An invoice, quote or receipt when the invoicing tool isn't at hand: the same sheet invoices.chronosleb.com prints. Lines add up as you type | Chrome or Edge |
| [`report.docx`](report.docx) | Project and student reports: cover, contents, headings, figure and table captions, a styled table, a callout | Word, Google Docs |
| [`certificate.html`](certificate.html) | Certificates of completion for the programs: pick the program, type the name, dates and signatories. A4 landscape, edge to edge | Chrome or Edge |
| [`certificate-sample.pdf`](certificate-sample.pdf) | A sample (the name and number are examples) | |
| [`business-card.html`](business-card.html) | Business cards: type your name, title, phone and email; prints a print-shop PDF, front and back | Chrome or Edge |
| [`business-card-sample.pdf`](business-card-sample.pdf), [`-crop-marks.pdf`](business-card-sample-crop-marks.pdf) | Samples, without and with crop marks | A print shop |
| [`business-card-front.svg`](business-card-front.svg), [`-back.svg`](business-card-back.svg) | The card's two sides, to edit in Figma, Inkscape or Illustrator | Design apps |
| [`company-profile.pdf`](company-profile.pdf) | The company profile (portfolio), 12 pages: who we are, why, what we do, programs, products, selected work, the lab, the team, contact | Email, print, meetings |
| [`one-pager.pdf`](one-pager.pdf) | Chronos on one page | Events, first emails |
| [`memo.docx`](memo.docx) | An internal memo | Word, Google Docs |
| [`minutes.docx`](minutes.docx) | Meeting minutes: details, agenda, decisions, actions | Word, Google Docs |
| [`spreadsheet.xlsx`](spreadsheet.xlsx) | Internal tables: a branded table to copy, with dates, dollars and Lebanese pounds; a sample; the cell styles | Excel, Google Sheets |
| `company-profile.html`, `one-pager.html` | The sources of the two PDFs | |
| `chronos-print.css`, `chronos-fill.js` | The look and the typing that every HTML document here shares | |
| `assets/` | The website's photos and renders, sized for print | |
| `preview/` | Pictures of each document, for this page and pull requests | |

## In the browser (the `.html` files)

1. Get the whole repo, not one file: the pages load the fonts and logos from
   `fonts/` and `logo/` (clone it, or on GitHub: **Code > Download ZIP**).
2. Open the page in **Chrome** or **Edge** (double-click it, or drag it onto
   the browser).
3. Click any outlined text and type. Your text stays in that browser until
   you press **Reset**; nothing is sent anywhere.
4. Press **Print or save PDF** and check these settings:
   - **Destination:** Save as PDF (or your printer)
   - **Paper size:** A4 (the certificate turns landscape and the business
     card sizes itself)
   - **Margins:** Default (None for the certificate and the business card)
   - **More settings > Options:** tick **Background graphics**, untick
     **Headers and footers**

Firefox and Safari show the pages, but their PDFs leave out the page numbers
and the running header: use Chrome or Edge to print.

**Letter.** Page 1 carries the letterhead. If the letter runs on, page 2
onwards shows the recipient and date at the top and the page number at the
bottom.

**Proposal.** "Add a row" and "Remove the last row" under each table change
its length; the price table multiplies quantity by unit price and adds the
total. Prices are in US dollars: the note under the table says so.

**Certificate.** Choose the program in the toolbar: its name, theme, the
website's description and its duration fill in. Give each certificate its own
number (for example `CHR-PU-2027-0001`); the side panel tells anyone checking
it to write to team@chronosleb.com with that number. Leave **Hours** empty to
leave it off.

**Business card.** 85 × 55 mm with 3 mm of bleed (the PDF's pages are
91 × 61 mm), text at least 4 mm inside the cut. Page 1 is the front, page 2
the back. Tick **Crop marks** if the print shop wants them. Save one PDF per
person, named after them (`business-card-rami-kronbi.pdf`). The PDF is in RGB;
print shops convert it, so ask for a proof of the red and the dark back.

## In Word

Open the `.docx` and type over the example text. The brand is in the
**styles** (Home > Styles), so anything typed in them stays on brand:

| Style | For |
|---|---|
| Title | The document's title (Bricolage Grotesque) |
| Heading 1, Heading 2 | Chapters and sections (they make the contents) |
| Heading 3 | Small red capitals above a block |
| Normal | Text (Figtree 10 pt) |
| Lead | A larger grey opening paragraph |
| Label | Small grey capitals: labels, over details |
| Callout | A toned box for the one thing a reader must not miss |
| Caption | Under figures and tables (Insert Caption numbers them) |
| Small | Notes and fine print |
| Accent word | One word of a title, in red Newsreader italic |
| Chronos Table | Tables: header row in small capitals, quiet rules |

- The fonts are **embedded**, so the files look right on computers without
  them. To keep them embedded when you save: File > Options > Save > **Embed
  fonts in the file** (Windows), or Word > Preferences > Save (Mac). Or
  install the three fonts (links in the kit's [README](../../README.md#fonts)).
- Page 1 has the letterhead (or a cover); from page 2 a small wordmark and
  the document's name sit at the top. The footer has the address and page
  numbers on every page but a cover.
- The report's contents and the page counts update when Word opens the file
  (it asks); or select all and press **F9**.

## In Google Docs and Sheets

Upload the file to Drive, then right-click it > **Open with > Google Docs**
(or Sheets). The three fonts are Google Fonts, so Docs shows them; the
styles, the header and the footer come through. Two things to check: the
cover's large grey gear may move (drag it back or delete it), and in Sheets
the cell styles become plain formatting. To reuse a document, use
**File > Make a copy** of the one you converted.

## The spreadsheet

The **Table** sheet is the one to copy (right-click its tab > Move or copy >
Create a copy): a dated list with quantities, unit prices and totals in US
dollars, and the same totals in Lebanese pounds once you type the day's rate
in the toned cell at the top. The header row stays in view, the filter
arrows are on, and it prints on A4, landscape, with the page numbers.
**Formats** shows the cell styles (Home > Cell Styles in Excel): Chronos
text, number, USD, LBP, date, percent, input and total. **Sample** is the
lab's equipment as the website lists it.

## To decide

These are left as `[placeholders]` because the website doesn't state them:

- **Registration number** and **bank details**, if invoices or proposals need
  them (the invoice is a separate tool).
- **VAT**: whether prices include it (the proposal's price note).
- **Payment terms** and **who owns the work** after final payment (the
  proposal's terms).
- **Who signs** certificates and proposals for Chronos, and their titles.
- **Email addresses** for each person's business card (the samples use
  team@chronosleb.com).

## Rebuilding

The Word and Excel files, the PDFs, the card's SVGs and the previews are made
by [`scripts/build_documents.py`](../../scripts/build_documents.py). Edit the
HTML pages, `chronos-print.css` or the designs in the script, then:

```bash
python3 scripts/build_documents.py                  # everything
python3 scripts/build_documents.py office           # only the Word and Excel files
python3 scripts/build_documents.py pdf previews     # the PDFs, then the previews
python3 scripts/build_documents.py --website ../website photos   # refresh the photos
```

It needs Python 3 with `python-docx`, `openpyxl`, `pillow`, `fonttools` and
`brotli`, plus Google Chrome (or Chromium), LibreOffice and `pdftoppm`
(poppler-utils) for the PDFs and previews. The photos step reads the
website's development branch from a checkout of chronosleb/chronos-website.
On a shared computer, `CHRONOS_RENDER_PREFIX` wraps each Chrome and
LibreOffice run (the script's docstring has an example).

When the website's words change (the description, services, programs, work
or team), change the same words in `company-profile.html`, `one-pager.html`,
`proposal.html`, `certificate.html` and the script's word list at the top,
then rebuild.

## Previews

| | |
|---|---|
| ![Letter](preview/letter.png) | ![Letterhead in Word](preview/letterhead-word.png) |
| ![Memo](preview/memo-word.png) | ![Minutes](preview/minutes-word.png) |

![Proposal (browser)](preview/proposal.png)
![Proposal (Word)](preview/proposal-word.png)
![Report](preview/report-word.png)
![Certificate](preview/certificate.png)
![Business card](preview/business-card.png)
![Company profile](preview/company-profile.png)
![One-pager](preview/one-pager.png)
![Spreadsheet](preview/spreadsheet.png)
