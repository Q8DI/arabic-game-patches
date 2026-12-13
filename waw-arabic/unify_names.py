"""Make each speaker tag (^1ROEBUCK: -> ^1روباك:) use the same Arabic spelling in every translation."""
import glob, json, re
from collections import Counter, defaultdict
from arabic_text import check

TAG = re.compile(r'^\^\d([^:\n^]{1,40}):')
eng = {}
for p in glob.glob('out/batches/batch_*.json'):
    eng.update(json.load(open(p, encoding='utf-8')))
files = {p: json.load(open(p, encoding='utf-8')) for p in glob.glob('translations/batch_*.json')}

seen = defaultdict(Counter)
for d in files.values():
    for k, v in d.items():
        e, a = TAG.match(eng.get(k, '')), TAG.match(v or '')
        if e and a:
            seen[e.group(1).strip()][a.group(1).strip()] += 1

fixed = 0
for p, d in files.items():
    for k, v in d.items():
        e, a = TAG.match(eng.get(k, '')), TAG.match(v or '')
        if not (e and a):
            continue
        best = seen[e.group(1).strip()].most_common(1)[0][0]
        if a.group(1).strip() != best:
            new = v[:a.start(1)] + best + v[a.end(1):]
            if not check(eng[k], new):
                d[k] = new; fixed += 1
    json.dump(d, open(p, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print(f'{len(seen)} speakers, {fixed} name spellings unified')
