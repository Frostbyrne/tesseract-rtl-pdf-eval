"""OCR each page to PDF with two Tesseract builds, in the default mode and with pdf_rtl_logical_order=1,
extract the text layer with every extractor of ../harness/evalrtl.py and count the Arabic-Indic number
tokens of the ground truth found exactly or reversed.
Usage: TESS_MAIN=... TESS_FIX=... TESSDATA=... [EVALRTL_HARNESS=...] python -I pdf_eval.py LANG OUTDIR"""
import glob, os, re, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__))
# The harness directory needs `npm install` in its js/ for the pdf.js extractors.
sys.path.insert(0, os.environ.get("EVALRTL_HARNESS", os.path.join(HERE, "..", "harness")))
import evalrtl
lang, out = sys.argv[1:3]
MARKS = dict.fromkeys(map(ord, "‎‏؜‪‫‬‭‮"))
NUM = re.compile(r"\d(?:[\d٫٬/:.,\-]*\d)?")
tot = {}
pages = sorted(glob.glob(os.path.join(HERE, "pages", "*.png")))
for png in pages:
    name = os.path.basename(png)[:-4]
    gt = open(png[:-4] + ".gt.txt", encoding="utf-8").read()
    toks = NUM.findall(gt); gw = gt.split()
    for v in ("main", "fix"):
        for mode in (0, 1):
            base = os.path.join(out, f"{name}_{v}_lo{mode}")
            subprocess.run([os.environ["TESS_" + v.upper()], png, base, "-l", lang, "--tessdata-dir", os.environ["TESSDATA"],
                            "-c", f"pdf_rtl_logical_order={mode}", "pdf"], check=True, capture_output=True,
                           env=dict(os.environ, OMP_THREAD_LIMIT="1"))
            for ex in evalrtl.EXTRACTORS:
                t = " ".join(evalrtl.extract(base + ".pdf", ex).translate(MARKS).split())
                tw = {}
                for w in t.split(): tw[w] = tw.get(w, 0) + 1
                wok = 0
                for w in gw:
                    if tw.get(w, 0): tw[w] -= 1; wok += 1
                d = tot.setdefault((ex, mode, v), [0, 0, 0, 0, 0])
                d[0] += sum(k in t for k in toks); d[1] += sum(len(k) > 1 and k not in t and k[::-1] in t for k in toks)
                d[2] += len(toks); d[3] += wok; d[4] += len(gw)
    print("done", name, file=sys.stderr)
for mode, title in ((0, "default (visual order)"), (1, "pdf_rtl_logical_order=1")):
    print(f"\n{title}: numbers found exactly (reversed) / words found, {len(pages)} pages\n")
    print("| extractor | main numbers | fix numbers | main words | fix words |\n|---|---|---|---|---|")
    for ex in evalrtl.EXTRACTORS:
        m, f = tot[(ex, mode, "main")], tot[(ex, mode, "fix")]
        print(f"| {ex} | {m[0]}/{m[2]} ({m[1]}) | {f[0]}/{f[2]} ({f[1]}) | {m[3]}/{m[4]} | {f[3]}/{f[4]} |")
