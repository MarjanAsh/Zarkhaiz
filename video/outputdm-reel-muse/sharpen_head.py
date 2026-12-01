"""Replace the soft head of a composed start frame by the sharp design head (same face), aligned on face landmarks.

Usage: ~/.video-pipeline/venvs/char3d/bin/python video/outputdm-reel-muse/sharpen_head.py <frame.png> <out.png>
The full-body original has a 412 px head; enlarged for the medium shot it was soft and Muse redrew the face as another
man (s1_v001, rejected). mascot/model3d/design/head_front.png is the same head at 1254 px. It is cut from its white
background (flood fill from the borders, edge pulled in 3 px so no white fringe), moved onto the frame's head by a
similarity fit of the MediaPipe landmarks, graded like the body, and blended in down to just under the beard.
"""
import sys
from pathlib import Path
import numpy as np, cv2
from PIL import Image
from scipy import ndimage
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "mascot/model3d/rig"))
from landmarks import detect
frame, out = sys.argv[1], sys.argv[2]
hp = ROOT / "mascot/model3d/design/head_front.png"
Lh, himg = detect(str(hp)); Lf, fimg = detect(frame); assert Lh is not None and Lf is not None, "face not found"
Lh, Lf = Lh[:468, :2], Lf[:468, :2]
M, _ = cv2.estimateAffinePartial2D(Lh.astype(np.float32), Lf.astype(np.float32), method=cv2.LMEDS)
a = himg.astype(float); white = (a.min(2) > 236) & ((a.max(2) - a.min(2)) < 14)
lab, n = ndimage.label(white); border = set(np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]]))) - {0}
fg = ndimage.binary_erosion(~np.isin(lab, list(border)), iterations=3)
chin = Lh[152, 1]; yy = np.arange(himg.shape[0])[:, None]
fade = np.clip((chin + 0.085 * himg.shape[0] - yy) / (0.05 * himg.shape[0]), 0, 1)         # keep the head down to under the beard
alpha = cv2.GaussianBlur((fg * fade).astype(np.float32), (0, 0), 1.5)
H, W = fimg.shape[:2]
wh = cv2.warpAffine(himg, M, (W, H), flags=cv2.INTER_LANCZOS4).astype(float) / 255.0
wa = cv2.warpAffine(alpha, M, (W, H), flags=cv2.INTER_LINEAR)[..., None]
wh = np.clip(wh * np.array([1.0, 0.94, 0.85]) * 0.96, 0, 1)                                 # the same warm grade as the body
res = fimg.astype(float) / 255.0 * (1 - wa) + wh * wa
Image.fromarray((res * 255).astype(np.uint8)).save(out)
r = np.linalg.norm((Lh @ M[:, :2].T + M[:, 2]) - Lf, axis=1); s = float(np.hypot(M[0, 0], M[0, 1]))
print(f"head scale {s:.3f}, landmark fit median {np.median(r):.1f} px, max {r.max():.1f} px")
