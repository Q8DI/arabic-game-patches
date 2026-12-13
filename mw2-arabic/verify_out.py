"""Check out/<file>.ff against the original: same size when unpacked, only text + glyph table bytes differ."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build_patch as b
from extract import read_ff, ZONE

f = sys.argv[1]
oh, o = read_ff(os.path.join(b.BACKUP, f) if os.path.exists(os.path.join(b.BACKUP, f)) else os.path.join(ZONE, f))
nh, n = read_ff(os.path.join(b.OUT, f))
assert oh == nh and len(o) == len(n), 'header or size changed'
diff = [i for i in range(len(o)) if o[i] != n[i]]
print('same header and unpacked size;', len(diff), 'bytes differ')
# group the differences into runs
runs, start = [], None
for i in diff:
    if start is None or i - prev > 16:
        if start is not None:
            runs.append((start, prev))
        start = i
    prev = i
if start is not None:
    runs.append((start, prev))
glyph_lo = min(off for off, _ in b.font_glyphs(o, 'bigFont'))
glyph_hi = max(off for off, _ in b.font_glyphs(o, 'hudSmallFont')) + 24
text = [r for r in runs if not (glyph_lo - 4096 <= r[0] <= glyph_hi + 4096)]
print(len(runs), 'runs;', len(text), 'outside the font tables (should be the 5 text lines)')
for s, e in text[:10]:
    print('  at', s, o[s:e + 1][:30], '->', bytes(n[s:e + 1])[:30])
