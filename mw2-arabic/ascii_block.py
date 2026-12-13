"""Is the first block of every font exactly 0x20..0x7F in order? (reads only, ORIGINAL file)"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build_patch as b
from extract import read_ff

_, raw = read_ff(os.path.join(b.BACKUP, 'code_post_gfx.ff'))
for n in b.ATLAS_FONTS:
    letters = [g[0] for _, g in b.font_glyphs(raw, n)]
    exp = list(range(0x20, 0x80))
    bad = [(i, hex(l)) for i, l in enumerate(letters[:100]) if i < 96 and l != exp[i]]
    print(n, 'count', len(letters), 'sorted', letters == sorted(letters), 'first mismatches', bad[:5], 'letters 90..100', [hex(x) for x in letters[90:100]])
