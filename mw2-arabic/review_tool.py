"""Review pass over translations.
    python review_tool.py check NN     check reviews/batch_NN.json against the English and the old Arabic (no writes)
    python review_tool.py apply NN     write the accepted changes into translations/batch_NN.json (only if check is clean)
reviews/batch_NN.json = {KEY: ["new Arabic", "short reason"]}   (only keys that change)
"""
import json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'waw-arabic'))
from arabic_text import check  # noqa: E402

sys.stdout.reconfigure(encoding='utf-8')
mode, nn = sys.argv[1], sys.argv[2]
name = f'batch_{nn}.json'
english = json.load(open(os.path.join(HERE, 'out', 'batches', name), encoding='utf-8'))
tpath = os.path.join(HERE, 'translations', name)
old = json.load(open(tpath, encoding='utf-8'))
rev = json.load(open(os.path.join(HERE, 'reviews', name), encoding='utf-8'))
bad = 0
for k, v in rev.items():
    if k not in english:
        print(f'UNKNOWN KEY {k}'); bad += 1; continue
    if not (isinstance(v, list) and len(v) == 2 and isinstance(v[0], str) and v[0].strip()):
        print(f'{k}: must be ["new Arabic", "reason"]'); bad += 1; continue
    if old.get(k) is None:
        print(f'{k}: was kept English (null); review does not change that'); bad += 1; continue
    for e in check(english[k], v[0]):
        print(f'{k}: {e}'); bad += 1
    if v[0] == old[k]:
        print(f'{k}: same as before'); bad += 1
print(f'{name}: {len(rev)} change(s) of {len(english)} lines, {bad} problem(s)')
if mode == 'apply':
    if bad:
        sys.exit('not applied: fix the problems first')
    for k, v in rev.items():
        old[k] = v[0]
    json.dump(old, open(tpath, 'w', encoding='utf-8', newline='\n'), ensure_ascii=False, indent=1)
    print('applied')
sys.exit(1 if bad else 0)
