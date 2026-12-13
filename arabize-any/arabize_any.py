"""Universal Arabization helper: any game's text (JSON) -> Arabic that the game can draw.

It does the TEXT step only. Getting text out of / back into a game is per game (or use a tool like
XUnity.AutoTranslator / Translator++). Visual mode needs a game font that has the U+FE70-FEFF shapes.

  1. extract  game_strings.json todo.json      -> flat {key: English}  (numbers/true/null are left alone)
  2. translate todo.json -> done.json (Claude or DeepL; keep {0} %s <b> &&1 ^1 codes exactly)
  3. check    game_strings.json done.json      -> broken codes / line breaks / missing keys / odd letters
  4. build    game_strings.json done.json out.json [--mode visual|logical] [--wrap N]
     visual  = letters joined + reversed, for games with NO Arabic support (most old games)
     logical = plain Arabic, only wrapped, for engines that already shape/RTL (Unity+plugin, Unreal, Godot)
"""
import argparse, json, os, re, sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'waw-arabic'))
from arabic_text import visual, FORMS, ARABIC_PUNCT  # noqa: E402  (the proven joiner + simple bidi)

# anything the game fills in or formats: must survive translation untouched
_B = r'\[[A-Za-z0-9_:.=#/-]+\]'  # [tag] without spaces or Arabic: "[&&1 متبقية]" is text, not a code
_BIND = r'\[\{[^{}]*\}\]'  # MW2 style [{+activate}]: one code for the check; visual() keeps it whole (the swap used to cut its brackets apart on real MW2 text)
CODE = re.compile(_BIND + r'|\{[^{}]*\}|%\d*\$?[sdif]|<[^<>]+>|' + _B + r'|&&\d|\^\d|\\n|\$\w+|@\w+')
SWAP = re.compile(r'(?<!\[)\{[^{}]*\}(?!\])|%\d*\$?[sdif]|<[^<>]+>|' + _B + r'|\\n|\$\w+|@\w+')  # ^N and && stay with visual()
MARKS = re.compile('[ً-ْـ]')  # tashkeel + tatweel: they break letter joining, drop them


def flat(obj, prefix=''):
    """Nested JSON -> {'a.b.0': 'text'} (strings only)."""
    if isinstance(obj, str):
        return {prefix: obj}
    items = obj.items() if isinstance(obj, dict) else enumerate(obj) if isinstance(obj, list) else []
    out = {}
    for k, v in items:
        out.update(flat(v, f'{prefix}.{k}' if prefix else str(k)))
    return out


def unflat(src, tr, prefix=''):
    """Rebuild the original JSON shape with translated strings; non-string leaves stay as they are."""
    if isinstance(src, str):
        return tr.get(prefix, src)
    if isinstance(src, dict):
        return {k: unflat(v, tr, f'{prefix}.{k}' if prefix else str(k)) for k, v in src.items()}
    if isinstance(src, list):
        return [unflat(v, tr, f'{prefix}.{i}' if prefix else str(i)) for i, v in enumerate(src)]
    return src


def load(path):
    return json.loads(open(path, encoding='utf-8-sig').read())


def wrap(text, width):
    if width <= 0 or '\n' in text or len(text) <= width:
        return text
    lines, cur = [], ''
    for w in text.split(' '):
        if cur and len(cur) + 1 + len(w) > width:
            lines.append(cur); cur = w
        else:
            cur = f'{cur} {w}' if cur else w
    return '\n'.join(lines + [cur])


def convert(text, mode='visual', width=0):
    """One translated string -> what to put in the game file. Raises ValueError if it cannot be done safely."""
    if mode == 'logical':
        return wrap(text, width)
    text = wrap(MARKS.sub('', text), width)
    codes = SWAP.findall(text)
    for i, c in enumerate(codes):  # swap codes for safe Latin tokens so bidi cannot mirror or reverse them
        text = text.replace(c, f'ZQ{i}Z', 1)
    back = list(codes)
    for i, c in enumerate(codes):  # <b>..</b> flips in reversed text: swap the pair back
        m = re.fullmatch(r'<(\w+)[^<>]*>', c)
        j = next((j for j in range(i + 1, len(codes)) if codes[j] == f'</{m.group(1)}>'), None) if m else None
        if j is not None:
            if '\n' in text[text.index(f'ZQ{i}Z'):text.index(f'ZQ{j}Z')]:
                raise ValueError(f'line wrap splits {c}...{codes[j]}; shorten it or raise --wrap')
            back[i], back[j] = codes[j], codes[i]
    text = visual(text)
    for i, c in enumerate(back):
        text = text.replace(f'ZQ{i}Z', c, 1)
    return text


