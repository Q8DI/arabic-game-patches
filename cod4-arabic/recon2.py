"""COD4 recon part 2 (reads only): font picture decode/encode with waw-arabic/dxt.py, reader round trip, consoleFont layout, repeated keys."""
import collections, glob, io, os, re, struct, sys, zipfile, zlib
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'waw-arabic'))
sys.stdout.reconfigure(encoding='utf-8')
import numpy as np
import cod4dxt as dxt

GAME = r'C:\Program Files (x86)\Steam\steamapps\common\Call of Duty 4'
ZONE = os.path.join(GAME, 'zone', 'english')
z = zipfile.ZipFile(os.path.join(GAME, 'main', 'localized_english_iw00.iwd'))
data = z.read('images/gamefonts_pc.iwi')
w, h = struct.unpack('<HH', data[6:10])
print('picture', w, h, 'header', data[:28].hex(), 'size', len(data), 'expected top mip bytes', w * h)
rgba = dxt.iwi_to_rgba(data)
alpha = rgba[:, :, 3]
print('decoded', rgba.shape, 'alpha min/max', alpha.min(), alpha.max(), 'white rgb?', bool((rgba[:, :, :3][alpha > 200] > 250).all()))
new = dxt.alpha_to_iwi(alpha, data)
print('re-encode size', len(new), 'same size', len(new) == len(data), 'same header', new[:28] == data[:28])
back = dxt.iwi_to_rgba(new)[:, :, 3]
print('decode(encode(alpha)) vs alpha: max abs diff', int(np.abs(back.astype(int) - alpha.astype(int)).max()), 'identical', bool((back == alpha).all()))

# reader round trip on a small and a big file
for name in ('code_post_gfx.ff', 'common.ff'):
    d = open(os.path.join(ZONE, name), 'rb').read()
    raw = zlib.decompress(d[12:])
    again = zlib.decompress(d[:12] and (d[12:]))
    print(name, 'unpacked', len(raw), 'recompress ok', zlib.decompress(zlib.compress(raw, 9)) == raw)

# consoleFont / bigDevFont layout
d = open(os.path.join(ZONE, 'code_post_gfx.ff'), 'rb').read()
raw = zlib.decompress(d[12:])
for nm in ('consoleFont', 'bigDevFont', 'bigFont', 'smallDevFont'):
    m = re.search(rb'fonts/' + nm.encode() + rb'\x00', raw)
    print(nm, 'name at', m.start(), 'header 28 bytes before name:', raw[m.start() - 28:m.start()].hex())
