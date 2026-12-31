"""Would a line-level inverse of the bidi algorithm order Tesseract's text better than ResultIterator?
For each OCR line: `current` = words and symbols in ResultIterator order (hOCR order), `line` = the same
symbols put in visual order by their boxes, then reordered by the bidi algorithm with the paragraph's
direction (python-bidi get_display, as extractors do). Both are scored against the ground truth."""
import glob, html, json, os, re, subprocess, sys
from rapidfuzz.distance import Levenshtein
from bidi.algorithm import get_display
H = os.path.expanduser
T = H("~/tess-rtl"); L = H("~/omp-rtl/lineorder"); W = f"{L}/work"; os.makedirs(W, exist_ok=True)
BIN = f"{T}/bin-fix/tesseract"
MARKS = dict.fromkeys(map(ord, "‎‏؜‪‫‬‭‮⁦⁧⁨⁩"))
MIRROR = str.maketrans("()[]{}<>«»", "||||||||||")  # ignore bracket mirroring in the comparison

items = []  # (name, image, lang, tessdata, psm, gt_lines)
for l in open(H("~/omp-rtl/data/hob-gt/lines_mixed_synth.jsonl"), encoding="utf-8"):
    d = json.loads(l)
    items.append((f"hobline_{d['slice']}_{d['id']}", H("~/omp-rtl/data/hob-gt/lines/") + os.path.basename(d["image"]), "heb", f"{T}/tessdata", "7", [d["text"]]))
for l in open(H("~/omp-rtl/data/hob-gt/pages.jsonl"), encoding="utf-8"):
    d = json.loads(l)
    items.append((f"hobpage_{d['id']}", H("~/omp-rtl/data/hob/heb_hob_") + d["id"] + ".png", "heb", f"{T}/tessdata", "3", d["lines"]))
for p in sorted(glob.glob(f"{L}/pages/ara_eu_*.png")):
    items.append((os.path.basename(p)[:-4], p, "ara", f"{T}/i4544/td", "3", open(p[:-4] + ".gt.txt", encoding="utf-8").read().splitlines()))
for p in sorted(glob.glob(f"{L}/pages/an_*.png")):
    items.append((os.path.basename(p)[:-4], p, "ara-Amiri", f"{T}/i4544/td", "3", open(p[:-4] + ".gt.txt", encoding="utf-8").read().splitlines()))

def ocr(name, img, lang, td, psm):
    out = f"{W}/{name}"
    if not os.path.exists(out + ".hocr"):
        subprocess.run([BIN, img, out, "-l", lang, "--tessdata-dir", td, "--psm", psm, "-c", "hocr_char_boxes=1", "hocr"],
                       check=True, capture_output=True, env=dict(os.environ, OMP_THREAD_LIMIT="1"))
    return open(out + ".hocr", encoding="utf-8").read()

def parse(h):
    """-> list of (paragraph_rtl, [(word_left, [(char, x_center)])]) per line, words and chars in hOCR order."""
    lines, stack, rtl = [], [], False
    for m in re.finditer(r"<(/?)(\w+)([^>]*)>|([^<]+)", h):
        close, tag, attrs, text = m.groups()
        if text is not None:
            if stack and stack[-1][0] == "ocrx_cinfo":
                stack[-1][1].append(html.unescape(text))
            continue
        if tag != "span" and tag != "p" and tag != "div":
            continue
        if close:
            if not stack: continue
            cls, buf, info = stack.pop()
            if cls == "ocrx_cinfo" and lines and lines[-1][1]:
                lines[-1][1][-1][1].append(("".join(buf), info))
            continue
        cm = re.search(r"class='([^']+)'", attrs)
        cls = cm.group(1) if cm else ""
        info = None
        if cls == "ocr_par":
            rtl = "dir='rtl'" in attrs
        elif cls in ("ocr_line", "ocr_header", "ocr_caption", "ocr_textfloat"):
            lines.append((rtl, []))
        elif cls == "ocrx_word":
            b = re.search(r"bbox (\d+) \d+ (\d+)", attrs)
            if lines: lines[-1][1].append((int(b.group(1)), []))
        elif cls == "ocrx_cinfo":
            b = re.search(r"x_bboxes (\d+) \d+ (\d+)", attrs)
            info = (int(b.group(1)) + int(b.group(2))) / 2
        stack.append((cls, [], info))
    return [(r, [w for w in ws if w[1]]) for r, ws in lines if any(w[1] for w in ws)]

def norm(s): return " ".join(s.translate(MARKS).split())
res = {}
diff_examples = []
for name, img, lang, td, psm, gt in items:
    group = name.split("_")[0] + ("_" + name.split("_")[1] if name.startswith("hobline") else "")
    if name.startswith("hobline"): group = "hob lines: " + "_".join(name.split("_")[1:-2])
    elif name.startswith("hobpage"): group = "hob pages"
    elif name.startswith("ara_eu"): group = "Arabic, European digits"
    else: group = "Arabic, Arabic-Indic digits"
    lines = parse(ocr(name, img, lang, td, psm))
    gtn = [norm(g) for g in gt if norm(g)]
    r = res.setdefault(group, dict(lines=0, differ=0, cur_better=0, line_better=0, cur_err=0, line_err=0, chars=0))
    for rtl, words in lines:
        cur = norm(" ".join("".join(c for c, _ in w) for _, w in words))
        visual = " ".join("".join(c for c, _ in sorted(w, key=lambda t: t[1])) for _, w in sorted(words, key=lambda t: t[0]))
        est = norm(get_display(visual, base_dir="R" if rtl else "L"))
        if not cur: continue
        g = max(gtn, key=lambda x: Levenshtein.normalized_similarity(x, cur)) if gtn else ""
        ec = Levenshtein.distance(cur.translate(MIRROR), g.translate(MIRROR)); el = Levenshtein.distance(est.translate(MIRROR), g.translate(MIRROR))
        r["lines"] += 1; r["chars"] += len(g); r["cur_err"] += ec; r["line_err"] += el
        if cur.translate(MIRROR) != est.translate(MIRROR):
            r["differ"] += 1
            r["cur_better"] += ec < el; r["line_better"] += el < ec
            diff_examples.append((group, g, cur, est, ec, el))
print("| data | lines | lines that differ | current closer | line-level closer | CER current | CER line-level |\n|---|---|---|---|---|---|---|")
for g, r in res.items():
    print(f"| {g} | {r['lines']} | {r['differ']} | {r['cur_better']} | {r['line_better']} | {100*r['cur_err']/max(1,r['chars']):.2f}% | {100*r['line_err']/max(1,r['chars']):.2f}% |")
json.dump(diff_examples, open(f"{W}/diffs.json", "w", encoding="utf-8"), ensure_ascii=False, indent=0)
