"""Render RTL / mixed-direction test pages with Chromium (full shaping + bidi) -> PNG.

Usage: .venv/bin/python -I make_corpus.py OUTDIR
Each page: OUTDIR/<name>.png (+ <name>.gt.txt, the source text in logical order, one line per <p>).
Tilted variants (<name>_tilt.png) are rotated 2.5 degrees.
"""
import html
import os
import subprocess
import sys
import tempfile

from PIL import Image

OUT = sys.argv[1]
os.makedirs(OUT, exist_ok=True)

PAGES = {
    "ara_udhr": ("ar", "rtl", "Noto Naskh Arabic", [
        "يولد جميع الناس أحرارًا متساوين في الكرامة والحقوق.",
        "وهم قد وهبوا عقلاً وضميرًا وعليهم أن يعامل بعضهم بعضًا بروح الإخاء.",
        "لكل إنسان حق التمتع بكافة الحقوق والحريات الواردة في هذا الإعلان،",
        "دون أي تمييز، كالتمييز بسبب العنصر أو اللون أو الجنس أو اللغة أو الدين.",
        "لكل فرد الحق في الحياة والحرية وسلامة شخصه.",
    ]),
    "ara_mixed": ("ar", "rtl", "Noto Naskh Arabic", [
        "رقم الهاتف: 0123-456-789 والفاكس 555-1234",
        "في عام 2024 بلغت النسبة 45.6% من السكان",
        "استخدم برنامج Tesseract OCR الإصدار 5.5 لقراءة النصوص",
        "التاريخ ١٤/٠٣/٢٠٢٤ والمبلغ ١٢٥٠ دينار",
        "زوروا الموقع www.example.org للمزيد من المعلومات",
    ]),
    "heb_udhr": ("he", "rtl", "Noto Serif Hebrew", [
        "כל בני האדם נולדו בני חורין ושווים בערכם ובזכויותיהם.",
        "כולם חוננו בתבונה ובמצפון, לפיכך חובה עליהם",
        "לנהוג איש ברעהו ברוח של אחוה.",
        "כל אדם יש לו הזכות לחיים, לחירות ולבטחון אישי.",
    ]),
    "heb_mixed": ("he", "rtl", "Noto Serif Hebrew", [
        "טלפון: 03-1234567 פקס: 03-7654321",
        "בשנת 2009 נפתח האתר www.example.co.il לציבור",
        "המערכת Tesseract תומכת בעברית ובאנגלית",
        "המחיר הוא 1,250 ש\"ח כולל מע\"מ 17%",
        "תאריך: 21.07.2009 מיקוד 6473921",
    ]),
    "fas_udhr": ("fa", "rtl", "Noto Naskh Arabic", [
        "تمام افراد بشر آزاد به دنیا می‌آیند و از لحاظ حیثیت و حقوق با هم برابرند.",
        "همه دارای عقل و وجدان هستند و باید نسبت به یکدیگر",
        "با روح برادری رفتار کنند.",
        "هر کس حق زندگی، آزادی و امنیت شخصی دارد.",
        "سال ۱۴۰۳ شماره ۲۵۶ صفحه ۱۲",
    ]),
    "urd_udhr": ("ur", "rtl", "Noto Naskh Arabic", [
        "تمام انسان آزاد اور حقوق و عزت کے اعتبار سے برابر پیدا ہوئے ہیں۔",
        "انہیں ضمیر اور عقل ودیعت ہوئی ہے۔",
        "اس لئے انہیں ایک دوسرے کے ساتھ بھائی چارے کا سلوک کرنا چاہیئے۔",
        "ہر شخص کو اپنی جان، آزادی اور ذاتی تحفظ کا حق ہے۔",
    ]),
    "eng_udhr": ("en", "ltr", "Noto Serif", [
        "All human beings are born free and equal in dignity and rights.",
        "They are endowed with reason and conscience and should act",
        "towards one another in a spirit of brotherhood.",
        "Phone: 0123-456-789, 45.6% in 2024, version 5.5.",
    ]),
}

TEMPLATE = """<!doctype html><html lang="{lang}" dir="{dir}"><head><meta charset="utf-8">
<style>body{{margin:60px 70px;background:#fff;color:#000;font-family:'{font}';font-size:30px;line-height:2.0}}
p{{margin:0 0 18px 0;white-space:nowrap}}</style></head><body>{body}</body></html>"""


def render(name, lang, d, font, lines):
    body = "".join(f"<p>{html.escape(l)}</p>" for l in lines)
    with tempfile.TemporaryDirectory() as td:
        hp = os.path.join(td, "p.html")
        with open(hp, "w", encoding="utf-8") as f:
            f.write(TEMPLATE.format(lang=lang, dir=d, font=font, body=body))
        png = os.path.join(OUT, name + ".png")
        h = 140 + len(lines) * 78
        subprocess.run(["chromium", "--headless", "--disable-gpu", "--no-sandbox", "--hide-scrollbars",
                        f"--screenshot={png}", f"--window-size=1300,{h}", "--force-device-scale-factor=2.5",
                        "file://" + hp], check=True, capture_output=True, timeout=120)
    im = Image.open(png).convert("L")
    im.save(png, dpi=(240, 240))
    with open(os.path.join(OUT, name + ".gt.txt"), "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")
    t = im.rotate(2.5, expand=True, fillcolor=255, resample=Image.BICUBIC)
    t.save(os.path.join(OUT, name + "_tilt.png"), dpi=(240, 240))
    with open(os.path.join(OUT, name + "_tilt.gt.txt"), "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")


for name, (lang, d, font, lines) in PAGES.items():
    render(name, lang, d, font, lines)
    print("rendered", name)
