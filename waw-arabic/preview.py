"""Draw patched strings exactly like the game would (glyph table + font picture) -> out/preview.png

    python preview.py KEY1 KEY2 ...   (default: a few menu and subtitle keys)
"""
import os, re, sys
import numpy as np
from PIL import Image
import build_patch as bp, dxt

keys = sys.argv[1:] or ['MENU_SOLO_COOP_MENU', 'MENU_OPTIONS_CONTROLS_CAP', 'MENU_NAZI_ZOMBIES']
head, raw = bp.read_ff(os.path.join(bp.OUT, bp.FONT_FF))
atlas = dxt.iwi_to_rgba(open(os.path.join(bp.OUT, 'gamefonts_pc.iwi'), 'rb').read())[..., 3]
W = atlas.shape[1]
texts = {}
for f in ['ui.ff', 'common.ff', 'code_post_gfx.ff']:
    p = os.path.join(bp.OUT, f)
    if os.path.exists(p):
        r = bp.read_ff(p)[1]
        for k in keys:
            m = re.search(rb'\xff{8}([^\x00]*)\x00' + k.encode() + rb'\x00', r)
            if m and k not in texts:
                texts[k] = m.group(1)

glyphs = {g[0]: g for _, g in bp.font_glyphs(raw, 'normalFont')}
rows = []
for k in keys:
    for line in re.sub(rb'\^\d', b'', texts.get(k, k.encode())).split(b'\n'):
        canvas = np.zeros((44, 900), np.uint8)
        x, base = 10, 32
        for b in line:
            _, x0, y0, dx, pw, ph, _, s0, t0, s1, t1 = glyphs.get(b, glyphs[ord('?')])
            if pw and ph and 0 <= x + x0 and x + x0 + pw < 900:
                src = atlas[int(round(t0 * W)):int(round(t1 * W)), int(round(s0 * W)):int(round(s1 * W))]
                src = np.array(Image.fromarray(src).resize((pw, ph)))  # game stretches the rect to pw x ph
                ty, tx = base + y0, x + x0
                canvas[ty:ty + ph, tx:tx + pw] = np.maximum(canvas[ty:ty + ph, tx:tx + pw], src)
            x += dx
        rows.append(canvas)
    rows.append(np.full((4, 900), 60, np.uint8))
Image.fromarray(np.vstack(rows)).save(os.path.join(bp.OUT, 'preview.png'))
print('saved out/preview.png')
