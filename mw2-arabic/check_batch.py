"""Check a translation file: python check_batch.py translations/batch_03.json
JSON {KEY: "Arabic text" or null}; null = keep English. Exit code 0 only when the batch is complete and OK.
Same rules as WaW (arabic_text.check): letters the font can show, codes unchanged, line breaks, length <= English.
"""
import json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'waw-arabic'))
from arabic_text import check  # noqa: E402

sys.stdout.reconfigure(encoding='utf-8')
path = sys.argv[1]
name = os.path.basename(path)
english = json.load(open(os.path.join(HERE, 'out', 'batches', name), encoding='utf-8'))
try:
    arabic = json.load(open(path, encoding='utf-8'))
except (OSError, ValueError) as e:
    sys.exit(f'cannot read {path}: {e}')
problems = 0
for k in [k for k in english if k not in arabic][:20]:
    print(f'MISSING {k}'); problems += 1
for k in [k for k in arabic if k not in english][:20]:
    print(f'UNKNOWN KEY {k}'); problems += 1
for k, v in arabic.items():
    if k in english and v is not None:
        for e in check(english[k], v):
            print(f'{k}: {e}'); problems += 1
done = sum(1 for k in english if arabic.get(k) is not None)
print(f'{name}: {done}/{len(english)} translated, {problems} problem(s)')
sys.exit(1 if problems else 0)
