"""Arabic patch for Call of Duty: World at War (Campaign + Zombies).

    python build_patch.py            build into out/ (does not touch the game)
    python build_patch.py install    build, back up originals, copy into the game
    python build_patch.py uninstall  put the original files back

How it works: the game's fonts only know Latin-1 letters. We draw Arabic letter
shapes into the font picture and give them the byte slots 0xA1-0xFF (accented
letters English text never uses). Translations (translations/*.json) are joined,
put in right-to-left order (arabic_text.visual) and written with those bytes,
never longer than the English, padded with invisible ^7 colour codes, so nothing
else inside a game file moves.
"""
import filecmp, glob, json, os, re, shutil, struct, sys, zlib, zipfile
from collections import Counter
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import dxt
from arabic_text import visual, wrap, FORMS, LAM_ALEF

GAME = r'C:\Program Files (x86)\Steam\steamapps\common\Call of Duty World at War'
ZONE = os.path.join(GAME, 'zone', 'english')
FONT_FF = 'code_post_gfx.ff'                        # font glyph tables live here
FONT_IWD = os.path.join(GAME, 'main', 'localized_english_iw00.iwd')
NEW_IWD = os.path.join(GAME, 'main', 'localized_english_iw07.iwd')  # loads after iw00, so it wins
ATLAS_FONTS = ['bigFont', 'smallFont', 'boldFont', 'normalFont', 'extraBigFont', 'objectiveFont']
KEEP_LATIN = {0xA9, 0xAE, 0xB0}                      # (c) (R) degree: still used by English text
SLOTS = [b for b in range(0xA1, 0x100) if b not in KEEP_LATIN]
TTF = r'C:\Windows\Fonts\tahomabd.ttf'
HERE = os.path.dirname(os.path.abspath(__file__))
BACKUP, OUT = os.path.join(HERE, 'backup'), os.path.join(HERE, 'out')
SP_FILE = re.compile(r'(^mp_|_mp\.ff$|^localized_mp_|^credits\.ff$)')
# text may not contain 0xFF: a run of more than 8 0xFF bytes means the entry starts later (else we'd overwrite its pointers)
ENTRY = re.compile(rb'\xff{8}([^\x00\xff]*)\x00([A-Z0-9_]{2,})\x00')


def read_ff(path):
    d = open(path, 'rb').read()
    assert d[:8] == b'IWffu100', 'not an unsigned WaW fastfile: ' + path
    return d[:12], bytearray(zlib.decompress(d[12:]))


def write_ff(path, head, raw):
    comp = zlib.compress(bytes(raw), 9)
    assert zlib.decompress(comp) == bytes(raw)
    open(path, 'wb').write(head + comp)


GLYPH = struct.Struct('<HbbBBBB4f')  # letter, x0, y0, dx, pixelWidth, pixelHeight, pad, s0 t0 s1 t1


def font_glyphs(raw, name):
    m = re.search(rb'fonts/' + name.encode() + rb'\x00', raw)
    count = struct.unpack('<i', raw[m.start() - 16:m.start() - 12])[0]
    return [(m.end() + GLYPH.size * i, list(GLYPH.unpack_from(raw, m.end() + GLYPH.size * i)))
            for i in range(count)]


def src(f):
    b = os.path.join(BACKUP, f)
    if os.path.exists(b):
        return b
    g, o = os.path.join(ZONE, f), os.path.join(OUT, f)
    # an Arabic game file must never be read or backed up as an original
    # with no backup at all, our font pack in the game also means "patched", even when out/ is gone or differs
    # (with backups, a file without one is a file the patch never changes)
    patched = os.path.exists(NEW_IWD) and not glob.glob(os.path.join(BACKUP, '*.ff'))
    if patched or (os.path.exists(g) and os.path.exists(o) and filecmp.cmp(g, o, shallow=False)):
        sys.exit(f'Stopped, nothing changed in the game: it looks Arabic and there is no English backup of {f}.\n'
                 'To build or install again, first use Steam "Verify integrity of game files",\n'
                 f'then delete this file if it is still there (Verify may keep it): {NEW_IWD}')
    return g


def copy_whole(source, backup):
    """A backup appears under its real name only when complete."""
    shutil.copy2(source, backup + '.tmp')
    os.replace(backup + '.tmp', backup)


# ---------- letter shapes -> byte slots ----------
FORM_INFO = {}  # presentation form -> (letter, form index)
for _ch, (_start, _n) in FORMS.items():
    for _i in range(_n):
        FORM_INFO[chr(_start + _i)] = (_ch, _i)
for _ch, _start in LAM_ALEF.items():
    FORM_INFO[chr(_start)] = ('ل' + _ch, 0); FORM_INFO[chr(_start + 1)] = ('ل' + _ch, 1)
FALLBACK = {0: [1, 3, 2], 1: [0, 3, 2], 2: [3, 0, 1], 3: [2, 1, 0]}


