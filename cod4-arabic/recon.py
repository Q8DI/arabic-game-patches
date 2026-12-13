"""COD4 (2007) recon, reads only: fonts and glyph slots, English byte use, font picture, reader round trip, repeated keys."""
import collections, glob, os, re, struct, sys, zipfile, zlib
sys.stdout.reconfigure(encoding='utf-8')
GAME = r'C:\Program Files (x86)\Steam\steamapps\common\Call of Duty 4'
ZONE = os.path.join(GAME, 'zone', 'english')
ENTRY = re.compile(rb'\xff{8}([^\x00\xff]*)\x00([A-Z0-9_]{2,})\x00')
GLYPH = struct.Struct('<HbbBBBB4f')
MP_FILE = re.compile(r'(^mp_|_mp[._]|^localized_)')


def read_ff(path):
    d = open(path, 'rb').read()
    assert d[:8] == b'IWffu100'
    o = zlib.decompressobj(15)
    raw = bytearray(o.decompress(d[12:]))
    assert not o.unused_data
    return d[:12], raw


# 1. fonts
head, raw = read_ff(os.path.join(ZONE, 'code_post_gfx.ff'))
raw = bytes(raw)
names = [m.group(1).decode() for m in re.finditer(rb'fonts/(\w+)\x00', raw)]
print('1. fonts in code_post_gfx.ff:', names)
for m in re.finditer(rb'fonts/(\w+)\x00', raw):
    n = struct.unpack('<i', raw[m.start() - 16:m.start() - 12])[0]
    ok = 0 < n < 2000
    letters = []
    if ok:
        letters = [GLYPH.unpack_from(raw, m.end() + GLYPH.size * i)[0] for i in range(n)]
    hi = [hex(c) for c in letters if c >= 0x80]
    sortd = letters == sorted(letters)
    print(f'   {m.group(1).decode():14} count {n:5} sorted {sortd} first {hex(letters[0]) if letters else None} ascii-block {letters[:96] == list(range(0x20, 0x80))} codes>=0x80: {len(hi)} {hi[:12]}')

# English byte use in single-player files
use = collections.Counter()
keys = collections.defaultdict(set)
files = [p for p in sorted(glob.glob(os.path.join(ZONE, '*.ff'))) if not MP_FILE.search(os.path.basename(p))]
print('single-player files:', [os.path.basename(p) for p in files])
total = 0
for p in files:
    _, r = read_ff(p)
    for m in ENTRY.finditer(r):
        k, t = m.group(2).decode(), m.group(1)
        if '_' not in k or len(k) < 4:
            continue
        total += 1
        keys[k].add(t)
        for b in t:
            if b >= 0x80:
                use[b] += 1
print('entries', total, 'unique keys', len(keys), 'keys with 2+ different texts', sum(1 for v in keys.values() if len(v) > 1))
print('2. bytes >= 0x80 in English text:', sorted((hex(k), v) for k, v in use.items()))

# 3. font picture
for p in sorted(glob.glob(os.path.join(GAME, 'main', '*.iwd'))):
    z = zipfile.ZipFile(p)
    for i in z.infolist():
        if 'gamefonts' in i.filename.lower():
            data = z.read(i)
            print('3. font picture in', os.path.basename(p), i.filename, len(data), data[:8], data[:32].hex())

# 4. repeated keys
n = 0
for k, v in keys.items():
    if len(v) > 1 and n < 6:
        n += 1
        print('4.', k, [t[:50] for t in v])
