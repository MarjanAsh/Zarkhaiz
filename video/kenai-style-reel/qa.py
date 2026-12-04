"""Export QA for the reel with plain ffmpeg/ffprobe (the checks of the video-export-qa skill, without its Mac toolchain).

Usage: python3 video/kenai-style-reel/qa.py <video.mp4> <out_dir> [--cuts 2.625,5.75,...] [--holds a-b,...]
Writes <out_dir>/qa.json, qa.md, contact.jpg, open_*.jpg, mid.jpg, end.jpg, cut_<t>_before/after.jpg.
Automated: container, H.264 yuv420p, size, fps, AAC 48 kHz, A/V duration match, full decode, black frames, frozen
stretches, loudness (integrated, true peak), silences, and single-frame brightness dips or jumps away from the cuts
(the project's "no blinking" rule). Looking and listening stay manual and are listed as such.
"""
import json, re, subprocess, sys
from pathlib import Path
import numpy as np

V = sys.argv[1]; OUT = Path(sys.argv[2]); OUT.mkdir(parents=True, exist_ok=True)
def opt(name, default=""):
    return sys.argv[sys.argv.index(name) + 1] if name in sys.argv else default
CUTS = [float(x) for x in opt("--cuts").split(",") if x]
def run(cmd): return subprocess.run(cmd, capture_output=True, text=True)
R = []
def rec(check, status, evidence): R.append({"check": check, "status": status, "evidence": str(evidence)})

p = json.loads(run(["ffprobe", "-v", "error", "-show_format", "-show_streams", "-of", "json", V]).stdout)
vs = [s for s in p["streams"] if s["codec_type"] == "video"]; au = [s for s in p["streams"] if s["codec_type"] == "audio"]
v = vs[0]; dur = float(p["format"]["duration"]); fps = eval(v["r_frame_rate"]); nfr = int(v.get("nb_frames", 0))
rec("container / duration", "PASS", f"{p['format']['format_name']}, {dur:.3f} s, {int(p['format']['size']) / 1e6:.1f} MB")
rec("video codec", "PASS" if v["codec_name"] == "h264" and v["pix_fmt"] == "yuv420p" else "FAIL", f"{v['codec_name']} {v['pix_fmt']}")
rec("dimensions", "PASS" if (v["width"], v["height"]) == (1080, 1920) else "FAIL", f"{v['width']}x{v['height']}")
rec("frame rate", "PASS" if abs(fps - 24) < 0.01 else "WARN", f"{v['r_frame_rate']} ({nfr} frames)")
rec("streams", "PASS" if len(vs) == 1 and len(au) == 1 else "FAIL", f"{len(vs)} video, {len(au)} audio")
if au:
    a = au[0]; rec("audio codec", "PASS" if a["codec_name"] == "aac" and a["sample_rate"] == "48000" else "WARN", f"{a['codec_name']} {a['sample_rate']} Hz {a.get('channels')} ch")
    d = abs(float(a["duration"]) - float(v["duration"])); rec("A/V duration match", "PASS" if d <= 2 / fps + 0.03 else "FAIL", f"video {v['duration']} s, audio {a['duration']} s, diff {d:.3f} s")
