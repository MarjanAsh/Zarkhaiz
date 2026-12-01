"""Start frames with the ORIGINAL mascot pixels on an empty office plate (Dec 1, 2026).

Usage: ~/.video-pipeline/venvs/char3d/bin/python video/outputdm-reel-muse/compose_start.py <plate.png> <out.png> [--height 0.80] [--feet 0.905] [--zoom 1.0]
Why: Muse's image tool kept the room and the face but changed the body every time (a cartoon head, then slimmer and
taller), and pasting the original over Muse's man left his hands and shoes showing. So the room is generated EMPTY
(frames/office_plate_v001.png) and the man is the client's own image, mascot/rig/cutout_full.png, untouched in shape:
only graded warm, with a soft contact shadow and a faint floor reflection so he stands in the room.
Output 1080x1920. --height: figure height as a share of the frame; --feet: shoe line as a share of the frame height;
--zoom > 1 crops into the plate (for the medium shot, with a bigger --height).
"""
import sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageFilter, ImageDraw
ROOT = Path(__file__).resolve().parents[2]
a = sys.argv; plate, out = a[1], a[2]
def opt(n, d): return float(a[a.index(n) + 1]) if n in a else d
W, H = 1080, 1920; fh, feet, zoom = opt("--height", 0.80), opt("--feet", 0.905), opt("--zoom", 1.0)
bg = Image.open(plate).convert("RGB"); s = max(W / bg.width, H / bg.height) * zoom
bg = bg.resize((round(bg.width * s), round(bg.height * s)), Image.LANCZOS)
x = (bg.width - W) // 2; y = round((bg.height - H) * opt("--plate-y", 0.5)); bg = bg.crop((x, y, x + W, y + H))
if zoom > 1.01: bg = bg.filter(ImageFilter.GaussianBlur(2.0 * zoom))            # closer shot: softer room
cut = Image.open(ROOT / "mascot/rig/cutout_full.png").convert("RGBA")
from scipy import ndimage                                                         # the cutout file also holds faint hand drawings:
ca = np.asarray(cut).copy(); lab, n = ndimage.label(ca[..., 3] > 128)             # keep only the biggest piece, the man
big = 1 + int(np.argmax(ndimage.sum(np.ones_like(lab), lab, range(1, n + 1)))); keep = ndimage.binary_dilation(lab == big, iterations=3)
ca[..., 3] = np.where(keep, ca[..., 3], 0); cut = Image.fromarray(ca)
al = ca[..., 3] > 128; ys, xs = np.where(al); cut = cut.crop((xs.min(), ys.min(), xs.max() + 1, ys.max() + 1))
k = fh * H / cut.height; c2 = cut.resize((round(cut.width * k), round(cut.height * k)), Image.LANCZOS)
rgb = np.asarray(c2.convert("RGB"), float) / 255.0; alpha = np.asarray(c2)[..., 3].astype(float) / 255.0
rgb = rgb * np.array([1.0, 0.94, 0.85]) * 0.96                                   # warm room light
yy = np.linspace(0, 1, rgb.shape[0])[:, None, None]; rgb *= 1.0 - 0.20 * np.clip((yy - 0.55) / 0.45, 0, 1)   # legs fall off
am = Image.fromarray((alpha * 255).astype(np.uint8))
edge = np.asarray(am.filter(ImageFilter.GaussianBlur(6)), float) / 255.0
rim = np.clip(alpha - edge, 0, 1)[..., None] * np.array([1.0, 0.72, 0.38]) * 0.9  # thin warm rim from the gold lights
rgb = np.clip(rgb + rim, 0, 1)
am = am.filter(ImageFilter.GaussianBlur(0.7)); fg = Image.fromarray((rgb * 255).astype(np.uint8))
x0 = (W - c2.width) // 2; y1 = round(feet * H); y0 = y1 - c2.height
res = bg.copy()
if y1 < H:                                                                        # only when the feet are in frame
    refl = fg.transpose(Image.FLIP_TOP_BOTTOM); rm = np.asarray(am.transpose(Image.FLIP_TOP_BOTTOM), float) / 255.0
    fade = np.clip(1.0 - np.linspace(0, 1, rm.shape[0]) / 0.16, 0, 1)[:, None] * 0.22
    res.paste(refl, (x0, y1 - 6), Image.fromarray((rm * fade * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(3)))
    sh = Image.new("L", (W, H), 0); d = ImageDraw.Draw(sh); sw = c2.width * 0.36
    d.ellipse((W / 2 - sw, y1 - 26, W / 2 + sw, y1 + 30), fill=170); sh = sh.filter(ImageFilter.GaussianBlur(22))
    res = Image.composite(Image.new("RGB", (W, H), (0, 0, 0)), res, sh)
res.paste(fg, (x0, y0), am); res.save(out)
print(f"figure {c2.size} at ({x0},{y0}), feet row {y1}, frame {W}x{H}")
