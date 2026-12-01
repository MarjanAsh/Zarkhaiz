"""Likeness fit, step 2: solve MPFB face-target weights so the model's landmarks match the design views.

Usage: ~/.video-pipeline/venvs/char3d/bin/python mascot/model3d/rig/fit_face.py <fit_dir> <ref_front> <ref_34> <params.json>
  <fit_dir> comes from fit_export.py (head.npz, fit_front.png, fit_34.png).
Method: MediaPipe landmarks on the model's own front render are tied to the nearest camera-facing vertices (so the
detector's habits cancel out); the same landmarks on the reference front and 3/4 views are the targets; a bounded
least-squares solve moves the target weights (left/right pairs tied, so the face stays symmetric) plus a 2D
similarity per view and the 3/4 view's yaw/pitch. Writes the weights into params.json ("targets") and a report.
"""
import json, sys
from math import radians, cos, sin
from pathlib import Path
import numpy as np
from scipy.optimize import least_squares
sys.path.insert(0, str(Path(__file__).resolve().parent))
from landmarks import detect

fit, ref_front, ref_34, params = Path(sys.argv[1]), sys.argv[2], sys.argv[3], Path(sys.argv[4])
LAMBDA = float(sys.argv[5]) if len(sys.argv) > 5 else 0.02
D = np.load(fit / "head.npz", allow_pickle=True)
B, NRM, DEL, names = D["basis"].astype(float), D["normals"].astype(float), D["deltas"].astype(float), [str(x) for x in D["names"]]
cz, scale, W = D["cam"]

def rot(X, yaw, pitch=0.0, roll=0.0):
    a, p, r = radians(yaw), radians(pitch), radians(roll)
    Rz = np.array([[cos(a), sin(a), 0], [-sin(a), cos(a), 0], [0, 0, 1]])       # camera yaw a == model turned by -a
    Rx = np.array([[1, 0, 0], [0, cos(p), -sin(p)], [0, sin(p), cos(p)]])
    Ry = np.array([[cos(r), 0, sin(r)], [0, 1, 0], [-sin(r), 0, cos(r)]])
    return X @ Rz.T @ Rx.T @ Ry.T
def cam_px(X, yaw):                      # the fit_export orthographic camera
    Y = rot(X - np.array([0, 0, cz]), yaw)
    return np.stack([(Y[:, 0] / scale + 0.5) * W, (0.5 - Y[:, 2] / scale) * W], 1)

# 1 correspondences on the model's own front render
lm_f, _ = detect(str(fit / "fit_front.png")); lm_q, _ = detect(str(fit / "fit_34.png"))
assert lm_f is not None, "no face found in the model render"
lm_f, NL = lm_f[:468, :2], 468
px = cam_px(B, 0); facing = NRM[:, 1] < -0.15
cand = np.where(facing)[0]
d2 = ((px[cand][None, :, :] - lm_f[:, None, :]) ** 2).sum(-1); vid = cand[d2.argmin(1)]; dist = np.sqrt(d2.min(1))
ok_f = dist < 6.0
ok_q = np.zeros(NL, bool)
if lm_q is not None:
    res = np.linalg.norm(cam_px(B[vid], 40) - lm_q[:468, :2], axis=1); ok_q = ok_f & (res < 14.0)
print(f"correspondences: front {ok_f.sum()}/468 (median {np.median(dist):.1f} px), usable in 3/4: {ok_q.sum()}")

# 2 reference landmarks
Lf, imf = detect(ref_front); Lq, imq = detect(ref_34)
Lf, Lq = Lf[:468, :2], Lq[:468, :2]
iod_f = np.linalg.norm(Lf[33] - Lf[263]); iod_q = np.linalg.norm(Lq[33] - Lq[263])
OVAL_TOP = [10, 338, 297, 332, 284, 251, 109, 67, 103, 54, 21]
OVAL_LOW = [389, 356, 454, 323, 361, 288, 397, 365, 379, 378, 400, 377, 152, 148, 176, 149, 150, 136, 172, 58, 132, 93, 234, 127, 162]
wl = np.ones(NL); wl[OVAL_TOP] = 0.25; wl[OVAL_LOW] = 0.6
wf = wl * ok_f; wq = wl * ok_q * 0.7

