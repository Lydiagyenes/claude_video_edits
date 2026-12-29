"""Split the Lydigital logo (cream background) into transparent layers: wordmark and flower spray.
Usage: python3 -I logo_layers.py <logo image> <out dir>"""
import sys
import numpy as np
from PIL import Image
from scipy import ndimage as nd
im = np.asarray(Image.open(sys.argv[1]).convert("RGB"), np.float32)
# background estimate: median over a coarse grid of the cream paper, then smooth
small = im[::8, ::8]
bg = np.stack([nd.median_filter(small[..., c], size=25) for c in range(3)], -1)
bg = np.stack([nd.zoom(bg[..., c], 8, order=1) for c in range(3)], -1)[:im.shape[0], :im.shape[1]]
bg = nd.gaussian_filter(bg, (20, 20, 0))
d = np.abs(im - bg).max(-1)
alpha = np.clip((d - 6) / 40, 0, 1)
# un-premultiply against the background so edges keep the ink colour
a = np.maximum(alpha, 1e-3)[..., None]
fg = np.clip((im - bg * (1 - a)) / a, 0, 255)
rgba = np.dstack([fg, alpha * 255]).astype(np.uint8)
H, W = alpha.shape
yy, xx = np.mgrid[0:H, 0:W]
# flower spray: the upper-right region minus every letter (letters = solid shapes reaching below y 760)
lab, n = nd.label(alpha > 0.5)
ymax = np.asarray(nd.maximum(yy, lab, range(1, n + 1)))
cen = np.asarray(nd.center_of_mass(np.ones_like(alpha), lab, range(1, n + 1)))
is_letter = (ymax > 760) | ((cen[:, 1] < 1100) & (cen[:, 0] > 680))   # tall letters + the i-dot
letters = np.isin(lab, 1 + np.where(is_letter)[0])
letters = nd.binary_dilation(letters, iterations=4)
flower = (xx > 880) & (yy < 760) & ~letters
word = ~flower
out = sys.argv[2]
for name, m in (("logo-word", word), ("logo-flower", flower)):
    x = rgba.copy(); x[..., 3] = (x[..., 3] * m).astype(np.uint8)
    Image.fromarray(x).save(f"{out}/{name}.png")
print("bg corners", bg[5, 5], bg[-5, -5], "mean bg", bg.mean((0, 1)))
