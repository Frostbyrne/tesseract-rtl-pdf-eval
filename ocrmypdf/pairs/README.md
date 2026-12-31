# Word pairs in right-to-left lines (OCRmyPDF #1892, review follow-up)

The metric follows the review on [OCRmyPDF#1892](https://github.com/ocrmypdf/OCRmyPDF/pull/1892):
the share of neighbouring word pairs of Tesseract's own text that an extractor puts out in reading
order with a space between them, on one line. "Reversed" counts pairs that come out the other way
round. Pages: [PAGES.md](PAGES.md) (90 pages: 48 Hebrew, 35 Arabic, 7 Persian/Urdu).

Each page is OCR'd once; `render.py` renders the same hOCR with the fpdf2 renderer of each variant:

- `main`: OCRmyPDF `main` (a1b8f16)
- `pr`: the first version of #1892 (877f16f), which shrinks a word that runs into the next word's
  space
- `noclamp`: `pr` without that shrinking
- `wordstart`: `pr`, shrinking only words that run into the next word's first glyph
- `gapfit`: the second version of #1892 (56b7902), which fits every gap of a right-to-left line
  to 0.15–0.5 times the font size (gaps over 1.5 times the font size are left alone)

`pdfjs54` is pdf.js 5.4.530, `pdfjs` 6.5.438; their `getTextContent` code is identical, and so are
their results. Results: [results.md](results.md).

## Why pdf.js breaks lines

pdf.js keeps glyphs in one text item, inserting a space at a gap, only while the gap before each
glyph is between 0.102 and 0.6 times the font size (space glyphs are not counted). Otherwise, and at
every change of font, it starts a new item, and it joins the items in the order they are written,
which in a right-to-left line written in visual order reverses the words. The renderer's font size is
the height from the baseline to the top of the line, so ordinary word gaps of Hebrew, which has few
ascenders, are often wider than 0.6 times it. `gapfit` stretches or shrinks the word before each gap.
The pairs pdf.js 5.4/6.5 still misses are mostly at font changes: Noto Sans Hebrew has no digits and
no punctuation except the hyphen, so these are drawn with Noto Sans.

## The same text printed by Chromium

`chromium_rtl.html`, printed with `chromium --headless --print-to-pdf`, gives in MuPDF and pypdf

```
.6  ונגד, חברי מועצה17 בעד הצביעו
```

for `בעד הצביעו 17 חברי מועצה, ונגד 6.`, exactly as the OCRmyPDF and Tesseract text layers do,
and `pdftotext -raw` puts its words in visual order. These extractors handle numbers in
right-to-left lines and content order this way for any PDF written in visual order.
