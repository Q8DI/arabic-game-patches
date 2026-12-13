"""Arabic patch for Call of Duty: Modern Warfare 2 (2009), single player + Spec Ops. Same method as waw-arabic.

    python build_patch.py [--only a.ff,b.ff]            build into out/ (does not touch the game)
    python build_patch.py install [--only a.ff,b.ff]    build, back up originals, copy into the game
    python build_patch.py uninstall                     put the original files back

Arabic letter shapes are drawn into the font picture and get byte slots 0xA1-0xFF; text is joined + reversed
(arabic_text.visual) and written in place, never longer than the English (padded with invisible ^7).
Originals are backed up OUTSIDE the project (BACKUP below). Multiplayer files are never touched.
"""
import filecmp, glob, json, os, re, shutil, struct, sys, zipfile, zlib
from collections import Counter
import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, '..', 'waw-arabic'))
import mw2dxt as dxt  # noqa: E402
from arabic_text import visual, wrap, FORMS, LAM_ALEF  # noqa: E402
from extract import read_ff, GAME, ZONE, MP_FILE, ENTRY, HEAD  # noqa: E402

FONT_FF = 'code_post_gfx.ff'                        # font glyph tables AND the menu strings live here
FONT_IWD = os.path.join(GAME, 'main', 'localized_english_iw00.iwd')
NEW_IWD = os.path.join(GAME, 'main', 'localized_english_iw05.iwd')  # next free name, loads after iw00..iw04
ATLAS_FONTS = ['bigFont', 'smallFont', 'boldFont', 'normalFont', 'extraBigFont', 'objectiveFont', 'hudBigFont', 'hudSmallFont']
KEEP_LATIN = {0xA9, 0xAE}                            # (c) (R): English text still uses them (0xB0 and ~ appear in no entry: free, asciiuse.py/latinuse.py)
EXTRA_SLOTS = [0x7E]                                 # ~ : never appears in any localize entry of the 49 files
NOT_IN_OBJECTIVE_FONT = set()                        # grow_fonts() now adds every missing slot glyph to every font, objectiveFont included
C1_SLOTS = list(range(0x80, 0xA0))                   # 32 more byte values: only English use is a dash/TM inside lines that are translated (c1check.py)
# 93 (0xA1-0xFF) + ~ + 32 (0x80-0x9F) = 126 slots = every one of the 126 Arabic shapes gets its OWN exact glyph
SLOTS = [b for b in range(0xA1, 0x100) if b not in KEEP_LATIN] + EXTRA_SLOTS + C1_SLOTS
if 0xB0 not in SLOTS:
    raise SystemExit('slot table broken')
TTF = r'C:\Windows\Fonts\tahomabd.ttf'
BACKUP = os.path.join(os.path.expanduser('~'), 'mw2-arabic-backup')         # outside the project and the scratch folder, on purpose
OUT = os.path.join(HERE, 'out')
GLYPH = struct.Struct('<HbbBBBB4f')  # letter, x0, y0, dx, pixelWidth, pixelHeight, pad, s0 t0 s1 t1


def write_ff(path, head, raw):
    comp = zlib.compress(bytes(raw), 9)
    assert zlib.decompress(comp) == bytes(raw) and head[:8] == b'IWffu100' and len(head) == HEAD
    open(path, 'wb').write(head + comp)


def font_glyphs(raw, name):
    m = re.search(rb'fonts/' + name.encode() + rb'\x00', raw)
    count = struct.unpack('<i', raw[m.start() - 28:m.start() - 24])[0]
    assert 100 < count < 400, (name, count)
    return [(m.end() + GLYPH.size * i, list(GLYPH.unpack_from(raw, m.end() + GLYPH.size * i)))
            for i in range(count)]


def _name_at(raw, name):
    m = re.search(rb'fonts/' + name.encode() + rb'\x00', raw)
    return m.start(), m.end()


def _count(raw, name):
    return struct.unpack_from('<i', raw, _name_at(raw, name)[0] - 28)[0]


