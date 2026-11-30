"""Check generated views against the v2 master and make a contact sheet (Dec 1, 2026).

Usage: python3 mascot/model3d/check_views.py [files...]   (default: every PNG in views/)
Prints, per image: figure top and feet (rows of the first/last non-white pixel) against the master, figure width,
and for front views the mean grey difference of the head box against the master (same face = small number).
Writes views/sheet.jpg (master first).
"""
import sys
from pathlib import Path
import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
MASTER = HERE.parents[1] / "mascot/anim/raw_v2/new_master.png"


def grey(p):
    return np.asarray(Image.open(p).convert("L").resize((1024, 1536)), float)


def box(a):
    ys, xs = np.where(a < 235)
    return ys.min(), ys.max(), xs.min(), xs.max()


M = grey(MASTER)
mt, mb, ml, mr = box(M)
files = [Path(f) for f in sys.argv[1:]] or sorted((HERE / "views").glob("*.png"))
for f in files:
    a = grey(f)
    t, b, l, r = box(a)
    head = np.abs(a[60:330, 350:700] - M[60:330, 350:700]).mean()
    print(f"{f.name:16s} top {t - mt:+4d}  feet {b - mb:+4d}  width {r - l:4d} (master {mr - ml})  head diff {head:5.1f}")
ims = [Image.open(MASTER).convert("RGB")] + [Image.open(f).convert("RGB") for f in files]
w, h = 341, 512
sheet = Image.new("RGB", (w * len(ims), h), "white")
for i, im in enumerate(ims):
    sheet.paste(im.resize((w, h)), (i * w, 0))
sheet.save(HERE / "views" / "sheet.jpg", quality=88)
print("sheet", HERE / "views" / "sheet.jpg")
