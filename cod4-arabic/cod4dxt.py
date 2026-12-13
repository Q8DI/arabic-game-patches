"""IWi v6 font picture of COD4 (512 x 1024, DXT5, full mip chain down to 1 x 1): decode and rebuild. Uses the DXT5 pieces of waw-arabic/dxt.py
(that one only builds square pictures, so the mip chain is made here)."""
import os, struct, sys
import numpy as np
from PIL import Image

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'waw-arabic'))
from dxt import HDR, encode_dxt5, iwi_to_rgba  # noqa: E402,F401


def alpha_to_iwi(alpha, orig):
    """Same header as `orig`; the picture and every mip (smallest first in the file) regenerated from `alpha` (h x w uint8)."""
    h, w = alpha.shape
    assert struct.unpack('<HH', orig[6:10]) == (w, h), 'picture size differs from the original header'
    mips = []
    img = Image.fromarray(alpha)
    cw, ch = w, h
    while True:
        a = alpha if (cw, ch) == (w, h) else np.array(img.resize((cw, ch), Image.LANCZOS))
        if cw < 4 or ch < 4:  # a DXT block is 4 x 4: tiny mips are stored padded
            pad = np.zeros((max(ch, 4), max(cw, 4)), np.uint8)
            pad[:ch, :cw] = a
            a = pad
        mips.append(encode_dxt5(a))
        if cw == 1 and ch == 1:
            break
        cw, ch = max(cw // 2, 1), max(ch // 2, 1)
    body = b''.join(reversed(mips))
    assert len(body) == len(orig) - HDR, (len(body), len(orig) - HDR)
    return orig[:HDR] + body
