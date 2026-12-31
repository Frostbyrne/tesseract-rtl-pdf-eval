"""OCRmyPDF #1892 follow-up: neighbouring word pairs (from Tesseract's own text) found in reading
order with a space between, per extractor and renderer variant.
Usage: python -I pairs.py VARIANT... (variants are dirs under /tmp/ompv)"""
import glob, json, os, subprocess, sys
H = os.path.expanduser
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "harness"))
import evalrtl
W = H("~/omp-rtl/pairs/work")
variants = sys.argv[1:]
pages = []
for src, pat in [("data", "~/omp-rtl/data/*/*.png"), ("real", "~/tess-rtl/corpus_real/*.png"), ("synth", "~/tess-rtl/corpus/*.png")]:
    for p in sorted(glob.glob(H(pat))):
        b = os.path.basename(p)[:-4]
        if b.startswith("eng"): continue
        lang = evalrtl.lang_for(b)
        pages.append((f"{src}__{b}", lang, p))
os.makedirs(f"{W}/ocr", exist_ok=True)
env = dict(os.environ, TESSDATA_PREFIX=H("~/tess-rtl/tessdata"), OMP_THREAD_LIMIT="1")
for name, lang, p in pages:
    if not os.path.exists(f"{W}/ocr/{name}.hocr"):
        subprocess.run(["nice", "-n", "19", "tesseract", p, f"{W}/ocr/{name}", "-l", lang, "hocr", "txt"], check=True, capture_output=True, env=env)
print("ocr done", len(pages), file=sys.stderr, flush=True)
EXS = ["pdfium", "pdfjs54", "pdfjs", "pdfjs_master", "poppler", "poppler_raw", "mupdf", "pypdf", "pdfminer", "ghostscript"]
PDFJS = {"pdfjs54": H("~/omp-rtl/harness/js54/node_modules/pdfjs-dist/legacy/build/pdf.mjs"),
         "pdfjs": H("~/tess-rtl/harness/js/node_modules/pdfjs-dist/legacy/build/pdf.mjs"),
         "pdfjs_master": H("~/pdfjs-master/src/build/generic-legacy/build/pdf.mjs")}
for v in variants:
    d = f"{W}/pdf/{v}"
    todo = [f"{W}/ocr/{n}.hocr" for n, _, _ in pages if not os.path.exists(f"{d}/{n}.pdf")]
    if todo:
        subprocess.run(["nice", "-n", "19", H("~/omp-rtl/.venv/bin/python"), H("~/omp-rtl/pairs/render.py"), f"/tmp/ompv/{v}", d] + todo, check=True)
    pdfs = [f"{d}/{n}.pdf" for n, _, _ in pages]
    for ex, mod in PDFJS.items():
        todo = [f for f in pdfs if not os.path.exists(f"{f}.{ex}.txt")]
        for i in range(0, len(todo), 40):
            subprocess.run(["nice", "-n", "19", "node", H("~/omp-rtl/pairs/batch_pdfjs.mjs"), mod, ex] + todo[i:i + 40], check=True)
    for f in pdfs:
        for ex in EXS:
            if ex in PDFJS or os.path.exists(f"{f}.{ex}.txt"): continue
            try: t = evalrtl.extract(f, ex)
            except Exception as e: t = f"<<ERR {e}>>"
            open(f"{f}.{ex}.txt", "w", encoding="utf-8").write(t)
    print("variant done", v, file=sys.stderr, flush=True)

def pairs_of(text):
    out = []
    for line in evalrtl.norm(text).splitlines():
        ws = line.split()
        out += list(zip(ws, ws[1:]))
    return out
groups = {"Hebrew": lambda n: n.startswith(("data__heb", "data__hebrew", "real__heb", "synth__heb")),
          "Arabic": lambda n: n.startswith(("data__ara", "real__arabic", "real__issue", "synth__ara")),
          "Persian/Urdu": lambda n: n.startswith(("data__fas", "synth__fas", "synth__urd"))}
res = {}
for name, lang, p in pages:
    g = next(k for k, f in groups.items() if f(name))
    prs = pairs_of(open(f"{W}/ocr/{name}.txt", encoding="utf-8").read())
    for v in variants:
        for ex in EXS:
            # each extracted line with its whitespace collapsed; a pair counts only within a line
            t = "\n".join(" " + " ".join(l.split()) + " " for l in evalrtl.norm(open(f"{W}/pdf/{v}/{name}.pdf.{ex}.txt", encoding="utf-8").read()).splitlines())
            ok = sum(f" {a} {b} " in t for a, b in prs)
            rev = sum(f" {a} {b} " not in t and f" {b} {a} " in t for a, b in prs)
            r = res.setdefault((g, ex, v), [0, 0, 0]); r[0] += ok; r[1] += rev; r[2] += len(prs)
json.dump({"|".join(k): v for k, v in res.items()}, open(f"{W}/pairs.json", "w"))
for g in groups:
    n = res[(g, EXS[0], variants[0])][2]
    npages = sum(1 for nm, _, _ in pages if groups[g](nm))
    print(f"\n{g}: {npages} pages, {n} pairs; in order with a space % (reversed %)\n")
    print("| extractor | " + " | ".join(variants) + " |\n|---|" + "---|" * len(variants))
    for ex in EXS:
        print(f"| {ex} | " + " | ".join(f"{100*res[(g,ex,v)][0]/max(1,n):.1f} ({100*res[(g,ex,v)][1]/max(1,n):.1f})" for v in variants) + " |")
