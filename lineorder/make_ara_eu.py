"""Arabic lines with European digits, separators and Latin words, rendered by Chromium (UBA). OUTDIR"""
import html, os, subprocess, sys, tempfile
from PIL import Image
OUT = sys.argv[1]; os.makedirs(OUT, exist_ok=True)
LINES = [
    "رقم الهاتف 0123-456-789 للاستفسار",
    "خلال الفترة 1990-2000 تضاعف عدد السكان",
    "اتصل على 971-50-1234567 الآن",
    "الصفحات 12-15 من الكتاب",
    "المبلغ 1,250.75 دولار",
    "بتاريخ 2024/03/14 صدر القرار",
    "النسبة 45% من الطلاب",
    "الإصدار 5.5 من برنامج Tesseract",
    "زوروا www.example.org للمزيد",
    "الطريق السريع A1 والطريق M25",
    "الغرفة 304 في الطابق 12",
    "من الساعة 9:30 إلى 17:45",
    "المرجع ISO 9001 للجودة",
    "الرمز البريدي 11564 الرياض",
    "سعر الصرف 3.75 ريال للدولار",
    "درجة الحرارة -5 مئوية",
    "العدد 7 من المجلد 3",
    "الصفوف 1-3 و 5-7",
    "حساب رقم 12-345-678 فرع 9",
    "كود الخصم SAVE20 صالح حتى 31/12",
]
FONTS = {"naskh": "Noto Naskh Arabic", "sans": "Noto Sans Arabic", "freeserif": "FreeSerif"}
TEMPLATE = """<!doctype html><html lang="ar" dir="rtl"><head><meta charset="utf-8">
<style>body{{margin:60px 70px;background:#fff;color:#000;font-family:'{font}';font-size:30px;line-height:2.0}}
p{{margin:0 0 18px 0;white-space:nowrap}}</style></head><body>{body}</body></html>"""
for key, font in FONTS.items():
    name = "ara_eu_" + key
    body = "".join(f"<p>{html.escape(l)}</p>" for l in LINES)
    with tempfile.TemporaryDirectory() as td:
        hp = os.path.join(td, "p.html")
        open(hp, "w", encoding="utf-8").write(TEMPLATE.format(font=font, body=body))
        png = os.path.join(OUT, name + ".png")
        subprocess.run(["chromium", "--headless", "--disable-gpu", "--no-sandbox", "--hide-scrollbars", f"--screenshot={png}",
                        f"--window-size=1300,{140 + len(LINES) * 78}", "--force-device-scale-factor=2.5", "file://" + hp],
                       check=True, capture_output=True, timeout=120)
    Image.open(png).convert("L").save(png, dpi=(240, 240))
    open(os.path.join(OUT, name + ".gt.txt"), "w", encoding="utf-8").write("\n".join(LINES) + "\n")
    print("rendered", name)
