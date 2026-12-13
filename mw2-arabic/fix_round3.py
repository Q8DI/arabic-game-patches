"""Round-3 fixes found by the rule scans (hamza qat/wasl, wording) + sprint wording. Keyed by line key; refuses if the old text is not there."""
import os, sys, json, glob
HERE = os.path.dirname(os.path.abspath(__file__))
sys.stdout.reconfigure(encoding='utf-8')
FIX = [  # (key, old fragment, new fragment)
    ('PLATFORM_DYK_MSG14', 'اسقط المروحية', 'أسقط المروحية'),                    # Form IV imperative: hamza qat'
    ('RANK_SPC', 'اخت.', 'مختص'),                                                  # Spc. = Specialist, 'اخت.' read as 'sister'
    ('AF_CAVES_OBJ_AMBUSH', 'وانصبا كمينا', 'وانصب كمينا'),                       # dual form by mistake, the player is one person
    ('DEADQUOTE_JUGGERNAUT_HEADSHOTS', 'اصوب على الرأس', 'صوب نحو الرأس'),       # 'اصوب' is not an imperative of any form
    ('PMC_PMC_CONTRACT_3_DESC', 'اصد هجوم', 'صد هجوم'),                            # imperative of صدّ
]
SPRINT = ('للعدو', 'للركض')  # 'sprint' lines: 'للعدو' reads 'to the enemy' in a war game
n = 0
for p in sorted(glob.glob(os.path.join(HERE, 'translations', 'batch_*.json'))):
    d = json.load(open(p, encoding='utf-8')); ch = False
    for k, v in list(d.items()):
        if not v:
            continue
        for key, old, new in FIX:
            if k == key:
                assert old in v, (k, v)
                d[k] = v.replace(old, new); ch = True; n += 1; print(k, '->', d[k][:70])
        if 'sprint' in k.lower() and SPRINT[0] in d[k]:
            d[k] = d[k].replace(*SPRINT); ch = True; n += 1; print(k, '->', d[k][:70])
    if ch:
        json.dump(d, open(p, 'w', encoding='utf-8', newline='\n'), ensure_ascii=False, indent=1)
print(n, 'changes')
