"""Full v2 key set: the gesture keys of tools/gen_keys.py, made as edits of raw_v2/new_master.png (Nov 28).

Usage: python3 mascot/anim/raw_v2/gen_keys_v2.py <phase>     phase = end | mid | q   (run in that order, push between)
       python3 mascot/anim/raw_v2/gen_keys_v2.py only <name> ...
Skips files that exist. Same prompts as tools/gen_keys.py; relaxedL/R_end are not made (new_master is the relaxed
stance). End keys get the three character references too; mid/q keys get only the base and the motion refs, so the
"second attached image" in their prompts is the motion reference. Each result is checked against new_master
(head and leg difference, figure top and feet); a failing one is retried, at most 3 tries.
Refs travel as raw.githubusercontent.com URLs (see make_v2.py), so a phase's inputs must be pushed first.
"""
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE)); sys.path.insert(0, str(HERE.parent / "tools"))
from gen_keys import KEYS, REFS  # noqa: E402
from make_v2 import job, REFS as CHAR_REFS, LOOK  # noqa: E402

MASTER = HERE / "new_master.png"
SKIP = {"relaxedL_end", "relaxedR_end"}
KEEP = (" Everything else must stay pixel-identical to the base image: the same man, face, expression, head position, "
        "torso, legs, shoes, scale, position in the frame, lighting and the pure white background. " + LOOK)


def refs_of(name):
    if name in REFS:
        return REFS[name]
    if name.endswith("_mid") and name != "countL_mid":
        return [name.split("_")[0] + "_end"]
    return []


def phase(name):
    if name.endswith("_q1") or name.endswith("_q3"):
        return "q"
    if name.endswith("_mid") and name != "countL_mid":
        return "mid"
    return "end"


M = np.asarray(Image.open(MASTER).convert("L"), float)


def bbox(a):
    ys, xs = np.where(a < 235)
    return ys.min(), ys.max()


MT, MB = bbox(M)


def check(p):
    a = np.asarray(Image.open(p).convert("L"), float)
    head = np.abs(a[60:330, 350:700] - M[60:330, 350:700]).mean()
    legs = np.abs(a[1050:1480, 250:800] - M[1050:1480, 250:800]).mean()
    t, b = bbox(a)
    ok = head < 8 and legs < 6 and abs(t - MT) <= 8 and abs(b - MB) <= 8
    return ok, f"head {head:.1f} legs {legs:.1f} top {t - MT:+d} feet {b - MB:+d}"


def one(name):
    out = HERE / f"{name}.png"
    if out.exists():
        return f"skip {name}"
    motion = [HERE / f"{r}.png" for r in refs_of(name)]
    imgs = [MASTER] + motion + ([] if motion else CHAR_REFS)
    log = []
    for t in range(3):
        tmp = HERE / f".try_{name}_{t}.png"
        try:
            jid = job(tmp, KEYS[name] + KEEP, imgs, True)
        except Exception as e:
            log.append(f"try{t + 1} ERROR {str(e)[:160]}")
            if "USAGE LIMIT" in str(e):
                break
            continue
        ok, msg = check(tmp)
        log.append(f"try{t + 1} {jid} {msg} {'OK' if ok else 'REJECT'}")
        if ok:
            tmp.rename(out)
            break
    for f in HERE.glob(f".try_{name}_*.png"):
        f.unlink()
    res = f"{'ok' if out.exists() else 'FAIL'} {name}: " + "; ".join(log)
    with open(HERE / "gen_log.txt", "a") as fh:
        fh.write(res + "\n")
    return res


if __name__ == "__main__":
    names = sys.argv[2:] if sys.argv[1] == "only" else [n for n in KEYS if n not in SKIP and phase(n) == sys.argv[1]]
    with ThreadPoolExecutor(4) as ex:
        for r in ex.map(one, names):
            print(r, flush=True)
