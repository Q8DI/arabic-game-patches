"""Show the bytes around a text in an ORIGINAL fastfile.  usage: ctxhex.py common.ff "Earn 4 stars" [before] [after]"""
import os, sys, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build_patch as b
from extract import read_ff

name, needle = sys.argv[1], sys.argv[2].encode('latin-1')
before = int(sys.argv[3]) if len(sys.argv) > 3 else 200
after = int(sys.argv[4]) if len(sys.argv) > 4 else 700
path = os.path.join(b.BACKUP, name)
_, raw = read_ff(path)
raw = bytes(raw)
i = raw.find(needle)
seg = raw[i - before:i + after]
print('offset', i, 'file size', len(raw))
print(re.sub(rb'[^ -~\xff]', lambda m: b'.' if m.group(0) != b'\xff' else b'#', seg).decode('latin-1'))
