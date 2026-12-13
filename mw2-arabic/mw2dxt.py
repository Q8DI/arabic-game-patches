"""MW2 (IWi version 8) font picture: 32 byte header, width/height at byte 10, ONE DXT5 level and no mips."""
import io, os, struct, sys
import numpy as np
from PIL import Image

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'waw-arabic'))
from dxt import dds_header, encode_dxt5  # noqa: E402  (same DXT5 blocks as WaW)

HDR = 32


def size_of(data):
    assert data[:3] == b'IWi' and data[3] == 8 and data[8] == 0x0D, 'not an IWi8 DXT5 picture'
    w, h, _ = struct.unpack('<HHH', data[10:16])
    assert len(data) == HDR + w * h, (len(data), w, h)
    return w, h


def iwi_to_rgba(data):
    w, h = size_of(data)
    return np.array(Image.open(io.BytesIO(dds_header(w, h) + data[HDR:])).convert('RGBA'))


def alpha_to_iwi(alpha, orig):
    """Same header as `orig`, picture rebuilt from `alpha` (white RGB + alpha)."""
    assert alpha.shape == size_of(orig)[::-1]
    return orig[:HDR] + encode_dxt5(alpha)


if __name__ == '__main__':
    a = (np.random.default_rng(0).random((8, 8)) * 255).astype(np.uint8)
    fake = b'IWi\x08' + b'\0' * 4 + b'\x0d\0' + struct.pack('<HHH', 8, 8, 1) + b'\0' * 16 + b'\0' * 64
    back = iwi_to_rgba(alpha_to_iwi(a, fake))
    assert np.abs(back[..., 3].astype(int) - a).max() <= 20 and (back[..., :3] == 255).all()
    print('mw2dxt self-check OK')