def _set_count(raw, name, n):
    struct.pack_into('<i', raw, _name_at(raw, name)[0] - 28, n)


def _dev_array(raw, name, next_name):
    """Glyph array of a font whose array does not start right after its name: it ends 40 bytes before the next font's name."""
    a = _name_at(raw, next_name)[0] - 40 - _count(raw, name) * GLYPH.size
    first = struct.unpack_from('<H', raw, a)[0]
    assert first == 0x20, (name, hex(first))
    return a


def _cut_tail(raw, name, next_name, keep, nbytes):
    """Remove the last nbytes of the glyph array of an unused developer font (keeps its first `keep` glyphs = ASCII)."""
    a, c, take = _dev_array(raw, name, next_name), _count(raw, name), nbytes // GLYPH.size
    assert nbytes % GLYPH.size == 0 and c - take >= keep, (name, c, take)
    del raw[a + (c - take) * GLYPH.size:a + c * GLYPH.size]
    _set_count(raw, name, c - take)


def grow_fonts(raw):
    """Give every font a glyph for every slot byte (the 32 bytes 0x80-0x9F that 5 fonts lack, objectiveFont's 7 gaps).
    The room comes from glyphs of fonts the game never draws in single player (consoleFont / bigDevFont: unused tails), so the
    unpacked size stays EXACTLY the same and nothing after the fonts moves (zone pointers stay valid). Checked by asserts."""
    total0 = len(raw)
    need = {n: sorted(c for c in SLOTS if c not in {g[0] for _, g in font_glyphs(raw, n)}) for n in ATLAS_FONTS}
    nbytes = sum(len(v) for v in need.values()) * GLYPH.size
    from_console = min(nbytes, (_count(raw, 'consoleFont') - 96) * GLYPH.size)
    _cut_tail(raw, 'consoleFont', 'bigDevFont', 96, from_console)
    if nbytes > from_console:
        _cut_tail(raw, 'bigDevFont', 'bigFont', 80, nbytes - from_console)
    for n in ATLAS_FONTS:
        if not need[n]:                                 # boldFont/hudBigFont/hudSmallFont already hold every slot byte (their table is not sorted: leave it)
            continue
        ents = font_glyphs(raw, n)
        assert [g[0] for _, g in ents] == sorted(g[0] for _, g in ents), n
        glyphs = [g for _, g in ents] + [[c, 0, 0, 0, 0, 0, 0, 0.0, 0.0, 0.0, 0.0] for c in need[n]]
        glyphs.sort(key=lambda g: g[0])
        assert [g[0] for g in glyphs[:96]] == list(range(0x20, 0x80)), n    # first 96 stay the direct-indexed ASCII block
        assert len({g[0] for g in glyphs}) == len(glyphs), n
        raw[ents[0][0]:ents[0][0] + len(ents) * GLYPH.size] = b''.join(GLYPH.pack(*g) for g in glyphs)
        _set_count(raw, n, len(glyphs))
    assert len(raw) == total0, f'unpacked size changed by {len(raw) - total0}'
    print(f'  fonts grown: {nbytes // GLYPH.size} glyphs added, taken from unused developer-font tails; size unchanged')


def src(f):
    b = os.path.join(BACKUP, f)
    if os.path.exists(b):
        return b
    g, o = os.path.join(ZONE, f), os.path.join(OUT, f)
    patched = os.path.exists(NEW_IWD) and not glob.glob(os.path.join(BACKUP, '*.ff'))  # our font pack and no backup: the game is Arabic
    if patched or (os.path.exists(o) and filecmp.cmp(g, o, shallow=False)):  # an Arabic file is never used as the original
        sys.exit(f'Stopped: {f} in the game looks Arabic and there is no English backup. '
                 f'Use Steam Verify first, then delete {NEW_IWD} if it is still there.')
    return g


def copy_whole(source, backup):
    """A backup appears under its real name only when complete and verified."""
    os.makedirs(os.path.dirname(backup), exist_ok=True)
    shutil.copy2(source, backup + '.tmp')
    assert os.path.getsize(source) == os.path.getsize(backup + '.tmp'), 'backup copy has the wrong size'
    os.replace(backup + '.tmp', backup)


