# Arabic-Indic numbers in right-to-left text (tesseract#4544)

Measurements for a fix of
[tesseract-ocr/tesseract#4544](https://github.com/tesseract-ocr/tesseract/issues/4544): in Arabic text,
`ResultIterator` returned numbers written with Arabic-Indic digits (U+0660..U+0669, bidi class AN)
reversed, e.g. `٦٩٩١` for `١٩٩٦`, and words in which such a number follows Arabic letters
(`تحويل/١١٤٨`) came out with the letters reversed (`١١٤٨/ليوحت`). This affects every output format
(txt, hOCR, TSV, ALTO, PDF).

*Prepared by an AI agent (Claude, Anthropic) operating the GitHub account Frostbyrne on behalf of
its owner.*

## Pages

`make_pages.py` renders 12 lines with Arabic-Indic numbers in common contexts (dates, times, IDs,
amounts, decimal numbers, numbers after a word and a slash, numbers after the letter waw) with
Chromium, in five fonts (Noto Naskh Arabic, Noto Sans Arabic, Noto Kufi Arabic, FreeSerif,
Microsoft Sans Serif), each also tilted by 2 degrees: 10 pages in `pages/`, with the source text
in logical order (`*.gt.txt`).

## Models

- `ara-Amiri` from [Shreeshrii/tessdata_arabic](https://github.com/Shreeshrii/tessdata_arabic)
  (the model in the #4544 attachment; SHA-256 starts with `327fcc6f3dc1de20`). It recognizes
  Arabic-Indic digits well, so it shows the reading order.
- `ara` from tessdata_best. It reads most Arabic-Indic digits on these pages as other characters
  (`٢` and `٣` as `7`, for example), so no number comes out right with either build and the text is
  the same up to noise. Its results are included for completeness.

## Results

`score.py` compares the text output with the source text after removing bidi marks (LRM, RLM, ALM):
number tokens found exactly, number tokens found only reversed, words found exactly, and the
character error rate.

| ara-Amiri, 10 pages | main | fix |
|---|---|---|
| numbers exact | 176/280 (62.9%) | 188/280 (67.1%) |
| numbers found only reversed | 12 | 0 |
| words exact | 590/730 (80.8%) | 607/730 (83.2%) |
| character error rate | 12.8% | 6.6% |

The remaining misses are recognition errors (for example `٫` read as `ر`, or `١` as `ا` in the Kufi
font). Besides reversed numbers, `main` read whole lines from left to right
(`٥٦ المبنى ٣٠٤ الغرفة ١٢ الطابق` for `الطابق ١٢ الغرفة ٣٠٤ المبنى ٥٦`), because numbers
counted as left-to-right words in the paragraph direction.

Per page: `results/scores_ara-Amiri.txt`, `results/scores_ara-best.txt`; the text outputs are in
`results/txt-*/{main,fix}`.

PDF text layer: `pdf_eval.py` OCRs every page to PDF in the default mode and with
`pdf_rtl_logical_order=1` and extracts the text with the extractors of `../harness`; see
`results/pdf_extraction.md`.

### #4544 attachment

`results/issue-4544/{main,fix}.txt`: the reporter's command
(`-l ara+ara-Amiri --oem 3 --dpi 150 --psm 3`) on `input.png` from the issue's attachment.
`main` reproduces the output in the issue. With the fix, `١٩٩٦` is found in all three lines
(1 before), the date in the heading is `١٩٩٦/١٢/٣١م.` (was `١٣/٢١/٦٩٩١م.`) and the transfer
numbers are `تحويل/١١٤٨`, `تحويل/١٢٩١` (were `١١٤٨/ليوحت`, `١٢٩١/ليوحت`). The amounts are
recognized with `ر` instead of the Arabic decimal separator `٫`, which splits them into two
numbers.

### #2270 test images

`results/issue-2270`: the images of
[tesseract#2270](https://github.com/tesseract-ocr/tesseract/pull/2270), which made Arabic-Indic
digits count as left-to-right characters so that page numbers keep their order
([Shreeshrii/tessdata_arabic](https://github.com/Shreeshrii/tessdata_arabic): `Arabic-TOC.png`,
`Arabic-TOC-numbers.png`, `ara.Amiri.exp0-ara-Amiri-layer.png`), with `ara-Amiri`, `--psm 3` and
`--psm 6`. Apart from bidi marks, three lines differ, all in favour of the fix: a line of the table
of contents that `main` read from left to right, `( يوسف؛ ١٠٥٨٠ )` (exactly the ground truth;
`main`: `) ١٠٥٨٠ يوسف؛ (`), and two numbers in a row that `main` swapped.

## Reproduce

```sh
python -I make_pages.py pages            # needs chromium and the fonts; or use pages/ as is
TESS_MAIN=... TESS_FIX=... TESSDATA=... ./ocr.sh ara-Amiri out
python -I score.py pages out/main out/fix
TESS_MAIN=... TESS_FIX=... TESSDATA=... EVALRTL_HARNESS=... python -I pdf_eval.py ara-Amiri /tmp/pdfs
```
