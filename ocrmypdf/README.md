# OCRmyPDF (fpdf2 renderer): word order of right-to-left lines

Measurements for [ocrmypdf/OCRmyPDF#1892](https://github.com/ocrmypdf/OCRmyPDF/pull/1892). The same corpus and the same extractors as the Tesseract evaluation in the parent directory were used. Here the reference is OCRmyPDF's `--sidecar` text.

```sh
python ocrmypdf/evalomp.py runs/main CORPUS_DIR REAL_SCANS_DIR      # with OCRmyPDF main installed
python ocrmypdf/evalomp.py runs/patched CORPUS_DIR REAL_SCANS_DIR   # with the PR branch installed
python ocrmypdf/table.py runs/main/scores.json runs/patched/scores.json
```

Results: [results/TABLES.md](results/TABLES.md).
