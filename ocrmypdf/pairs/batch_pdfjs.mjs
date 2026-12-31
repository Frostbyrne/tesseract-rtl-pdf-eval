// Usage: node batch_pdfjs.mjs PDFJS_MODULE SUFFIX file.pdf... -> writes file.pdf.SUFFIX.txt (getTextContent items joined in order)
import { readFileSync, writeFileSync } from 'node:fs';
const { getDocument } = await import(process.argv[2]);
const suffix = process.argv[3];
for (const f of process.argv.slice(4)) {
  let out = '';
  try {
    const task = getDocument({ data: new Uint8Array(readFileSync(f)), verbosity: 0, useSystemFonts: false });
    const doc = await task.promise;
    for (let i = 1; i <= doc.numPages; i++) {
      const tc = await (await doc.getPage(i)).getTextContent();
      for (const it of tc.items) { if ('str' in it) out += it.str + (it.hasEOL ? '\n' : ''); }
      out += '\n';
    }
    await task.destroy();
  } catch (e) { out = '<<ERR ' + e + '>>'; }
  writeFileSync(f + '.' + suffix + '.txt', out);
}
