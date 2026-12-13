"""Collect the real localized strings of Campaign + Zombies fastfiles.

Writes out/strings.json {key: english} and out/key_files.json {key: [ff files]}.
"""
import glob, json, os, re
import build_patch as bp

PAT = re.compile(rb'\xff{8}([^\x00\xff]*)\x00([A-Z0-9_]{2,})\x00')  # no 0xFF in text: see build_patch.ENTRY
TEXT_OK = re.compile(r'^[\x20-\x7e\n\x91-\x97\xa0-\xff]*[A-Za-z]{2}[\x20-\x7e\n\x91-\x97\xa0-\xff]*$')
SKIP_FILE = re.compile(r'(^mp_|_mp\.ff$|^localized_mp_|^credits\.ff$)')  # multiplayer + end credits


def sp_files():
    return [os.path.basename(p) for p in sorted(glob.glob(os.path.join(bp.ZONE, '*.ff')))
            if not SKIP_FILE.search(os.path.basename(p))]


def entries(raw):
    """(english bytes, key bytes, start, end) for every real localize entry in a decompressed fastfile."""
    for m in PAT.finditer(raw):
        if TEXT_OK.match(m.group(1).decode('latin-1')):
            yield m


if __name__ == '__main__':
    allstr, key_files = {}, {}
    for name in sp_files():
        _, raw = bp.read_ff(bp.src(name))   # stops instead of reading Arabic files as English
        for m in entries(raw):
            k, v = m.group(2).decode(), m.group(1).decode('latin-1')
            allstr.setdefault(k, v)
            key_files.setdefault(k, []).append(name)
    os.makedirs(bp.OUT, exist_ok=True)
    json.dump(allstr, open(os.path.join(bp.OUT, 'strings.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
    json.dump(key_files, open(os.path.join(bp.OUT, 'key_files.json'), 'w'), indent=0)
    print('files with text:', sorted({f for fs in key_files.values() for f in fs}))
    print('unique keys', len(allstr), 'chars', sum(map(len, allstr.values())))
