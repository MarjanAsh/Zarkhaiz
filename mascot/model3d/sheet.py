"""Contact sheet of turntable stills on white: python3 mascot/model3d/sheet.py <stills_dir> (writes sheet.jpg)."""
import sys
from pathlib import Path
from PIL import Image

d = Path(sys.argv[1])
ims = []
for n in ("front", "34", "side", "back", "face"):
    im = Image.open(d / f"{n}.png").convert("RGBA")
    bg = Image.new("RGBA", im.size, (246, 246, 246, 255))
    ims.append(Image.alpha_composite(bg, im).convert("RGB"))
w, h = ims[0].size
s = Image.new("RGB", (w * len(ims), h), "white")
for i, im in enumerate(ims):
    s.paste(im, (i * w, 0))
s.resize((s.width // 2, s.height // 2)).save(d / "sheet.jpg", quality=88)
print(d / "sheet.jpg")
