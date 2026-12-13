"""Second try: text = very bright thin strokes (>=245) that stand out from a 7x7 blur by >= 45 in the region; sample 2 frames/second.
Saves crops of NEW text (region content changed) to out/rec/sheets/<region>_NN.png, 6 crops per sheet with time stamps."""
import os, sys, subprocess
import numpy as np
from PIL import Image, ImageDraw

W, H = 1720, 996
REGIONS = {'sub': (330, 790, 1390, 970), 'hint': (330, 250, 1390, 400), 'obj': (0, 55, 640, 240)}
video = sys.argv[1]
out = os.path.join(os.path.dirname(video), 'sheets')
os.makedirs(out, exist_ok=True)
proc = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', video, '-vf', 'fps=2', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE)
size = W * H * 3
saved = {k: [] for k in REGIONS}
last = {k: None for k in REGIONS}


def box_blur(a, r):
    k = 2 * r + 1
    p = np.pad(a, r, mode='edge')
    c = p.cumsum(0).cumsum(1)
    c = np.pad(c, ((1, 0), (1, 0)))
    return (c[k:, k:] - c[:-k, k:] - c[k:, :-k] + c[:-k, :-k]) / (k * k)


n = 0
while True:
    buf = proc.stdout.read(size)
    if len(buf) < size:
        break
    sec = n / 2
    n += 1
    frame = np.frombuffer(buf, np.uint8).reshape(H, W, 3)
    for name, (x0, y0, x1, y1) in REGIONS.items():
        crop = frame[y0:y1, x0:x1]
        lum = crop.mean(axis=2)
        mask = (lum >= 245) & (lum - box_blur(lum, 3) >= 45)
        density = mask.mean()
        if 0.003 < density < 0.15:
            small = np.asarray(Image.fromarray(mask.astype(np.uint8) * 255).resize((106, 18)), dtype=np.float32) / 255
            if last[name] is None or np.abs(small - last[name]).mean() > 0.05:
                saved[name].append((sec, Image.fromarray(crop.copy())))
            last[name] = small
        else:
            last[name] = None
proc.wait()
print('frames', n, {k: len(v) for k, v in saved.items()})
for name, items in saved.items():
    for s in range(0, len(items), 6):
        chunk = items[s:s + 6]
        w = max(i.width for _, i in chunk)
        sheet = Image.new('RGB', (w, sum(i.height + 18 for _, i in chunk)), (20, 20, 20))
        d = ImageDraw.Draw(sheet); y = 0
        for sec, im in chunk:
            d.text((4, y + 2), f'{name} t={int(sec) // 60}:{int(sec) % 60:02d}', fill=(255, 220, 80))
            sheet.paste(im, (0, y + 16)); y += im.height + 18
        sheet.save(os.path.join(out, f'{name}_{s // 6 + 1:02d}.png'))
