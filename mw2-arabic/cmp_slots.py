import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.stdout.reconfigure(encoding='utf-8')
import build_patch as b
tr = b.load_translations()
chosen, slot_of, _, _ = b.encode(tr)
slots = {}
for ch, s in slot_of.items():
    slots.setdefault(s, []).append(ch)
shared = {hex(s): [hex(ord(c)) for c in v] for s, v in slots.items() if len(v) > 1}
print('shapes with a slot:', len(slot_of), '| distinct slots:', len(slots), '| slots shared by 2+ shapes:', shared)
for ch in ('\uFED9', '\uFEA1', '\uFEA5', '\uFEBF', '\uFEB9'):
    print(hex(ord(ch)), 'slot', hex(slot_of.get(ch, -1)))
import hashlib; print('slot map hash', hashlib.md5(repr(sorted(slot_of.items())).encode()).hexdigest())
