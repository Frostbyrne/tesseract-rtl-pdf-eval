# ActualText in the text layer: experiment

Question from [tesseract#238](https://github.com/tesseract-ocr/tesseract/issues/238): would
`/ActualText` spans let PDF viewers reorder right-to-left text themselves?

`actualtext.patch` (an experiment, not proposed) makes Tesseract wrap each word of the PDF text
layer in `/Span <</ActualText <FEFF...>>> BDC ... EMC`, with the word's text in logical order, when
`TESS_ACTUALTEXT` is set. `run.py` OCRs the 18 right-to-left pages of the main evaluation (6 real
scans, 12 rendered Arabic, Hebrew, Persian and Urdu pages) in four variants and scores the text
extracted by each engine of `../harness` against Tesseract's own text output:

- `V`: visual order (the default since #4867)
- `VA`: visual order with ActualText
- `L`: logical order (`pdf_rtl_logical_order=1`)
- `LA`: logical order with ActualText

Words found % / lines exact %: [table.md](table.md).

PDFium, Poppler and MuPDF use the ActualText but then reorder it as if it were in visual order, so
the words come out reversed (`ןופלט` for `טלפון`). pdf.js `master` uses it correctly; pdf.js 6.5
keeps the words but loses the lines. Ghostscript, pdfminer.six and pypdf ignore it.
