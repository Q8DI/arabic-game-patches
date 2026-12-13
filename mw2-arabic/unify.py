"""One Arabic text per English text for a few menu words (keyed by English, case-insensitive)."""
import os, sys, json, glob
HERE = os.path.dirname(os.path.abspath(__file__))
sys.stdout.reconfigure(encoding='utf-8')
en = json.load(open(os.path.join(HERE, 'out', 'strings.json'), encoding='utf-8'))
WANT = {'veteran': 'مخضرم', 'hardened': 'محنك', 'moderate': 'متوسط', 'spectator': 'مشاهد', 'pvt. james ramirez': 'جندي جيمس راميريز',
        'defend': 'دافع', 'jump': 'اقفز', 'close': 'أغلق', 'continue': 'تابع', 'leaderboards': 'لوحة الصدارة', 'leave party': 'غادر الفريق',
        'leave party?': 'غادر الفريق؟', 'try again': 'جرب مجددا', 'sub machine guns': 'رشاشات خفيفة', 'open xbox app': 'افتح Xbox'}
n = 0
for p in sorted(glob.glob(os.path.join(HERE, 'translations', 'batch_*.json'))):
    d = json.load(open(p, encoding='utf-8')); ch = False
    for k, v in d.items():
        w = WANT.get(en.get(k, '').strip().lower())
        if w and v and v.strip() != w and v.strip() != ' ' + w:
            print(k, repr(v), '->', w); d[k] = w; ch = True; n += 1
    if ch:
        json.dump(d, open(p, 'w', encoding='utf-8', newline='\n'), ensure_ascii=False, indent=1)
print(n, 'changed')
