"""Score OCR txt vs gt: Arabic-Indic number tokens found exactly / reversed, word accuracy, CER.
Usage: python -I score.py PAGESDIR OUTDIR_main OUTDIR_fix"""
import os, re, sys
pages, *outs = sys.argv[1:]
MARKS = dict.fromkeys(map(ord, "‎‏؜‪‫‬‭‮"))
NUM = re.compile(r"[٠-٩](?:[٠-٩٫٬/:.,\-]*[٠-٩])?")
def norm(s): return " ".join(s.translate(MARKS).split())
def lev(a, b):
    p = list(range(len(b) + 1))
    for i, ca in enumerate(a, 1):
        c = [i]
        for j, cb in enumerate(b, 1):
            c.append(min(p[j] + 1, c[j - 1] + 1, p[j - 1] + (ca != cb)))
        p = c
    return p[-1]
tot = {o: dict(num=0, rev=0, words=0, edits=0) for o in outs}; N = W = C = 0; per = []
for gt in sorted(f for f in os.listdir(pages) if f.endswith(".gt.txt")):
    name = gt[:-7]; g = norm(open(os.path.join(pages, gt), encoding="utf-8").read())
    toks = NUM.findall(g); gw = g.split(); N += len(toks); W += len(gw); C += len(g)
    row = [name]
    for o in outs:
        t = norm(open(os.path.join(o, name + ".txt"), encoding="utf-8").read())
        tw = t.split(); twc = {}
        for w in tw: twc[w] = twc.get(w, 0) + 1
        hit = sum(1 for k in toks if k in t); rev = sum(1 for k in toks if len(k) > 1 and k not in t and k[::-1] in t)
        wok = 0
        for w in gw:
            if twc.get(w, 0) > 0: twc[w] -= 1; wok += 1
        e = lev(g, t)
        d = tot[o]; d["num"] += hit; d["rev"] += rev; d["words"] += wok; d["edits"] += e
        row.append(f"num {hit}/{len(toks)} rev {rev} words {wok}/{len(gw)} cer {e/len(g):.3f}")
    per.append(row)
for r in per: print(r[0].ljust(14), " | ".join(r[1:]))
print(f"TOTAL tokens={N} words={W} chars={C}")
for o in outs:
    d = tot[o]; print(f"{o:6} numbers exact {d['num']}/{N} ({100*d['num']/N:.1f}%), reversed {d['rev']}, words exact {d['words']}/{W} ({100*d['words']/W:.1f}%), CER {d['edits']/C:.4f}")
