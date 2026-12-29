"""Remove the cable, headphones and cap from the bottom-right corner.
Static camera: a fixed mask (mask.npy, full-frame bool) is refilled every frame by a harmonic
(Laplace) interpolation from that frame's own surrounding wall pixels; frame edges are Neumann.
Writes an RGBA patch video (alpha = mask) that is overlaid on the untouched source.
Usage: python3 remove_objects.py <mask.npy> <source> <patch.mkv>"""
import subprocess, sys
import numpy as np
from scipy import sparse
from scipy.sparse.linalg import splu

X0, Y0, CW, CH = 1560, 940, 360, 140
mask = np.load(sys.argv[1])[Y0:Y0 + CH, X0:X0 + CW]
ys, xs = np.where(mask); n = len(ys)
idx = -np.ones(mask.shape, int); idx[ys, xs] = np.arange(n)
diag = np.zeros(n); rows, cols, bnd = [], [], []
for dy, dx in [(0, 1), (0, -1), (1, 0), (-1, 0)]:
    ny, nx = ys + dy, xs + dx
    ok = (ny >= 0) & (ny < CH) & (nx >= 0) & (nx < CW)
    if not ((ny < 0) | (nx < 0)).sum() == 0:
        raise SystemExit("mask touches crop top/left edge")
    # outside the crop at bottom/right = outside the frame -> Neumann
    e = np.where(ok)[0]; diag[e] += 1
    yy, xx = ny[e], nx[e]; unk = mask[yy, xx]
    rows += list(e[unk]); cols += list(idx[yy[unk], xx[unk]])
    bnd.append((e[~unk], yy[~unk], xx[~unk]))
A = sparse.csc_matrix((np.r_[diag, -np.ones(len(rows))], (np.r_[np.arange(n), rows], np.r_[np.arange(n), cols])), (n, n))
lu = splu(A)
alpha = (mask * 255).astype(np.uint8)

dec = subprocess.Popen(["ffmpeg", "-v", "error", "-i", sys.argv[2], "-vf", f"crop={CW}:{CH}:{X0}:{Y0}",
                        "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{CW}x{CH}",
                        "-r", "60", "-i", "-", "-c:v", "ffv1", sys.argv[3]], stdin=subprocess.PIPE)
fs = CW * CH * 3; f = 0
while True:
    raw = dec.stdout.read(fs)
    if len(raw) < fs:
        break
    img = np.frombuffer(raw, np.uint8).reshape(CH, CW, 3).astype(np.float64)
    out = img.copy()
    for c in range(3):
        b = np.zeros(n)
        for e, yy, xx in bnd:
            np.add.at(b, e, img[yy, xx, c])
        out[ys, xs, c] = lu.solve(b)
    rgba = np.dstack([np.clip(out + 0.5, 0, 255).astype(np.uint8), alpha])
    enc.stdin.write(rgba.tobytes()); f += 1
enc.stdin.close(); enc.wait(); dec.wait()
print("frames", f)
