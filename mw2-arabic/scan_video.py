"""Stream the recorded video at 1 frame/second, find frames that show text in 3 screen regions (subtitle, centre hint, top-left objective)
and write contact sheets (several crops + time stamp each) to out/rec/sheets/.  usage: scan_video.py <video.mp4>"""
import os, sys, subprocess
import numpy as np
from PIL import Image, ImageDraw

W, H = 1720, 996
REGIONS = {                     # name: (x0, y0, x1, y1) in the 1720x996 recording
    'sub': (330, 800, 1390, 960),
    'hint': (330, 260, 1390, 390),
    'obj': (0, 60, 620, 230),
}
video = sys.argv[1]
out = os.path.join(os.path.dirname(video), 'sheets')
os.makedirs(out, exist_ok=True)
cmd = ['ffmpeg', '-v', 'error', '-i', video, '-vf', 'fps=1', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-']
proc = subprocess.Popen(cmd, stdout=subprocess.PIPE)
size = W * H * 3
saved = {k: [] for k in REGIONS}
last = {k: None for k in REGIONS}
t = 0
while True:
    buf = proc.stdout.read(size)
    if len(buf) < size:
        break
    frame = np.frombuffer(buf, np.uint8).reshape(H, W, 3)
    for name, (x0, y0, x1, y1) in REGIONS.items():
        crop = frame[y0:y1, x0:x1]
        lum = crop.mean(axis=2)
        white = lum > 225
        dark_near = np.zeros_like(white)
        dark = lum < 70
        for dx, dy in ((2, 0), (-2, 0), (0, 2), (0, -2)):
            dark_near |= np.roll(dark, (dy, dx), axis=(0, 1))
        text = white & dark_near
        density = text.mean()
        if 0.004 < density < 0.12:
            small = np.asarray(Image.fromarray(text.astype(np.uint8) * 255).resize((106, 16)), dtype=np.float32) / 255
            if last[name] is None or np.abs(small - last[name]).mean() > 0.06:
                saved[name].append((t, Image.fromarray(crop.copy())))
                last[name] = small
    t += 1
proc.wait()
print('seconds scanned', t, {k: len(v) for k, v in saved.items()})
for name, items in saved.items():
    per = 7
    for s in range(0, len(items), per):
        chunk = items[s:s + per]
        w = max(i.width for _, i in chunk)
        sheet = Image.new('RGB', (w, sum(i.height + 18 for _, i in chunk)), (20, 20, 20))
        y = 0
        d = ImageDraw.Draw(sheet)
        for sec, im in chunk:
            d.text((4, y + 2), f'{name} t={sec // 60}:{sec % 60:02d}', fill=(255, 220, 80))
            sheet.paste(im, (0, y + 16)); y += im.height + 18
        sheet.save(os.path.join(out, f'{name}_{s // per + 1:02d}.png'))
