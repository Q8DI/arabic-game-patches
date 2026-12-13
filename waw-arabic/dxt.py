"""DXT5 decode (via Pillow) and alpha-only encode for the WaW font atlas (white RGB + alpha)."""
import struct, io
import numpy as np
from PIL import Image

HDR = 28  # IWi v6 header size


def dds_header(w, h, fourcc=b'DXT5'):
    pf = struct.pack('<II4sIIIII', 32, 4, fourcc, 0, 0, 0, 0, 0)
    return (b'DDS ' + struct.pack('<IIIIIII', 124, 0x1007, h, w, w * h, 0, 1)
            + b'\0' * 44 + pf + struct.pack('<IIIII', 0x1000, 0, 0, 0, 0))


def iwi_to_rgba(data):
    w, h = struct.unpack('<HH', data[6:10])
    top = data[-w * h:]  # largest mip is stored last; DXT5 = 1 byte/pixel
    return np.array(Image.open(io.BytesIO(dds_header(w, h) + top)).convert('RGBA'))


def encode_alpha_block(a):
    """a: 16 uint8 alpha values -> 8-byte DXT5 alpha block."""
    hi, lo = int(a.max()), int(a.min())
    if hi == lo:
        return bytes([hi, lo]) + b'\0' * 6
    pal = [hi, lo] + [((7 - i) * hi + i * lo) // 7 for i in range(1, 7)]  # hi>lo: 8-level mode
    pal = np.array(pal)
    idx = np.abs(a[:, None].astype(int) - pal[None, :]).argmin(1)
    bits = 0
    for i, v in enumerate(idx):
        bits |= int(v) << (3 * i)
    return bytes([hi, lo]) + bits.to_bytes(6, 'little')


WHITE_COLOR = struct.pack('<HHI', 0xFFFF, 0xFFFF, 0)  # both endpoints white


def encode_dxt5(alpha):
    h, w = alpha.shape
    out = bytearray()
    for by in range(0, h, 4):
        for bx in range(0, w, 4):
            out += encode_alpha_block(alpha[by:by + 4, bx:bx + 4].reshape(16)) + WHITE_COLOR
    return bytes(out)


def alpha_to_iwi(alpha, orig):
    """Build an IWi with the same header as `orig`, all mips regenerated from `alpha` (smallest first)."""
    mips = []
    img = Image.fromarray(alpha)
    w = alpha.shape[1]
    while True:
        a = np.array(img.resize((max(w, 4), max(w, 4)), Image.LANCZOS)) if w != alpha.shape[1] else alpha
        mips.append(encode_dxt5(a))
        if w == 1:
            break
        w //= 2
    body = b''.join(reversed(mips))
    assert len(body) == len(orig) - HDR, (len(body), len(orig) - HDR)
    return orig[:HDR] + body


if __name__ == '__main__':
    # self-check: encode/decode round trip keeps alpha close
    a = (np.random.default_rng(0).random((8, 8)) * 255).astype(np.uint8)
    enc = encode_dxt5(a)
    back = np.array(Image.open(io.BytesIO(dds_header(8, 8) + enc)).convert('RGBA'))
    assert np.abs(back[..., 3].astype(int) - a).max() <= 20, 'alpha round trip too lossy'
    assert (back[..., :3] == 255).all()
    print('dxt self-check OK')
