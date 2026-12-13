"""One-time fixes after the review round: one Arabic text for a few repeated English texts, and one wrong word."""
import glob, json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.stdout.reconfigure(encoding='utf-8')
en = json.load(open(os.path.join(HERE, 'out', 'strings.json'), encoding='utf-8'))
WANT = {'22nd sas regiment': 'فوج SAS 22', 'pripyat, ukraine': 'بريبيات أوكرانيا',
        '1st force recon co., u.s.m.c.': 'الاستطلاع الأول، المارينز', 'killcam:': 'الإعادة:'}
KEYS = {'SUBTITLE_BOG_VSQ_OORAH10143': '^2الملازم فاسكيز: ^7أورا؟',
        'SUBTITLE_CARGOSHIP_GM1_BRIDGESECURE211': '^2SAS: ^7القمرة آمنة.'}  # a ship's bridge, not "command"
# the long tags do not fit many short radio lines, so the short tag is used everywhere
TAGS = {'^2الرقيب غريغز:': '^2غريغز:', '^2الرقيب نيوكاسل:': '^2نيوكاسل:', '^2المارينز:': '^2مارينز:'}
n = 0
for p in sorted(glob.glob(os.path.join(HERE, 'translations', 'batch_*.json'))):
    d = json.load(open(p, encoding='utf-8'))
    changed = False
    for k, v in d.items():
        w = KEYS.get(k) or WANT.get(en.get(k, '').strip().lower())
        if not w and v:
            w = v
            for old, new in TAGS.items():
                w = w.replace(old, new)
        if w and v and v != w:
            d[k] = w
            changed = True
            n += 1
    if changed:
        json.dump(d, open(p, 'w', encoding='utf-8', newline='\n'), ensure_ascii=False, indent=1)
print(n, 'changed')
