"""Hair for the rigged character: cut the hair off the generated wig-on-mannequin mesh and fit it to the MPFB head.

Usage: ~/.video-pipeline/venvs/char3d/bin/python mascot/model3d/rig/prep_hair.py <wig textured_mesh.glb> <fit_dir>
           <design head_front.png> <out_dir> [--yaw DEG] [--scale S] [--dx M] [--dy M] [--dz M] [--smooth N]
1 the texture splits hair (dark) from the mannequin (light grey); 2 the wig is turned so the mannequin's face looks
forward (mean normal of its face); 3 size and height come from the design front view, measured against the eye
distance (hair width, hair top above the eyes), and the depth from the mannequin's forehead meeting the model's
forehead; 4 the hair is smoothed and saved as <out_dir>/hair.glb in the model's rest-pose coordinates, and
<out_dir>/hair.json lists the head vertices under the hair (the scalp is painted dark there) with the numbers used.
(A first version registered the mannequin's face to the head by ICP: unstable, a generic face does not match his.)
The optional arguments are manual corrections applied last, about the head centre.
"""
import json, sys
from math import radians, cos, sin
from pathlib import Path
import numpy as np, trimesh
from scipy.spatial import cKDTree
sys.path.insert(0, str(Path(__file__).resolve().parent))
from landmarks import detect

a = sys.argv; wig, fit, design, out = Path(a[1]), Path(a[2]), a[3], Path(a[4]); out.mkdir(parents=True, exist_ok=True)
def opt(n, d): return float(a[a.index(n) + 1]) if n in a else d
s = trimesh.load(wig); g = list(s.geometry.values())[0] if hasattr(s, "geometry") else s
V = np.asarray(g.vertices, float); F = np.asarray(g.faces)
if hasattr(s, "graph"):                                                    # the file's node transform (trimesh keeps raw geometry)
    node = s.graph.nodes_geometry[0]; T, _ = s.graph[node]; V = V @ T[:3, :3].T + T[:3, 3]
V = np.stack([V[:, 0], -V[:, 2], V[:, 1]], 1)                              # glTF (Y up) -> Blender (Z up, front -Y)
img = np.asarray(g.visual.material.baseColorTexture.convert("RGB"), float) / 255.0
uv = np.asarray(g.visual.uv); h, w = img.shape[:2]
px = img[np.clip(((1 - uv[:, 1]) * (h - 1)).astype(int), 0, h - 1), np.clip((uv[:, 0] * (w - 1)).astype(int), 0, w - 1)]
lum = px @ np.array([0.299, 0.587, 0.114]); sat = px.max(1) - px.min(1)
hair_v = (lum < 0.50) | (sat > 0.16)
hair_f = hair_v[F].all(1)                                                  # all three corners: no long faces into the mannequin
zc_h = np.median(V[hair_v][:, 2])
mm = trimesh.Trimesh(V, F[~hair_v[F].any(1)], process=False)                # pure mannequin faces
cen = mm.triangles_center; band = (cen[:, 2] > zc_h - 0.75) & (cen[:, 2] < zc_h + 0.25)
n = (mm.face_normals[band] * mm.area_faces[band][:, None]).sum(0); yaw_face = np.degrees(np.arctan2(n[0], -n[1]))
def rz(deg):
    c, s_ = cos(radians(deg)), sin(radians(deg)); return np.array([[c, -s_, 0], [s_, c, 0], [0, 0, 1]])
R = rz(-yaw_face)                                                           # turn the face to -Y
Vr = V @ R.T; man = cen[band] @ R.T
hv = Vr[hair_v]; x0 = float(np.median(man[:, 0]))
print(f"hair vertices {hair_v.mean():.2f}; mannequin face looks {yaw_face:.1f} deg off the front; raw hair width {np.ptp(np.percentile(hv[:, 0], [0.5, 99.5])):.3f}")

# measurements on the design front view (hair = dark pixels), in units of the outer-eye distance
L, im = detect(design); L = L[:468, :2]; iod = np.linalg.norm(L[33] - L[263]); eye_y = (L[33, 1] + L[263, 1]) / 2; cx = (L[33, 0] + L[263, 0]) / 2
grey = im.astype(float) @ np.array([0.299, 0.587, 0.114])
dark = grey < 70; brow_y = min(L[105, 1], L[334, 1])
rows = np.where(dark[: int(brow_y)].sum(1) > 8)[0]; top_y = rows.min()
cols = np.where(dark[int(top_y): int(eye_y)].sum(0) > 8)[0]
hair_w = (cols.max() - cols.min()) / iod; hair_top = (eye_y - top_y) / iod; hair_cx = ((cols.max() + cols.min()) / 2 - cx) / iod
face_w = np.linalg.norm(L[234] - L[454]) / iod
print(f"design: hair width {hair_w:.3f}, hair top above eyes {hair_top:.3f}, face width {face_w:.3f}, hair centre offset {hair_cx:+.3f} (x eye distance)")

