"""Do any English strings (strings.json + extra table texts) use bytes 0x80-0x9F? Which Latin-1 supplement chars appear at all? (reads only)"""
import os, sys, json
from collections import Counter
HERE = os.path.dirname(os.path.abspath(__file__))
en = json.load(open(os.path.join(HERE, 'out', 'strings.json'), encoding='utf-8'))
ex = json.load(open(os.path.join(HERE, 'out', 'extra_en.json'), encoding='utf-8'))
c = Counter(ch for v in list(en.values()) + list(ex) for ch in v if 0x7F <= ord(ch) < 0x100)
print({hex(ord(k)): n for k, n in sorted(c.items())})
