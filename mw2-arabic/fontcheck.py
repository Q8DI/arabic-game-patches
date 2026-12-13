"""Step 2: where are the fonts in MW2? (reads only)"""
import re, struct, sys, zipfile, glob, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from extract import read_ff, ZONE, GAME

GLYPH = struct.Struct('<HbbBBBB4f')
_, raw = read_ff(os.path.join(ZONE, 'code_post_gfx.ff'))
print('raw', len(raw))
for m in re.finditer(rb'fonts/[A-Za-z0-9_]+\x00', raw):
    n = m.group().rstrip(b'\0').decode()
    cnt = struct.unpack('<i', raw[m.start() - 16:m.start() - 12])[0]
    print(n, 'at', m.start(), 'header ints', struct.unpack('<4i', raw[m.start() - 16:m.start()]), 'glyph count guess', cnt)
    if 0 < cnt < 2000:
        g = [GLYPH.unpack_from(raw, m.end() + GLYPH.size * i) for i in range(min(cnt, 400))]
        a = next((x for x in g if x[0] == ord('A')), None)
        print('   letters', [x[0] for x in g[:6]], '... A =', a)
for m in re.finditer(rb'gamefonts[A-Za-z0-9_]*', raw):
    print('gamefonts ref at', m.start(), raw[m.start():m.start() + 30])
for p in glob.glob(os.path.join(GAME, 'main', 'localized_english_iw0*.iwd')):
    if os.path.getsize(p) < 5e6:
        z = zipfile.ZipFile(p)
        print(os.path.basename(p), [n for n in z.namelist() if 'font' in n.lower()][:10], len(z.namelist()))
