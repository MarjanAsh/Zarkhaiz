"""Contact sheet of the build stills on a light ground: python3 mascot/model3d/rig/sheet.py <dir> [names...]"""
import sys
from pathlib import Path
from PIL import Image
d = Path(sys.argv[1]); names = sys.argv[2:] or ["body_front", "body_34", "body_side", "head_front", "head_34", "head_side"]
ims = []
for n in names:
    im = Image.open(d / f"{n}.png").convert("RGBA"); bg = Image.new("RGBA", im.size, (240, 240, 240, 255))
    im = Image.alpha_composite(bg, im).convert("RGB"); ims.append(im.resize((round(im.width * 576 / im.height), 576)))
s = Image.new("RGB", (sum(i.width for i in ims), 576), "white"); x = 0
for im in ims: s.paste(im, (x, 0)); x += im.width
s.save(d / "sheet.jpg", quality=88); print(d / "sheet.jpg", s.size)
