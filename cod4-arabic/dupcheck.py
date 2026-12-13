"""Same English text with different Arabic (reads only)."""
import os, sys, json, glob
from collections import defaultdict
HERE = os.path.dirname(os.path.abspath(__file__))
sys.stdout.reconfigure(encoding='utf-8')
en = json.load(open(os.path.join(HERE, 'out', 'strings.json'), encoding='utf-8'))
ar = {}
for p in sorted(glob.glob(os.path.join(HERE, 'translations', 'batch_*.json'))):
    ar.update({k: v for k, v in json.load(open(p, encoding='utf-8')).items() if v})
g = defaultdict(set)
for k, v in ar.items():
    g[en[k].strip().lower()].add(v)
n = 0
for e, s in g.items():
    if len(s) > 1:
        n += 1
        print(repr(e[:70]), '->', sorted(s)[:4])
print(n, 'English texts with more than one Arabic version')
