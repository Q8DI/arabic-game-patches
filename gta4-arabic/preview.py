"""Draw lines from the BUILT files the way the game does (picture cell looked up through fonts.dat),
so a build can be checked without starting the game.   python preview.py "Brief" "Options" ...
Writes out/preview_lines.png. Codes like ~s~ are skipped, ~n~ starts a new row."""
import io, os, re, sys
import numpy as np
from PIL import Image
import arabize as A, gxt

words = sys.argv[1:]
tr = A.load_translations()
built = gxt.read(os.path.join(A.OUT, 'common', 'text', 'american.gxt'))
orig = gxt.read(A.src(os.path.join('common', 'text', 'american.gxt')))
lines = []
for name, rows in orig.items():
    for j, (_, text) in enumerate(rows):
        if text in tr and (not words or any(w == text or (len(w) > 8 and w in text) for w in words)):
            if built[name][j][1] not in lines:
                lines.append(built[name][j][1])
rows = [r for line in lines[:14] for r in line.split('~n~')]
dat = open(os.path.join(A.OUT, 'common', 'data', 'fonts.dat'), encoding='latin-1').read()
a, b = A.font_section(dat, 0)
fmap, prop = A.numbers(dat[a:b], 'MAP'), A.numbers(dat[a:b], 'PROP')
_, raw = A.read_wtd(os.path.join(A.OUT, 'pc', 'textures', 'fonts.wtd'))
atlas = np.array(Image.open(io.BytesIO(A.dxt.dds_header(1024, 1024) + bytes(raw[A.SYS:A.SYS + 1024 * 1024]))).convert('RGBA'))[..., 3]
W = 2600
canvas = np.zeros((80 * len(rows), W), np.uint8)
for r, row in enumerate(rows):
    x = 4
    for ch in re.sub(r'~[^~]*~', '', row):
        if ch == ' ':
            x += 16; continue
        assert ord(ch) in fmap, f'letter code {ord(ch)} has no cell in the font'
        i = fmap.index(ord(ch)); cx, y0, y1 = A.cell_box(i); w = 2 * (32 - prop[i])
        if x + w > W:
            break
        canvas[r * 80:r * 80 + 78, x:x + w] = np.maximum(canvas[r * 80:r * 80 + 78, x:x + w], atlas[y0:y1, cx:cx + w]); x += w
Image.fromarray(canvas).resize((W // 2, 40 * len(rows))).save(os.path.join(A.OUT, 'preview_lines.png'))
print(len(rows), 'rows ->', os.path.join(A.OUT, 'preview_lines.png'))
