"""Print English + Arabic of every line holding one of the given Arabic words (reads only)."""
import os, sys, re, json, glob
HERE = os.path.dirname(os.path.abspath(__file__))
sys.stdout.reconfigure(encoding='utf-8')
en = json.load(open(os.path.join(HERE, 'out', 'strings.json'), encoding='utf-8'))
tr = {}
for p in sorted(glob.glob(os.path.join(HERE, 'translations', 'batch_*.json'))):
    tr.update({k: v for k, v in json.load(open(p, encoding='utf-8')).items() if v})
for w in sys.argv[1:]:
    for k, v in tr.items():
        if re.search('(?<![ء-ي])' + w + '(?![ء-ي])', v):
            print(w, '|', k, '|', en[k][:80].replace('\n', ' / '), '|', v[:80].replace('\n', ' / '))
