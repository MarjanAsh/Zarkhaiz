"""Character sheet and comparison with the originals from the build stills.

Usage: python3 mascot/model3d/rig/compose_sheet.py <stills_dir> <version, e.g. v002>     (run from the repo root)
Needs stills body_front, body_34, body_side, head_front, head_34, head_side, head_34r, head_sider.
Writes rig/sheet/character_sheet_<v>.jpg, compare_<v>.jpg and copies of the six sheet stills.
"""
import sys
from PIL import Image, ImageDraw, ImageFont
S, V = sys.argv[1], sys.argv[2]; OUT = "mascot/model3d/rig/sheet"
f = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 30); fs = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 22)
BG = (238, 238, 240)
def tile(p, w, h, bg=BG):
    im = Image.open(p).convert("RGBA"); b = Image.new("RGBA", im.size, bg + (255,)); im = Image.alpha_composite(b, im).convert("RGB")
    return im.resize((w, h), Image.LANCZOS)
W = 720; sheet = Image.new("RGB", (W * 3, 70 + 1080 + 720 + 20), BG); d = ImageDraw.Draw(sheet)
d.text((24, 18), f"Zarkhaiz, rigged 3D character v3 {V}: front, three-quarter, profile (neutral, simple light)", fill=(40, 40, 40), font=f)
for i, n in enumerate(("body_front", "body_34", "body_side")): sheet.paste(tile(f"{S}/{n}.png", W, 1080), (i * W, 70))
for i, n in enumerate(("head_front", "head_34", "head_side")): sheet.paste(tile(f"{S}/{n}.png", W, 720), (i * W, 70 + 1080))
sheet.save(f"{OUT}/character_sheet_{V}.jpg", quality=92)
D = "mascot/model3d/design"; T = 560
cmp = Image.new("RGB", (T * 6, 60 + T + 60 + 840), "white"); d = ImageDraw.Draw(cmp)
d.text((16, 14), f"Reference (design views of the original)  vs  3D model v3 {V}", fill=(40, 40, 40), font=f)
for i, (a, b) in enumerate([(f"{D}/head_front.png", f"{S}/head_front.png"), (f"{D}/head_34.png", f"{S}/head_34r.png"), (f"{D}/head_profile.png", f"{S}/head_sider.png")]):
    cmp.paste(tile(a, T, T, (255, 255, 255)), (i * 2 * T, 60)); cmp.paste(tile(b, T, T), ((i * 2 + 1) * T, 60))
    d.text((i * 2 * T + 10, 60 + T + 6), "reference", fill=(0, 110, 0), font=fs); d.text(((i * 2 + 1) * T + 10, 60 + T + 6), "3D model", fill=(180, 0, 0), font=fs)
y0 = 60 + T + 60
orig = Image.open("mascot/rig/source.webp").convert("RGB"); orig = orig.resize((round(orig.width * 840 / orig.height), 840)); cmp.paste(orig, (40, y0))
x = 40 + orig.width + 40; cmp.paste(tile(f"{S}/body_front.png", 560, 840), (x, y0))
o2 = Image.open("mascot/office-v2/03_front_smile.png").convert("RGB").resize((560, 840)); cmp.paste(o2, (x + 600, y0))
cmp.paste(tile(f"{S}/body_34.png", 560, 840), (x + 1200, y0))
d.text((40, y0 + 4), "original (rig/source)", fill=(0, 110, 0), font=fs); d.text((x + 10, y0 + 4), "3D model", fill=(180, 0, 0), font=fs)
d.text((x + 610, y0 + 4), "original (office-v2)", fill=(0, 200, 0), font=fs); d.text((x + 1210, y0 + 4), "3D model", fill=(180, 0, 0), font=fs)
cmp.save(f"{OUT}/compare_{V}.jpg", quality=90)
for n in ("body_front", "body_34", "body_side", "head_front", "head_34", "head_side"):
    Image.open(f"{S}/{n}.png").save(f"{OUT}/{n}_{V}.png")
print("written", OUT, V)
