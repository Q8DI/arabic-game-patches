"""Arabic patch for GTA IV: The Complete Edition (main game + The Lost and Damned + The Ballad of Gay Tony).

    python arabize.py            build into out/ (does not touch the game)
    python arabize.py install    build, back up the originals, copy into the game
    python arabize.py uninstall  put the original files back

How it works: the game font is a picture with 208 cells (16 x 13) and fonts.dat says which letter code
each cell is. We draw Arabic letter shapes into the cells of accented letters (English never needs them)
and into empty cells, give them free codes, and write the translations (translations/*.json,
{English text: Arabic text}) joined and reversed (gta_text.visual) using those codes.
"""
import filecmp, glob, io, json, os, re, shutil, sys, zlib
from collections import Counter
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import gxt
from gta_text import visual, wrap, check
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'waw-arabic'))
import dxt                                    # noqa: E402  DXT5 picture code from the WaW patch
import build_patch as waw                     # noqa: E402  FORM_INFO / FALLBACK tables of the letter shapes

GAME = gxt.GAME
HERE = os.path.dirname(os.path.abspath(__file__))
BACKUP, OUT = os.path.join(HERE, 'backup'), os.path.join(HERE, 'out')
EPISODES = ['', 'TLAD', 'TBoGT']
TTF = r'C:\Windows\Fonts\tahomabd.ttf'
SIZE, COLS, ROWS, CELL_W = 1024, 16, 13, 64
NARROW = 0.85
SYS = 4096                                   # the pictures start after this many bytes inside a .wtd
# codes for Arabic shapes: not used by the cells we keep, and not 224-254 (if the game makes a text
# UPPERCASE it would turn those into 192-222 and show the wrong letter)
KEEP_CODES = {140, 153, 154, 156, 158, 163, 169, 172, 174, 176, 180}
CODES = [c for c in list(range(161, 224)) + list(range(128, 160)) if c not in KEEP_CODES]
N_SHAPES = 80                                 # 49 accented-letter cells + 31 empty cells in the main font


