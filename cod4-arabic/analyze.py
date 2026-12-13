"""What is in out/strings.json: key prefixes, credits, how many English texts match an already translated MW2 / WaW line (reads only)."""
import collections, glob, json, os, re, sys
sys.stdout.reconfigure(encoding='utf-8')
HERE = os.path.dirname(os.path.abspath(__file__))
S = json.load(open(os.path.join(HERE, 'out', 'strings.json'), encoding='utf-8'))
where = json.load(open(os.path.join(HERE, 'out', 'where.json')))
pre = collections.Counter(k.split('_')[0] for k in S)
print('prefixes:', pre.most_common(25))
for f in ('ac130.ff', 'coup.ff', 'simplecredits.ff', 'common.ff'):
    ks = where[f]
    print(f, len(ks), 'sample', ks[:4], ks[-2:])
print('keys with a byte >= 0x80:', [(k, v[:60]) for k, v in S.items() if any(ord(c) >= 0x80 for c in v)])


def norm(t):
    return re.sub(r'\s+', ' ', t.strip().lower())


known = {}  # normalized English -> (source, arabic)
for proj, enb, trb in (('mw2', 'mw2-arabic/out/batches/batch_*.json', 'mw2-arabic/translations/batch_*.json'),
                       ('waw', 'waw-arabic/out/batches/batch_*.json', 'waw-arabic/translations/batch_*.json')):
    en, ar = {}, {}
    for f in sorted(glob.glob(os.path.join(HERE, '..', enb))):
        en.update(json.load(open(f, encoding='utf-8')))
    for f in sorted(glob.glob(os.path.join(HERE, '..', trb))):
        ar.update(json.load(open(f, encoding='utf-8')))
    n = 0
    for k, v in ar.items():
        if v and k in en:
            known.setdefault(norm(en[k]), (proj, v))
            n += 1
    print(proj, 'English files found:', len(en), 'translated lines:', n)
hit = {k for k, v in S.items() if norm(v) in known}
same_key = {k for k in S if False}
print('COD4 English lines that exactly match an already translated line:', len(hit), 'of', len(S))
sp = [k for k in S if not k.startswith('CREDIT')]
print('non-credit keys', len(sp))
longk = sorted(S.items(), key=lambda kv: -len(kv[1]))[:3]
print('longest', [(k, len(v)) for k, v in longk])
