"""Draw chosen Arabic shapes the way build_patch does, large, side by side with the shape each slot really holds (reads only)."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import Image, ImageDraw, ImageFont
import build_patch as b

tr = b.load_translations()
chosen, slot_of, _, _ = b.encode(tr)
for name, ch in (('thaa final', 'ﺚ'), ('khaa final', 'ﺦ'), ('khaa isolated', 'ﺥ'), ('thaa isolated', 'ﺙ'),
                 ('thaa initial', 'ﺛ'), ('thaa medial', 'ﺜ'), ('khaa initial', 'ﺧ'), ('khaa medial', 'ﺨ')):
    slot = slot_of.get(ch)
    held = [k for k, v in slot_of.items() if v == slot and k != ch]
    print(f'{name:14} U+{ord(ch):04X} chosen={ch in chosen} slot={hex(slot) if slot else None} also uses this slot: {[hex(ord(x)) for x in held]}')
tt = ImageFont.truetype(b.TTF, 90)
img = Image.new('L', (1500, 300), 0)
d = ImageDraw.Draw(img)
x = 20
for ch in ('ﺚ', 'ﺙ', 'ﺛ', 'ﺜ', 'ﺦ', 'ﺥ', 'ﺧ', 'ﺨ'):
    d.text((x, 200), ch, font=tt, fill=255, anchor='ls')
    x += 180
img.save(os.path.join(b.OUT, 'glyphs_big.png'))
