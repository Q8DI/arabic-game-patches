"""Step 1 for Modern Warfare 2 (2009) single player: read the English text out of the .ff files (game is NOT changed).

    python extract.py      -> out/strings.json {KEY: text}, out/where.json {file: [keys]}, out/stats.txt
"""
import glob, json, os, re, zlib
from collections import Counter

GAME = r'C:\Program Files (x86)\Steam\steamapps\common\Call of Duty Modern Warfare 2'
ZONE = os.path.join(GAME, 'zone', 'english')
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, 'out')
MP_FILE = re.compile(r'(^mp_|_mp[._]|^localized_)')  # single player only: never touch multiplayer files
ENTRY = re.compile(rb'\xff{8}([^\x00\xff]*)\x00([A-Z0-9_]{2,})\x00')
HEAD = 21  # 8 magic "IWffu100" + 4 version + 9 bytes; one zlib stream follows (copied unchanged when writing)


def read_ff(path):
    d = open(path, 'rb').read()
    assert d[:8] == b'IWffu100', 'not an unsigned fastfile: ' + path
    o = zlib.decompressobj(15)
    raw = bytearray(o.decompress(d[HEAD:]))
    assert not o.unused_data, 'extra data after the zlib stream: ' + path
    return d[:HEAD], raw


def main():
    os.makedirs(OUT, exist_ok=True)
    strings, where, clash = {}, {}, []
    for p in sorted(glob.glob(os.path.join(ZONE, '*.ff'))):
        f = os.path.basename(p)
        if MP_FILE.search(f):
            continue
        _, raw = read_ff(p)
        keys = []
        for m in ENTRY.finditer(raw):
            k, t = m.group(2).decode(), m.group(1)
            if '_' not in k or len(k) < 4 or k.startswith('CREDIT'):
                continue  # 2-3 letter keys are binary that looks like text; CREDIT* are names of people
            keys.append(k)
            if k in strings and strings[k] != t:
                clash.append(k)
            strings.setdefault(k, t)
        where[f] = keys
        print(f, len(keys), flush=True)
    text = {k: v.decode('latin-1') for k, v in strings.items()}
    json.dump(text, open(os.path.join(OUT, 'strings.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
    json.dump(where, open(os.path.join(OUT, 'where.json'), 'w'))
    hi = Counter(c for v in strings.values() for c in v if c >= 0xA1)
    codes = Counter(c for v in text.values() for c in re.findall(r'&&\d|\[\{[^}]*\}\]|\^\d|%[sdi]|\{[^}]*\}|<[^>]*>', v))
    lines = [f'files {len(where)}', f'unique keys {len(text)}', f'total entries {sum(map(len, where.values()))}',
             f'characters {sum(len(v) for v in text.values())}', f'same key, different text in two files: {len(set(clash))}',
             f'bytes >= 0xA1 in English: {sorted(hi.items())}', f'code shapes: {codes.most_common(40)}']
    open(os.path.join(OUT, 'stats.txt'), 'w', encoding='utf-8').write('\n'.join(lines))
    print('\n'.join(lines))


if __name__ == '__main__':
    main()
