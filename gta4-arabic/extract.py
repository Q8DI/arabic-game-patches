"""Write every English line that still needs Arabic into batches/batch_NNN.json ({id: English}).

A translator fills translations/batch_NNN.json ({same id: Arabic}). Lines are kept in game order, so a
conversation stays together. Each different English line is listed once (the three games share many).
The same game files always give the same batches and ids, so batches/ is not saved in git: run this to re-make it.
"""
import json, os, re
import gxt
from arabize import GAME, HERE, EPISODES

BATCH_LETTERS = 13000
SKIP_TABLES = {'CREDIT'}                      # the credits are people's names


def english_lines():
    seen, out = set(), []
    for ep in EPISODES:
        b = os.path.join(HERE, 'backup', ep, 'common', 'text', 'american.gxt')   # the game copy may already be Arabic
        tables = gxt.read(b if os.path.exists(b) else os.path.join(GAME, ep, 'common', 'text', 'american.gxt'))
        for name, rows in tables.items():
            if name in SKIP_TABLES:
                continue
            for _, text in rows:
                if re.fullmatch(r'[A-Z0-9]+(_[A-Z0-9]+)+', text):      # R1_BV_XXX1, SFX_PAUSE_4000: sound labels, never shown
                    continue
                if text not in seen and re.search('[A-Za-z]{2}', re.sub(r'~[^~]*~', '', text)):
                    seen.add(text); out.append(text)
    return out


if __name__ == '__main__':
    os.makedirs(os.path.join(HERE, 'batches'), exist_ok=True)
    todo = english_lines()
    n, batch, size = 0, {}, 0
    for i, text in enumerate(todo):
        batch[f'{n + 1:03}_{len(batch) + 1:04}'] = text
        size += len(text)
        if size >= BATCH_LETTERS or i == len(todo) - 1:
            n += 1
            json.dump(batch, open(os.path.join(HERE, 'batches', f'batch_{n:03}.json'), 'w', encoding='utf-8'),
                      ensure_ascii=False, indent=0)
            batch, size = {}, 0
    print(f'{len(todo)} lines, {sum(map(len, todo))} letters -> {n} batches')