def assign_slots(texts):
    """Which letter shapes get their own cell, and which code every shape is written with.
    A letter has up to 4 shapes: alone, end (they look alike) and start, middle (they look alike).
    Every used letter first gets one shape of each look-alike pair, so a shape without a cell can
    always borrow its look-alike (WaW's rule let a word END borrow a MIDDLE shape, which looks cut)."""
    freq = Counter(c for t in texts for c in t if ord(c) >= 0x600)
    order = sorted(freq, key=lambda c: -freq[c])
    info = lambda c: waw.FORM_INFO.get(c, (c, 0))
    chosen, pairs = [], set()
    for c in order:
        pair = (info(c)[0], info(c)[1] // 2)
        if pair not in pairs:
            pairs.add(pair); chosen.append(c)
    assert len(chosen) <= N_SHAPES, f'{len(chosen)} shapes needed but only {N_SHAPES} cells'
    chosen += [c for c in order if c not in chosen][:N_SHAPES - len(chosen)]
    slot_of = {c: CODES[i] for i, c in enumerate(chosen)}
    for c in order:
        if c not in slot_of:
            letter, idx = info(c)
            slot_of[c] = next(slot_of[k] for j in waw.FALLBACK[idx] for k in chosen if info(k) == (letter, j))
    print(f'{len(freq)} letter shapes used, {len(chosen)} drawn, {len(freq) - len(chosen)} borrow a look-alike shape')
    return chosen, slot_of


def src(rel):
    b = os.path.join(BACKUP, rel)
    return b if os.path.exists(b) else os.path.join(GAME, rel)


def cell_box(i):
    r, c = divmod(i, COLS)
    y0 = round(r * SIZE / ROWS)
    return c * CELL_W, y0, y0 + SIZE // ROWS          # x0, y0, y1 (every cell 78 rows high)


# ---------- fonts.dat ----------
def font_section(dat, font_id):
    m = re.search(r'\[FONT_ID\]\s*\n\s*%d\b' % font_id, dat)
    end = dat.find('[FONT_ID]', m.end())
    return m.start(), (end if end > 0 else len(dat))


def numbers(sec, tag):
    body = re.search(r'\[%s\](.*?)\[/%s\]' % (tag, tag), sec, re.S).group(1)
    return [int(x) for line in body.splitlines() for x in line.split('#')[0].split()]


def set_numbers(sec, tag, vals):
    rows = '\n'.join(' '.join(f'{v:3}' for v in vals[i:i + 16]) for i in range(0, len(vals), 16))
    return re.sub(r'\[%s\].*?\[/%s\]' % (tag, tag), lambda _: f'[{tag}]\n{rows}\n[/{tag}]', sec, flags=re.S)


def set_range(sec, tag, a, b):
    return re.sub(r'(\[%s\]\s*\n)\s*\d+\s+\d+' % tag, lambda m: f'{m.group(1)}{a} {b}', sec)


# ---------- font picture ----------
def read_wtd(path):
    d = open(path, 'rb').read()
    assert d[:4] == b'RSC\x05', path
    return d[:12], bytearray(zlib.decompress(d[12:]))


def glyph_images(shapes):
    """Draw every shape as tall as the cell allows. -> {shape: picture}, row of the baseline inside a cell."""
    full = SIZE // ROWS
    cell_h = full - 6                                   # 3 rows of air above and below, or cells bleed into each other
    ref = ImageFont.truetype(TTF, 100)
    boxes = [ref.getbbox(c, anchor='ls') for c in shapes]
    up, down = -min(b[1] for b in boxes), max(b[3] for b in boxes)
    size = int(100 * cell_h / (up + down))
    tt = ImageFont.truetype(TTF, size)
    base = 3 + round(up * size / 100)                   # baseline row inside the cell
    out = {}
    for c in shapes:
        adv = round(tt.getlength(c))
        canvas = Image.new('L', (size * 4, full))
        ox = size
        ImageDraw.Draw(canvas).text((ox, base), c, font=tt, fill=255, anchor='ls')
        l, _, r, _ = canvas.getbbox()
        img = canvas.crop((min(l, ox), 0, max(r, ox + adv), full))
        # the game font is a narrow one: make Arabic 15% narrower too, and squeeze what is still wider than a cell
        img = img.resize((max(2, min(round(img.width * NARROW), CELL_W - 4)), full), Image.LANCZOS)
        out[c] = np.array(img)
    return out, size


def build_font(dat, wtd_rel, tex, font_id, chosen, slot_of, move_subfont):
    """Put the Arabic shapes into font `font_id` (picture number `tex` in the .wtd). Returns new fonts.dat text."""
    a, b = font_section(dat, font_id)
    sec = dat[a:b]
    fmap, prop = numbers(sec, 'MAP'), numbers(sec, 'PROP')
    fmap += [32] * (208 - len(fmap)); prop += [0] * (208 - len(prop))
    rng = lambda tag: [int(x) for x in re.search(r'\[%s\]\s*\n\s*(\d+)\s+(\d+)' % tag, sec).groups()]
    main, sub1, common = rng('MAINFONT'), rng('SUBFONT_1'), rng('COMMON_FONT')
    head, raw = read_wtd(src(wtd_rel))
    px = raw[SYS + tex * SIZE * SIZE: SYS + (tex + 1) * SIZE * SIZE]
    old = np.array(Image.open(io.BytesIO(dxt.dds_header(SIZE, SIZE) + bytes(px))).convert('RGBA'))[..., 3]
    new = old.copy()

    def cell(arr, i):
        x, y0, y1 = cell_box(i)
        return arr[y0:y1, x:x + CELL_W]

    def wipe(i):                                         # the whole cell, with the spare row before the next one
        x, y0, _ = cell_box(i)
        new[y0:round((i // COLS + 1) * SIZE / ROWS), x:x + CELL_W] = 0

    accented = [i for i in range(*main) if fmap[i] > 160 and fmap[i] not in KEEP_CODES]
    if move_subfont:
        new[:] = 0
        # this font has no empty cells: drop the accented capitals of subfont 1 and slide the rest of the
        # cells up, so the main font gets one unbroken run of cells for Arabic
        keep = [i for i in range(main[1], 207) if fmap[i] not in (32, 140, 156)        # 140/156 = oe ligatures
                and not (sub1[0] <= i < sub1[1] and fmap[i] > 160)]
        first = accented[0]
        order = list(range(first)) + [None] * N_SHAPES + keep
        assert len(order) <= 207, 'not enough cells in font %d' % font_id
        order += [None] * (207 - len(order)) + [207]
        pos = {s: dst for dst, s in enumerate(order) if s is not None}
        new_start = lambda old_start: min(pos[i] for i in keep + [207] if i >= old_start)
        fmap2, prop2 = [32] * 208, [0] * 208
        for dst, s in enumerate(order):
            cell(new, dst)[:] = cell(old, s) if s is not None else 0
            if s is not None:
                fmap2[dst], prop2[dst] = fmap[s], prop[s]
        fmap, prop = fmap2, prop2
        free = list(range(first, first + N_SHAPES))
        sec = set_range(sec, 'MAINFONT', 0, first + N_SHAPES)
        sec = set_range(sec, 'SUBFONT_1', new_start(sub1[0]), 1 + max(pos[i] for i in keep if i < sub1[1]))
        sec = set_range(sec, 'COMMON_FONT', new_start(common[0]), 208)
    else:
        empty = [i for i in range(*common) if fmap[i] == 32 and i != 207 and not cell(old, i).any()]
        free = accented + empty
    assert len(free) >= len(chosen), f'font {font_id}: {len(free)} free cells for {len(chosen)} shapes'
    imgs, size = glyph_images(chosen)
    for i, c in zip(free, chosen):
        img = imgs[c]
        wipe(i)
        cell(new, i)[:, :img.shape[1]] = img
        fmap[i] = slot_of[c]
        prop[i] = 32 - max(1, img.shape[1] // 2)        # width in half pixels; rounding down lets joined letters touch
    for i in free[len(chosen):]:
        wipe(i); fmap[i] = 32
    # write back only the 4x4 blocks that changed (some other cells are coloured: keep their bytes as they are)
    for by, bx in zip(*np.nonzero((new != old).reshape(SIZE // 4, 4, SIZE // 4, 4).any((1, 3)))):
        off = (by * (SIZE // 4) + bx) * 16
        px[off:off + 16] = dxt.encode_alpha_block(new[by * 4:by * 4 + 4, bx * 4:bx * 4 + 4].reshape(16)) + dxt.WHITE_COLOR
    raw[SYS + tex * SIZE * SIZE: SYS + (tex + 1) * SIZE * SIZE] = px
    out = os.path.join(OUT, wtd_rel)
    os.makedirs(os.path.dirname(out), exist_ok=True)
    open(out, 'wb').write(head + zlib.compress(bytes(raw), 9))
    Image.fromarray(new).save(os.path.join(OUT, f'preview_{wtd_rel.replace(os.sep, "_")}_font{font_id}.png'))
    sec = set_numbers(set_numbers(sec, 'MAP', fmap), 'PROP', prop)
    print(f'  {wtd_rel} font {font_id}: {len(chosen)} Arabic shapes, drawn at {size}px')
    return dat[:a] + sec + dat[b:]


# ---------- names that must stay English ----------
# The area and street names in the bottom-right corner are drawn with a font that has no Arabic letters
# (translated, they showed up as stray accented capitals: seen in the game).
STREET = re.compile(r"[A-Z][A-Za-z'. -]{2,34} (St|Ave|Road|Drive|Boulevard|Lane|Place|Bridge|Tunnel|Expressway|Parkway|Turnpike|Square|Court|Terrace)")


# loading screens and car names are drawn with that same font (matched against the play-test pictures)
KEEP_TEXT = {'LOADING...', 'Loading', 'Loading -', "Roman's Taxi"}


def key_hash(label):
    """The number a .gxt stores instead of a text label (Jenkins one-at-a-time hash of the lowercase label)."""
    h = 0
    for c in label.lower().encode():
        h = (h + c) & 0xFFFFFFFF; h = (h + (h << 10)) & 0xFFFFFFFF; h ^= h >> 6
    h = (h + (h << 3)) & 0xFFFFFFFF; h ^= h >> 11
    return (h + (h << 15)) & 0xFFFFFFFF


def english_only(main_rows):
    """Hashes of the main game's MAIN entries that are area names (listed in info.zon) or street names."""
    areas = set()
    for line in open(os.path.join(GAME, 'common', 'data', 'info.zon'), encoding='latin-1'):
        parts = [x.strip() for x in line.split('#')[0].split(',')]
        if len(parts) >= 10:
            areas.add(key_hash(parts[-1]))
    found = areas & {h for h, _ in main_rows}
    assert len(found) >= 70, f'only {len(found)} area names matched info.zon'
    return found | {h for h, text in main_rows if STREET.fullmatch(text)}


# ---------- safety ----------
def looks_arabic(gxt_path):
    """Our Arabic files use these letter codes in over half of all lines; English ones in almost none."""
    codes = set(CODES)
    rows = [t for table in gxt.read(gxt_path).values() for _, t in table]
    return sum(sum(ord(c) in codes for c in t) >= 2 for t in rows) > len(rows) * 0.05


def check_originals():
    """Stop unless every original that build() reads is really this game version's English file."""
    # shortcut: one text file speaks for its episode; an update that changes only fonts while the text stays Arabic is missed
    for ep in EPISODES:
        text = os.path.join(GAME, ep, 'common', 'text', 'american.gxt')
        if not os.path.exists(text):
            sys.exit('Game files not found: ' + text + '. Install the game in Steam first.')
        arabic = looks_arabic(text)
        for rel in (os.path.join(ep, 'common', 'text', 'american.gxt'), os.path.join(ep, 'common', 'data', 'fonts.dat'),
                    os.path.join(ep, 'pc', 'textures', 'fonts.wtd'), os.path.join(ep, 'pc', 'textures', 'fonts_streamed_1.wtd')):
            game, backup = os.path.join(GAME, rel), os.path.join(BACKUP, rel)
            if not os.path.exists(game):
                continue                     # an episode without its own streamed font
            if arabic and not os.path.exists(backup):
                sys.exit(f'Stopped, nothing changed in the game: it is Arabic and there is no English backup of {rel}.\n'
                         'First use Steam "Verify integrity of game files".')
            if not arabic and os.path.exists(backup) and not filecmp.cmp(game, backup, shallow=False):
                sys.exit(f'Stopped, nothing changed in the game: {rel} is not the same as the backup (game update?).\n'
                         f'First use Steam "Verify integrity of game files", then delete the old backup folder: {BACKUP}')


# ---------- build ----------
def load_translations():
    """{English: Arabic}. A file translations/batch_NNN.json is {id: Arabic}; batches/batch_NNN.json has {id: English}."""
    tr = {}
    for p in sorted(glob.glob(os.path.join(HERE, 'translations', '*.json'))):
        ar = json.load(open(p, encoding='utf-8'))
        ids = os.path.join(HERE, 'batches', os.path.basename(p))
        en = json.load(open(ids, encoding='utf-8')) if os.path.exists(ids) else {k: k for k in ar}
        tr.update({en[k]: v for k, v in ar.items() if v and k in en})
    return tr


def build():
    check_originals()
    tr = load_translations()
    bad = {k: check(k, v) for k, v in tr.items() if check(k, v)}
    assert not bad, f'{len(bad)} translations have problems, e.g. {list(bad.items())[:3]}'
    vis = {k: visual(wrap(v)) for k, v in tr.items()}
    chosen, slot_of = assign_slots(list(vis.values()))
    enc = {k: ''.join(chr(slot_of[c]) if c in slot_of else c for c in v) for k, v in vis.items()}
    assert all(ord(c) < 256 for v in enc.values() for c in v), 'a letter has no cell in the font'
    changed = []
    for ep in EPISODES:
        rel = os.path.join(ep, 'common', 'text', 'american.gxt')
        if not os.path.exists(src(rel)):   # else an empty build would overwrite the good one in out/
            sys.exit('Game files not found: ' + src(rel) + '. Install the game in Steam first.')
        tables = gxt.read(src(rel))
        if not ep:
            keep = english_only(tables['MAIN'])
        n = total = 0
        for name, rows in tables.items():
            for j, (h, text) in enumerate(rows):
                total += 1
                if text in enc and not (name == 'MAIN' and (h in keep or text in KEEP_TEXT)):
                    rows[j] = (h, enc[text]); n += 1
        os.makedirs(os.path.dirname(os.path.join(OUT, rel)), exist_ok=True)
        gxt.write(os.path.join(OUT, rel), tables)
        assert gxt.read(os.path.join(OUT, rel)) == tables
        print(f'  {rel}: {n} of {total} lines in Arabic ({100 * n // total}%)')
        changed.append(rel)

        dat_rel = os.path.join(ep, 'common', 'data', 'fonts.dat')
        dat = open(src(dat_rel), encoding='latin-1').read()
        fonts_rel = os.path.join(ep, 'pc', 'textures', 'fonts.wtd')
        dat = build_font(dat, fonts_rel, 0, 0, chosen, slot_of, move_subfont=False)
        changed.append(fonts_rel)
        streamed = os.path.join(ep, 'pc', 'textures', 'fonts_streamed_1.wtd')
        # an episode without its own streamed font uses the main game's picture, so its fonts.dat must match it
        streamed_src = streamed if os.path.exists(src(streamed)) else os.path.join('pc', 'textures', 'fonts_streamed_1.wtd')
        dat = build_font(dat, streamed_src, 0, 3, chosen, slot_of, move_subfont=True)
        if streamed_src == streamed:
            changed.append(streamed)
        os.makedirs(os.path.dirname(os.path.join(OUT, dat_rel)), exist_ok=True)
        open(os.path.join(OUT, dat_rel), 'w', encoding='latin-1', newline='').write(dat)
        changed.append(dat_rel)
    json.dump(changed, open(os.path.join(OUT, 'changed_files.json'), 'w'))
    return changed


def install():
    changed = build()
    for rel in changed:                      # back up originals before anything is copied in
        b = os.path.join(BACKUP, rel)
        if not os.path.exists(b):
            os.makedirs(os.path.dirname(b), exist_ok=True)
            shutil.copy2(os.path.join(GAME, rel), b + '.tmp')
            os.replace(b + '.tmp', b)       # a half-written copy never counts as a backup
    for rel in changed:
        shutil.copy2(os.path.join(OUT, rel), os.path.join(GAME, rel))
    print('installed. Originals are in', BACKUP)


def uninstall():
    files = [b for b in glob.glob(os.path.join(BACKUP, '**', '*.*'), recursive=True) if not b.endswith('.tmp')]
    if not files:
        sys.exit('Stopped, nothing changed: there is no English backup.\n'
                 'To get English back, use Steam "Verify integrity of game files".')
    for b in files:
        shutil.copy2(b, os.path.join(GAME, os.path.relpath(b, BACKUP)))
    print('original game files restored')


if __name__ == '__main__':
    {'install': install, 'uninstall': uninstall}.get(sys.argv[1] if len(sys.argv) > 1 else '', build)()
