"""Step 2b: structure of one font (reads only)"""
import os, re, struct, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from extract import read_ff, ZONE

_, raw = read_ff(os.path.join(ZONE, 'code_post_gfx.ff'))
for name in (b'fonts/bigFont', b'fonts/smallFont', b'fonts/gamefonts_pc'):
    m = re.search(name + rb'\x00', raw)
    print(name, 'at', m.start())
    print(' before:', struct.unpack('<8i', raw[m.start() - 32:m.start()]))
    print(' after :', raw[m.end():m.end() + 64].hex())
