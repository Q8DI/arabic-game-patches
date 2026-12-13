"""Round 4: 'X للعدو' (= 'X for the enemy') used for 'enemy X'. Arabic says مدرعات العدو (idafa) or المعادي. Refuses if old text missing."""
import os, sys, json, glob
HERE = os.path.dirname(os.path.abspath(__file__))
sys.stdout.reconfigure(encoding='utf-8')
FIX = [
    ('DCBURNING_OBJ_COMMERCE', "أمن 'عش الغراب' للعدو", "أمن 'عش الغراب' التابع للعدو"),
    ('SCRIPT_INTELLIGENCE_FOUND', 'وجدت معلومات للعدو.', 'وجدت معلومات العدو.'),
    ('SCRIPT_INTELLIGENCE_ONEREMAINING', 'بقيت &&1 معلومة للعدو.', 'بقيت &&1 من معلومات العدو.'),
    ('SCRIPT_INTELLIGENCE_PTS', 'وجدت &&1 نقطة معلومات للعدو.', 'وجدت &&1 نقطة من معلومات العدو.'),
    ('SUBTITLE_DCBURN_MCY_FIVEECHO1711', 'سقط فريق RPG للعدو', 'سقط فريق RPG المعادي'),
    ('SUBTITLE_DCBURN_MCY_NEGATIVE242', 'مدرعات ومروحيات للعدو', 'مدرعات ومروحيات العدو'),
    ('SUBTITLE_DCBURN_MCY_WHATEVERYOUFIND257', 'استخدم أي ذخيرة للعدو تجدها', 'استخدم أي ذخيرة من العدو تجدها'),
    ('SUBTITLE_EST_SNP1_FASTATTACK92', 'مروحيات هجومية سريعة للعدو', 'مروحيات العدو الهجومية السريعة'),
    ('SUBTITLE_INV_SIX_CLOSEAIRSUPPORT67', 'للعدو دعم جوي قريب', 'لدى العدو دعم جوي قريب'),
    ('SUBTITLE_INV_SIX_ONFOOT2211', 'مدرعات للعدو', 'مدرعات العدو'),
    ('SUBTITLE_INV_TCO_SMOKESCRWEST917', 'ستارة دخان للعدو', 'ستارة دخان معادية'),
    ('SUBTITLE_SO_CHOP_INV_HP1_BA_TRUCKS110', 'شاحنات للعدو', 'شاحنات العدو'),
]
n = 0
for p in sorted(glob.glob(os.path.join(HERE, 'translations', 'batch_*.json'))):
    d = json.load(open(p, encoding='utf-8')); ch = False
    for key, old, new in FIX:
        if key in d and d[key]:
            assert old in d[key], (key, d[key])
            d[key] = d[key].replace(old, new); ch = True; n += 1
    if ch:
        json.dump(d, open(p, 'w', encoding='utf-8', newline='\n'), ensure_ascii=False, indent=1)
print(n, 'of', len(FIX), 'changed')
