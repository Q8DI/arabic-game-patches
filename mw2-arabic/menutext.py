"""Hard-coded menu texts (no localize key) in the ORIGINAL fastfiles: pattern  ff*8 + 4 bytes + 00*4 + text + 00  (like 'Earn 4 stars to unlock.'). Reads only."""
import os, sys, re, glob
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from collections import defaultdict
import build_patch as b
from extract import read_ff

PAT = re.compile(rb'\xff{8}[\x00-\xff]{4}\x00{4}([ -~]{3,300}?)\x00', re.S)
found = defaultdict(list)
for p in sorted(glob.glob(os.path.join(b.GAME, 'zone', 'english', '*.ff'))):
    name = os.path.basename(p)
    path = os.path.join(b.BACKUP, name)
    path = path if os.path.exists(path) else p
    try:
        _, raw = read_ff(path)
    except AssertionError:
        continue
    for m in PAT.finditer(bytes(raw)):
        found[m.group(1).decode('latin-1')].append((name, m.start(1)))
print(len(found), 'different texts')
for t, locs in sorted(found.items(), key=lambda x: x[0]):
    print(repr(t)[:100], locs[0][0], len(locs))
