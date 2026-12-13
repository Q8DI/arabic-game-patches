"""Subtitles and objective lines carry a bright GREEN speaker/objective colour: find frames with green text, crop the region around it,
dedupe by position/time, write contact sheets out/rec/sheets3/.  usage: scan_video3.py <video.mp4>"""
import os, sys, subprocess
import numpy as np
from PIL import Image, ImageDraw

W, H = 1720, 996
video = sys.argv[1]
out = os.path.join(os.path.dirname(video), 'sheets3')
os.makedirs(out, exist_ok=True)
proc = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', video, '-vf', 'fps=2', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE)
size = W * H * 3
items, lastkey, n = [], None, 0
while True:
    buf = proc.stdout.read(size)
    if len(buf) < size:
        break
    sec = n / 2; n += 1
    f = np.frombuffer(buf, np.uint8).reshape(H, W, 3).astype(np.int16)
    r, g, b = f[..., 0], f[..., 1], f[..., 2]
    mask = (g >= 225) & (r <= 205) & (b <= 205) & (g - r >= 40)
    mask[:60] = False                         # window title bar
    ys, xs = np.nonzero(mask)
    if len(ys) < 120:
        lastkey = None
        continue
    cy, cx = int(np.median(ys)), int(np.median(xs))
    # text block: crop 1000 x 150 around the green name tag (tag is at the right end of line 1 of a subtitle)
    y0, y1 = max(60, cy - 40), min(H, cy + 110)
    x0, x1 = max(0, cx - 900), min(W, cx + 160)
    key = (cy // 40, cx // 120)
    if key != lastkey:
        items.append((sec, Image.fromarray(f[y0:y1, x0:x1].astype(np.uint8))))
    lastkey = key
proc.wait()
print('frames', n, 'green-text events', len(items))
for s in range(0, len(items), 8):
    chunk = items[s:s + 8]
    w = max(i.width for _, i in chunk)
    sheet = Image.new('RGB', (w, sum(i.height + 18 for _, i in chunk)), (20, 20, 20))
    d = ImageDraw.Draw(sheet); y = 0
    for sec, im in chunk:
        d.text((4, y + 2), f't={int(sec) // 60}:{int(sec) % 60:02d}', fill=(255, 220, 80))
        sheet.paste(im, (0, y + 16)); y += im.height + 18
    sheet.save(os.path.join(out, f'green_{s // 8 + 1:02d}.png'))
