"""List printable text runs (null-terminated, >= 5 chars) around a text in an ORIGINAL fastfile.  usage: runs.py common.ff "Earn 4 stars" before after"""
import os, sys, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.stdout.reconfigure(encoding='utf-8')
import build_patch as b
from extract import read_ff

name, needle = sys.argv[1], sys.argv[2].encode('latin-1')
before, after = int(sys.argv[3]), int(sys.argv[4])
_, raw = read_ff(os.path.join(b.BACKUP, name))
raw = bytes(raw)
i = raw.find(needle)
seg = raw[i - before:i + after]
n = 0
for m in re.finditer(rb'(?<![ -~])([ -~\n]{5,400})\x00', seg):
    print(i - before + m.start(1), repr(m.group(1).decode('latin-1'))[:130]); n += 1
print(n, 'runs')