def assign_slots(texts):
    """Give the most used letter shapes their own byte; rarer shapes borrow a sibling shape of the same letter."""
    freq = Counter(c for t in texts for c in t if ord(c) >= 0x600)
    order = sorted(freq, key=lambda c: -freq[c])
    chosen, seen_letter = [], set()
    for c in order:                                  # pass 1: every letter gets its most common shape
        letter = FORM_INFO.get(c, (c, 0))[0]
        if letter not in seen_letter:
            seen_letter.add(letter); chosen.append(c)
    assert len(chosen) <= len(SLOTS), f'{len(chosen)} letters but only {len(SLOTS)} slots'
    for c in order:                                  # pass 2: fill the rest by frequency
        if len(chosen) == len(SLOTS):
            break
        if c not in chosen:
            chosen.append(c)
    slot_of = {c: SLOTS[i] for i, c in enumerate(chosen)}
    for c in order:                                  # shapes without a slot borrow a sibling's
        if c not in slot_of:
            letter, idx = FORM_INFO[c]
            sib = [k for k, v in FORM_INFO.items() if v[0] == letter]
            for j in FALLBACK[idx]:
                alt = next((k for k in sib if FORM_INFO[k][1] == j and k in chosen), None)
                if alt:
                    slot_of[c] = slot_of[alt]; break
    print(f'{len(freq)} letter shapes used, {len(chosen)} drawn, {len(freq) - len(chosen)} borrow a sibling shape')
    return chosen, slot_of


def load_translations():
    tr = {}
    for p in sorted(glob.glob(os.path.join(HERE, 'translations', 'batch_*.json'))):
        tr.update({k: v for k, v in json.load(open(p, encoding='utf-8')).items() if v})
    return tr


# ---------- font picture ----------
def build_font(raw, chosen, slot_of):
    iwi_src = os.path.join(BACKUP, 'gamefonts_pc.iwi')
    orig_iwi = open(iwi_src, 'rb').read() if os.path.exists(iwi_src) else \
        zipfile.ZipFile(FONT_IWD).read('images/gamefonts_pc.iwi')
    old = dxt.iwi_to_rgba(orig_iwi)[..., 3]
    W = old.shape[1]
    alpha = np.zeros_like(old)
    used = np.zeros(old.shape, bool)
    fonts = {n: font_glyphs(raw, n) for n in ATLAS_FONTS}
    for glyphs in fonts.values():                    # keep every glyph we are not replacing
        for _, g in glyphs:
            if g[0] in SLOTS or g[4] == 0:
                continue
            x0, y0 = int(round(g[7] * W)), int(round(g[8] * W))
            x1, y1 = int(round(g[9] * W)), int(round(g[10] * W))
            alpha[y0:y1, x0:x1] = old[y0:y1, x0:x1]
            used[max(y0 - 1, 0):y1 + 1, max(x0 - 1, 0):x1 + 1] = True

    def place(w, h):
        sat = np.pad(used.cumsum(0).cumsum(1), ((1, 0), (1, 0)))
        win = sat[h:, w:] - sat[:-h, w:] - sat[h:, :-w] + sat[:-h, :-w]
        ys, xs = np.nonzero(win == 0)
        assert len(ys), 'font picture is full'
        return ys[0], xs[0]

    drawn = {}  # (drawn size, char) -> x, y, w, h, left offset, top offset, advance

    def draw(size, c):
        if (size, c) not in drawn:
            tt = ImageFont.truetype(TTF, size)
            adv = tt.getlength(c)
            canvas = Image.new('L', (size * 4, size * 4))
            ox, base = size, size * 3
            ImageDraw.Draw(canvas).text((ox, base), c, font=tt, fill=255, anchor='ls')
            l, t, r, b = canvas.getbbox()
            l, r = min(l, ox), max(r, ox + int(round(adv)))
            img = np.array(canvas.crop((l, t, r, b)))
            h, w = img.shape
            y, x = place(w + 2, h + 2)
            y, x = y + 1, x + 1
            alpha[y:y + h, x:x + w] = img
            used[y - 1:y + h + 1, x - 1:x + w + 1] = True
            drawn[size, c] = (x, y, w, h, l - ox, t - base, adv)
        return drawn[size, c]

    # draw tallest shapes first so they pack well
    order = sorted(chosen, key=lambda c: (lambda b: b[1] - b[3])(ImageFont.truetype(TTF, 23).getbbox(c, anchor='ls')))
    for name, glyphs in fonts.items():
        by_letter = {g[0]: (off, g) for off, g in glyphs}
        cap = by_letter[ord('A')][1]
        baseline = cap[2] + cap[5]                   # y0 + height of 'A'
        size = 6                                     # Arabic size so alef is as tall as 'A'
        while (lambda b: b[3] - b[1])(ImageFont.truetype(TTF, size + 1).getbbox('\uFE8D', anchor='ls')) <= cap[5]:
            size += 1
        canon = 12 if size < 18 else 23              # fonts of similar size share one drawn copy (picture is small)
        f = size / canon                             # the game stretches the picture to pixelWidth x pixelHeight
        for c in order:
            off, g = by_letter[slot_of[c]]
            x, y, w, h, lo, to, adv = draw(canon, c)
            g[1:7] = [round(lo * f), baseline + round(to * f), round(adv * f), max(1, round(w * f)), max(1, round(h * f)), 0]
            g[7:11] = [x / W, y / W, (x + w) / W, (y + h) / W]
            GLYPH.pack_into(raw, off, *g)
        print(f'  {name}: Arabic size {size}px (drawn at {canon}px)')
    Image.fromarray(alpha).save(os.path.join(OUT, 'gamefonts_pc_preview.png'))
    open(os.path.join(OUT, 'gamefonts_pc.iwi'), 'wb').write(dxt.alpha_to_iwi(alpha, orig_iwi))
    if not os.path.exists(iwi_src):
        os.makedirs(BACKUP, exist_ok=True)
        open(iwi_src + '.tmp', 'wb').write(orig_iwi)
        os.replace(iwi_src + '.tmp', iwi_src)


