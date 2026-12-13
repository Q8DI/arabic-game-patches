"""In the ORIGINAL (backup) files: how often bytes >= 0x80 appear in localize entries, and in which keys for A9/AE/B0 (reads only)."""
import os, sys, glob
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from collections import Counter, defaultdict
import build_patch as b
from extract import read_ff, ENTRY

use = Counter(); keys = defaultdict(list)
for p in sorted(glob.glob(os.path.join(b.BACKUP, '*.ff'))):
    _, raw = read_ff(p)
    for m in ENTRY.finditer(bytes(raw)):
        for byte in set(m.group(1)):
            if byte >= 0x80:
                use[byte] += 1
                if byte in (0xA9, 0xAE, 0xB0):
                    keys[byte].append((os.path.basename(p), m.group(2).decode('latin-1')))
print({hex(k): v for k, v in sorted(use.items())})
for k, v in keys.items():
    print(hex(k), v[:12])
