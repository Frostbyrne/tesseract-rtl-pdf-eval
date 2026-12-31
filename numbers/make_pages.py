"""Render Arabic pages with Arabic-Indic numbers in many contexts (Chromium: shaping + UBA).
Usage: python -I make_pages.py OUTDIR"""
import html, os, subprocess, sys, tempfile
from PIL import Image
OUT = sys.argv[1]; os.makedirs(OUT, exist_ok=True)
LINES = [
    "التاريخ ١٤/٠٣/٢٠٢٤ والمبلغ ١٢٥٠ دينار",
    "صدر القرار رقم ١١٤٨ بتاريخ ١٩٩٦/١٢/٣١ في الرياض",
    "تحويل/١١٤٨ وارد/٢٣٧ صادر/٩٠٥",
    "النسبة ٤٥٫٦٪ من السكان و٣٫١٤ تقريبا",
    "عدد السكان ١٢٬٣٤٥٬٦٧٨ نسمة في عام ٢٠٢٠",
    "المادة ٢٧ الفقرة ٣ البند ١٥ من القانون",
    "سنة ١٤٤٥ هـ الموافق ٢٠٢٤ م",
    "الساعة ١٠:٣٠ صباحا حتى ٤:٤٥ مساء",
    "الصفحة ١٢٣ من ٤٥٦ في المجلد ٧",
    "رقم الهوية ١٠٢٣٤٥٦٧٨٩ وتاريخ الميلاد ٠٥/٠٧/١٩٨٨",
    "الفاتورة ٨٨٧٦ بقيمة ٣٫٧٥٠ ريال",
    "الطابق ١٢ الغرفة ٣٠٤ المبنى ٥٦",
]
FONTS = {"naskh": "Noto Naskh Arabic", "sans": "Noto Sans Arabic", "kufi": "Noto Kufi Arabic", "freeserif": "FreeSerif", "mss": "Microsoft Sans Serif"}
TEMPLATE = """<!doctype html><html lang="ar" dir="rtl"><head><meta charset="utf-8">
<style>body{{margin:60px 70px;background:#fff;color:#000;font-family:'{font}';font-size:30px;line-height:2.0}}
p{{margin:0 0 18px 0;white-space:nowrap}}</style></head><body>{body}</body></html>"""
for key, font in FONTS.items():
    name = "an_" + key
    body = "".join(f"<p>{html.escape(l)}</p>" for l in LINES)
    with tempfile.TemporaryDirectory() as td:
        hp = os.path.join(td, "p.html")
        open(hp, "w", encoding="utf-8").write(TEMPLATE.format(font=font, body=body))
        png = os.path.join(OUT, name + ".png")
        h = 140 + len(LINES) * 78
        subprocess.run(["chromium", "--headless", "--disable-gpu", "--no-sandbox", "--hide-scrollbars",
                        f"--screenshot={png}", f"--window-size=1300,{h}", "--force-device-scale-factor=2.5",
                        "file://" + hp], check=True, capture_output=True, timeout=120)
    im = Image.open(png).convert("L"); im.save(png, dpi=(240, 240))
    t = im.rotate(2.0, expand=True, fillcolor=255, resample=Image.BICUBIC)
    t.save(os.path.join(OUT, name + "_tilt.png"), dpi=(240, 240))
    for n in (name, name + "_tilt"):
        open(os.path.join(OUT, n + ".gt.txt"), "w", encoding="utf-8").write("\n".join(LINES) + "\n")
    print("rendered", name)
