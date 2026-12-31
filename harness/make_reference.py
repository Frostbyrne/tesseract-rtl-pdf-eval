"""Print the corpus pages to PDF with Chromium (reference producer) and extract/score them like Tesseract PDFs."""
import html, os, subprocess, sys, tempfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import make_corpus_pages as mc  # noqa
import evalrtl
OUT = os.path.expanduser("~/tess-rtl/runs/ref/chrome")
os.makedirs(OUT, exist_ok=True)
for name, (lang, d, font, lines) in mc.PAGES.items():
    body = "".join(f"<p>{html.escape(l)}</p>" for l in lines)
    with tempfile.TemporaryDirectory() as td:
        hp = os.path.join(td, "p.html")
        open(hp, "w", encoding="utf-8").write(mc.TEMPLATE.format(lang=lang, dir=d, font=font, body=body))
        pdf = os.path.join(OUT, name + ".pdf")
        subprocess.run(["chromium", "--headless", "--disable-gpu", "--no-sandbox", "--no-pdf-header-footer",
                        f"--print-to-pdf={pdf}", "file://" + hp], check=True, capture_output=True, timeout=120)
    gt = "\n".join(lines) + "\n"
    open(os.path.join(OUT, name + ".txt"), "w", encoding="utf-8").write(gt)
    for ex in evalrtl.EXTRACTORS:
        try:
            t = evalrtl.extract(pdf, ex)
        except Exception as e:
            t = f"<<EXTRACTOR ERROR {e}>>"
        open(os.path.join(OUT, f"{name}.{ex}.txt"), "w", encoding="utf-8").write(t)
    print("ref", name)
