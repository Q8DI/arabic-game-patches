"""Spelling-rule scan over all translations (reads only). Rules from ar.wikipedia (hamza, joining) and Unicode ArabicShaping."""
import os, sys, re, json, glob
from collections import defaultdict
HERE = os.path.dirname(os.path.abspath(__file__))
sys.stdout.reconfigure(encoding='utf-8')
tr = {}
for p in sorted(glob.glob(os.path.join(HERE, 'translations', 'batch_*.json'))):
    tr.update({k: v for k, v in json.load(open(p, encoding='utf-8')).items() if v})
AR = '[ء-ي]'
rules = {
    # hamza qat' words written with a bare alef (must be أ إ آ)
    'bare alef where hamza is needed': re.compile(r'(?<![ء-ي])(ان|انت|انا|انتم|اذا|الى|الا|او|اي|ايضا|اخر|اخرى|امام|اكثر|اقل|احد|اولا|اول|اثناء|اسفل|اعلى|اسلحة|اعداء|امن|ارض|اهلا|ايها|اصبح|اصبحت|اصابة|اخذ|امر|اكمل|اطلق|اسقط|اعد|اترك|ابق|اترك|اوقف)(?![ء-ي])'),
    'ya instead of alef-maqsura (final)': re.compile(r'(?<![ء-ي])(الي|علي|حتي|متي|لدي|سوي|هدي|اولي|اخري|كبري|صغري|عليا|دنيا|رؤي|مستشفي|مبني|معني|مقهي|اقصي|اعلي|ادني)(?![ء-ي])'),
    'alef-maqsura inside a word': re.compile('ى(?=' + AR + ')'),
    'ta marbuta inside a word (before a letter)': re.compile('ة(?=[ء-ي])'),
    'AL + bare alef (check hamza qat or wasl)': re.compile(r'(?<![ء-ي])ال+ا[ء-ي]{2,}'),
    'double space': re.compile(r'[ء-ي]  +[ء-ي]'),
    'space before comma/question': re.compile(r' [،؟؛.!]'),
    'no space after Arabic comma': re.compile(r'،(?=[^\s\n])'),
    'latin comma/question inside Arabic': re.compile(AR + r'[?,;]'),
    'word ends with a lone و or ا doubled': re.compile(r'اا|ءء|ييي|ووو'),
    'hamza on alef after AL fixed ones missing (الاسم) ok-list': re.compile(r'(?<![ء-ي])ال(اسم|ابن|اثنين)(?![ء-ي])'),
}
for name, rx in rules.items():
    hits = defaultdict(list)
    for k, v in tr.items():
        for m in rx.finditer(v):
            w = re.search(r'[ء-ي]*' + re.escape(m.group(0)) + r'[ء-ي]*', v)
            hits[w.group(0) if w else m.group(0)].append(k)
    print(f'== {name}: {sum(len(x) for x in hits.values())} hits, {len(hits)} different')
    for w, ks in sorted(hits.items(), key=lambda x: -len(x[1]))[:25]:
        print('   ', w, len(ks), ks[0])
