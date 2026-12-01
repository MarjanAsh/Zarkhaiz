"""Body proportions from a front silhouette (same measure for the originals and for model renders).

Usage: python3 mascot/model3d/rig/proportions.py <image> [...]
heads tall = height / (top of the hair to the narrowest neck row); head width and belly width (the run through the
body centre at 47 % of the height, so separate arms do not count) as shares of the height.
"""
import sys
import numpy as np
from PIL import Image

def sil(p):
    im = Image.open(p)
    if im.mode == "RGBA" and np.asarray(im)[..., 3].min() < 250: return np.asarray(im)[..., 3] > 128
    return np.asarray(im.convert("L"), float) < 238
def measure(m):
    ys = np.where(m.any(1))[0]; top, bot = ys.min(), ys.max(); H = bot - top
    hx = int(np.median(np.where(m[top + int(H * 0.06)])[0]))
    def run(y):
        r = m[y]
        if not r[hx]: return 0
        a = hx
        while a > 0 and r[a - 1]: a -= 1
        b = hx
        while b < len(r) - 1 and r[b + 1]: b += 1
        return b - a + 1
    rw = np.array([run(y) for y in range(top, bot + 1)], float)
    a, b = int(H * 0.10), int(H * 0.30); neck = a + int(np.argmin(rw[a:b]))
    return {"heads tall": H / neck, "head width": rw[:neck].max() / H, "belly width": rw[int(H * 0.47)] / H, "neck width": rw[neck] / H}
if __name__ == "__main__":
    for p in sys.argv[1:]:
        r = measure(sil(p)); print(f"{p.split('/')[-2] + '/' + p.split('/')[-1]:44s}" + "  ".join(f"{k} {v:.3f}" for k, v in r.items()))
