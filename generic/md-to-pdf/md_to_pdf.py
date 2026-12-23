"""Convert a Markdown file to a clean PDF (Chrome/Edge headless).

Usage (from repo root, venv activated):
    python .claude/skills/md-to-pdf/md_to_pdf.py <input.md> [output.pdf]

If [output.pdf] is omitted, the PDF is written next to the source .md.

Why Chrome/Edge headless and not xhtml2pdf: the docs in this repo use emoji
(🎯 ⚙ ❓) and Markdown tables heavily. ReportLab (xhtml2pdf) renders emoji as
empty boxes and tables poorly. A Chromium print gives faithful output.

Gotchas baked in (so nobody has to rediscover them):
- Chrome delegates to an already-running instance and silently ignores
  --print-to-pdf unless given an isolated --user-data-dir. We always pass one.
- Only the `markdown` package (in env/) is required; it is already installed.
- No poppler here, so PDFs can't be rasterised for verification. To eyeball a
  render, pass --screenshot to also emit a PNG of the top of the page.
"""

from __future__ import annotations

import html
import os
import subprocess
import sys
import tempfile
from pathlib import Path

import markdown

CSS = """
@page { size: A4; margin: 18mm 16mm 20mm 16mm; }
:root { --ink:#1a1a1a; --muted:#5b6570; --line:#dfe3e8; --accent:#0b5cad; --codebg:#f4f6f8; }
* { box-sizing: border-box; }
html { -webkit-print-color-adjust: exact; print-color-adjust: exact; }
body {
  font-family: "Segoe UI", "Segoe UI Emoji", Arial, sans-serif;
  color: var(--ink); font-size: 10.5pt; line-height: 1.5; margin: 0; padding: 0;
}
h1, h2, h3, h4 { line-height: 1.25; font-weight: 650; margin: 1.3em 0 .5em; }
h1 { font-size: 20pt; border-bottom: 2px solid var(--accent); padding-bottom: .25em; color: var(--accent); }
h2 { font-size: 14.5pt; margin-top: 1.6em; border-bottom: 1px solid var(--line); padding-bottom: .2em; }
h3 { font-size: 12pt; }
h4 { font-size: 10.8pt; color: var(--muted); }
h2, h3 { page-break-after: avoid; }
p { margin: .5em 0; }
a { color: var(--accent); text-decoration: none; }
code {
  font-family: "Cascadia Code", "Consolas", monospace; font-size: 9pt;
  background: var(--codebg); padding: .1em .35em; border-radius: 3px;
  border: 1px solid var(--line); word-break: break-word;
}
pre { background: var(--codebg); border: 1px solid var(--line); border-radius: 6px;
  padding: .8em 1em; overflow-x: auto; page-break-inside: avoid; }
pre code { background: none; border: none; padding: 0; font-size: 8.6pt; }
blockquote {
  margin: .8em 0; padding: .5em .9em; border-left: 3px solid var(--accent);
  background: #f6f9fc; color: #2c3640; border-radius: 0 4px 4px 0; page-break-inside: avoid;
}
blockquote p { margin: .3em 0; }
table { border-collapse: collapse; width: 100%; margin: .9em 0; font-size: 9.3pt; page-break-inside: avoid; }
th, td { border: 1px solid var(--line); padding: .4em .55em; text-align: left; vertical-align: top; }
th { background: #eef3f8; font-weight: 650; }
tr:nth-child(even) td { background: #fafbfc; }
hr { border: none; border-top: 1px solid var(--line); margin: 1.6em 0; }
ul, ol { margin: .5em 0 .5em 1.3em; padding: 0; }
li { margin: .25em 0; }
strong { font-weight: 650; }
"""

BROWSER_CANDIDATES = [
    r"C:\Program Files\Google\Chrome\Application\chrome.exe",
    r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
    r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
    r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
]


def find_browser() -> str:
    for path in BROWSER_CANDIDATES:
        if Path(path).exists():
            return path
    raise SystemExit("No Chrome or Edge found. Install one, or add its path to BROWSER_CANDIDATES.")


def md_to_html(src: Path) -> str:
    body = markdown.markdown(
        src.read_text(encoding="utf-8"),
        extensions=["tables", "fenced_code", "sane_lists", "attr_list", "toc"],
        output_format="html5",
    )
    title = html.escape(src.stem)
    return (
        f'<!DOCTYPE html><html lang="fr"><head><meta charset="utf-8">'
        f"<title>{title}</title><style>{CSS}</style></head><body>{body}</body></html>"
    )


def render(html_path: Path, out_path: Path, browser: str, screenshot: bool) -> None:
    file_url = "file:///" + str(html_path).replace("\\", "/")
    with tempfile.TemporaryDirectory(prefix="md2pdf-udd-") as udd:
        base = [
            browser, "--headless=new", "--disable-gpu", "--no-first-run",
            f"--user-data-dir={udd}",  # isolated profile → do NOT delegate to a running Chrome
        ]
        if out_path.exists():
            out_path.unlink()
        subprocess.run(
            base + ["--no-pdf-header-footer", f"--print-to-pdf={out_path}", file_url],
            check=True,
        )
        if screenshot:
            png = out_path.with_suffix(".preview.png")
            subprocess.run(
                base + ["--hide-scrollbars", "--window-size=900,1400",
                        f"--screenshot={png}", file_url],
                check=True,
            )
            print(f"Preview PNG: {png}")


def main() -> None:
    args = [a for a in sys.argv[1:] if a != "--screenshot"]
    screenshot = "--screenshot" in sys.argv[1:]
    if not args:
        raise SystemExit(__doc__)
    src = Path(args[0]).resolve()
    if not src.exists():
        raise SystemExit(f"Not found: {src}")
    out = Path(args[1]).resolve() if len(args) > 1 else src.with_suffix(".pdf")

    with tempfile.NamedTemporaryFile("w", suffix=".html", delete=False, encoding="utf-8") as fh:
        fh.write(md_to_html(src))
        html_path = Path(fh.name)
    try:
        render(html_path, out, find_browser(), screenshot)
    finally:
        os.unlink(html_path)

    size_kb = round(out.stat().st_size / 1024, 1)
    print(f"PDF OK: {out} ({size_kb} KB)")


if __name__ == "__main__":
    main()
