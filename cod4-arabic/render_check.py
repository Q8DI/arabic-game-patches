"""Draw lines exactly as the game would (bytes -> glyph table -> font picture), no game needed.
    python render_check.py <out.png> <font> <text> [<text> ...]      (needs out/code_post_gfx.ff and out/gamefonts_pc.iwi from a build)
"""
import os, sys
import numpy as np
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build_patch as b
import cod4dxt as dxt
from extract import read_ff


def render(raw, atlas, fontname, data):
    H, W = atlas.shape
    glyphs = {g[0]: g for _, g in b.font_glyphs(raw, fontname)}
    base = glyphs[ord('A')][2] + glyphs[ord('A')][5]
    x, pieces, top, bottom = 4, [], 0, 0
    for ch in data:
        g = glyphs.get(ch)
        if g is None:
            continue
        _, x0, y0, dx, pw, ph, _, s0, t0, s1, t1 = g
        if pw and ph:
            cut = atlas[int(round(t0 * H)):int(round(t1 * H)), int(round(s0 * W)):int(round(s1 * W))]
            img = Image.fromarray(cut).resize((pw, ph), Image.BILINEAR)
            pieces.append((x + x0, y0, img)); top = min(top, y0); bottom = max(bottom, y0 + ph)
        x += dx
    canvas = Image.new('L', (x + 8, bottom - top + 8), 0)
    for px, py, im in pieces:
        canvas.paste(im, (px, py - top + 4), im)
    return canvas


if __name__ == '__main__':
    out, font, texts = sys.argv[1], sys.argv[2], sys.argv[3:]
    _, raw = read_ff(os.path.join(b.OUT, 'code_post_gfx.ff'))
    atlas = dxt.iwi_to_rgba(open(os.path.join(b.OUT, 'gamefonts_pc.iwi'), 'rb').read())[..., 3]
    tr = b.load_translations()
    chosen, slot_of, _, _ = b.encode(tr)
    rows = []
    for t in texts:
        v = b.visual(t)
        data = bytes(slot_of.get(c, ord(c)) for c in v)
        rows.append(render(raw, atlas, font, data))
    w = max(r.width for r in rows); h = sum(r.height + 6 for r in rows)
    sheet = Image.new('L', (w, h), 0); y = 0
    for r in rows:
        sheet.paste(r, (0, y)); y += r.height + 6
    sheet = sheet.resize((sheet.width * 3, sheet.height * 3), Image.NEAREST)
    sheet.save(out)
    print('saved', out, sheet.size)
