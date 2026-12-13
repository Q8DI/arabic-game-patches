"""Look at the zone header at the start of the unpacked data of the ORIGINAL code_post_gfx.ff and common.ff (reads only)."""
import os, sys, struct
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build_patch as b
from extract import read_ff

for name in ('code_post_gfx.ff', 'ui.ff'):
    head, raw = read_ff(os.path.join(b.BACKUP, name))
    print(name, 'head', head.hex(), 'unpacked', len(raw))
    print(' first 64 bytes as uint32:', [struct.unpack_from('<I', raw, i)[0] for i in range(0, 64, 4)])