# ---------- letter shapes -> byte slots ----------
FORM_INFO = {}  # presentation form -> (letter, form index)
for _ch, (_start, _n) in FORMS.items():
    for _i in range(_n):
        FORM_INFO[chr(_start + _i)] = (_ch, _i)
for _ch, _start in LAM_ALEF.items():
    FORM_INFO[chr(_start)] = ('ل' + _ch, 0); FORM_INFO[chr(_start + 1)] = ('ل' + _ch, 1)
FALLBACK = {0: [1, 3, 2], 1: [0, 3, 2], 2: [3, 0, 1], 3: [2, 1, 0]}


def _shape_bitmap(c, cache={}):
    if c not in cache:
        im = Image.new('L', (160, 160), 0)
        ImageDraw.Draw(im).text((40, 110), c, font=ImageFont.truetype(TTF, 48), fill=255, anchor='ls')
        cache[c] = np.array(im) > 100
    return cache[c]


def _look_cost(c, s):
    """How wrong it looks when shape c is drawn as shape s (same letter): ink that differs, relative to the ink."""
    a, b = _shape_bitmap(c), _shape_bitmap(s)
    return float((a ^ b).sum()) / max(1, int(max(a.sum(), b.sum())))


OBJECTIVE_KEY = re.compile(r'OBJ|OBJECTIVE')
EXTRA_JSON = os.path.join(HERE, 'translations_extra.json')   # {English text: Arabic} for texts without a localize key
EXTRA_PREFIX = 'EXTRA::'
EXTRA_FILE = 'common.ff'


def assign_slots(texts, obj_texts=()):
    """Pick which shapes get their own byte. Every other shape is drawn as the sibling shape of the SAME letter that
    looks most like it. Cost of a borrow = occurrences x picture difference; we drop, one by one, the shape whose
    removal costs least, until the shapes fit the slots. An end shape (isolated/final) never borrows an initial or
    medial one, and punctuation never borrows (that is what drew thaa/khaa wrongly before)."""
    freq = Counter(c for t in texts for c in t if ord(c) >= 0x600)
    order = sorted(freq, key=lambda c: -freq[c])
    marks = [c for c in order if c not in FORM_INFO]
    sibs = {c: [k for k in freq if k in FORM_INFO and FORM_INFO[k][0] == FORM_INFO[c][0]] for c in order if c in FORM_INFO}
    INF = float('inf')

    def borrow(c, s):
        if c == s:
            return 0.0
        if FORM_INFO[c][1] != FORM_INFO[s][1] and not (FORM_INFO[c][1] < 2 and FORM_INFO[s][1] < 2):
            return INF   # initial and medial never borrow each other: a missing join gap breaks a word more than an extra tick
        return freq[c] * _look_cost(c, s)

    drawn = set(order)
    def best_cost(c, pool):
        return min((borrow(c, s) for s in sibs[c] if s in pool), default=INF)
    while len(drawn) > len(SLOTS):
        pick, pick_delta = None, INF
        for d in order:
            if d not in drawn or d not in FORM_INFO:
                continue
            rest = drawn - {d}
            delta = sum(best_cost(c, rest) - best_cost(c, drawn) for c in sibs[d] if c in drawn or c == d)
            if delta < pick_delta:
                pick, pick_delta = d, delta
        assert pick is not None and pick_delta < INF, 'cannot fit the letter shapes into the slots'
        drawn.discard(pick)
    objfreq = Counter(c for t in obj_texts for c in t)
    # walk `order`, not the set `drawn`: a set of str iterates in a different order every run, so equal-count letters got different slots each build
    letters = sorted((c for c in order if c in drawn and c in FORM_INFO), key=lambda c: (objfreq[c], freq[c]))
    tail = letters[:len(NOT_IN_OBJECTIVE_FONT)]         # these get the slots objectiveFont lacks: shapes no objective/hint line needs
    chosen = sorted((c for c in order if c in drawn and c not in tail), key=lambda c: -freq[c]) + sorted(tail, key=lambda c: -freq[c])
    print('blank in objectiveFont:', [(hex(ord(c)), freq[c], objfreq[c]) for c in tail])
    slot_of = {c: SLOTS[i] for i, c in enumerate(chosen)}
    cost = 0.0
    for c in order:
        if c not in slot_of:
            s = min((s for s in sibs[c] if s in drawn), key=lambda s: borrow(c, s))
            slot_of[c] = slot_of[s]
            cost += borrow(c, s)
    print(f'{len(freq)} letter shapes used, {len(chosen)} drawn, {len(freq) - len(chosen)} borrow a sibling shape (look cost {cost:.0f})')
    return chosen, slot_of


