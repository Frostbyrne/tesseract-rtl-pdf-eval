"""Check pdfbidi.h against Python's unicodedata (types) and python-bidi (reordering).

Usage: ../harness/.venv/bin/python -I fuzz_bidi.py
"""
import random
import subprocess
import unicodedata
MARK_BLOCKS = [(0x0300, 0x036F), (0x0483, 0x0489), (0x0591, 0x08FF), (0x1AB0, 0x1AFF), (0x1DC0, 0x1DFF),
               (0x20D0, 0x20FF), (0xFB1E, 0xFB1E), (0xFE00, 0xFE0F), (0xFE20, 0xFE2F), (0x10800, 0x10FFF),
               (0x1E800, 0x1EFFF)]

from bidi import get_display

CLI = "./bidi_cli"
NAMES = ["L", "R", "AL", "EN", "ES", "ET", "AN", "CS", "NSM", "BN", "WS", "ON"]
# How UCD classes map onto the reduced set used for one OCR word.
UCD_MAP = {"S": "WS", "B": "WS", "LRE": "BN", "RLE": "BN", "PDF": "BN", "LRO": "BN", "RLO": "BN",
           "LRI": "BN", "RLI": "BN", "FSI": "BN", "PDI": "BN"}


def run(lines):
    r = subprocess.run([CLI], input="\n".join(lines) + "\n", capture_output=True, text=True, check=True)
    return r.stdout.splitlines()


def check_types():
    ranges = [(0x20, 0x2FFF), (0xFB00, 0xFEFF), (0xFF00, 0xFFEF), (0x10800, 0x10FFF), (0x1E800, 0x1EFFF)]
    cps = [c for lo, hi in ranges for c in range(lo, hi + 1) if unicodedata.category(chr(c)) != "Cn"]
    out = run([f"T {c:X}" for c in cps])
    bad = []
    for c, o in zip(cps, out):
        ucd = unicodedata.bidirectional(chr(c))
        ucd = UCD_MAP.get(ucd, ucd)
        if ucd == "NSM" and not any(lo <= c <= hi for lo, hi in MARK_BLOCKS):
            ucd = "L"
        mine = NAMES[int(o)]
        if ucd != mine:
            bad.append((c, ucd, mine))
    print(f"type table: {len(cps)} assigned code points checked, {len(bad)} differ")
    # summarise differences by block-ish ranges
    from collections import Counter
    cnt = Counter((b[1], b[2]) for b in bad)
    print("  differences (ucd -> mine):", dict(cnt.most_common(20)))
    rtlish = [b for b in bad if 0x0590 <= b[0] <= 0x08FF or 0xFB1D <= b[0] <= 0xFEFF or b[0] < 0x0300]
    print("  in ASCII/Latin-1/Hebrew/Arabic/presentation forms:", [(hex(c), u, m) for c, u, m in rtlish[:40]])
    return bad


ALPHA = {
    "heb": [chr(c) for c in range(0x05D0, 0x05EB)],
    "ara": [chr(c) for c in range(0x0627, 0x064B)],
    "lat": list("abcXYZ"),
    "dig": list("0123456789"),
    "andig": [chr(c) for c in range(0x0660, 0x066A)],
    "exdig": [chr(c) for c in range(0x06F0, 0x06FA)],
    "sep": list("-+.,:/%$#!\"'*;=?@&") + ["،", "٪", "٫", "٬", " "],
    "ws": [" "],
    "nsm_off": ["ً", "َ", "ّ", "ַ", "ּ", "́"],
    "bn": ["‌", "‍"],
}


def rand_word(rng):
    kinds = list(ALPHA)
    weights = [5, 5, 3, 4, 2, 2, 4, 1, 0, 0.0]
    n = rng.randint(1, 10)
    return "".join(rng.choice(ALPHA[rng.choices(kinds, weights)[0]]) for _ in range(n))


def check_order(n=100000, seed=7):
    rng = random.Random(seed)
    cases = []
    for _ in range(n):
        s = rand_word(rng)
        if rng.random() < 0.5:
            s += " "
        cases.append((rng.choice("RL"), s))
    out = run([f"{d} " + " ".join(f"{ord(ch):X}" for ch in s) for d, s in cases])
    bad = []
    for (d, s), o in zip(cases, out):
        mine = "".join(chr(int(h, 16)) for h in o.split())
        ref = get_display(s, base_dir=d)
        if mine != ref:
            bad.append((d, s, mine, ref))
    print(f"reordering: {len(cases)} random words, {len(bad)} differ from python-bidi")
    for d, s, m, r in bad[:15]:
        print("  ", d, [f"{ord(c):04X}" for c in s], "mine", [f"{ord(c):04X}" for c in m], "ref", [f"{ord(c):04X}" for c in r])
    return bad


if __name__ == "__main__":
    check_types()
    check_order()
