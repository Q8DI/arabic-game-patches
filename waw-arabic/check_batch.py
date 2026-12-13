"""Check a translation file: python check_batch.py translations/batch_03.json

The file is JSON {KEY: "Arabic text" or null}. null = keep English.
Prints every problem; exit code 0 only when the whole batch is OK and complete.
"""
import json, os, sys
from arabic_text import check

sys.stdout.reconfigure(encoding='utf-8')   # else Arabic output saved to a file crashes
HERE = os.path.dirname(os.path.abspath(__file__))
path = sys.argv[1]
name = os.path.basename(path)
english = json.load(open(os.path.join(HERE, 'out', 'batches', name), encoding='utf-8'))
try:
    arabic = json.load(open(path, encoding='utf-8'))
except (OSError, ValueError) as e:
    sys.exit(f'cannot read {path}: {e}')

problems = 0
missing = [k for k in english if k not in arabic]
extra = [k for k in arabic if k not in english]
for k in missing[:20]:
    print(f'MISSING {k}')
for k in extra[:20]:
    print(f'UNKNOWN KEY {k}')
problems += len(missing) + len(extra)
for k, v in arabic.items():
    if k in english and v is not None:
        for e in check(english[k], v):
            print(f'{k}: {e}')
            problems += 1
done = sum(1 for k in english if arabic.get(k) is not None)
print(f'{name}: {done}/{len(english)} translated, {problems} problem(s)')
sys.exit(1 if problems else 0)