def load_translations():
    tr = {}
    pattern = 'batch_*.json' if glob.glob(os.path.join(HERE, 'translations', 'batch_*.json')) else '*.json'  # proof.json only until batches exist
    for p in sorted(glob.glob(os.path.join(HERE, 'translations', pattern))):
        tr.update({k: v for k, v in json.load(open(p, encoding='utf-8')).items() if v})
    for eng, ar in json.load(open(EXTRA_JSON, encoding='utf-8')).items():   # un-keyed Spec Ops table texts of common.ff
        tr[EXTRA_PREFIX + eng] = ar
    return tr


# ---------- font picture ----------
def build_font(raw, chosen, slot_of):
    iwi_src = os.path.join(BACKUP, 'gamefonts_pc.iwi')
    orig_iwi = open(iwi_src, 'rb').read() if os.path.exists(iwi_src) else \
        zipfile.ZipFile(FONT_IWD).read('images/gamefonts_pc.iwi')
    old = dxt.iwi_to_rgba(orig_iwi)[..., 3]
    H, W = old.shape  # not square in MW2 (512 x 1104)
    alpha = np.zeros_like(old)
    used = np.zeros(old.shape, bool)
    fonts = {n: font_glyphs(raw, n) for n in ATLAS_FONTS}
    for glyphs in fonts.values():                    # keep every glyph we are not replacing
        for _, g in glyphs:
            if g[0] in SLOTS or g[4] == 0:
                continue
            x0, y0 = int(round(g[7] * W)), int(round(g[8] * H))
            x1, y1 = int(round(g[9] * W)), int(round(g[10] * H))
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

    order = sorted(chosen, key=lambda c: (lambda b: b[1] - b[3])(ImageFont.truetype(TTF, 23).getbbox(c, anchor='ls')))
    for name, glyphs in fonts.items():
        by_letter = {g[0]: (off, g) for off, g in glyphs}
        cap = by_letter[ord('A')][1]
        baseline = cap[2] + cap[5]                   # y0 + height of 'A'
        size = 6                                     # Arabic size so alef is as tall as 'A'
        while (lambda b: b[3] - b[1])(ImageFont.truetype(TTF, size + 1).getbbox('\uFE8D', anchor='ls')) <= cap[5]:
            size += 1
        canon = 12 if size < 18 else 23 if size < 30 else 40  # fonts of similar size share one drawn copy
        f = size / canon                             # the game stretches the picture to pixelWidth x pixelHeight
        for c in order:
            if slot_of[c] not in by_letter:   # this font has no glyph for that byte (objectiveFont): rare shape stays blank there
                continue
            off, g = by_letter[slot_of[c]]
            x, y, w, h, lo, to, adv = draw(canon, c)
            g[1:7] = [round(lo * f), baseline + round(to * f), round(adv * f), max(1, round(w * f)), max(1, round(h * f)), 0]
            g[7:11] = [x / W, y / H, (x + w) / W, (y + h) / H]
            GLYPH.pack_into(raw, off, *g)
        print(f'  {name}: Arabic size {size}px (drawn at {canon}px)')
    os.makedirs(OUT, exist_ok=True)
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
    obj = [v for k, v in list(vis.items()) + list(plain.items()) if OBJECTIVE_KEY.search(k)]  # lines objectiveFont probably draws
    chosen, slot_of = assign_slots(list(vis.values()) + list(plain.values()), obj)
    to_bytes = lambda s: bytes(slot_of.get(c, ord(c)) for c in s)
    return chosen, slot_of, {k: to_bytes(v) for k, v in vis.items()}, {k: to_bytes(v) for k, v in plain.items()}