def problems(en, ar, mode='visual'):
    errs = []
    if sorted(CODE.findall(en)) != sorted(CODE.findall(ar)):
        errs.append(f'codes differ: {sorted(CODE.findall(en))} vs {sorted(CODE.findall(ar))}')
    if en.count('\n') != ar.count('\n'):
        errs.append('line breaks differ')
    if not ar.strip():
        errs.append('empty')
    if mode == 'visual':
        odd = sorted({c for c in MARKS.sub('', ar) if '؀' <= c <= 'ۿ' and c not in FORMS and c not in ARABIC_PUNCT})
        if odd:
            errs.append('letters the joiner cannot shape: ' + ' '.join(f'{c}(U+{ord(c):04X})' for c in odd))
    return errs


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('cmd', choices=['extract', 'build', 'check'])
    p.add_argument('files', nargs='+')
    p.add_argument('--mode', choices=['visual', 'logical'], default='visual')
    p.add_argument('--wrap', type=int, default=0, help='max letters per line (0 = no wrapping)')
    a = p.parse_args(argv)
    if a.cmd == 'extract':
        src, dst = a.files
        data = flat(load(src))
        json.dump(data, open(dst, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
        print(f'{len(data)} strings -> {dst}')
        return 0
    todo, done = (flat(load(f)) for f in a.files[:2])
    bad = [(k, e) for k, en in todo.items() for e in (problems(en, done[k], a.mode) if k in done else ['missing'])]
    out = {}
    if a.cmd == 'build' and not bad:
        for k, v in done.items():
            try:
                out[k] = convert(v, a.mode, a.wrap)
            except ValueError as e:
                bad.append((k, str(e)))
    for k, e in bad:
        print(f'{k}: {e}')
    if a.cmd == 'check':
        print(f'{len(todo) - len({k for k, _ in bad})}/{len(todo)} OK')
        return 1 if bad else 0
    if bad:
        print('fix these first (build refused)'); return 1
    json.dump(unflat(load(a.files[0]), out), open(a.files[2], 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print(f'{len(out)} strings -> {a.files[2]}')
    return 0


if __name__ == '__main__':
    if len(sys.argv) == 1:  # no arguments = self-check
        assert convert('اضغط {0} للبناء').count('{0}') == 1
        assert convert('مرحبا %s').startswith('%s')
        assert convert('<b>نعم</b>').startswith('<b>') and convert('<b>نعم</b>').endswith('</b>')
        assert convert('<b>نعم</b>', 'logical') == '<b>نعم</b>'
        assert '[{+activate}]' in convert('اضغط [{+activate}] للبدء') and '[{+activate}]' in convert('[{+activate}]Auto_Shot')  # real MW2 bind codes
        assert convert('^1نعم').startswith('^1') and convert('^1نعم') == visual('^1نعم')
        assert convert('مرحبًا') == convert('مرحبا') and convert('ـ') == ''
        assert convert('كلمة ' * 10, 'logical', 12).count('\n') >= 3
        assert flat({'a': {'b': 'x'}, 'c': ['y']}) == {'a.b': 'x', 'c.0': 'y'}
        src = {'id': 3, 'on': True, 'n': None, 't': 'x', 'l': ['y', 5]}
        assert unflat(src, {'t': 'T', 'l.0': 'Y'}) == {'id': 3, 'on': True, 'n': None, 't': 'T', 'l': ['Y', 5]}
        assert problems('Hi {0}\nX', 'مرحبا {0}\nس') == [] and problems('Hi {0}', 'مرحبا')
        assert problems('Hi', 'مرحبا ٣') and not problems('Hi', 'مرحبًا')
        try:
            convert('<b>' + 'كلمة ' * 6 + '</b>', 'visual', 10); assert False
        except ValueError:
            pass
        print('arabize_any self-check OK')
    else:
        sys.exit(main())
