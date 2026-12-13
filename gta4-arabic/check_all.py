"""Check every translated batch with the builder's own rules, and show how names were spelled.   python check_all.py"""
import glob, json, os, re, sys
from collections import Counter
from gta_text import check, visual, wrap

sys.stdout.reconfigure(encoding='utf-8')   # else Arabic output saved to a file crashes
here = os.path.dirname(os.path.abspath(__file__))
bad = missing = lines = same = 0
names = {}
WATCH = ['Niko', 'Roman', 'Jacob', 'Brucie', 'Packie', 'Dwayne', 'Michelle', 'Kate', 'Mallorie', 'Vlad', 'Faustin', 'Dimitri',
         'Bulgarin', 'Manny', 'Elizabeta', 'Francis', 'Gerry', 'Derrick', 'Ray', 'Phil', 'Pegorino', 'Bernie', 'Darko',
         'Florian', 'Johnny', 'Billy', 'Jim', 'Luis', 'Tony', 'Yusuf', 'Armando', 'Henrique', 'Bryce', 'Frankie', 'Stevie',
         'Gracie', 'Kenny', 'Petrovic', 'Mikhail', 'Algonquin', 'Alderney', 'Broker', 'Bohan', 'Dukes', 'Liberty City',
         'Terry', 'Clay', 'Brian', 'Ashley', 'Mori', 'Gay Tony', 'Rocco', 'Bell', 'Ilyena', 'Karen', 'Jeff', 'Ivan', 'Angie',
         'Playboy', 'Michael', 'Anthony', 'Jason', 'Mickey', 'Tom', 'Evan', 'Santo', 'Timur', 'Mr. Bellic', 'Bellic']
AR = re.compile(r'[؀-ۿ]+')
for p in sorted(glob.glob(os.path.join(here, 'batches', 'batch_*.json'))):
    en = json.load(open(p, encoding='utf-8'))
    t = os.path.join(here, 'translations', os.path.basename(p))
    ar = json.load(open(t, encoding='utf-8')) if os.path.exists(t) else {}
    for k, e in en.items():
        lines += 1
        a = ar.get(k)
        if not a:
            missing += 1; continue
        if check(e, a):
            bad += 1; print(k, check(e, a)[0][:120]); continue
        visual(wrap(a))
        same += a == e
        # a name that appears once in the English: which Arabic words appear only in lines with that name?
        for n in WATCH:
            if re.search(r'\b%s\b' % re.escape(n), e):
                names.setdefault(n, Counter()).update(set(AR.findall(a)))
print(f'{lines} lines, {missing} missing, {bad} with problems, {same} left in English')
json.dump({n: c.most_common(12) for n, c in names.items()}, open(os.path.join(here, 'out', 'names.json'), 'w', encoding='utf-8'),
          ensure_ascii=False, indent=0)
