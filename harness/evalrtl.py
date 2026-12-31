"""Evaluate the text layer of Tesseract PDFs across PDF text extractors.

Usage:
  .venv/bin/python -I evalrtl.py run   --tess BIN --modes 0,1 --corpus DIR --out DIR [--pages a,b]
  .venv/bin/python -I evalrtl.py score --out DIR [--modes 0,1]

`run`: for each page image and mode, runs `BIN img base -l LANG pdf txt` with TESS_PDF_RTL_MODE=<mode>
(dev switch in the patched renderer; mode 0 = current upstream behaviour), then extracts the text
of the PDF with every extractor into OUT/<mode>/<page>.<extractor>.txt.
`score`: compares each extraction with the ground truth (<page>.gt.txt) and with Tesseract's own
txt output for the same run, and prints per-extractor / per-mode tables.
"""
import argparse
import glob
import json
import os
import re
import subprocess
import sys
import unicodedata

HERE = os.path.dirname(os.path.abspath(__file__))
TESSDATA = os.path.expanduser("~/tess-rtl/tessdata")
LANGS = {"ara_mixed": "ara+eng", "heb_mixed": "heb+eng", "ara": "ara", "heb": "heb", "fas": "fas",
         "urd": "urd", "eng": "eng", "arabic": "ara", "hebrew": "heb", "hebtypo": "heb", "issue": "ara"}
EXTRACTORS = ["pdfium", "pdfjs", "pdfjs_master", "poppler", "poppler_raw", "mupdf", "ghostscript", "pdfminer", "pypdf"]
BIDI_CTRL = re.compile("[‎‏‪-‮⁦-⁩؜]")


def lang_for(page):
    for k in sorted(LANGS, key=len, reverse=True):
        if page.startswith(k):
            return LANGS[k]
    raise SystemExit(f"no language for {page}")


def ex_pdfium(pdf):
    import pypdfium2 as pdfium
    doc = pdfium.PdfDocument(pdf)
    out = []
    for p in doc:
        tp = p.get_textpage()
        out.append(tp.get_text_range())
    return "\n".join(out)


def ex_mupdf(pdf):
    import pymupdf
    return "\n".join(p.get_text("text") for p in pymupdf.open(pdf))


def ex_pdfminer(pdf):
    from pdfminer.high_level import extract_text
    return extract_text(pdf)


def ex_pypdf(pdf):
    import pypdf
    return "\n".join(p.extract_text() or "" for p in pypdf.PdfReader(pdf).pages)


def ex_cmd(cmd):
    r = subprocess.run(cmd, capture_output=True, timeout=120)
    return r.stdout.decode("utf-8", "replace")


def extract(pdf, name):
    if name == "pdfium":
        return ex_pdfium(pdf)
    if name == "mupdf":
        return ex_mupdf(pdf)
    if name == "pdfminer":
        return ex_pdfminer(pdf)
    if name == "pypdf":
        return ex_pypdf(pdf)
    if name == "poppler":
        return ex_cmd(["pdftotext", "-enc", "UTF-8", pdf, "-"])
    if name == "poppler_raw":
        return ex_cmd(["pdftotext", "-raw", "-enc", "UTF-8", pdf, "-"])
    if name == "ghostscript":
        return ex_cmd(["gs", "-q", "-dNOPAUSE", "-dBATCH", "-dSAFER", "-sDEVICE=txtwrite", "-sOutputFile=-", pdf])
    if name == "pdfjs":
        return ex_cmd(["node", os.path.join(HERE, "js", "extract_pdfjs.mjs"), pdf])
    if name == "pdfjs_master":  # pdf.js built from mozilla/pdf.js master (unreleased)
        return ex_cmd(["node", os.path.join(HERE, "js", "extract_pdfjs_master.mjs"), pdf])
    raise ValueError(name)


def cmd_run(a):
    pages = sorted(os.path.basename(p)[:-4] for p in glob.glob(os.path.join(a.corpus, "*.png")))
    if a.pages:
        want = a.pages.split(",")
        pages = [p for p in pages if p in want]
    for mode in a.modes.split(","):
        od = os.path.join(a.out, mode)
        os.makedirs(od, exist_ok=True)
        for pg in pages:
            base = os.path.join(od, pg)
            env = dict(os.environ, TESS_PDF_RTL_MODE=mode, OMP_THREAD_LIMIT="1")
            subprocess.run(["nice", "-n", "19", a.tess, os.path.join(a.corpus, pg + ".png"), base, "-l", lang_for(pg),
                            "--tessdata-dir", TESSDATA, "pdf", "txt"], env=env, check=True, capture_output=True)
            for ex in EXTRACTORS:
                try:
                    t = extract(base + ".pdf", ex)
                except Exception as e:  # keep going; record the failure
                    t = f"<<EXTRACTOR ERROR {type(e).__name__}: {e}>>"
                with open(f"{base}.{ex}.txt", "w", encoding="utf-8") as f:
                    f.write(t)
            print("done", mode, pg, file=sys.stderr)


