// Usage: node extract_pdfjs.mjs file.pdf  -> text in pdf.js getTextContent order (as Firefox find/copy sees it)
import { getDocument } from process.env.PDFJS_MASTER || 'pdfjs-master/build/generic-legacy/build/pdf.mjs';
import { readFileSync } from 'node:fs';
const data = new Uint8Array(readFileSync(process.argv[2]));
const doc = await getDocument({ data, verbosity: 0, useSystemFonts: false }).promise;
let out = '';
for (let i = 1; i <= doc.numPages; i++) {
  const page = await doc.getPage(i);
  const tc = await page.getTextContent();
  for (const it of tc.items) { if ('str' in it) out += it.str + (it.hasEOL ? '\n' : ''); }
  out += '\n';
}
process.stdout.write(out);
