"""Which byte values have a glyph in all 8 fonts and appear in NO text of the game's single-player strings (reads only)."""
import os, sys, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from collections import Counter
import build_patch as b
from extract import read_ff

_, raw = read_ff(os.path.join(b.OUT, 'code_post_gfx.ff'))
have = {}
for n in b.ATLAS_FONTS:
    have[n] = {g[0] for _, g in b.font_glyphs(raw, n)}
allf = set.intersection(*have.values())
print('glyph codes present in all 8 fonts:', len(allf), ' below 0x20:', sorted(hex(x) for x in allf if x < 0x20), ' 0x7F-0xA0:', sorted(hex(x) for x in allf if 0x7F <= x < 0xA1))
for n, s in have.items():
    print(n, 'total', len(s), 'missing from 0x20..0xFF:', [hex(x) for x in range(0x20, 0x100) if x not in s])
strings = json.load(open(os.path.join(b.HERE, 'out', 'strings.json'), encoding='utf-8'))
used = Counter()
for v in strings.values():
    for ch in v:
        if ord(ch) < 0x100:
            used[ord(ch)] += 1
free = [x for x in sorted(allf) if x not in used and x not in b.SLOTS]
print('in all fonts, unused in English strings, not already a slot:', [hex(x) for x in free])
rare = [(hex(x), used[x]) for x in sorted(allf) if 0 < used[x] <= 3 and x not in b.SLOTS]
print('used 1..3 times in English strings:', rare)
