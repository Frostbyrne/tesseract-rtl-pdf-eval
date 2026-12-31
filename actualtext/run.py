"""ActualText experiment: per-word /ActualText (logical order) on top of the visual-order (default)
and logical-order text layers. Score = evalrtl.score_one vs Tesseract's txt output."""
import glob, json, os, subprocess, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "harness"))
import evalrtl
T = os.environ.get("TESS_RTL", os.path.expanduser("~/tess-rtl"))  # bin-exp/, tessdata/, corpus*/
OUT = os.path.join(T, "actualtext", "out"); os.makedirs(OUT, exist_ok=True)
pages = sorted(glob.glob(f"{T}/corpus_real/*.png")) + sorted(p for p in glob.glob(f"{T}/corpus/*.png") if not os.path.basename(p).startswith("eng"))
CONF = {"V": (0, False), "VA": (0, True), "L": (1, False), "LA": (1, True)}
res = {}
for png in pages:
    name = os.path.basename(png)[:-4]
    lang = evalrtl.lang_for(name)
    ref = None
    for c, (mode, at) in CONF.items():
        base = os.path.join(OUT, f"{name}_{c}")
        env = dict(os.environ, OMP_THREAD_LIMIT="1")
        if at: env["TESS_ACTUALTEXT"] = "1"
        subprocess.run([f"{T}/bin-exp/tesseract", png, base, "-l", lang, "--tessdata-dir", f"{T}/tessdata",
                        "-c", f"pdf_rtl_logical_order={mode}", "txt", "pdf"], check=True, capture_output=True, env=env)
        if ref is None: ref = open(base + ".txt", encoding="utf-8").read()
        for ex in evalrtl.EXTRACTORS:
            try: t = evalrtl.extract(base + ".pdf", ex)
            except Exception as e: t = ""
            s = evalrtl.score_one(ref, t)
            r = res.setdefault((c, ex), [0, 0, 0, 0])
            r[0] += s["word_recall"] * s["n_words"]; r[1] += s["n_words"]; r[2] += s["line_exact"] * s["n_lines"]; r[3] += s["n_lines"]
    print("done", name, file=sys.stderr, flush=True)
print(f"{len(pages)} pages; words found % / lines exact %\n")
print("| extractor | " + " | ".join(CONF) + " |\n|---|" + "---|" * len(CONF))
for ex in evalrtl.EXTRACTORS:
    cells = []
    for c in CONF:
        r = res[(c, ex)]; cells.append(f"{100*r[0]/r[1]:.1f} / {100*r[2]/r[3]:.1f}")
    print(f"| {ex} | " + " | ".join(cells) + " |")
