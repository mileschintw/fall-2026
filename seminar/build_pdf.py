"""Build seminar review PDFs from au26/paperN.txt via headless Edge/Chrome.

paperN.txt: citation lines (Key: value), a line '#Title', then blank-line separated paragraphs.
Usage: python seminar/build_pdf.py [au26]
"""
import html, subprocess, sys, tempfile, time
from pathlib import Path

NAME = "Tsung-Wei Chin"
DATE = "Dec 11, 2026"
term = sys.argv[1] if len(sys.argv) > 1 else "au26"
root = Path(__file__).resolve().parent / term
out = root / "pdf"
out.mkdir(exist_ok=True)
browser = next(p for p in [
    r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
    r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
    r"C:\Program Files\Google\Chrome\Application\chrome.exe",
] if Path(p).exists())

CSS = """@page{size:Letter;margin:1in}
body{font-family:Arial,Helvetica,sans-serif;font-size:11pt;line-height:1.35;color:#000}
.cite p{margin:0}.cite{margin-bottom:12pt}h1{font-size:11pt;font-weight:bold;text-align:center;margin:0 0 12pt}
.body p{margin:0 0 10pt;text-align:left}"""

for src in sorted(root.glob("paper*.txt")):
    lines = src.read_text(encoding="utf-8").strip().split("\n")
    t = next(i for i, l in enumerate(lines) if l.startswith("#"))
    cite = [f"Name: {NAME}", f"Today Date: {DATE}"] + lines[:t]
    title = lines[t][1:]
    paras = [p.replace("\n", " ") for p in "\n".join(lines[t + 1:]).strip().split("\n\n")]
    words = sum(len(p.split()) for p in paras)
    doc = (f"<!DOCTYPE html><html><head><meta charset='utf-8'><title>{html.escape(title)}</title><style>{CSS}</style></head><body>"
           + "<div class='cite'>" + "".join(f"<p>{html.escape(c)}</p>" for c in cite) + "</div>"
           + f"<h1>{html.escape(title)}</h1><div class='body'>" + "".join(f"<p>{html.escape(p)}</p>" for p in paras)
           + "</div></body></html>")
    h = out / (src.stem + ".html")
    h.write_text(doc, encoding="utf-8")
    pdf = out / f"{src.stem}_{title.replace(' Review', '')}.pdf"
    subprocess.run([browser, "--headless=new", "--disable-gpu", f"--user-data-dir={tempfile.mkdtemp()}", "--no-pdf-header-footer", f"--print-to-pdf={pdf}", h.as_uri()],
                   check=True, capture_output=True)
    for _ in range(120):  # Edge can return before the PDF is on disk
        if pdf.exists() and pdf.stat().st_size > 0:
            break
        time.sleep(0.5)
    time.sleep(1)
    h.unlink()
    pages = subprocess.run(["pdfinfo", str(pdf)], capture_output=True, text=True).stdout
    pages = next((l.split()[-1] for l in pages.splitlines() if l.startswith("Pages:")), "?")
    print(f"{pdf.name}: {words} words, {pages} pages")
