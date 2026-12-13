"""Per letter: counts of isolated vs final shape in the real text, picture difference between them (reads only)."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from collections import Counter
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import build_patch as b

tr = b.load_translations()
texts = [b.visual(b.wrap(v)) for v in tr.values()] + [b.visual(v) for v in tr.values()]
occ = Counter(c for t in texts for c in t if ord(c) >= 0x600)
tt = ImageFont.truetype(b.TTF, 48)


def bmp(c):
    im = Image.new('L', (160, 160), 0)
    ImageDraw.Draw(im).text((40, 110), c, font=tt, fill=255, anchor='ls')
    return np.array(im) > 100


by = {}
for c in b.FORM_INFO:
    letter, idx = b.FORM_INFO[c]
    by.setdefault(letter, {})[idx] = c
tot_iso = tot_fin = 0
rows = []
for letter, forms in by.items():
    if 0 in forms and 1 in forms:
        iso, fin = forms[0], forms[1]
        ni, nf = occ[iso], occ[fin]
        a, bb = bmp(iso), bmp(fin)
        diff = (a ^ bb).sum() / max(1, max(a.sum(), bb.sum()))
        rows.append((min(ni, nf) * diff, letter, ni, nf, round(float(diff), 2)))
rows.sort(reverse=True)
print('cost = (count of the less common shape) x picture difference; letter, isolated count, final count, difference')
for r in rows:
    print(f'{r[0]:8.0f} {r[1]} iso={r[2]:5} fin={r[3]:5} diff={r[4]}')
cur = sum(occ[by[l][0]] * d for _, l, i, f, d in rows)
best = sum(min(i, f) * d for _, l, i, f, d in rows)
print('mismatch cost now (isolated drawn as final):', round(cur), ' if the more common one is exact:', round(best))
print('mismatched occurrences now', sum(i for _, l, i, f, d in rows), ' best', sum(min(i, f) for _, l, i, f, d in rows))
