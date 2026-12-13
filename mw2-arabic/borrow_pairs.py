"""Per letter: how often an isolated shape is drawn as the final one, and a big picture of each borrowed pair (reads only)."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from collections import Counter
from PIL import Image, ImageDraw, ImageFont
import build_patch as b

tr = b.load_translations()
chosen, slot_of, _, _ = b.encode(tr)
occ = Counter(c for v in tr.values() for c in b.visual(b.wrap(v)) if ord(c) >= 0x600)
rows = []
for c, n in occ.items():
    if c in chosen or c not in b.FORM_INFO:
        continue
    letter, idx = b.FORM_INFO[c]
    sib = next(k for k in chosen if b.FORM_INFO.get(k, (None,))[0] == letter and slot_of[k] == slot_of[c])
    rows.append((n, letter, c, sib))
rows.sort(reverse=True)
print('borrowed shapes (count, letter, wanted, drawn instead):')
for n, letter, c, sib in rows:
    print(f'{n:6} {letter} U+{ord(c):04X} -> U+{ord(sib):04X} idx {b.FORM_INFO[c][1]}->{b.FORM_INFO[sib][1]}')
tt = ImageFont.truetype(b.TTF, 70)
img = Image.new('L', (170 * 2 + 40, 110 * len(rows)), 255)
d = ImageDraw.Draw(img)
for i, (n, letter, c, sib) in enumerate(rows):
    d.text((60, 85 + 110 * i), c, font=tt, fill=0, anchor='ls')
    d.text((230, 85 + 110 * i), sib, font=tt, fill=0, anchor='ls')
img.save(os.path.join(b.OUT, 'borrow_pairs.png'))
print('saved', img.size)
