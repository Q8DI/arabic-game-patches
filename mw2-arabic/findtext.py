"""Find a text in the ORIGINAL (backup) fastfiles, every .ff of zone/english (reads only).  usage: findtext.py "stars to unlock" ..."""
import os, sys, glob
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build_patch as b
from extract import read_ff

needles = [n.encode('latin-1') for n in sys.argv[1:]]
for p in sorted(glob.glob(os.path.join(b.GAME, 'zone', 'english', '*.ff'))):
    name = os.path.basename(p)
    src = os.path.join(b.BACKUP, name)
    path = src if os.path.exists(src) else p
    try:
        _, raw = read_ff(path)
    except AssertionError:
        continue
    raw = bytes(raw)
    for n in needles:
        i = raw.find(n)
        if i >= 0:
            print(name, ('(backup)' if path == src else '(game)'), n, 'at', i, '->', raw[max(0, i - 80):i + 80])
