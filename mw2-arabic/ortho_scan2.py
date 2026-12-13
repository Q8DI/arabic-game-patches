"""Full lists (no cut-offs): every word starting with a bare alef (also after one joined prefix), AL+alef words, endings ه/ى, with English for the odd ones (reads only)."""
import os, sys, re, json, glob
from collections import defaultdict
HERE = os.path.dirname(os.path.abspath(__file__))
sys.stdout.reconfigure(encoding='utf-8')
en = json.load(open(os.path.join(HERE, 'out', 'strings.json'), encoding='utf-8'))
tr = {}
for p in sorted(glob.glob(os.path.join(HERE, 'translations', 'batch_*.json'))):
    tr.update({k: v for k, v in json.load(open(p, encoding='utf-8')).items() if v})
words = defaultdict(list)
for k, v in tr.items():
    for w in re.findall('[ء-ي]+', v):
        words[w].append(k)
mode = sys.argv[1]
if mode == 'alef':       # bare alef at word start, or after a joined prefix (و ف ب ل ك), but not AL
    out = {w: ks for w, ks in words.items() if re.match('^[وفبلك]?ا(?!ل)', w) and not re.match('^[وفبلك]?ال', w)}
elif mode == 'al':
    out = {w: ks for w, ks in words.items() if re.match('^[وفبلك]*ال+ا', w) and w.startswith(('ال', 'وال', 'بال', 'لال', 'فال', 'كال'))}
elif mode == 'heh':
    out = {w: ks for w, ks in words.items() if w.endswith('ه') and len(w) > 2}
elif mode == 'maq':
    out = {w: ks for w, ks in words.items() if re.search('(فى|الذى|التى|الى|على|الي)$', w)}
elif mode == 'show':
    for k in sys.argv[2:]:
        print(k, '|', en.get(k, '')[:90].replace('\n', ' / '), '|', tr[k][:90].replace('\n', ' / '))
    sys.exit()
for w, ks in sorted(out.items(), key=lambda x: -len(x[1])):
    print(w, len(ks), ks[0])
print(mode, len(out), 'different words')
