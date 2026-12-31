"""Run OCRmyPDF (from the venv) on the RTL corpus and score the text layer with evalrtl's extractors.
Usage: evalomp.py OUTDIR CORPUS..."""
import os, subprocess, sys, json
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'harness'))
import evalrtl
out = sys.argv[1]; corpora = sys.argv[2:]
os.makedirs(out, exist_ok=True)
env = dict(os.environ, TESSDATA_PREFIX=os.environ.get('TESSDATA_PREFIX', os.path.expanduser('~/tess-rtl/tessdata')), OMP_THREAD_LIMIT='1')
rows = []
for corpus in corpora:
    for f in sorted(os.listdir(corpus)):
        if not f.endswith('.png'): continue
        pg = f[:-4]
        lang = evalrtl.lang_for(pg)
        pdf = f'{out}/{pg}.pdf'; side = f'{out}/{pg}.txt'
        r = subprocess.run(['nice', '-n', '19', os.environ.get('OCRMYPDF', 'ocrmypdf'), '-q', '-l', lang, '--jobs', '1',
                            '--output-type', 'pdf', '--sidecar', side, os.path.join(corpus, f), pdf], env=env, capture_output=True, text=True)
        if r.returncode != 0:
            print('FAIL', pg, r.stderr[-300:], file=sys.stderr); continue
        ref = open(side, encoding='utf-8').read()
        for ex in evalrtl.EXTRACTORS:
            try: t = evalrtl.extract(pdf, ex)
            except Exception as e: t = f'<<ERR {e}>>'
            open(f'{out}/{pg}.{ex}.txt', 'w', encoding='utf-8').write(t)
            rows.append({'page': pg, 'extractor': ex, 'score': evalrtl.score_one(ref, t)})
        print('done', pg, file=sys.stderr)
json.dump(rows, open(f'{out}/scores.json', 'w'), ensure_ascii=False, indent=1)
