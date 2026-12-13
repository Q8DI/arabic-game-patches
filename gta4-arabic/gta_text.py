"""Logical Arabic text -> the left-to-right string GTA IV draws (letters joined, order reversed).

GTA IV text codes look like ~x~:
  ~n~                      new line
  ~s~ ~r~ ~b~ ~y~ ~h~ ...  colour / style for the text AFTER it (one letter), also ~COL_NET_1~
  ~z~                      first code of every subtitle (must stay first)
  ~1~ ~a~ ~e~ ~INPUT_..~ ~PAD_..~ ~BLIP_..~   a number, a name or a button picture (kept as one piece)
"""
import os, re, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'waw-arabic'))
from arabic_text import _visual_run, shape, FORMS, ARABIC_PUNCT   # noqa: E402  (same joining code as the WaW patch)

CODE = re.compile(r'~[^~]*~')
STYLE = re.compile(r'(~(?:[b-df-mo-zB-DF-MO-Z]|COL_NET_\d+)~)')   # one letter, but not ~a~ ~e~ ~n~
# an English word may hold dots and colons, but the ones that END a line belong to the Arabic sentence
TOKEN = re.compile(r"(?P<A>[؀-ۿ]+)|(?P<L>~[^~]*~|[A-Za-z0-9$][A-Za-z0-9'._/:%$-]*?(?:(?=[.:]+$)|(?![A-Za-z0-9'._/:%$-])))|(?P<N>.)")
ALLOWED = set(FORMS) | set(ARABIC_PUNCT) | {chr(c) for c in range(0x20, 0x7F)}
LIMIT_SUBTITLE, LIMIT_OTHER = 56, 38      # letters per line before we split it ourselves


def _len(text):
    return len(CODE.sub('xx', text))       # a code is drawn as a small picture or as nothing


def wrap(text, limit=None):
    """Split long lines with ~n~ ourselves (in reading order). If the game wrapped the reversed string,
    the END of the sentence would land on the first line."""
    limit = limit or (LIMIT_SUBTITLE if text.startswith('~z~') else LIMIT_OTHER)
    out = []
    for line in text.split('~n~'):
        n = -(-_len(line) // limit)
        words, lines, cur = line.split(' '), [], ''
        target = _len(line) / max(n, 1)
        for w in words:
            if cur and _len(cur) + 1 + _len(w) > target + 3 and len(lines) < n - 1:
                lines.append(cur); cur = w
            else:
                cur = f'{cur} {w}' if cur else w
        out += lines + [cur]
    return '~n~'.join(out)


def visual(text):
    lead = '~z~' if text.startswith('~z~') else ''
    text = text[len(lead):]
    styled = bool(STYLE.search(text))
    style, lines = None, []
    for line in text.split('~n~'):
        parts = STYLE.split(line)                       # [text, code, text, code, text...]
        segs = [(style, parts[0])] + list(zip(parts[1::2], parts[2::2]))
        style = segs[-1][0]
        if not styled:
            lines.append(_visual_run(line, TOKEN)); continue
        lines.append(''.join((c or '~s~') + _visual_run(t, TOKEN) for c, t in reversed(segs) if t or c))
    return lead + '~n~'.join(lines)


def check(english, arabic):
    """List of problems with one translation (empty list = OK)."""
    errs = []
    bad = sorted({c for c in CODE.sub('', arabic) if c not in ALLOWED})
    if bad:
        errs.append('letters the game font cannot show: ' + ' '.join(f'{c}(U+{ord(c):04X})' for c in bad))
    want, got = sorted(CODE.findall(english)), sorted(CODE.findall(arabic))
    if want != got:
        errs.append(f'the ~codes~ must be the same as the English: English {want}, Arabic {got}')
    if english.startswith('~z~') != arabic.startswith('~z~'):
        errs.append('~z~ must stay at the very start')
    return errs


if __name__ == '__main__':
    assert visual('خروج') == shape('خروج')
    v = visual('~z~اذهب إلى ~y~المبنى~s~ الآن')
    assert v.startswith('~z~~s~') and v.index('~y~') > v.index('~s~'), v      # last part comes first, each keeps its colour
    assert visual('اضغط ~INPUT_PICKUP~ للركوب').count('~INPUT_PICKUP~') == 1
    assert visual('سطر~n~آخر').count('~n~') == 1
    assert visual('المال: $500') .startswith('$500')
    assert '~1~/~1~' in visual('~1~/~1~')
    assert visual('طراز Las Venturas.').startswith('.Las Venturas') and 'U.S. Army' in visual('في U.S. Army الآن')
    assert 'MOUSE 1' in visual('اضغط MOUSE 1.') and '~1~.~1~' in visual('المسافة ~1~.~1~م')
    w = wrap(' '.join(['كلمة'] * 30))
    assert all(_len(l) <= LIMIT_OTHER + 3 for l in w.split('~n~')) and w.replace('~n~', ' ') == ' '.join(['كلمة'] * 30)
    assert wrap('قصير') == 'قصير'
    assert not check('Go to ~y~X~s~ ~1~', '~1~ اذهب ~y~هناك~s~') and check('Hi ~1~', 'مرحبا') and check('Hi', 'مرحبا é')
    print('gta_text self-check OK')