def game_files(only):
    files = [os.path.basename(p) for p in sorted(glob.glob(os.path.join(ZONE, '*.ff')))
             if not MP_FILE.search(os.path.basename(p))]
    if not files:  # else an empty build would overwrite the good one in out/
        sys.exit('Game files not found in ' + ZONE + '. Install the game in Steam first.')
    if only:
        assert set(only) <= set(files), f'unknown or multiplayer file in --only: {set(only) - set(files)}'
        files = [f for f in files if f in only]
    return files


def build(only=None):
    os.makedirs(OUT, exist_ok=True)
    tr = load_translations()
    chosen, slot_of, enc, enc_plain = encode(tr)
    changed, done, too_long = [], set(), []
    for f in game_files(only):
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
        if f == EXTRA_FILE:                          # text cells of the Spec Ops string table: \0English\0, same in-place rule
            for key in [k for k in enc if k.startswith(EXTRA_PREFIX)]:
                eng = key[len(EXTRA_PREFIX):].encode('latin-1')
                at = raw.find(b'\x00' + eng + b'\x00')
                if at < 0:
                    print('  extra text not found:', key[:60]); continue
                new = enc[key] if len(enc[key]) <= len(eng) else enc_plain[key]
                extra = len(eng) - len(new)
                if extra < 0:
                    too_long.append(key); continue
                raw[at + 1:at + 1 + len(eng)] = new + b'^7' * (extra // 2) + b' ' * (extra % 2)
                done.add(key); n += 1
        if f == FONT_FF:
            grow_fonts(raw)
            build_font(raw, chosen, slot_of)
        if n or f == FONT_FF:
            write_ff(os.path.join(OUT, f), head, raw)
            changed.append(f)
            print(f'  {f}: {n} lines in Arabic')
    json.dump(sorted(set(too_long)), open(os.path.join(OUT, 'too_long.json'), 'w'))
    print(f'{len(done)}/{len(tr)} translated lines placed; kept English because too long after wrapping: {len(set(too_long))} keys (list: out/too_long.json)')
    json.dump(changed, open(os.path.join(OUT, 'changed_files.json'), 'w'))
    return changed


def fresh(only):
    """True when out/ already holds a full build made after the last change to a translation or script."""
    listing = os.path.join(OUT, 'changed_files.json')
    if only or not os.path.exists(listing):
        return False
    srcs = glob.glob(os.path.join(HERE, 'translations', '*.json')) + glob.glob(os.path.join(HERE, '*.py')) + [EXTRA_JSON]
    return os.path.getmtime(listing) > max(map(os.path.getmtime, srcs))


def install(only=None):
    free = shutil.disk_usage(os.path.dirname(BACKUP)).free
    changed = json.load(open(os.path.join(OUT, 'changed_files.json'))) if fresh(only) else build(only)
    need = sum(os.path.getsize(os.path.join(ZONE, f)) for f in changed)
    assert free > need * 1.5, f'only {free // 2**20} MB free, need about {need * 3 // 2 // 2**20} MB for the backups'
    for f in changed:  # back up originals (never over an existing backup) before anything is copied in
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
    if not originals:
        sys.exit('Stopped, nothing changed: there is no English backup. Use Steam "Verify integrity of game files".')
    for p in originals:
        shutil.copy2(p, os.path.join(ZONE, os.path.basename(p)))
    if os.path.exists(NEW_IWD):
        os.remove(NEW_IWD)
    print('original game files restored')


if __name__ == '__main__':
    args = sys.argv[1:]
    only = args.pop(args.index('--only') + 1).split(',') if '--only' in args else None
    args = [a for a in args if a != '--only']
    {'install': lambda: install(only), 'uninstall': uninstall}.get(args[0] if args else '', lambda: build(only))()
