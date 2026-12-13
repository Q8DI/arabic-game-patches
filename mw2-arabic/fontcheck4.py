"""Step 2d: which byte slots exist in each font (reads only)"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build_patch as b
from extract import read_ff, ZONE

_, raw = read_ff(os.path.join(ZONE, b.FONT_FF))
for n in b.ATLAS_FONTS:
    g = b.font_glyphs(raw, n)
    have = {x[1][0] for x in g}
    miss = [hex(s) for s in b.SLOTS if s not in have]
    print(n, 'glyphs', len(g), 'height', g[0][1][5], 'A', [x[1][4:6] for x in g if x[1][0] == 65], 'missing slots', miss[:12], len(miss))
