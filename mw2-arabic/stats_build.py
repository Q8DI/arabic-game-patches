"""Numbers about the planned build (reads only): lines left English because too long, and how many letters borrow a sibling shape."""
import json, os, sys
from collections import Counter
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build_patch as b
from extract import ENTRY, read_ff, ZONE

tr = b.load_translations()
chosen, slot_of, enc, plain = b.encode(tr)
s = json.load(open(os.path.join(b.HERE, 'out', 'strings.json'), encoding='utf-8'))
too_long = [k for k in tr if k in s and len(plain[k]) > len(s[k].encode('latin-1'))]
print('keys with a translation:', len(tr), '| too long even without line splits (stay English):', len(too_long))
print(' examples:', too_long[:8])
vis = {k: b.visual(b.wrap(v)) for k, v in tr.items()}
occ = Counter(c for t in vis.values() for c in t if ord(c) >= 0x600)
total = sum(occ.values())
borrowed = sum(n for c, n in occ.items() if c not in chosen)
print(f'letter occurrences {total}; drawn shapes {len(chosen)}; occurrences using a borrowed sibling shape: {borrowed} ({100 * borrowed / total:.2f}%)')
print(' most used borrowed:', [(c, n) for c, n in occ.most_common() if c not in chosen][:8])
