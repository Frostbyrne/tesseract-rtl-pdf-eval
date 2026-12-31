# Word-level or line-level reordering in Tesseract's text output

Question from [tesseract#238](https://github.com/tesseract-ocr/tesseract/issues/238): would applying the
bidi algorithm to whole lines order Tesseract's text (txt, hOCR, TSV) better than `ResultIterator`,
which orders the words of a line and then the symbols of each word?

`lineorder.py` OCRs each page or line with the build of
[tesseract#4868](https://github.com/tesseract-ocr/tesseract/pull/4868) and `hocr_char_boxes=1`. It
compares, against the ground truth:

- **current:** `ResultIterator`'s order;
- **line-level:** the same symbols put in visual order by their boxes, then reordered by the bidi
  algorithm with the paragraph's direction (python-bidi 0.6.12), as PDF text extractors do.

Data:

- the 300 mixed lines and 9 pages of [RivoksLab/hebrew-ocr-benchmark](https://github.com/RivoksLab/hebrew-ocr-benchmark) (Hebrew, `heb` from tessdata_fast);
- 3 rendered pages of Arabic with European digits (`make_ara_eu.py`, `ara` from tessdata_best);
- 3 rendered pages with Arabic-Indic digits from `../numbers` (`ara-Amiri`).

Results: [results.md](results.md).

- **Hebrew:** reordering whole lines changes almost nothing.
- **Arabic-Indic digits (with #4868):** no difference.
- **Arabic with European digits:** 18 of 60 lines differ, and the line-level order is closer to the ground truth in all 18 (character error rate 17.3% → 10.0%). They are all numbers whose groups are joined by a hyphen: phone numbers, ranges, account numbers. Tesseract returns `789-456-0123` for `0123-456-789` and `2000-1990` for `1990-2000`.

The cause is rule W2: after an Arabic-script letter, European digits behave like Arabic numbers, so a hyphen no longer joins their groups. That depends on the text before the word, which a word-level step can't see. The same applies to Persian and Urdu digits (class EN) after Persian or Urdu letters.

A caution for any fix: a number in its own table cell is a separate paragraph, where W2 doesn't apply, and authors often correct the display of phone numbers by hand. Taking context from the previous word on the line would reverse such numbers wrongly. A line-level approach would need to split lines at column gaps, as pdf.js does when it starts a new text item.
