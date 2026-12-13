"""Turn logical Arabic game text into the visual left-to-right string the game draws.

Every output character becomes ONE byte in the game (Arabic letter shapes get Latin-1 slots later),
so len(visual(text)) is the byte cost of a translation.
"""
import re

# letter -> first code of its Presentation Forms-B run; 4 forms = isol, final, init, medi; 2 = isol, final
_FORMS = [('ء', 0xFE80, 1), ('آ', 0xFE81, 2), ('أ', 0xFE83, 2), ('ؤ', 0xFE85, 2), ('إ', 0xFE87, 2),
          ('ئ', 0xFE89, 4), ('ا', 0xFE8D, 2), ('ب', 0xFE8F, 4), ('ة', 0xFE93, 2), ('ت', 0xFE95, 4),
          ('ث', 0xFE99, 4), ('ج', 0xFE9D, 4), ('ح', 0xFEA1, 4), ('خ', 0xFEA5, 4), ('د', 0xFEA9, 2),
          ('ذ', 0xFEAB, 2), ('ر', 0xFEAD, 2), ('ز', 0xFEAF, 2), ('س', 0xFEB1, 4), ('ش', 0xFEB5, 4),
          ('ص', 0xFEB9, 4), ('ض', 0xFEBD, 4), ('ط', 0xFEC1, 4), ('ظ', 0xFEC5, 4), ('ع', 0xFEC9, 4),
          ('غ', 0xFECD, 4), ('ف', 0xFED1, 4), ('ق', 0xFED5, 4), ('ك', 0xFED9, 4), ('ل', 0xFEDD, 4),
          ('م', 0xFEE1, 4), ('ن', 0xFEE5, 4), ('ه', 0xFEE9, 4), ('و', 0xFEED, 2), ('ى', 0xFEEF, 2),
          ('ي', 0xFEF1, 4)]
FORMS = {ch: (start, n) for ch, start, n in _FORMS}
LAM_ALEF = {'آ': 0xFEF5, 'أ': 0xFEF7, 'إ': 0xFEF9, 'ا': 0xFEFB}  # isol; +1 = final
ARABIC_PUNCT = '،؟؛'
ALLOWED = set(FORMS) | set(ARABIC_PUNCT) | {chr(c) for c in range(0x20, 0x7F)} | {'\n'}
PLACEHOLDER = re.compile(r'&&\d|\[\{[^}]*\}\]|\^\d|%[sdi]')
COLOR = re.compile(r'(\^\d)')
MIRROR = str.maketrans('()[]<>{}', ')(][><}{')


def shape(word):
    """Logical Arabic word -> presentation forms in visual (left-to-right) order."""
    out, i = [], 0
    joins_left = lambda c: c in FORMS and FORMS[c][1] == 4
    while i < len(word):
        c = word[i]
        if c not in FORMS:
            out.append(c); i += 1; continue
        prev_joins = i > 0 and joins_left(word[i - 1])
        if c == 'ل' and i + 1 < len(word) and word[i + 1] in LAM_ALEF:
            out.append(chr(LAM_ALEF[word[i + 1]] + prev_joins)); i += 2; continue
        start, n = FORMS[c]
        next_joins = n == 4 and i + 1 < len(word) and word[i + 1] in FORMS and FORMS[word[i + 1]][1] > 1  # not hamza
        if n == 1:
            form = 0
        elif n == 2:
            form = 1 if prev_joins else 0
        else:
            form = {(0, 0): 0, (1, 0): 1, (0, 1): 2, (1, 1): 3}[(prev_joins, next_joins)]
        out.append(chr(start + form)); i += 1
    return ''.join(reversed(out))


_TOKEN = re.compile(r'(?P<A>[؀-ۿ]+)|(?P<L>&&\d|\[\{[^}]*\}\]|%[sdi]|[A-Za-z0-9][A-Za-z0-9\'._/-]*)|(?P<N>.)')


