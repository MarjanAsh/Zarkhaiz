"""Front-view face ratios from MediaPipe landmarks, for comparing a render with the reference.

Usage: ~/.video-pipeline/venvs/char3d/bin/python mascot/model3d/rig/face_metrics.py <image> [...]
All values are shares of the distance between the outer eye corners (so image scale does not matter).
"""
import sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parent))
from landmarks import detect

def d(L, a, b): return float(np.linalg.norm(L[a, :2] - L[b, :2]))
def metrics(L):
    e = d(L, 33, 263)
    eye_y = (L[33, 1] + L[263, 1] + L[133, 1] + L[362, 1]) / 4
    return {
        "face width (ear to ear)": d(L, 234, 454) / e, "jaw width (jaw angles)": d(L, 172, 397) / e,
        "cheek width at mouth": d(L, 58, 288) / e, "chin width": d(L, 149, 378) / e,
        "eye inner gap": d(L, 133, 362) / e, "eye width": (d(L, 33, 133) + d(L, 362, 263)) / 2 / e,
        "eye opening": (d(L, 159, 145) + d(L, 386, 374)) / 2 / e,
        "brow to eye": ((L[159, 1] - L[105, 1]) + (L[386, 1] - L[334, 1])) / 2 / e,
        "nose width": d(L, 129, 358) / e, "nose length (eyes to base)": (L[2, 1] - eye_y) / e,
        "mouth width": d(L, 61, 291) / e, "eyes to mouth": (L[13, 1] - eye_y) / e,
        "eyes to chin": (L[152, 1] - eye_y) / e, "mouth to chin": (L[152, 1] - L[13, 1]) / e,
        "forehead (top to eyes)": (eye_y - L[10, 1]) / e,
    }
if __name__ == "__main__":
    cols = []
    for p in sys.argv[1:]:
        L, _ = detect(p); cols.append((Path(p).stem[:16], metrics(L) if L is not None else None))
    keys = list(next(m for _, m in cols if m).keys())
    print(f"{'ratio':28s}" + "".join(f"{n:>18s}" for n, _ in cols))
    for k in keys:
        print(f"{k:28s}" + "".join(f"{(m[k] if m else float('nan')):18.3f}" for _, m in cols))
