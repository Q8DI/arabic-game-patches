"""Locate the glyph arrays of ALL fonts (also those whose array does not start right after the name): array end = 40 bytes before the next font name (reads only)."""
import os, sys, re, struct
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build_patch as b
from extract import read_ff

_, raw = read_ff(os.path.join(b.BACKUP, 'code_post_gfx.ff'))
raw = bytes(raw)
fonts = [(m.group(1).decode(), m.start(), m.end()) for m in re.finditer(rb'fonts/([A-Za-z0-9_]+)\x00', raw)]
glyph_fonts = [f for f in fonts if struct.unpack('<i', raw[f[1] - 28:f[1] - 24])[0] > 0]
for i, (name, start, end) in enumerate(glyph_fonts):
    count = struct.unpack('<i', raw[start - 28:start - 24])[0]
    nxt = glyph_fonts[i + 1][1] if i + 1 < len(glyph_fonts) else None
    guess = (nxt - 40 - count * 24) if nxt else None
    for cand in ([end] if name not in ('smallDevFont', 'consoleFont') else []) + ([guess] if guess else []):
        ok = []
        for k in range(min(count, 5)):
            ok.append(hex(struct.unpack_from('<H', raw, cand + 24 * k)[0]))
        last = hex(struct.unpack_from('<H', raw, cand + 24 * (count - 1))[0])
        print(name, 'count', count, 'array at', cand, 'ends', cand + count * 24, 'first letters', ok, 'last', last)
    print('   header bytes (28 before name):', raw[start - 36:start - 4].hex())
