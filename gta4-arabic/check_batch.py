"""Check a translated batch with the same code the builder uses.   python check_batch.py 007"""
import json, os, sys
from gta_text import check, visual, wrap

sys.stdout.reconfigure(encoding='utf-8')   # else Arabic output saved to a file crashes
here = os.path.dirname(os.path.abspath(__file__))
n = sys.argv[1]
en = json.load(open(os.path.join(here, 'batches', f'batch_{n}.json'), encoding='utf-8'))
path = os.path.join(here, 'translations', f'batch_{n}.json')
ar = json.load(open(path, encoding='utf-8')) if os.path.exists(path) else {}
problems = 0
for k, e in en.items():
    errs = ['missing'] if not ar.get(k) else check(e, ar[k])
    if not errs:
        visual(wrap(ar[k]))                    # must not crash in the builder either
    for err in errs:
        problems += 1
        print(f'{k}: {err}\n    EN: {e}\n    AR: {ar.get(k, "")}')
extra = set(ar) - set(en)
if extra:
    problems += len(extra); print('ids that are not in the batch:', sorted(extra)[:10])
print(f'{problems} problems')
