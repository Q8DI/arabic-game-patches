"""Compare arabize_any.convert (visual) with the proven waw arabic_text.visual on every real WaW translation."""
import glob, json, os, sys

here = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, here)
import arabize_any as a  # noqa: E402
from arabic_text import visual  # noqa: E402

n = diff = 0
for f in sorted(glob.glob(os.path.join(here, '..', 'waw-arabic', 'translations', '*.json'))):
    d = json.load(open(f, encoding='utf-8'))
    vals = d.values() if isinstance(d, dict) else d
    for v in vals:
        s = v if isinstance(v, str) else (v.get('ar') or v.get('arabic') or '') if isinstance(v, dict) else ''
        if not s:
            continue
        n += 1
        try:
            got = a.convert(s, 'visual')
        except ValueError:
            got = None
        if got != visual(s):
            diff += 1
            if diff <= 5:
                print('DIFF', repr(s)[:70])
print(f'{n} strings, {diff} differ')
