"""Speaker tags ("^2Ghost: ^7...") must be spelled the same in every line. Lists English names with more than one Arabic spelling.
    python check_names.py          list
    python check_names.py --fix    rewrite the minority spellings in translations/ to the most common one (or MANUAL below)
"""
import glob, json, os, re, sys
from collections import Counter, defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
TAG = re.compile(r'^(\^\d)?([^:^\n]{1,30}):')
MANUAL = {'Marine': 'مارينز', 'Cobra Pilot': 'طيار كوبرا', 'News Caster': 'المذيع',  # English name -> Arabic spelling to force
          'Russian Loyalist': 'موال روسي', 'Killcam': 'الإعادة', 'SSgt. Griggs': 'غريغز', 'Sgt. Newcastle': 'نيوكاسل'}
en, ar, where = {}, {}, {}
for p in sorted(glob.glob(os.path.join(HERE, 'out', 'batches', 'batch_*.json'))):
    en.update(json.load(open(p, encoding='utf-8')))
for p in sorted(glob.glob(os.path.join(HERE, 'translations', 'batch_*.json'))):
    for k, v in json.load(open(p, encoding='utf-8')).items():
        ar[k] = v; where[k] = p
names = defaultdict(Counter)
for k, v in ar.items():
    if v is None or k not in en:
        continue
    a, b = TAG.match(en[k]), TAG.match(v)
    if a and b and a.group(2).strip() != b.group(2).strip():
        names[a.group(2).strip()][b.group(2).strip()] += 1
multi = {n: c for n, c in names.items() if len(c) > 1}
for n, c in sorted(multi.items(), key=lambda x: -sum(x[1].values())):
    print(n, dict(c))
print(len(names), 'speaker names;', len(multi), 'with more than one spelling')
if '--fix' in sys.argv:
    fixes = {}
    for n, c in multi.items():
        best = MANUAL.get(n) or c.most_common(1)[0][0]
        for spelling in c:
            if spelling != best:
                fixes[(n, spelling)] = best
    changed = 0
    for p in sorted(set(where.values())):
        d = json.load(open(p, encoding='utf-8'))
        for k, v in d.items():
            if v is None or k not in en:
                continue
            a, b = TAG.match(en[k]), TAG.match(v)
            if a and b and (a.group(2).strip(), b.group(2).strip()) in fixes:
                new = fixes[(a.group(2).strip(), b.group(2).strip())]
                d[k] = v[:b.start(2)] + new + v[b.end(2):]
                changed += 1
        json.dump(d, open(p, 'w', encoding='utf-8', newline=chr(10)), ensure_ascii=False, indent=1)
    print('rewritten tags:', changed)
