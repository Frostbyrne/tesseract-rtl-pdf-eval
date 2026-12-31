import json, sys
VIEW = [("pdfium","PDFium (Chrome, Edge)"),("pdfjs","pdf.js 6.5.438 (current release)"),("pdfjs_master","pdf.js master (unreleased)"),("poppler","Poppler (Evince, Okular, pdftotext)"),
        ("mupdf","MuPDF (SumatraPDF)"),("pypdf","pypdf"),("ghostscript","Ghostscript txtwrite"),("pdfminer","pdfminer.six")]
a = json.load(open(sys.argv[1])); b = json.load(open(sys.argv[2]))
groups = [("synthetic, straight", lambda p: not p.startswith(('eng','arabic','hebrew','hebtypo','issue')) and not p.endswith('_tilt')),
          ("synthetic, tilted 2.5°", lambda p: not p.startswith('eng') and p.endswith('_tilt')),
          ("real scans", lambda p: p.startswith(('hebrew','hebtypo','issue'))),
          ("English", lambda p: p.startswith('eng'))]
for name, pred in groups:
    print(f"\n**RTL {name}**\n" if name!="English" else "\n**English pages**\n")
    print("| Extractor | words found, main | words found, patched | lines exact, main | lines exact, patched |\n|---|---:|---:|---:|---:|")
    for k, label in VIEW:
        def m(rows, met):
            v=[r['score'][met] for r in rows if r['extractor']==k and pred(r['page']) and r['score']['n_words']>0]
            return sum(v)/len(v) if v else float('nan')
        print(f"| {label} | {m(a,'word_recall'):.1%} | {m(b,'word_recall'):.1%} | {m(a,'line_exact'):.1%} | {m(b,'line_exact'):.1%} |")
