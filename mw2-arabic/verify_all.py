"""Check every built file in out/ against its original: same header and unpacked size, and every changed byte
sits inside a text entry of the original (or in the font tables of code_post_gfx.ff). Reads only."""
import json, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build_patch as b
from extract import read_ff, ENTRY, ZONE

bad = 0
files = json.load(open(os.path.join(b.OUT, 'changed_files.json')))
for f in files:
    orig = os.path.join(b.BACKUP, f) if os.path.exists(os.path.join(b.BACKUP, f)) else os.path.join(ZONE, f)
    oh, o = read_ff(orig)
    nh, n = read_ff(os.path.join(b.OUT, f))
    if oh != nh or len(o) != len(n):
        print(f, 'HEADER OR SIZE CHANGED'); bad += 1; continue
    a, c = np.frombuffer(o, np.uint8), np.frombuffer(n, np.uint8)
    diff = np.nonzero(a != c)[0]
    allowed = np.zeros(len(a), bool)
    for m in ENTRY.finditer(o):
        allowed[m.start(1):m.end(1)] = True
    if f == b.EXTRA_FILE:
        for eng in json.load(open(b.EXTRA_JSON, encoding='utf-8')):
            at = o.find(b'\x00' + eng.encode('latin-1') + b'\x00')
            if at >= 0:
                allowed[at + 1:at + 1 + len(eng)] = True
    if f == b.FONT_FF:
        # grow_fonts moves bytes only between the console/dev fonts' glyph tails and the 8 fonts' glyph tables: all inside this stretch
        start = b._name_at(o, 'consoleFont')[0] - 28   # from consoleFont's header (its glyph count lives there)
        last = b.font_glyphs(o, 'hudSmallFont')[-1][0] + b.GLYPH.size
        allowed[start:last] = True
    outside = int((~allowed[diff]).sum())
    print(f'{f}: {len(diff)} bytes changed, {outside} outside text/font', 'OK' if outside == 0 else 'BAD')
    bad += outside > 0
print('files checked', len(files), 'bad', bad)