e = run(["ffmpeg", "-v", "error", "-i", V, "-f", "null", "-"]).stderr.strip()
rec("full decode", "PASS" if not e else "FAIL", e[:200] or "no errors")
e = run(["ffmpeg", "-i", V, "-vf", "blackdetect=d=0.2:pix_th=0.10", "-an", "-f", "null", "-"]).stderr
b = re.findall(r"black_start:([\d.]+) black_end:([\d.]+)", e); rec("black frames (>= 0.2 s)", "PASS" if not b else "FAIL", b or "none")
e = run(["ffmpeg", "-i", V, "-vf", "freezedetect=n=0.003:d=1", "-an", "-f", "null", "-"]).stderr
f = re.findall(r"freeze_start: ([\d.]+)", e); rec("frozen stretches (>= 1 s)", "PASS" if not f else "WARN", f or "none")
if au:
    e = run(["ffmpeg", "-i", V, "-af", "ebur128=peak=true", "-vn", "-f", "null", "-"]).stderr
    I = float(re.findall(r"I:\s+(-?[\d.]+) LUFS", e)[-1]); tp = max(float(x) for x in re.findall(r"Peak:\s+(-?[\d.]+) dBFS", e))
    rec("integrated loudness", "PASS" if -16 <= I <= -12 else "WARN", f"{I} LUFS (target -14 +/- 2)")
    rec("true peak", "PASS" if tp <= -1.0 else "FAIL", f"{tp} dBTP (limit -1)")
    e = run(["ffmpeg", "-i", V, "-af", "silencedetect=n=-45dB:d=0.6", "-vn", "-f", "null", "-"]).stderr
    s = re.findall(r"silence_start: ([\d.]+)", e); rec("silences (>= 0.6 s under -45 dB)", "PASS" if not s else "WARN", s or "none")

# per-frame brightness: single-frame dips or jumps away from the cuts ("no blinking")
raw = subprocess.run(["ffmpeg", "-v", "error", "-i", V, "-vf", "scale=54:96,format=gray", "-f", "rawvideo", "-"], capture_output=True).stdout
Y = np.frombuffer(raw, np.uint8).reshape(-1, 96 * 54).mean(1); n = len(Y); flick = []
for i in range(1, n - 1):
    if any(abs(i / fps - c) < 2.5 / fps for c in CUTS): continue
    d0, d1 = Y[i] - Y[i - 1], Y[i] - Y[i + 1]
    if abs(d0) > 3.0 and abs(d1) > 3.0 and d0 * d1 > 0: flick.append((round(i / fps, 3), round(float(d0), 1)))
rec("single-frame brightness dips/jumps", "PASS" if not flick else "FAIL", flick or f"none in {n} frames (mean luma {Y.mean():.1f}, min {Y.min():.1f}, max {Y.max():.1f})")
jumps = [(round(i / fps, 3), round(float(Y[i] - Y[i - 1]), 1)) for i in range(1, n) if abs(Y[i] - Y[i - 1]) > 6 and not any(abs(i / fps - c) < 1.5 / fps for c in CUTS)]
rec("brightness steps away from cuts", "PASS" if not jumps else "WARN", jumps or "none")

def grab(t, name): run(["ffmpeg", "-v", "error", "-y", "-ss", f"{max(0, t):.3f}", "-i", V, "-frames:v", "1", "-vf", "scale=540:-1", "-q:v", "3", str(OUT / name)])
for t in (0.0, 0.5, 1.0, 2.0, 3.0): grab(t, f"open_{t:.1f}.jpg")
grab(dur / 2, "mid.jpg"); grab(dur - 1.5 / fps, "end.jpg")
for c in CUTS: grab(c - 1.2 / fps, f"cut_{c:06.3f}_before.jpg"); grab(c + 0.2 / fps, f"cut_{c:06.3f}_after.jpg")
cols = 8; rows = int(np.ceil(dur / cols)) if dur > cols else 1
rows = max(1, int(np.ceil(dur * 2 / cols)))
run(["ffmpeg", "-v", "error", "-y", "-i", V, "-vf", f"fps=2,scale=200:-1,tile={cols}x{rows}", "-frames:v", "1", "-q:v", "4", str(OUT / "contact.jpg")])

(OUT / "qa.json").write_text(json.dumps({"video": V, "results": R}, indent=1))
md = [f"# QA: {Path(V).name}", "", "| Check | Result | Evidence |", "|---|---|---|"] + [f"| {r['check']} | {r['status']} | {r['evidence']} |" for r in R]
(OUT / "qa.md").write_text("\n".join(md) + "\n")
for r in R: print(f"{r['status']:5s} {r['check']}: {r['evidence'][:150]}")
