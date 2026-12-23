---
name: md-to-pdf
description: Export a Markdown file to a clean, print-ready PDF (emoji + tables faithful). Use when the user asks to export/convert a .md doc to PDF, e.g. a doc/ protocol, readme, or MR recap.
---

# Skill: Markdown → PDF export

Converts any Markdown file to a clean A4 PDF. Handles emoji (🎯 ⚙ ❓), Markdown
tables, blockquotes, and inline/fenced code faithfully — because the rendering
is done by **Chrome/Edge headless**, not xhtml2pdf (ReportLab renders emoji as
empty boxes and tables poorly).

## How to run

Single command, from the repo root, **venv activated** (PowerShell — the project
non-negotiable):

```powershell
& .\env\Scripts\Activate.ps1; python .claude/skills/md-to-pdf/md_to_pdf.py doc/protocole_test_ux_v2.md
```

- Output defaults to `<same-name>.pdf` next to the source. Pass a second arg to
  choose the path: `... md_to_pdf.py doc/foo.md build/foo.pdf`.
- Add `--screenshot` to also emit a `.preview.png` of the top of the document —
  use it to eyeball the render (see verification note below).

The bundled script `md_to_pdf.py` does everything: `markdown` → styled HTML →
Chrome/Edge `--print-to-pdf`. Only the `markdown` package is required and it is
already installed in `env/`.

## Gotchas already handled (do not rediscover)

- **Chrome silently produces no PDF** if an instance is already running — it
  delegates the command to that instance and ignores `--print-to-pdf`. The
  script always passes an isolated `--user-data-dir`, which fixes it.
- **Browser detection**: the script probes the standard Chrome then Edge install
  paths. If neither is found it errors clearly; add the path to
  `BROWSER_CANDIDATES` in the script if the user has a non-standard install.
- **No poppler in this environment** → you cannot `Read` the PDF pages to verify
  the render. Instead run with `--screenshot` and `Read` the resulting PNG.

## Styling

The CSS lives inline in `md_to_pdf.py` (`CSS` constant): A4, accent-blue
headings with rules, zebra-striped tables, accent-bordered blockquotes, grey
code chips. Tweak that constant to change the look; it applies to every export.
