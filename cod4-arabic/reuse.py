"""Pre-fill translations/batch_NN.json with MW2 translations of English lines that are identical (after trimming blanks and case), when they
also pass the COD4 check (letters, codes, line breaks, length). Keys not filled are listed in out/todo.json for the helpers.

    python reuse.py            never overwrites an existing translations/ file
"""
import glob, json, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'waw-arabic'))
sys.stdout.reconfigure(encoding='utf-8')
from arabic_text import check  # noqa: E402

norm = lambda t: re.sub(r'\s+', ' ', t.strip().lower())
mw2_en, mw2_ar = {}, {}
for f in sorted(glob.glob(os.path.join(HERE, '..', 'mw2-arabic', 'out', 'batches', 'batch_*.json'))):
    mw2_en.update(json.load(open(f, encoding='utf-8')))
for f in sorted(glob.glob(os.path.join(HERE, '..', 'mw2-arabic', 'translations', 'batch_*.json'))):
    mw2_ar.update(json.load(open(f, encoding='utf-8')))
known = {}
for k, v in mw2_ar.items():
    if v and k in mw2_en:
        known.setdefault(norm(mw2_en[k]), v)
os.makedirs(os.path.join(HERE, 'translations'), exist_ok=True)
todo, reused, rejected = {}, 0, 0
for p in sorted(glob.glob(os.path.join(HERE, 'out', 'batches', 'batch_*.json'))):
    name = os.path.basename(p)
    en = json.load(open(p, encoding='utf-8'))
    out = {}
    for k, t in en.items():
        ar = known.get(norm(t))
        if ar is None:
            todo.setdefault(name, []).append(k)
        elif check(t, ar):
            rejected += 1
            todo.setdefault(name, []).append(k)
        else:
            out[k] = ar
            reused += 1
    target = os.path.join(HERE, 'translations', name)
    assert not os.path.exists(target), target + ' exists; refusing to overwrite'
    json.dump(out, open(target, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
json.dump(todo, open(os.path.join(HERE, 'out', 'todo.json'), 'w'), indent=1)
print(f'reused {reused} lines from MW2; {rejected} matched but failed the COD4 check; still to translate: {sum(map(len, todo.values()))} in {len(todo)} batches')
