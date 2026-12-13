"""After the patch: how often each ASCII byte still appears in any localize entry of the 49 built files (reads only)."""
import os, sys, re, glob
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from collections import Counter
import build_patch as b
from extract import read_ff, ENTRY

use = Counter()
files = sorted(glob.glob(os.path.join(b.OUT, '*.ff')))
for p in files:
    _, raw = read_ff(p)
    for m in ENTRY.finditer(bytes(raw)):
        for byte in m.group(1):
            if byte < 0x80:
                use[byte] += 1
print(len(files), 'files')
print('ASCII printable bytes that never appear in any entry text:', [chr(x) for x in range(0x21, 0x7F) if use[x] == 0])
print('rare (1-5):', [(chr(x), use[x]) for x in range(0x21, 0x7F) if 0 < use[x] <= 5])
