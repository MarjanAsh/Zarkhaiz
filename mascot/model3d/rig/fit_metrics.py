"""Likeness fit by face ratios: solve MPFB target weights so the model's front-view ratios equal the reference's.

Usage: ~/.video-pipeline/venvs/char3d/bin/python mascot/model3d/rig/fit_metrics.py <fit_dir> <ref_front> <params.json>
           [--lam 0.4] [--offset file.json]
The ratios are those of face_metrics.py (jaw width, cheek width, nose length, eyes to mouth, ...), measured on the
vertices that sit under the MediaPipe landmarks of the model's own front render (fit_export.py). Left/right targets
are tied. The smallest set of slider changes that reaches the reference ratios is kept (ridge term --lam).
--offset: per-ratio corrections (reference minus what the detector measured on the last fitted render), for a second pass.
"""
import json, sys
from pathlib import Path
import numpy as np
from scipy.optimize import least_squares
sys.path.insert(0, str(Path(__file__).resolve().parent))
from landmarks import detect
from face_metrics import metrics

a = sys.argv
fit, ref_front, params = Path(a[1]), a[2], Path(a[3])
LAM = float(a[a.index("--lam") + 1]) if "--lam" in a else 0.4
OFF = json.loads(Path(a[a.index("--offset") + 1]).read_text()) if "--offset" in a else {}
D = np.load(fit / "head.npz", allow_pickle=True)
B, NRM, DEL, names = D["basis"].astype(float), D["normals"].astype(float), D["deltas"].astype(float), [str(x) for x in D["names"]]
cz, scale, W = D["cam"]
# targets the solver may not use: they reach a ratio by distorting the expression or the skull (seen Dec 1: an angry
# frown from eyebrows-angle-down, drooping eye corners, a diamond skull)
SKIP = ("ear-", "head-age", "epicanthus", "neck", "head-trans", "head-angle", "nose-greek", "nose-hump", "asym",
        "eyebrows-angle", "eye-corner", "eye-push", "eye-eyefold", "eye-bag", "head-diamond", "head-triangular",
        "head-invertedtriangular", "head-square", "head-rectangular", "nose-septumangle", "cupidsbow", "dimples",
        "laugh-lines", "philtrum", "chin-cleft", "chin-triangle", "eyebrows-trans-forward", "eyebrows-trans-backward")
lm, _ = detect(str(fit / "fit_front.png")); lm = lm[:468, :2]
px = np.stack([(B[:, 0] / scale + 0.5) * W, (0.5 - (B[:, 2] - cz) / scale) * W], 1)
cand = np.where(NRM[:, 1] < -0.15)[0]
vid = cand[((px[cand][None] - lm[:, None]) ** 2).sum(-1).argmin(1)]
groups, seen = [], set()
for i, t in enumerate(names):
    if i in seen or any(s in t for s in SKIP): continue
    if t.startswith("l-") and ("r-" + t[2:]) in names:
        j = names.index("r-" + t[2:]); groups.append((t, [i, j])); seen.update([i, j])
    elif t.startswith("r-"): continue
    else: groups.append((t, [i])); seen.add(i)
K = len(groups); Bm = B[vid]; Dm = np.stack([DEL[g].sum(0)[vid] for _, g in groups])
def proj(X): return np.stack([X[:, 0], -X[:, 2]], 1)                      # x right, y down (image-like)
def M(w): return metrics(proj(Bm + np.tensordot(w, Dm, 1)))
Lr, _ = detect(ref_front); ref = metrics(Lr[:468]); keys = list(ref.keys())
tgt = np.array([ref[k] + OFF.get(k, 0.0) for k in keys]); m0 = M(np.zeros(K))
WGT = {"eye opening": 0.3, "brow to eye": 0.3, "forehead (top to eyes)": 0.3, "chin width": 0.5}
wk = np.array([WGT.get(k, 1.0) for k in keys])
def resid(w): return np.concatenate([(np.array([M(w)[k] for k in keys]) - tgt) / 0.01 * wk, LAM * w])
r = least_squares(resid, np.full(K, 0.01), bounds=(np.zeros(K), np.ones(K)), max_nfev=200)
w = r.x; m1 = M(w)
print(f"{'ratio':28s}{'reference':>11s}{'target':>9s}{'before':>9s}{'solved':>9s}")
for k, t in zip(keys, tgt): print(f"{k:28s}{ref[k]:11.3f}{t:9.3f}{m0[k]:9.3f}{m1[k]:9.3f}")
targets = {}
for (t, g), x in zip(groups, w):
    if x >= 0.03:
        for i in g: targets[names[i]] = round(float(x), 3)
for t in list(targets):
    for p_, q_ in (("-incr", "-decr"), ("-up", "-down"), ("-in", "-out"), ("-forward", "-backward")):
        if t in targets and t.endswith(p_) and (t[:-len(p_)] + q_) in targets:
            o = t[:-len(p_)] + q_; d = targets.pop(t) - targets.pop(o)
            if abs(d) >= 0.03: targets[t if d > 0 else o] = round(abs(d), 3)
P = json.loads(params.read_text()); P["targets"] = targets; params.write_text(json.dumps(P, indent=1))
print("targets:", len(targets), json.dumps(dict(sorted(targets.items(), key=lambda t: -t[1]))))
