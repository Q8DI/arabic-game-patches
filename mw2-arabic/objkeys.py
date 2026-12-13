"""Which keys contain the shapes that are blank in objectiveFont (reads only)."""
import os, sys, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build_patch as b

tr = b.load_translations()
chosen, slot_of, _, _ = b.encode(tr)
last = [c for c in chosen if slot_of[c] in b.NOT_IN_OBJECTIVE_FONT]
ks = collections.defaultdict(set)
for k, v in tr.items():
    vv = b.visual(b.wrap(v))
    for c in last:
        if c in vv:
            ks[k].add(hex(ord(c)))
print(len(ks), 'keys')
print(collections.Counter(k.split('_')[1] if k.startswith('SUBTITLE') else k.split('_')[0] for k in ks).most_common(12))
for k in sorted(ks)[:40]:
    print(k, sorted(ks[k]), tr[k][:50])