def _visual_run(text, token=_TOKEN):
    """Simplified bidi for one colour segment of one line (base direction right-to-left)."""
    toks = [(m.lastgroup, m.group()) for m in token.finditer(text)]
    # neutrals sitting between two LTR tokens belong to the LTR run ("MOUSE 1", "3 - 2")
    kinds = [k for k, _ in toks]
    for i, k in enumerate(kinds):
        if k == 'N':
            left = next((kinds[j] for j in range(i - 1, -1, -1) if kinds[j] != 'N'), None)
            right = next((kinds[j] for j in range(i + 1, len(kinds)) if kinds[j] != 'N'), None)
            kinds[i] = 'L' if left == right == 'L' else 'R'
    runs = []
    for (k0, t), k in zip(toks, kinds):
        if k == 'L' and runs and runs[-1][0] == 'L':
            runs[-1][1] += t
        else:
            runs.append([k, t if k0 != 'N' or k == 'L' else t.translate(MIRROR)])
    out = []
    for k, t in reversed(runs):
        out.append(t if k == 'L' else shape(t))
    return ''.join(out)


def visual(text):
    """Whole localized string (may hold \\n and ^N colour codes) -> visual string."""
    has_color = bool(COLOR.search(text))
    color, lines = None, []
    for line in text.split('\n'):
        parts = COLOR.split(line)            # [text, code, text, code, text...]
        segs = [(color, parts[0])]
        for code, t in zip(parts[1::2], parts[2::2]):
            segs.append((code, t))
        color = segs[-1][0]
        if not has_color:
            lines.append(_visual_run(line)); continue
        lines.append(''.join((c or '^7') + _visual_run(t) for c, t in reversed(segs) if t or c))
    return '\n'.join(lines)


WRAP = 36  # mission-select description box fits ~40 letters


def wrap(text):
    """Break one-line texts longer than WRAP at spaces (logical order), so the game never wraps them
    (the game would wrap the visual string and put the END of the sentence on the first line)."""
    if '\n' in text or len(text) <= WRAP:
        return text
    n = -(-len(text) // WRAP)
    words, lines, cur = text.split(' '), [], ''
    target = len(text) / n
    for w in words:
        if cur and len(cur) + 1 + len(w) > target + 3 and len(lines) < n - 1:
            lines.append(cur); cur = w
        else:
            cur = f'{cur} {w}' if cur else w
    return '\n'.join(lines + [cur])


def check(english, arabic):
    """List of problems with one translation (empty list = OK)."""
    errs = []
    bad = sorted({c for c in arabic if c not in ALLOWED})
    if bad:
        errs.append('characters the game font cannot show: ' + ' '.join(f'{c}(U+{ord(c):04X})' for c in bad))
    if sorted(PLACEHOLDER.findall(english)) != sorted(PLACEHOLDER.findall(arabic)):
        errs.append(f'codes must match English exactly: English has {sorted(PLACEHOLDER.findall(english))}, '
                    f'Arabic has {sorted(PLACEHOLDER.findall(arabic))}')
    if english.count('\n') != arabic.count('\n'):
        errs.append(f'needs exactly {english.count(chr(10))} line breaks (\\n) like the English')
    if not bad:
        # same cost the builder pays: long lines get split, and each new line in a coloured text adds a ^7
        cost, budget = len(visual(wrap(arabic))), len(english.encode('latin-1'))
        if cost > budget:
            errs.append(f'too long by {cost - budget} (cost {cost} incl. line splits, limit {budget}); shorten it')
    return errs


if __name__ == '__main__':
    assert shape('لعب') == 'ﺐﻌﻟ'
    assert shape('الطاقم') == 'ﻢﻗﺎﻄﻟﺍ'
    assert shape('لا') == 'ﻻ'
    assert shape('شيء') == '\uFE80\uFEF2\uFEB7'   # yeh takes its end shape before hamza
    v = visual('^1روباك: ^7اصمد.\nنحن نحمي المطار!')
    assert v.startswith('^7.') and '^1' in v and v.split('\n')[1].startswith('^7!'), repr(v)
    assert visual('اضغط &&1 للبناء').count('&&1') == 1
    assert 'MOUSE 1' in visual('اضغط MOUSE 1 الآن')
    assert visual('(نعم)') == '(' + shape('نعم') + ')'
    assert check('Hello &&1', 'مرحبا') and not check('Quit', 'خروج')
    assert wrap('a' * 10) == 'a' * 10 and all(len(l) <= WRAP + 3 for l in wrap(' '.join(['كلمة'] * 30)).split('\n'))
    long_colored = '^1روباك: ^7' + ' '.join(['كلمة'] * 9)   # 2 lines -> one extra ^7
    assert len(visual(wrap(long_colored))) > len(visual(long_colored))
    print('arabic_text self-check OK')