# ---------- build ----------
def encode(tr):
    """-> (drawn shapes, shape -> byte, key -> bytes, key -> bytes without line splits)"""
    vis = {k: visual(wrap(v)) for k, v in tr.items()}
    plain = {k: visual(v) for k, v in tr.items()}   # unsplit fallback: splitting can add colour codes
    chosen, slot_of = assign_slots(list(vis.values()) + list(plain.values()))
    to_bytes = lambda s: bytes(slot_of.get(c, ord(c)) for c in s)
    return chosen, slot_of, {k: to_bytes(v) for k, v in vis.items()}, {k: to_bytes(v) for k, v in plain.items()}


def build():
    os.makedirs(OUT, exist_ok=True)
    tr = load_translations()
    chosen, slot_of, enc, enc_plain = encode(tr)

    files = [os.path.basename(p) for p in sorted(glob.glob(os.path.join(ZONE, '*.ff')))
             if not SP_FILE.search(os.path.basename(p))]
    if not files:  # else an empty build would overwrite the good one in out/
        sys.exit('Game files not found in ' + ZONE + '. Install the game in Steam first.')
    changed, done, too_long = [], set(), []
    for f in files:
        head, raw = read_ff(src(f))
        n = 0
        for m in list(ENTRY.finditer(raw)):
            key = m.group(2).decode()
            if key not in enc:
                continue
            eng, new = m.group(1), enc[key]
            if len(new) > len(eng):
                new = enc_plain[key]
            extra = len(eng) - len(new)
            if extra < 0:
                too_long.append(key); continue
            raw[m.start(1):m.end(1)] = new + b'^7' * (extra // 2) + b' ' * (extra % 2)
            done.add(key); n += 1
        if f == FONT_FF:
            build_font(raw, chosen, slot_of)
        if n or f == FONT_FF:
            write_ff(os.path.join(OUT, f), head, raw)
            changed.append(f)
            print(f'  {f}: {n} lines in Arabic')
    print(f'{len(done)}/{len(tr)} translated lines placed; kept English (too long after wrapping): {sorted(set(too_long))[:10]}')
    json.dump(changed, open(os.path.join(OUT, 'changed_files.json'), 'w'))
    return changed


def fresh():
    """True when out/ was built after the last change to any translation or script."""
    listing = os.path.join(OUT, 'changed_files.json')
    srcs = glob.glob(os.path.join(HERE, 'translations', '*.json')) + glob.glob(os.path.join(HERE, '*.py'))
    return os.path.exists(listing) and os.path.getmtime(listing) > max(map(os.path.getmtime, srcs))


def install():
    # nothing changed since the last build: skip the slow rebuild and only copy
    changed = json.load(open(os.path.join(OUT, 'changed_files.json'))) if fresh() else build()
    os.makedirs(BACKUP, exist_ok=True)
    for f in changed:  # back up originals before anything is copied in
        if not os.path.exists(os.path.join(BACKUP, f)):
            copy_whole(src(f), os.path.join(BACKUP, f))
    if os.path.exists(NEW_IWD) and 'images/gamefonts_pc.iwi' not in zipfile.ZipFile(NEW_IWD).namelist():
        sys.exit(f'{NEW_IWD} exists and is not ours; stopping')
    with zipfile.ZipFile(NEW_IWD, 'w', zipfile.ZIP_DEFLATED) as z:
        z.write(os.path.join(OUT, 'gamefonts_pc.iwi'), 'images/gamefonts_pc.iwi')
    for f in changed:
        shutil.copy2(os.path.join(OUT, f), os.path.join(ZONE, f))
    print('installed. Originals are in', BACKUP)


def uninstall():
    originals = glob.glob(os.path.join(BACKUP, '*.ff'))
    if not originals:  # removing the font pack alone would break the Arabic text
        sys.exit('Stopped, nothing changed: there is no English backup.\n'
                 'To get English back, use Steam "Verify integrity of game files",\n'
                 f'then delete this file if it is still there (Verify may keep it): {NEW_IWD}')
    for p in originals:
        shutil.copy2(p, os.path.join(ZONE, os.path.basename(p)))
    if os.path.exists(NEW_IWD):
        os.remove(NEW_IWD)
    print('original game files restored')


if __name__ == '__main__':
    {'install': install, 'uninstall': uninstall}.get(sys.argv[1] if len(sys.argv) > 1 else '', build)()
