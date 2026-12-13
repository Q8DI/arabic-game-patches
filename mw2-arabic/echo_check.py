"""Why did the extra text 'Echo' stay English? (reads only)"""
import os, sys, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.stdout.reconfigure(encoding='utf-8')
import build_patch as b

tr = b.load_translations()
print('EXTRA::Echo in tr:', (b.EXTRA_PREFIX + 'Echo') in tr)
v = b.visual(b.wrap('إيكو'))
print('visual', [hex(ord(c)) for c in v], len(v))
chosen, slot_of, enc, plain = b.encode(tr)
k = b.EXTRA_PREFIX + 'Echo'
print('enc', enc.get(k), 'plain', plain.get(k))
print('too_long extras:', [x for x in json.load(open(os.path.join(b.OUT, 'too_long.json'))) if x.startswith('EXTRA')])
