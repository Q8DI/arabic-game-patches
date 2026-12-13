"""Read and write GTA IV text files (.gxt, version 4, 16-bit letters).

read(path)  -> {table name: [(key hash, text), ...]}   (order kept)
write(path, tables)
Run this file to self-check: every game .gxt must survive read -> write -> read unchanged.
"""
import struct, sys, glob, os

GAME = r'C:\Program Files (x86)\Steam\steamapps\common\Grand Theft Auto IV\GTAIV'


def read(path):
    d = open(path, 'rb').read()
    assert d[:8] == b'\x04\x00\x10\x00TABL', 'not a GTA IV gxt: ' + path
    n = struct.unpack_from('<I', d, 8)[0] // 12
    tables = {}
    for i in range(n):
        name, off = struct.unpack_from('<8sI', d, 12 + 12 * i)
        name = name.split(b'\0')[0].decode('latin-1')
        if name != 'MAIN':
            off += 8                                  # other tables repeat their name first
        assert d[off:off + 4] == b'TKEY', name
        ksize = struct.unpack_from('<I', d, off + 4)[0]
        keys = [struct.unpack_from('<II', d, off + 8 + j) for j in range(0, ksize, 8)]
        dat = off + 8 + ksize
        assert d[dat:dat + 4] == b'TDAT', name
        dsize = struct.unpack_from('<I', d, dat + 4)[0]
        data = d[dat + 8:dat + 8 + dsize]
        rows = []
        for toff, h in keys:
            end = toff
            while data[end:end + 2] != b'\0\0':
                end += 2
            rows.append((h, data[toff:end].decode('utf-16-le')))
        tables[name] = rows
    return tables


def write(path, tables):
    names = ['MAIN'] + sorted(n for n in tables if n != 'MAIN')   # the game expects MAIN first, rest sorted
    blocks = []
    for name in names:
        tdat, tkey = b'', []
        for h, text in tables[name]:
            tkey.append((len(tdat), h))
            tdat += text.encode('utf-16-le') + b'\0\0'
        b = b'' if name == 'MAIN' else name.encode('latin-1').ljust(8, b'\0')
        b += b'TKEY' + struct.pack('<I', 8 * len(tkey)) + b''.join(struct.pack('<II', *e) for e in tkey)
        b += b'TDAT' + struct.pack('<I', len(tdat)) + tdat
        if name != names[-1]:
            b += b'\0' * (-len(b) % 4)                # like the original: every table but the last is padded to 4 bytes
        blocks.append(b)
    out = b'\x04\x00\x10\x00TABL' + struct.pack('<I', 12 * len(names))
    off = len(out) + 12 * len(names)
    for name, b in zip(names, blocks):
        out += struct.pack('<8sI', name.encode('latin-1'), off)
        off += len(b)
    open(path, 'wb').write(out + b''.join(blocks))


if __name__ == '__main__':
    tmp = sys.argv[1]
    for p in sorted(glob.glob(os.path.join(GAME, '**', 'text', '*.gxt'), recursive=True)):
        t = read(p)
        write(tmp, t)
        t2 = read(tmp)
        same = {k: sorted(v) for k, v in t.items()} == {k: sorted(v) for k, v in t2.items()}
        identical = open(p, 'rb').read() == open(tmp, 'rb').read()
        rows = [x for v in t.values() for _, x in v]
        print(f'{os.path.relpath(p, GAME):40} tables {len(t):4} lines {len(rows):6} unique {len(set(rows)):6} '
              f'letters {sum(map(len, rows)):8} round-trip {"OK" if same else "FAIL"} byte-identical {identical}')
        assert same
