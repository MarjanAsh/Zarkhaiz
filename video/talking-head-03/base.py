#!/usr/bin/env python3
"""Stage 1: base cut. Every pause removed, jump zooms + a slow push-in per chunk.
Writes work/base.mp4 (no audio), work/voice.wav (clean voice) and work/timeline.json
(output start/end of every chunk)."""
import json, subprocess, os
H = os.path.dirname(os.path.abspath(__file__)); W = os.path.join(H, "work")
edl = json.load(open(os.path.join(H, "edl.json")))["chunks"]
PRE, POST = 0.04, 0.05
FPS = 30
PUSH = 0.0  # v004: no push-in, no crop (the user: keep the original framing)

segs, t = [], 0.0
for a, b, text, z in edl:
    s, e = a - PRE, b + POST
    # frame-exact lengths so audio and picture stay in sync
    n = round((e - s) * FPS); e = s + n / FPS
    segs.append({"src": [round(s, 4), round(e, 4)], "out": [round(t, 4), round(t + n / FPS, 4)], "text": text, "zoom": z})
    t += n / FPS
json.dump({"duration": t, "segments": segs}, open(os.path.join(W, "timeline.json"), "w"), indent=1)

fc = []
for i, g in enumerate(segs):
    s, e = g["src"]; d = e - s; z = g["zoom"]
    # slow push: +3% over the chunk; scale per frame (lanczos) then crop, face anchored at 40% height
    zz = f"({z}*(1+{PUSH}*t/{d:.3f}))"
    fc.append(f"[0:v]trim={s}:{e},setpts=PTS-STARTPTS,scale=w='trunc(1080*{zz}/2)*2':h='trunc(1920*{zz}/2)*2':eval=frame:flags=lanczos,"
              f"crop=1080:1920:(iw-1080)/2:(ih-1920)*0.4,unsharp=5:5:0.35,setsar=1,fps={FPS}[v{i}]")
    fc.append(f"[0:a]atrim={s}:{e},asetpts=PTS-STARTPTS,afade=t=in:d=0.012,afade=t=out:st={d-0.012:.4f}:d=0.012[a{i}]")
n = len(segs)
fc.append("".join(f"[v{i}]" for i in range(n)) + f"concat=n={n}:v=1:a=0[v]")
fc.append("".join(f"[a{i}]" for i in range(n)) + f"concat=n={n}:v=0:a=1,"
          "highpass=f=75,afftdn=nr=10:nf=-45,equalizer=f=3200:t=q:w=1.2:g=2.5,equalizer=f=250:t=q:w=1:g=-2,"
          "acompressor=threshold=0.08:ratio=3.5:attack=4:release=90:makeup=1.6[a]")
src = os.path.join(W, "sdr2.mov")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", src, "-filter_complex", ";".join(fc),
                "-map", "[v]", "-c:v", "libx264", "-preset", "medium", "-crf", "14", "-pix_fmt", "yuv420p", os.path.join(W, "base.mp4"),
                "-map", "[a]", "-ar", "48000", "-ac", "2", os.path.join(W, "voice.wav")], check=True)
print(f"base: {n} chunks, {t:.2f} s")
