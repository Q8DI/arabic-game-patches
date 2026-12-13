"""Un-keyed English texts of the Spec Ops string table inside common.ff (ORIGINAL file): runs between the first mission name and the wave texts, that are not keys. Writes out/extra_en.json."""
import os, sys, re, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.stdout.reconfigure(encoding='utf-8')
import build_patch as b
from extract import read_ff

_, raw = read_ff(os.path.join(b.BACKUP, 'common.ff'))
raw = bytes(raw)
a = raw.find(b'\x00Alpha\x00')
z = raw.find(b'SPECIAL_OPS_WAVEFINAL') + 30
KEY = re.compile(r'^[A-Z0-9_]{3,}$')
out = {}
for m in re.finditer(rb'(?<![ -~])([ -~\n]{3,600})\x00', raw[a:z]):
    t = m.group(1).decode('latin-1')
    if KEY.match(t):
        continue
    nxt = re.match(rb'(?:[\x00\xff]*)([A-Z0-9_]{3,})\x00', raw[a + m.end():a + m.end() + 80])
    out[t] = {'keyed': bool(nxt), 'count': raw.count(b'\x00' + t.encode('latin-1') + b'\x00')}
unkeyed = {t: v for t, v in out.items() if not v['keyed']}
print(len(out), 'texts in region,', len(unkeyed), 'without a following key')
for t, v in unkeyed.items():
    print(v['count'], repr(t)[:110])
json.dump({t: None for t in unkeyed}, open(os.path.join(b.OUT, 'extra_en.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
