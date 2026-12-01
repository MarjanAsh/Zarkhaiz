"""Medium-close start frame: the sharp head-and-shoulders design view of the original on the office plate.

Usage: ~/.video-pipeline/venvs/char3d/bin/python video/outputdm-reel-muse/compose_bust.py <plate.png> <out.png>
Why: the first medium frame enlarged the 412 px head of the full-body original and was soft; Muse then redrew the face
as another man (clip s1_v001, rejected). mascot/model3d/design/head_front.png is the same face at 1254 px (it kept the
identity in the Muse face test). The white background is removed by a flood fill from the borders.
"""
import sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageFilter
from scipy import ndimage
ROOT = Path(__file__).resolve().parents[2]
plate, out = sys.argv[1], sys.argv[2]; W, H = 1080, 1920
src = Image.open(ROOT / "mascot/model3d/design/head_front.png").convert("RGB"); a = np.asarray(src, float)
white = (a.min(2) > 236) & ((a.max(2) - a.min(2)) < 14)
lab, n = ndimage.label(white); border = set(np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]]))) - {0}
bgm = np.isin(lab, list(border)); fgm = ndimage.binary_erosion(~bgm, iterations=1)
alpha = Image.fromarray((fgm * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.2))
bg = Image.open(plate).convert("RGB"); s = max(W / bg.width, H / bg.height) * 2.3
bg = bg.resize((round(bg.width * s), round(bg.height * s)), Image.LANCZOS)
x = (bg.width - W) // 2; y = round((bg.height - H) * 0.30); bg = bg.crop((x, y, x + W, y + H)).filter(ImageFilter.GaussianBlur(6))
k = 1.36 * W / src.width                                             # the bust is wider than the frame: shoulders run off the sides
fg = src.resize((round(src.width * k), round(src.height * k)), Image.LANCZOS); al = alpha.resize(fg.size, Image.LANCZOS)
rgb = np.asarray(fg, float) / 255.0 * np.array([1.0, 0.95, 0.88]) * 0.97
am = np.asarray(al, float) / 255.0; edge = np.asarray(al.filter(ImageFilter.GaussianBlur(7)), float) / 255.0
rgb = np.clip(rgb + np.clip(am - edge, 0, 1)[..., None] * np.array([1.0, 0.72, 0.38]) * 0.8, 0, 1)
fg = Image.fromarray((rgb * 255).astype(np.uint8)); x0 = (W - fg.width) // 2; y0 = H - fg.height
res = bg.copy(); res.paste(fg, (x0, y0), al)
# below the bust image nothing exists, so the frame is cropped to where the bust fills it: 1080 wide, bust height tall
res = res.crop((0, y0 - int(0.16 * H) if y0 - int(0.16 * H) > 0 else 0, W, H)); res.save(out); print("bust", fg.size, "frame", res.size)