def norm(s):
    s = unicodedata.normalize("NFKC", s)
    s = BIDI_CTRL.sub("", s).replace(" ", " ").replace("ـ", "")
    return s


def lines_of(s):
    return [re.sub(r"\s+", " ", l).strip() for l in norm(s).splitlines() if l.strip()]


def words_of(s):
    out = []
    for w in norm(s).split():
        w = w.strip(".,:;!?()[]\"'«»،؛؟۔")
        if len(w) >= 2:
            out.append(w)
    return out


def score_one(ref_text, ext_text):
    from rapidfuzz.distance import Levenshtein
    ref_lines, ext_lines = lines_of(ref_text), lines_of(ext_text)
    flat = " " + " ".join(ext_lines) + " "
    words = words_of(ref_text)
    found = sum(1 for w in words if w in flat)
    # line fidelity: each reference line vs its best-matching extracted line
    sims = []
    for rl in ref_lines:
        best = max((Levenshtein.normalized_similarity(rl, el) for el in ext_lines), default=0.0)
        sims.append(best)
    exact = sum(1 for rl in ref_lines if rl in ext_lines)
    return {"word_recall": found / max(1, len(words)), "line_sim": sum(sims) / max(1, len(sims)),
            "line_exact": exact / max(1, len(ref_lines)), "n_words": len(words), "n_lines": len(ref_lines)}


def cmd_score(a):
    modes = a.modes.split(",") if a.modes else sorted(os.listdir(a.out))
    rows = []
    for mode in modes:
        od = os.path.join(a.out, mode)
        for txt in sorted(glob.glob(os.path.join(od, "*.pdfium.txt"))):
            pg = os.path.basename(txt)[: -len(".pdfium.txt")]
            ocr = open(os.path.join(od, pg + ".txt"), encoding="utf-8").read()
            gtp = os.path.join(a.corpus, pg + ".gt.txt")
            gt = open(gtp, encoding="utf-8").read() if os.path.exists(gtp) else ocr
            for ex in EXTRACTORS:
                e = open(os.path.join(od, f"{pg}.{ex}.txt"), encoding="utf-8").read()
                rows.append({"mode": mode, "page": pg, "extractor": ex, "vs_gt": score_one(gt, e), "vs_ocr": score_one(ocr, e)})
    with open(os.path.join(a.out, "scores.json"), "w") as f:
        json.dump(rows, f, ensure_ascii=False, indent=1)
    # table: per extractor x mode, mean over pages (RTL pages and LTR pages separately)
    groups = (("RTL straight", lambda p: not p.startswith("eng") and not p.endswith("_tilt")),
              ("RTL tilted", lambda p: not p.startswith("eng") and p.endswith("_tilt")),
              ("LTR pages", lambda p: p.startswith("eng")))
    for grp, pred in groups:
        for metric in ("word_recall", "line_sim", "line_exact"):
            for ref in ("vs_ocr", "vs_gt"):
                print(f"\n== {grp}: {metric} {ref}")
                print(f"{'extractor':12s} " + " ".join(f"{m:>7s}" for m in modes))
                for ex in EXTRACTORS:
                    vals = []
                    for m in modes:
                        v = [r[ref][metric] for r in rows if r["mode"] == m and r["extractor"] == ex and pred(r["page"])
                             and r[ref]["n_words"] > 0]
                        vals.append(sum(v) / len(v) if v else float("nan"))
                    print(f"{ex:12s} " + " ".join(f"{x:7.3f}" for x in vals))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["run", "score"])
    ap.add_argument("--tess", default=os.path.expanduser("~/tess-rtl/src/build/bin/tesseract"))
    ap.add_argument("--modes", default="0")
    ap.add_argument("--corpus", default=os.path.expanduser("~/tess-rtl/corpus"))
    ap.add_argument("--out", default=os.path.expanduser("~/tess-rtl/runs/r1"))
    ap.add_argument("--pages", default="")
    a = ap.parse_args()
    (cmd_run if a.cmd == "run" else cmd_score)(a)


if __name__ == "__main__":
    main()
