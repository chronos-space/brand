# AGENTS.md

Instructions for AI coding agents (Claude Code, Codex, Cursor, Copilot,
Gemini and others) and for the people working with them in this repo.

<!-- chronos:org-rules:start (managed by chronosleb/.github: don't edit inside this block) -->
## Org rules (Chronos Space)

Claude Code loads the full rules automatically when a session starts. Other
agents: run this first, and follow what it prints:

```bash
bash "${XDG_CONFIG_HOME:-$HOME/.config}/git/chronos-guardrails/agent/session-start.sh"
```

The rules are also online:
https://github.com/chronosleb/.github/blob/main/guardrails/agent/RULES.md

The essentials:

1. **Never commit or push to `main`.** Work on a branch and open a pull request.
2. **Never get around the guards:** no `--no-verify`, no `CHRONOS_*`
   overrides, no `gh pr merge --admin`, and no edits to the guard workflows.
   If a guard blocks you, fix the cause or ask the human.
3. **No secrets** in code, commits, issues or pull requests.
4. **Sign off every commit:** `git commit -s`. The `dco` check fails a pull
   request if any of its commits lacks the `Signed-off-by:` line.
5. **Fill in every section of the pull request template**, and tick or remove
   every checklist item. The `approval` check stays yellow until you do.
6. **File the bugs and future work you notice as GitHub issues**, labelled
   `type: ...` and `source: agent`, not as TODO comments.
7. **Run this repo's checks before you push** (see Commands below), and keep
   this file accurate when you change the project.
<!-- chronos:org-rules:end -->

## This project

**What it is:** the Chronos brand kit: logos, colours, fonts and templates
for anyone making something with the Chronos name on it.

**Stack:** SVG and PNG files, built by one Python script
(`scripts/build.py`) with `rsvg-convert`. No app and no CI build; one
workflow (`website-sync.yml`) checks the website still uses this kit's
colours, logos and fonts (`scripts/check_website.py`).

### Commands

| What | Command |
|---|---|
| Install | `sudo apt install librsvg2-bin` (or `brew install librsvg`), `pip install pillow fonttools brotli` |
| Rebuild every generated file | `python3 scripts/build.py` |
| Rebuild the slide and document templates | `python3 scripts/build_slides.py`, `python3 scripts/build_documents.py` (also need `pip install python-pptx python-docx openpyxl`, LibreOffice and Chrome for the previews; see each folder's README) |
| Check the website matches the kit | `python3 scripts/check_website.py` (`--ref main` for what's live, `--website ../website` for a local checkout) |
| **Before every push** | `python3 scripts/build.py`, look at the changed PNGs, then `python3 scripts/check_website.py` |

### Structure

```
logo/svg/      the logos; the two *-red.svg files are the sources
logo/png/      generated PNGs; logo/icons/: generated avatars and icons
colours/       colours.json (source: the team's palette) and colours.css (generated)
fonts/         the web fonts and their licences
templates/     generated social and banner templates; email-signature.html (by hand)
templates/slides/      the slide template (.pptx), the HTML deck, AI-BRIEF.md (build_slides.py)
templates/documents/   letterhead, proposal, report, invoice, certificate, cards, profile (build_documents.py)
scripts/       build.py (builds everything), check_website.py (the website
               still matches the kit), trace.py (traced the logos)
source/        the original raster the logos were traced from
```

### Conventions

- **Don't change the logo's shapes or colours** without the owners'
  approval: the brand is theirs. Open decisions are listed in the README.
- **The kit and the website stay in step.** `colours/colours.json` is the
  team's palette (Night and Day), which the website uses exactly; the fonts
  and logos are the website's files. A change on either side comes with the
  same change on the other: a pull request here for a website palette, font
  or logo change, and a website pull request for a change here.
  `check_website.py` fails when they differ.
- **Never edit generated files by hand** (anything `build.py` writes). Change
  the source and rebuild, and commit the sources and the rebuilt files
  together.
- Templates only use facts the website already states. Don't invent
  taglines, contact details or claims.
- Not open source: keep `LICENSE` as it is.
- CodeRabbit, an AI reviewer, comments on ready pull requests
  (`.coderabbit.yaml`). Address its comments: fix what's right, and reply
  with the reason when you disagree. It never counts as an approval.
