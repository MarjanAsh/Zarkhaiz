"""Wait for Muse bridge tasks and download their assets (clips or images), with a frame strip per clip.

Usage: python3 video/kenai-style-reel/fetch.py <name>=<task id>[@2] ...      (@2 = muse_secondary account)
Saves clips/<name>.mp4 (or frames/<name>.png for an image asset) and clips/<name>_strip.jpg (8 frames).
In a cloud session the proxy adds the bridge token; elsewhere set MUSE_BRIDGE_TOKEN.
"""
import hashlib, json, os, subprocess, sys, time, urllib.request
from pathlib import Path
HERE = Path(__file__).resolve().parent
B = "https://zarkhaiz.duckdns.org/muse-bridge"
HDR = {"X-Muse-Bridge-Token": os.environ["MUSE_BRIDGE_TOKEN"]} if os.environ.get("MUSE_BRIDGE_TOKEN") else {}
def get(p, raw=False):
    d = urllib.request.urlopen(urllib.request.Request(B + p, headers=HDR), timeout=180).read()
    return d if raw else json.loads(d)
jobs = {}
for a in sys.argv[1:]:
    n, tid = a.split("="); acc = "/accounts/muse-2" if tid.endswith("@2") else ""; jobs[n] = (tid.split("@")[0], acc)
t0 = time.time(); done = {}; last = {}
while time.time() - t0 < 1500 and len(done) < len(jobs):
    for n, (tid, acc) in jobs.items():
        if n in done: continue
        try: t = get(f"{acc}/tasks/{tid}")
        except Exception as e: t = {"status": "http " + str(e)[:40]}
        st = t.get("status")
        if st != last.get(n): print(int(time.time() - t0), "s", n, st, flush=True); last[n] = st
        if st in ("completed", "failed", "error", "needs_review", "expired"): done[n] = t
    if len(done) < len(jobs): time.sleep(12)
for n, t in done.items():
    assets = t.get("assets") or []
    vids = [a for a in assets if a["name"].lower().endswith((".mp4", ".webm"))]
    imgs = [a for a in assets if a["name"].lower().endswith((".png", ".jpg", ".jpeg", ".webp"))]
    txt = ((t.get("result") or {}).get("text") or "") if isinstance(t.get("result"), dict) else str(t.get("result") or "")
    if not vids and not imgs:
        print(n, "NO ASSET:", t.get("status"), txt[-400:].replace("\n", " "), t.get("error")); continue
    a = (vids or imgs)[0]; d = get(f"{jobs[n][1]}/files/{a['id']}", raw=True)
    ok = hashlib.sha256(d).hexdigest() == a.get("sha256")
    if vids:
        p = HERE / "clips" / f"{n}.mp4"; p.write_bytes(d)
        info = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height,r_frame_rate,nb_frames", "-of", "csv=p=0", str(p)], capture_output=True, text=True).stdout.strip()
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(p), "-vf", "fps=1.6,scale=-1:640,tile=8x1", "-frames:v", "1", str(p).replace(".mp4", "_strip.jpg")])
    else:
        p = HERE / "frames" / (n + Path(a["name"]).suffix.lower()); p.write_bytes(d); info = ""
    print(n, "saved", p.relative_to(HERE), len(d), "sha ok", ok, info, "|", txt[-200:].replace("\n", " "))
