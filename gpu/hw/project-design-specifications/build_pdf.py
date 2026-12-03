"""Build the design spec PDF from design_spec.md (Markdown -> HTML -> headless Chrome).

    python build_pdf.py            # writes Project-Team-13_Design_Spec.pdf next to this file
Needs `python -m pip install markdown` and Google Chrome (headless print; Prince would add a logo).
"""
import subprocess
from pathlib import Path

import markdown

HERE = Path(__file__).resolve().parent
SRC = HERE / "design_spec.md"
HTML = HERE / "build" / "design_spec.html"
PDF = HERE / "Project-Team-13_Design_Spec.pdf"

CSS = """
@page { size: Letter; margin: 0.6in 0.55in 0.65in 0.55in;
        @bottom-center { content: "Project-Team-13 · ResNet-18 design specification · page " counter(page) " of " counter(pages);
                         font: 8pt "Segoe UI", sans-serif; color: #666; } }
body { font: 9.6pt/1.38 "Segoe UI", "Helvetica Neue", Arial, sans-serif; color: #111; }
h1 { font-size: 17pt; margin: 0 0 4pt; }
h2 { font-size: 12.5pt; margin: 14pt 0 5pt; border-bottom: 1px solid #bbb; padding-bottom: 2pt;
     page-break-after: avoid; }
h3 { font-size: 10.5pt; margin: 10pt 0 4pt; page-break-after: avoid; }
p, li { margin: 3pt 0; }
ul, ol { padding-left: 16pt; margin: 3pt 0; }
blockquote { margin: 6pt 0; padding: 4pt 8pt; background: #f3f5f8; border-left: 3px solid #8aa; font-size: 8.8pt; }
blockquote p { margin: 0; }
code { font-family: Consolas, "Courier New", monospace; font-size: 8.6pt; background: #f4f4f4; padding: 0 1.5pt; }
pre { background: #f6f6f6; border: 1px solid #ddd; padding: 5pt 7pt; font-size: 8.2pt; line-height: 1.3;
      page-break-inside: avoid; white-space: pre-wrap; }
pre code { background: none; padding: 0; font-size: 8.2pt; }
p:has(+ pre), p:has(+ table), p:has(+ ul), p:has(+ ol) { break-after: avoid; }
h2, h3 { break-after: avoid; }
table { border-collapse: collapse; width: 100%; margin: 5pt 0 7pt; font-size: 7.9pt; line-height: 1.25;
        page-break-inside: auto; }
thead { display: table-header-group; }
tr { page-break-inside: avoid; }
th, td { border: 1px solid #c8c8c8; padding: 2pt 3.5pt; vertical-align: top; text-align: left; }
th { background: #eceff3; font-weight: 600; }
td code, th code { font-size: 7.6pt; }
"""


def main():
    md = SRC.read_text(encoding="utf-8")
    body = markdown.markdown(md, extensions=["tables", "fenced_code", "sane_lists"])
    HTML.parent.mkdir(exist_ok=True)
    HTML.write_text(f"<!doctype html><html><head><meta charset='utf-8'><title>Project-Team-13 Design Specification</title>"
                    f"<style>{CSS}</style></head><body>{body}</body></html>", encoding="utf-8")
    chrome = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
    subprocess.run([chrome, "--headless=new", "--disable-gpu", "--no-pdf-header-footer",
                    f"--print-to-pdf={PDF}", HTML.as_uri()], check=True, capture_output=True)
    print("wrote", PDF)


if __name__ == "__main__":
    main()
