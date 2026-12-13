"""Round 5 (found by walking the game menus): 'تصفير' (zeroing) used for 'reset'; 'ثبت جثو/انبطاح' for Hold Crouch/Prone. Each fix is checked with the real length checker."""
import os, sys, json, glob
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'waw-arabic'))
from arabic_text import check
sys.stdout.reconfigure(encoding='utf-8')
en = json.load(open(os.path.join(HERE, 'out', 'strings.json'), encoding='utf-8'))
FIX = {  # key: (old fragment, new fragment)
    'MENU_RESET': ('تصفير', 'إعادة'),
    'MENU_RESET_CLASS_CAPS': ('تصفير الفئة', 'إعادة الفئة'),
    'MENU_RESTORE_DEFAULT_CONTROLS': ('تصفير التحكم', 'استعادة التحكم'),
    'MENU_SETTINGS_RESET': ('تم تصفير إعدادات التحكم', 'تمت إعادة ضبط إعدادات التحكم'),
    'MENU_IWNET_RESET': ('تصفير السر', 'استعادة السر'),
    'MENU_IWNET_RESET_PASSWORD': ('تصفير كلمة سر الحساب', 'استعادة كلمة سر الحساب'),
    'MENU_IWNET_RESET_PASSWORD_CONFIRM': ('لتصفير كلمة سرك', 'لاستعادة كلمة سرك'),
    'MENU_IWNET_RP_SUCCESS': ('تم تصفير كلمة سرك', 'تمت استعادة كلمة سرك'),
    'MENU_IWNET_RP_TOOSOON': ('تم تصفير كلمة سر هذا الحساب', 'تمت استعادة كلمة سر هذا الحساب'),
    'MENU_RESETCUSTOMCLASSES': ('تم تصفير رتبتك', 'تمت إعادة ضبط رتبتك'),
    'MENU_STATS_WRONG_VERSION_WARNING': ('عليك تصفير رتبتك', 'عليك إعادة ضبط رتبتك'),
    'MENU_CORRUPT_STATS_WARNING_OFFLINE': ('يجب تصفير رتبتك', 'يجب إعادة ضبط رتبتك'),
    'MENU_CORRUPT_STATS_WARNING_ONLINE': ('يجب تصفير رتبتك', 'يجب إعادة ضبط رتبتك'),
    'MENU_HOLD_DOWN_CROUCH': ('ثبت جثو', 'ابق منحنيا'),
    'MENU_HOLD_DOWN_PRONE': ('ثبت انبطاح', 'ابق منبطحا'),
}
applied, refused = [], []
for p in sorted(glob.glob(os.path.join(HERE, 'translations', 'batch_*.json'))):
    d = json.load(open(p, encoding='utf-8')); ch = False
    for k, (old, new) in FIX.items():
        if k in d and d[k] and old in d[k]:
            cand = d[k].replace(old, new)
            if check(en[k], cand):
                refused.append((k, check(en[k], cand)))
                continue
            d[k] = cand; ch = True; applied.append(k)
    if ch:
        json.dump(d, open(p, 'w', encoding='utf-8', newline='\n'), ensure_ascii=False, indent=1)
print('applied', len(applied), applied)
print('refused (too long):', refused)
