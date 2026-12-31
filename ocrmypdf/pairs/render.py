"""Render hOCR files to text-only PDFs with the fpdf2 renderer of a given OCRmyPDF source tree.
Usage: python render.py VARIANT_DIR OUTDIR HOCR..."""
import sys
from pathlib import Path
sys.path.insert(0, sys.argv[1])
from ocrmypdf.font import MultiFontManager
from ocrmypdf.fpdf_renderer import Fpdf2PdfRenderer
from ocrmypdf.hocrtransform.hocr_parser import HocrParser
import ocrmypdf.fpdf_renderer.renderer as R
assert R.__file__.startswith(sys.argv[1]), R.__file__
out = Path(sys.argv[2]); out.mkdir(parents=True, exist_ok=True)
mfm = MultiFontManager(Path(sys.argv[1]) / "ocrmypdf" / "data")
for h in sys.argv[3:]:
    page = HocrParser(h).parse()
    Fpdf2PdfRenderer(page=page, dpi=page.dpi or 300, multi_font_manager=mfm, invisible_text=True).render(out / (Path(h).stem + ".pdf"))
