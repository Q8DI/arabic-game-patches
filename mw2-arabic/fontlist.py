"""All fonts in the ORIGINAL code_post_gfx.ff: offset, glyph count, glyph array end, what is between them (reads only)."""
import os, sys, re, struct
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build_patch as b
from extract import read_ff

_, raw = read_ff(os.path.join(b.BACKUP, 'code_post_gfx.ff'))
raw = bytes(raw)
prev_end = 0
for m in re.finditer(rb'fonts/([A-Za-z0-9_]+)\x00', raw):
    count = struct.unpack('<i', raw[m.start() - 28:m.start() - 24])[0]
    end = m.end() + count * b.GLYPH.size
    letters = [struct.unpack_from('<H', raw, m.end() + b.GLYPH.size * i)[0] for i in range(max(0, min(count, 400)))] if 0 < count < 400 else []
    print(m.group(1).decode(), 'name at', m.start(), 'count', count, 'array', m.end(), '-', end, 'gap from previous end', m.start() - 28 - prev_end,
          'first/last letter', (hex(letters[0]), hex(letters[-1])) if letters else None)
    prev_end = end
print('stream size', len(raw))
