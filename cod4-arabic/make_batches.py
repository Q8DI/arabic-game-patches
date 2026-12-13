"""Cut out/strings.json into out/batches/batch_NN.json (English, ~170 lines each), grouped by key prefix. CREDIT_* (names of people) are left out.
Never overwrites."""
import json, os

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, 'out', 'batches')
SIZE = 170
s = json.load(open(os.path.join(HERE, 'out', 'strings.json'), encoding='utf-8'))
keys = sorted(k for k in s if not k.startswith('CREDIT'))  # sorted: SUBTITLE_<MISSION>_* stay together, so one translator keeps a mission's names consistent
os.makedirs(OUT, exist_ok=True)
assert not os.listdir(OUT), 'out/batches is not empty; refusing to overwrite'
for n, i in enumerate(range(0, len(keys), SIZE), 1):
    part = {k: s[k] for k in keys[i:i + SIZE]}
    json.dump(part, open(os.path.join(OUT, f'batch_{n:02d}.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print(len(keys), 'lines in', n, 'batches;', sum(len(s[k]) for k in keys), 'characters')
