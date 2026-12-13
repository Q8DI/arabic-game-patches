"""Run arabize_any on the real MW2 (2009) text and compare with what was seen in game. Reads only.

  1. convert(visual) equals arabic_text.visual on every translated MW2 line (the output seen working in game)
  2. arabize_any `check` rules on every English/Arabic MW2 pair: what it reports that MW2's own check_batch.py accepts
  3. tahomabd.ttf has a glyph for every presentation form the tool can emit (parsed from the font's cmap, no picture)
"""
import collections, glob, json, os, struct, sys

here = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, here)
sys.path.insert(0, os.path.join(here, '..', 'waw-arabic'))
sys.stdout.reconfigure(encoding='utf-8')
import arabize_any as a  # noqa: E402
from arabic_text import visual, FORMS, LAM_ALEF, ARABIC_PUNCT  # noqa: E402

MW2 = os.path.join(here, '..', 'mw2-arabic')
english, arabic = {}, {}
for f in sorted(glob.glob(os.path.join(MW2, 'out', 'batches', 'batch_*.json'))):
    english.update(json.load(open(f, encoding='utf-8')))
for f in sorted(glob.glob(os.path.join(MW2, 'translations', 'batch_*.json'))):
    arabic.update(json.load(open(f, encoding='utf-8')))
kept = [k for k, v in arabic.items() if not v]
pairs = [(k, english[k], v) for k, v in arabic.items() if v and k in english]
print(f'MW2 keys: {len(english)} English, {len(arabic)} in translations, {len(kept)} null (kept English), {len(pairs)} translated pairs')

# 1. convert == visual
n = diff = fail = 0
for k, en, ar in pairs:
    n += 1
    try:
        got = a.convert(ar, 'visual')
    except ValueError:
        fail += 1
        continue
    if got != visual(ar):
        diff += 1
        if diff <= 5:
            print('DIFF', k, repr(ar)[:80])
print(f'1. convert vs visual: {n} lines, {diff} differ, {fail} refused (ValueError)')

# 2. check rules
kinds = collections.Counter()
examples = {}
for k, en, ar in pairs:
    for e in a.problems(en, ar):
        kind = e.split(':')[0]
        kinds[kind] += 1
        examples.setdefault(kind, []).append((k, e[:150]))
print('2. arabize_any check on MW2 pairs: lines with a problem:', sum(kinds.values()), dict(kinds))
for kind, ex in examples.items():
    for k, e in ex[:3]:
        print('   ', kind, '|', k, '|', e)
print('   null (kept English) keys are skipped by the pair loop above; arabize_any itself would call a null an empty line')


# 3. font cmap
def cmap(path):
    d = open(path, 'rb').read()
    num = struct.unpack('>H', d[4:6])[0]
    tables = {d[12 + 16 * i:16 + 16 * i].decode(): struct.unpack('>II', d[20 + 16 * i:28 + 16 * i]) for i in range(num)}
    off = tables['cmap'][0]
    ntab = struct.unpack('>H', d[off + 2:off + 4])[0]
    have = set()
    for i in range(ntab):
        pid, eid, so = struct.unpack('>HHI', d[off + 4 + 8 * i:off + 12 + 8 * i])
        t = off + so
        fmt = struct.unpack('>H', d[t:t + 2])[0]
        if fmt == 4:
            segx2 = struct.unpack('>H', d[t + 6:t + 8])[0]
            seg = segx2 // 2
            ends = struct.unpack(f'>{seg}H', d[t + 14:t + 14 + segx2])
            starts = struct.unpack(f'>{seg}H', d[t + 16 + segx2:t + 16 + 2 * segx2])
            for s, e in zip(starts, ends):
                have.update(range(s, e + 1))
        elif fmt == 12:
            ng = struct.unpack('>I', d[t + 12:t + 16])[0]
            for g in range(ng):
                s, e, _ = struct.unpack('>III', d[t + 16 + 12 * g:t + 28 + 12 * g])
                have.update(range(s, e + 1))
    return have


have = cmap(r'C:\Windows\Fonts\tahomabd.ttf')
need = set()
for ch, (start, cnt) in FORMS.items():
    need.update(range(start, start + cnt))
for iso in LAM_ALEF.values():
    need.update((iso, iso + 1))
need.update(ord(c) for c in ARABIC_PUNCT)
missing = sorted(need - have)
print(f'3. tahomabd.ttf: {len(need)} shapes the tool can emit, {len(missing)} missing from the font:', [hex(m) for m in missing])
