#!/usr/bin/env python3
"""Stage 4: base video + overlay frames + voice + ducked music + SFX -> out/th03_followup_vNNN.mp4 (-14 LUFS)."""
import json, subprocess, os, sys
H = os.path.dirname(os.path.abspath(__file__)); W = os.path.join(H, "work")
ver = sys.argv[1] if len(sys.argv) > 1 else "v001"
c = json.load(open(os.path.join(W, "cues.json")))
inp = ["-i", f"{W}/base.mp4", "-framerate", "30", "-i", f"{W}/ov/%05d.png", "-i", f"{W}/voice.wav", "-i", f"{W}/snd/music.wav"]
names = sorted({s["name"] for s in c["sfx"]}); idx = {}
for n in names: idx[n] = 4 + len(idx); inp += ["-i", f"{W}/snd/{n}.wav"]
fc = ["[0:v][1:v]overlay=format=auto,format=yuv420p[v]"]
# split each sfx input as many times as it is used
use = {n: [s for s in c["sfx"] if s["name"] == n] for n in names}; labs = []
for n in names:
    k = len(use[n]); fc.append(f"[{idx[n]}:a]asplit={k}" + "".join(f"[{n}{i}]" for i in range(k)) if k > 1 else f"[{idx[n]}:a]anull[{n}0]")
    for i, s in enumerate(use[n]):
        d = max(0, int(s["t"] * 1000)); fc.append(f"[{n}{i}]volume={s['gain']},adelay={d}|{d}[x{n}{i}]"); labs.append(f"[x{n}{i}]")
fc.append("[2:a]asplit=2[vo][vk]")
fc.append("[3:a]volume=0.55[mu];[mu][vk]sidechaincompress=threshold=0.03:ratio=6:attack=20:release=350:makeup=1[mud]")
fc.append(f"{''.join(labs)}amix=inputs={len(labs)}:normalize=0[fx]")
fc.append("[vo][mud][fx]amix=inputs=3:normalize=0:duration=first,loudnorm=I=-14:TP=-1.5:LRA=8,aresample=48000[a]")
out = os.path.join(H, "out", f"th03_followup_{ver}.mp4")
subprocess.run(["ffmpeg", "-v", "error", "-y", *inp, "-filter_complex", ";".join(fc), "-map", "[v]", "-map", "[a]",
                "-c:v", "libx264", "-preset", "slow", "-crf", "17", "-profile:v", "high", "-pix_fmt", "yuv420p",
                "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", "-shortest", out], check=True)
print(out)
