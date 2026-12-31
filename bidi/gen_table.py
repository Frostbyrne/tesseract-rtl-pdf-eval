"""Generate the bidi type range table for pdfrenderer.cpp from Python's UCD (unicodedata)."""
import unicodedata
UCD_MAP = {"S": "WS", "B": "WS", "LRE": "BN", "RLE": "BN", "PDF": "BN", "LRO": "BN", "RLO": "BN",
           "LRI": "BN", "RLI": "BN", "FSI": "BN", "PDI": "BN"}
MARK_BLOCKS = [(0x0300, 0x036F), (0x0483, 0x0489), (0x0591, 0x08FF), (0x1AB0, 0x1AFF), (0x1DC0, 0x1DFF),
               (0x20D0, 0x20FF), (0xFB1E, 0xFB1E), (0xFE00, 0xFE0F), (0xFE20, 0xFE2F), (0x10800, 0x10FFF),
               (0x1E800, 0x1EFFF)]
SPANS = [(0x0000, 0xFFFF), (0x10800, 0x10FFF), (0x1E800, 0x1EFFF)]


def bidi_type(c):
    ch = chr(c)
    if unicodedata.category(ch) == "Cn":
        return None  # unassigned: leave out of the table (treated as L)
    b = unicodedata.bidirectional(ch)
    if b == "NSM" and not any(lo <= c <= hi for lo, hi in MARK_BLOCKS):
        return "L"  # marks of left-to-right scripts: W1 gives them the type of their base
    return UCD_MAP.get(b, b)


ranges = []
for lo, hi in SPANS:
    cur = None
    for c in range(lo, hi + 1):
        v = bidi_type(c)
        if v in (None, "L"):
            if cur:
                ranges.append(cur)
                cur = None
            continue
        if cur and cur[2] == v and cur[1] == c - 1:
            cur[1] = c
        else:
            if cur:
                ranges.append(cur)
            cur = [c, c, v]
    if cur:
        ranges.append(cur)
print(f"// {len(ranges)} ranges, Unicode {unicodedata.unidata_version}")
cells = [f"{{0x{a:04X}, 0x{b:04X}, k{t}}}," for a, b, t in ranges]
line = "   "
for cell in cells:
    if len(line) + 1 + len(cell) > 100:
        print(line)
        line = "   "
    line += " " + cell
print(line)
