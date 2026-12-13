"""Step 2c: save the ORIGINAL font picture as a PNG to look at (reads only)"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image
import mw2dxt as dxt
from extract import GAME
import zipfile

d = zipfile.ZipFile(os.path.join(GAME, 'main', 'localized_english_iw00.iwd')).read('images/gamefonts_pc.iwi')
a = dxt.iwi_to_rgba(d)
print(a.shape, 'alpha', a[..., 3].min(), a[..., 3].max(), 'rgb', a[..., :3].min(), a[..., :3].max())
Image.fromarray(a[..., 3]).save(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'out', 'mw2_font_original_alpha.png'))
