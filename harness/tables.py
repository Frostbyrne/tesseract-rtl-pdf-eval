"""Print markdown tables (upstream vs patched) from evalrtl.py scores.json files.

Usage: python tables.py RUNDIR [RUNDIR ...]   (each RUNDIR holds scores.json with modes 'up' and 'new')
"""
import json
import sys

VIEWERS = [("pdfium", "PDFium (Chrome, Edge)"), ("pdfjs", "pdf.js 6.5.438 (current release)"), ("pdfjs_master", "pdf.js master (unreleased, 2026-12-30)"), ("poppler", "Poppler (Evince, Okular, pdftotext)"),
           ("mupdf", "MuPDF (SumatraPDF, mupdf)"), ("pypdf", "pypdf"), ("ghostscript", "Ghostscript txtwrite"),
           ("pdfminer", "pdfminer.six (pdfplumber)")]


def table(rows, pred, title):
    rows = [r for r in rows if pred(r["page"]) and r["vs_ocr"]["n_words"] > 0]
    pages = sorted({r["page"] for r in rows})
    print(f"\n**{title}** ({len(pages)} pages; reference = Tesseract's own text output for the same run)\n")
    print("| Extractor | words found, upstream | words found, patched | lines exact, upstream | lines exact, patched |")
    print("|---|---:|---:|---:|---:|")
    for key, name in VIEWERS:
        def mean(mode, metric):
            v = [r["vs_ocr"][metric] for r in rows if r["mode"] == mode and r["extractor"] == key]
            return sum(v) / len(v) if v else float("nan")
        print(f"| {name} | {mean('up','word_recall'):.1%} | {mean('new','word_recall'):.1%} | "
              f"{mean('up','line_exact'):.1%} | {mean('new','line_exact'):.1%} |")


for d in sys.argv[1:]:
    rows = json.load(open(f"{d}/scores.json"))
    table(rows, lambda p: not p.startswith("eng") and not p.endswith("_tilt"), f"{d}: right-to-left pages, straight")
    if any(r["page"].endswith("_tilt") for r in rows):
        table(rows, lambda p: not p.startswith("eng") and p.endswith("_tilt"), f"{d}: right-to-left pages, tilted 2.5°")
    if any(r["page"].startswith("eng") for r in rows):
        table(rows, lambda p: p.startswith("eng"), f"{d}: English pages (content streams identical)")