# 3 parameters: tied left/right targets
groups, seen = [], set()
for i, t in enumerate(names):
    if i in seen: continue
    if t.startswith("l-") and ("r-" + t[2:]) in names:
        j = names.index("r-" + t[2:]); groups.append((t[2:] + " (l+r)", [i, j])); seen.update([i, j])
    elif t.startswith("r-") and ("l-" + t[2:]) in names:
        continue
    else:
        groups.append((t, [i])); seen.add(i)
K = len(groups)
Bm = B[vid]; Dm = np.stack([DEL[g].sum(0)[vid] for _, g in groups])          # (K, 468, 3)
def shape(w): return Bm + np.tensordot(w, Dm, 1)
def view(X, s, tx, ty, yaw, pitch, roll):
    Y = rot(X - Bm.mean(0), yaw, pitch, roll); return np.stack([s * Y[:, 0] + tx, -s * Y[:, 2] + ty], 1)
def unpack(p): return p[:K], p[K:K + 4], p[K + 4:K + 10]
def resid(p):
    w, a, b = unpack(p); X = shape(w)
    rf = (view(X, a[0], a[1], a[2], 0.0, 0.0, a[3]) - Lf) / iod_f * wf[:, None]
    rq = (view(X, b[0], b[1], b[2], b[3], b[4], b[5]) - Lq) / iod_q * wq[:, None]
    return np.concatenate([rf.ravel(), rq.ravel(), LAMBDA * w])
span = np.ptp(Bm[:, 0])
s0f = np.ptp(Lf[:, 0]) / span; s0q = np.ptp(Lq[:, 0]) / span
p0 = np.concatenate([np.zeros(K), [s0f, Lf[:, 0].mean(), Lf[:, 1].mean(), 0.0], [s0q, Lq[:, 0].mean(), Lq[:, 1].mean(), -40.0, 0.0, 0.0]])
lo = np.concatenate([np.zeros(K), [s0f * 0.5, -1e5, -1e5, -8], [s0q * 0.5, -1e5, -1e5, -70, -15, -10]])
hi = np.concatenate([np.ones(K), [s0f * 2, 1e5, 1e5, 8], [s0q * 2, 1e5, 1e5, -15, 15, 10]])
def rms(p):
    w, a, b = unpack(p); X = shape(w)
    ef = np.linalg.norm(view(X, a[0], a[1], a[2], 0, 0, a[3]) - Lf, axis=1) / iod_f
    eq = np.linalg.norm(view(X, *b) - Lq, axis=1) / iod_q
    return float(np.sqrt((ef[ok_f] ** 2).mean())), float(np.sqrt((eq[ok_q] ** 2).mean())) if ok_q.any() else float("nan")
# pose only first, then everything
def resid_pose(q): return resid(np.concatenate([np.zeros(K), q]))
r0 = least_squares(resid_pose, p0[K:], bounds=(lo[K:], hi[K:]))
p0[K:] = r0.x; before = rms(p0)
r = least_squares(resid, p0, bounds=(lo, hi), max_nfev=60, verbose=0)
after = rms(r.x); w, a, b = unpack(r.x)
print(f"RMS (share of the eye distance) front {before[0]:.3f} -> {after[0]:.3f}, 3/4 {before[1]:.3f} -> {after[1]:.3f}; 3/4 yaw {b[3]:.1f}, pitch {b[4]:.1f}")
targets = {}
for (label, g), wk in sorted(zip(groups, w), key=lambda t: -t[1]):
    if wk < 0.03: continue
    for i in g: targets[names[i]] = round(float(wk), 3)
# cancel opposing incr/decr pairs
for t in list(targets):
    for a_, b_ in (("-incr", "-decr"), ("-up", "-down"), ("-in", "-out"), ("-forward", "-backward")):
        if t.endswith(a_) and (t[:-len(a_)] + b_) in targets:
            o = t[:-len(a_)] + b_; d = targets[t] - targets[o]
            targets.pop(t); targets.pop(o)
            if abs(d) >= 0.03: targets[t if d > 0 else o] = round(abs(d), 3)
P = json.loads(params.read_text()); P["targets"] = targets
P["fit"] = {"rms_front": [round(before[0], 4), round(after[0], 4)], "rms_34": [round(before[1], 4), round(after[1], 4)],
            "ref_front": Path(ref_front).name, "ref_34": Path(ref_34).name, "lambda": LAMBDA, "n_targets": len(targets)}
params.write_text(json.dumps(P, indent=1))
print("targets used:", len(targets)); print(json.dumps(dict(list(targets.items())[:40])))
