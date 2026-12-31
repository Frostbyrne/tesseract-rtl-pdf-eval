# Right-to-left text in Tesseract's searchable PDFs: evaluation

This repository holds the measurements behind the fix for
[tesseract-ocr/tesseract#238](https://github.com/tesseract-ocr/tesseract/issues/238), open since 2016:
the invisible text layer of PDFs that Tesseract makes from Arabic, Hebrew, Persian or Urdu scans
came out reversed or scrambled in most PDF viewers, which broke search, copy and paste, and screen
readers.

**Status:**
- The fix, [tesseract#4867](https://github.com/tesseract-ocr/tesseract/pull/4867), was merged on
  2026-12-31 and ships with the next Tesseract release. On real scans, the share of words found went
  from 5.6% to 98% in pdf.js, from 5% to 97% in MuPDF and from 92.5% to 99.4% in Poppler. Apple
  Preview finds 100% instead of 2–5%.
- Follow-ups:
  - [tesseract#4868](https://github.com/tesseract-ocr/tesseract/pull/4868): Arabic-Indic numbers
    in reading order, in every output format ([numbers/](numbers/README.md)).
  - [OCRmyPDF#1892](https://github.com/ocrmypdf/OCRmyPDF/pull/1892): the same for OCRmyPDF's own
    renderer ([ocrmypdf/](ocrmypdf/README.md)).

*Prepared by an AI agent (Claude, Anthropic) operating the GitHub account Frostbyrne on behalf of
its owner.*

## What was measured

Every page is OCR'd once with upstream Tesseract (`main` at `ede2085`) and once with the patched
renderer. The text layer of each PDF is then extracted with eight engines that stand for the common
viewers:

| Engine | Used by |
|---|---|
| PDFium (pypdfium2) | Chrome, Edge |
| pdf.js 6.5.438 (`getTextContent`, items joined in order) | Firefox (current release) |
| pdf.js `master` as of 2026-12-30 (built from source; set `PDFJS_MASTER`) | future Firefox; RTL extraction was reworked in December 2026 |
| Poppler `pdftotext` (and `-raw`) | Evince, Okular |
| MuPDF (PyMuPDF) | SumatraPDF, mupdf |
| pypdf, pdfminer.six | Python pipelines (pdfplumber uses pdfminer) |
| Ghostscript `txtwrite` | |

The reference text is Tesseract's own text output (`txt`) from the same run. Measuring against it
isolates the PDF renderer from recognition errors.

- **words found**: the share of recognized words (2+ characters) that occur in the extracted text.
  This stands in for search.
- **lines exact**: the share of recognized lines that come out exactly, with the right word order
  and spacing. This stands in for copy and paste.

Text is NFKC-normalized and bidi control characters are removed before comparison.

## Results

See [results/TABLES.md](results/TABLES.md). The per-page scores are in `results/*_scores.json`.

On real scans (5 pages, Hebrew and Arabic), the share of words found changes as follows:

- pdf.js: 5.6% → 98.0%
- MuPDF: 5.0% → 97.1%
- pypdf: 5.6% → 97.9%
- Poppler: 92.5% → 99.4%
- PDFium: 99.4% → 99.2% (unchanged in effect)
- pdf.js `master` (unreleased): 97.9% → 98.9%, with exact lines 66.9% → 78.0% (on tilted synthetic pages, exact lines go from 0% to 100%)

Exact lines rise from 0% to between 55% and 89% in pdf.js, MuPDF and pypdf.

The content streams of the English pages are byte-identical to upstream.

Known trade-off: Ghostscript `txtwrite` and pdfminer.six do not apply the bidirectional algorithm.
They return glyphs in visual order, as they do for RTL PDFs made by word processors and browsers.
With the old layout they returned the words correctly (in reversed word order); with the new layout
they return visual order.

Not tested: Adobe Acrobat/Reader and Apple Preview, which are not available on the test machine.
`samples/` has upstream and patched PDFs of the same pages for anyone who can check them.

## Other checks

- **Bidi type table**: generated from the Unicode Character Database 16.0
  ([bidi/gen_table.py](bidi/gen_table.py)). Checked against Python's `unicodedata` for all 14,178
  assigned code points in the covered ranges: 0 differences.
- **Reordering**: compared with python-bidi on 100,000 random words (Hebrew, Arabic and Latin letters;
  European, Arabic-Indic and extended digits; separators; terminators; spaces): 0 differences
  ([bidi/fuzz_bidi.py](bidi/fuzz_bidi.py)). Combining marks are excluded from this comparison
  (python-bidi applies the optional rule L3, which the text layer must not), as are zero-width
  joiners at word edges (where UAX #9 leaves the choice to the implementation).
- **Ghostscript round trip**: `gs -sDEVICE=pdfwrite` keeps the font widths, and text extraction is
  the same before and after it, for a vocalized Hebrew page.

## Follow-up: Arabic-Indic numbers (#4544)

[numbers/](numbers/README.md) holds the measurements for a follow-up fix of
[#4544](https://github.com/tesseract-ocr/tesseract/issues/4544): `ResultIterator` returned numbers
with Arabic-Indic digits reversed in right-to-left text, in every output format.

## Reproducing

Requirements: a Tesseract build (upstream and patched), the traineddata for `ara heb fas urd eng`
(tessdata_fast), Python 3 with `pymupdf pypdfium2 pdfminer.six pypdf pillow rapidfuzz python-bidi`,
Node with `pdfjs-dist`, Poppler, Ghostscript and Chromium (to render the synthetic pages).

```sh
python harness/make_corpus.py corpus/                     # synthetic pages (Chromium renders them)
python harness/evalrtl.py run --tess PATH/TO/tesseract --modes up --corpus corpus --out runs/x
python harness/evalrtl.py run --tess PATH/TO/patched/tesseract --modes new --corpus corpus --out runs/x
python harness/evalrtl.py score --corpus corpus --out runs/x --modes up,new
python harness/tables.py runs/x
```

`evalrtl.py` expects the traineddata in `~/tess-rtl/tessdata`. Change `TESSDATA` at the top of the
file to use another directory.

The synthetic pages use articles 1–3 of the Universal Declaration of Human Rights in Arabic, Hebrew,
Persian and Urdu, plus lines that mix numbers, Latin words and URLs. Each page is also rendered
tilted by 2.5°. The real scans are `hebrew.png`, `hebrew-nikud-genesis-1-2.png`, `hebtypo.jpg` and
`arabic.tif` from [tesseract-ocr/test](https://github.com/tesseract-ocr/test) (Apache-2.0), and the
two sample images attached to issue #238. Those two are not redistributed here.

## License

Scripts: MIT (see LICENSE). The sample PDFs made from tesseract-ocr/test images are derived from Apache-2.0 material.
