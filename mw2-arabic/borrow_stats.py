"""How the borrowed shapes break down (reads only)."""
import os, sys
from collections import Counter
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build_patch as b

tr = b.load_translations()
chosen, slot_of, _, _ = b.encode(tr)
occ = Counter(c for v in tr.values() for c in b.visual(b.wrap(v)) if ord(c) >= 0x600)
tot = sum(occ.values())
names = {0: 'isolated', 1: 'final', 2: 'initial', 3: 'medial'}
kinds = Counter()
for c, n in occ.items():
    if c in chosen:
        continue
    letter, idx = b.FORM_INFO[c]
    sib = next(k for k in chosen if b.FORM_INFO.get(k, (None,))[0] == letter and slot_of[k] == slot_of[c])
    kinds[(names[idx], names[b.FORM_INFO[sib][1]])] += n
for (a, d), n in kinds.most_common():
    print(f'{a:9} drawn as {d:9} {n:6} ({100 * n / tot:.2f}%)')
last = [c for c in chosen if slot_of[c] in b.NOT_IN_OBJECTIVE_FONT]
print('shapes without a glyph in objectiveFont:', [(hex(ord(c)), occ[c]) for c in last], 'occurrences', sum(occ[c] for c in last))
