"""Wait for Muse video tasks, download the clips and make a frame strip of each.

Usage: python3 video/outputdm-reel-muse/fetch_clips.py s1=<task id>[@2] s3=<task id>@2 ...   (@2 = muse_secondary account)
Saves clips/<shot>_v001.mp4 (next free version) and clips/<shot>_vNNN_strip.jpg (8 frames). Token: the muse-vps entry
of ~/.claude.json, read at run time.
"""
import hashlib, json, os, subprocess, sys, time, urllib.request
from pathlib import Path
D = Path(__file__).resolve().parent / "clips"; D.mkdir(exist_ok=True)
tok = json.load(open(os.path.expanduser("~/.claude.json")))["mcpServers"]["muse-vps"]["headers"]["X-Muse-Bridge-Token"]
B = "https://zarkhaiz.duckdns.org/muse-bridge"
def get(p, raw=False):
    d = urllib.request.urlopen(urllib.request.Request(B + p, headers={"X-Muse-Bridge-Token": tok}), timeout=180).read()
    return d if raw else json.loads(d)
jobs = {}
for a in sys.argv[1:]:
    shot, tid = a.split("="); acc = "/accounts/muse-2" if tid.endswith("@2") else ""; jobs[shot] = (tid.split("@")[0], acc)
t0 = time.time(); done = {}; last = {}
while time.time() - t0 < 560 and len(done) < len(jobs):
    for n, (tid, acc) in jobs.items():
        if n in done: continue
        try: t = get(f"{acc}/tasks/{tid}")
        except Exception as e: t = {"status": "http " + str(e)[:40]}
        st = t.get("status")
        if st != last.get(n): print(int(time.time() - t0), "s", n, st, flush=True); last[n] = st
        if st in ("completed", "failed", "error", "needs_review", "expired"): done[n] = t
    time.sleep(12)
for n, t in done.items():
    vids = [a for a in (t.get("assets") or []) if a["name"].lower().endswith((".mp4", ".webm"))]
    if not vids:
        print(n, "NO VIDEO:", t.get("status"), ((t.get("result") or {}).get("text") or "")[-300:].replace("\n", " "), t.get("error")); continue
    a = vids[0]; d = get(f"{jobs[n][1]}/files/{a['id']}", raw=True)
    v = 1
    while (D / f"{n}_v{v:03d}.mp4").exists(): v += 1
    p = D / f"{n}_v{v:03d}.mp4"; p.write_bytes(d)
    info = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height,r_frame_rate,nb_frames", "-of", "csv=p=0", str(p)], capture_output=True, text=True).stdout.strip()
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(p), "-vf", "fps=1.6,scale=-1:640,tile=8x1", "-frames:v", "1", str(p).replace(".mp4", "_strip.jpg")])
    print(n, "saved", p.name, len(d), "sha ok", hashlib.sha256(d).hexdigest() == a["sha256"], info)
