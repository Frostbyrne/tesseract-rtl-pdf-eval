
**Synthetic pages: right-to-left pages, straight** (6 pages; reference = Tesseract's own text output for the same run)

| Extractor | words found, upstream | words found, patched | lines exact, upstream | lines exact, patched |
|---|---:|---:|---:|---:|
| PDFium (Chrome, Edge) | 98.8% | 99.5% | 60.0% | 90.0% |
| pdf.js 6.5.438 (current release) | 16.5% | 98.8% | 0.0% | 80.0% |
| pdf.js master (unreleased, 2026-12-30) | 91.8% | 99.6% | 52.5% | 90.0% |
| Poppler (Evince, Okular, pdftotext) | 90.9% | 100.0% | 40.8% | 40.8% |
| MuPDF (SumatraPDF, mupdf) | 17.0% | 99.5% | 0.0% | 45.0% |
| pypdf | 15.3% | 97.8% | 0.0% | 52.5% |
| Ghostscript txtwrite | 100.0% | 17.5% | 0.0% | 0.0% |
| pdfminer.six (pdfplumber) | 100.0% | 17.5% | 80.0% | 0.0% |

**Synthetic pages: right-to-left pages, tilted 2.5°** (6 pages; reference = Tesseract's own text output for the same run)

| Extractor | words found, upstream | words found, patched | lines exact, upstream | lines exact, patched |
|---|---:|---:|---:|---:|
| PDFium (Chrome, Edge) | 98.8% | 99.4% | 0.0% | 83.3% |
| pdf.js 6.5.438 (current release) | 14.7% | 99.7% | 0.0% | 0.0% |
| pdf.js master (unreleased, 2026-12-30) | 91.8% | 100.0% | 0.0% | 100.0% |
| Poppler (Evince, Okular, pdftotext) | 54.3% | 65.6% | 4.2% | 4.2% |
| MuPDF (SumatraPDF, mupdf) | 14.7% | 100.0% | 0.0% | 25.0% |
| pypdf | 12.9% | 98.2% | 0.0% | 55.0% |
| Ghostscript txtwrite | 100.0% | 14.7% | 0.0% | 0.0% |
| pdfminer.six (pdfplumber) | 100.0% | 14.7% | 86.7% | 0.0% |

**Synthetic pages: English pages (content streams identical)** (2 pages; reference = Tesseract's own text output for the same run)

| Extractor | words found, upstream | words found, patched | lines exact, upstream | lines exact, patched |
|---|---:|---:|---:|---:|
| PDFium (Chrome, Edge) | 100.0% | 100.0% | 100.0% | 100.0% |
| pdf.js 6.5.438 (current release) | 100.0% | 100.0% | 50.0% | 50.0% |
| pdf.js master (unreleased, 2026-12-30) | 100.0% | 100.0% | 100.0% | 100.0% |
| Poppler (Evince, Okular, pdftotext) | 73.6% | 73.6% | 50.0% | 50.0% |
| MuPDF (SumatraPDF, mupdf) | 100.0% | 100.0% | 100.0% | 100.0% |
| pypdf | 100.0% | 100.0% | 100.0% | 100.0% |
| Ghostscript txtwrite | 100.0% | 100.0% | 50.0% | 50.0% |
| pdfminer.six (pdfplumber) | 100.0% | 100.0% | 100.0% | 100.0% |

**Real scans (tesseract-ocr/test images and the scans attached to issue 238): right-to-left pages, straight** (5 pages; reference = Tesseract's own text output for the same run)

| Extractor | words found, upstream | words found, patched | lines exact, upstream | lines exact, patched |
|---|---:|---:|---:|---:|
| PDFium (Chrome, Edge) | 99.4% | 99.2% | 55.4% | 60.2% |
| pdf.js 6.5.438 (current release) | 5.6% | 98.0% | 0.0% | 55.5% |
| pdf.js master (unreleased, 2026-12-30) | 97.9% | 98.9% | 66.9% | 78.0% |
| Poppler (Evince, Okular, pdftotext) | 92.5% | 99.4% | 50.1% | 50.1% |
| MuPDF (SumatraPDF, mupdf) | 5.0% | 97.1% | 0.0% | 80.2% |
| pypdf | 5.6% | 97.9% | 0.0% | 88.8% |
| Ghostscript txtwrite | 100.0% | 5.6% | 0.0% | 0.0% |
| pdfminer.six (pdfplumber) | 100.0% | 5.6% | 94.0% | 0.0% |
