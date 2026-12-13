"""Make names that the translators spelled in different ways the same everywhere.   python unify_names.py"""
import glob, os

SAME = {'بريان': 'برايان', 'براين': 'برايان', 'آشلي': 'أشلي', 'آنجي': 'أنجي', 'إيليينا': 'إيلينا',
        'فرينش توم': 'توم الفرنسي', 'غولدبيرغ': 'غولدبرغ'}
here = os.path.dirname(os.path.abspath(__file__))
total = 0
for p in sorted(glob.glob(os.path.join(here, 'translations', 'batch_*.json'))):
    text = open(p, encoding='utf-8').read()
    new = text
    for old, good in SAME.items():
        total += new.count(old)
        new = new.replace(old, good)
    if new != text:
        open(p, 'w', encoding='utf-8', newline='').write(new)
print(total, 'spellings changed')