# the model: fitted head in rest pose and its eye distance / eye height from the landmarks of the fitted render
D = np.load(fit / "head.npz", allow_pickle=True); cz, scale, W = D["cam"]
Lm, _ = detect(str(fit / "fitted_front.png")); Lm = Lm[:468, :2]
mx = (Lm[:, 0] / W - 0.5) * scale; mz = cz + (0.5 - Lm[:, 1] / W) * scale
iod_m = float(np.hypot(mx[33] - mx[263], mz[33] - mz[263])); z_eyes = float((mz[33] + mz[263]) / 2); x_mid = float((mx[33] + mx[263]) / 2)
P = json.loads((Path(__file__).resolve().parent / "params.json").read_text())
B, DEL, names = D["basis"].astype(float), D["deltas"].astype(float), [str(x) for x in D["names"]]
X = B.copy()
for t, wgt in P["targets"].items():
    if t in names: X += wgt * DEL[names.index(t)]
XH = X[(np.abs(X[:, 0]) < 0.115) & (X[:, 2] > X[:, 2].max() - 0.26)]
z_brow = float((mz[105] + mz[334]) / 2)
y_forehead = float(XH[(np.abs(XH[:, 0]) < 0.02) & (np.abs(XH[:, 2] - (z_brow + 0.02)) < 0.008)][:, 1].min())

sc = hair_w * iod_m / float(np.ptp(np.percentile(hv[:, 0], [0.5, 99.5]))) * opt("--scale", 1.0)
# mannequin forehead: its most forward point in the centre, just under the hair front
front_hair_z = float(np.percentile(hv[np.abs(hv[:, 0] - x0) < 0.08][:, 2], 20))
mf = man[(np.abs(man[:, 0] - x0) < 0.06) & (man[:, 2] < front_hair_z) & (man[:, 2] > front_hair_z - 0.25)]
y_man = float(mf[:, 1].min()) if len(mf) else float(man[:, 1].min())
tx = x_mid + hair_cx * iod_m - sc * float(np.mean(np.percentile(hv[:, 0], [0.5, 99.5])))
tz = z_eyes + hair_top * iod_m - sc * float(np.percentile(hv[:, 2], 99.8))
ty = y_forehead - sc * y_man
c = XH.mean(0); R2 = rz(opt("--yaw", 0.0)); off = np.array([opt("--dx", 0.0), opt("--dy", 0.0), opt("--dz", 0.0)])
def xf(Pts): return ((sc * (Pts @ R.T) + np.array([tx, ty, tz])) - c) @ R2.T + c + off
hair = trimesh.Trimesh(V, F[hair_f], process=False); hair.remove_unreferenced_vertices()
parts = hair.split(only_watertight=False); big = max(len(p.faces) for p in parts)
hair = trimesh.util.concatenate([p for p in parts if len(p.faces) > 0.004 * big and p.centroid[2] > zc_h - 0.7])
hair.vertices = xf(np.asarray(hair.vertices))
it = int(opt("--smooth", 8))
if it: trimesh.smoothing.filter_taubin(hair, lamb=0.5, nu=-0.53, iterations=it)
Hv = np.asarray(hair.vertices)
ht = cKDTree(Hv); d, idx = ht.query(X); rc = np.linalg.norm(X - c, axis=1); rh = np.linalg.norm(Hv[idx] - c, axis=1)
under = (d < 0.03) & (rh > rc - 0.004) & (X[:, 2] > z_brow)
exp = trimesh.Trimesh(np.stack([Hv[:, 0], Hv[:, 2], -Hv[:, 1]], 1), hair.faces, process=False)   # back to glTF axes
exp.export(out / "hair.glb")
meta = {"faces": int(len(hair.faces)), "scalp_under_hair": [int(i) for i in D["head_index"][under]], "scale": round(float(sc), 5),
        "yaw_face": round(float(yaw_face), 2), "design": {"hair_width": round(float(hair_w), 3), "hair_top": round(float(hair_top), 3), "face_width": round(float(face_w), 3)},
        "model": {"eye_distance_m": round(iod_m, 4), "z_eyes": round(z_eyes, 4), "y_forehead": round(y_forehead, 4)},
        "bounds": np.round(hair.bounds, 4).tolist(), "head_bounds": np.round([XH.min(0), XH.max(0)], 4).tolist()}
(out / "hair.json").write_text(json.dumps(meta)); print({k: v for k, v in meta.items() if k != "scalp_under_hair"}, "scalp verts", int(under.sum()))
