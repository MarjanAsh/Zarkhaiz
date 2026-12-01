"""Face texture for projection: warp the reference front view so every landmark lands on the model's own landmark.

Usage: ~/.video-pipeline/venvs/char3d/bin/python mascot/model3d/rig/prep_face_texture.py <fit_dir> <ref_front_noglasses>
           <params.json> <out.png>
Output image = the model's front orthographic frame (same centre and scale as fit_export.py), 2048 px, holding the
reference face moved onto the fitted geometry by a smooth thin-plate warp (landmarks detected on both images); <out>.json holds the frame (cz, scale),
the model landmark heights used for the mask and the reference skin colour. build_character.py projects it.
"""
import json, sys
from pathlib import Path
import numpy as np, cv2
from scipy.interpolate import RBFInterpolator
sys.path.insert(0, str(Path(__file__).resolve().parent))
from landmarks import detect

fit, ref, params, out = Path(sys.argv[1]), sys.argv[2], Path(sys.argv[3]), Path(sys.argv[4])
T = 2048
D = np.load(fit / "head.npz", allow_pickle=True)
B, NRM, DEL, names = D["basis"].astype(float), D["normals"].astype(float), D["deltas"].astype(float), [str(x) for x in D["names"]]
cz, scale, W = D["cam"]
lm, _ = detect(str(fit / "fitted_front.png"))        # the model as rendered by fit_export.py --with-targets (same frame)
assert lm is not None, "no face in fitted_front.png"
mod = lm[:468, :2] * (T / W)                           # model landmarks, output px
Xm = np.stack([(mod[:, 0] / T - 0.5) * scale, np.zeros(468), cz + (0.5 - mod[:, 1] / T) * scale], 1)   # model coords (x, -, z)
keep = np.ones(468, bool)
Lr, img = detect(ref); Lr = Lr[:468, :2]
# eyebrows: the bare model only has faint painted brows, so its brow landmarks are not trusted; the reference brows keep
# their own offset from the eye of their side, scaled by the eye-distance ratio
k = np.linalg.norm(mod[33] - mod[263]) / np.linalg.norm(Lr[33] - Lr[263])
for brow, eye in (([70, 63, 105, 66, 107, 55, 65, 52, 53, 46], [33, 133]), ([300, 293, 334, 296, 336, 285, 295, 282, 283, 276], [362, 263])):
    mod[brow] = mod[eye].mean(0) + (Lr[brow] - Lr[eye].mean(0)) * k
f = RBFInterpolator(mod[keep], Lr[keep], kernel="thin_plate_spline", smoothing=30.0)
g = 128; gy, gx = np.mgrid[0:g, 0:g].astype(float) * (T - 1) / (g - 1)
m = f(np.stack([gx.ravel(), gy.ravel()], 1)).reshape(g, g, 2).astype(np.float32)
mapx = cv2.resize(m[..., 0], (T, T), interpolation=cv2.INTER_CUBIC); mapy = cv2.resize(m[..., 1], (T, T), interpolation=cv2.INTER_CUBIC)
warped = cv2.remap(img, mapx, mapy, cv2.INTER_LANCZOS4, borderMode=cv2.BORDER_REPLICATE)
cv2.imwrite(str(out), cv2.cvtColor(warped, cv2.COLOR_RGB2BGR))
def patch(i, r=14):
    x, y = mod[i].astype(int); return warped[y - r:y + r, x - r:x + r].reshape(-1, 3)
skin = np.median(np.concatenate([patch(i) for i in (50, 280, 151, 9, 205, 425)]), 0)           # cheeks, forehead
meta = {"cz": float(cz), "scale": float(scale), "T": T, "z_forehead_top": float(Xm[10, 2]), "z_chin": float(Xm[152, 2]),
        "x_face_half": float((Xm[454, 0] - Xm[234, 0]) / 2), "skin_srgb": [round(float(c) / 255, 4) for c in skin],
        "z_eyes": float((Xm[33, 2] + Xm[263, 2]) / 2), "z_mouth": float((Xm[61, 2] + Xm[291, 2]) / 2),
        "x_mouth_half": float((Xm[291, 0] - Xm[61, 0]) / 2), "z_nose_base": float(Xm[2, 2]), "z_brow": float((Xm[105, 2] + Xm[334, 2]) / 2),
        "warp_px_median": float(np.median(np.linalg.norm(f(mod[keep]) - Lr[keep], axis=1)))}
Path(str(out) + ".json").write_text(json.dumps(meta, indent=1)); print(json.dumps(meta))
