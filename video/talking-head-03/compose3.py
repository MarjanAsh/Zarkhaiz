#!/usr/bin/env python3
"""v003 compose: back layer + presenter cutout (camera per section) + front layer, blur dip on section changes,
then voice + ducked music + quiet SFX. usage: compose3.py vNNN | compose3.py still 1.2 5.5 ..."""
import json, os, subprocess, sys
import numpy as np
from PIL import Image, ImageFilter
H = os.path.dirname(os.path.abspath(__file__)); W = f"{H}/work"; FPS = 30; FW, FH = 1080, 1920
c = json.load(open(f"{W}/cues3.json")); tl = json.load(open(f"{W}/timeline.json")); SEG = tl["segments"]; DUR = c["duration"]
N = round(DUR * FPS); SECT = c["sections"]

ease = lambda x: 0.5 - 0.5 * np.cos(np.pi * min(1, max(0, x)))


def scale_at(t):
    """(presenter scale, y of the hair line) at t: eased move over 0.42 s around every section change."""
    s, y = SECT[0][1], SECT[0][2]
    for (t0, s0, y0), (t1, s1, y1) in zip(SECT, SECT[1:]):
        if t >= t1 - 0.12: k = ease((t - (t1 - 0.12)) / 0.42); s = s0 + (s1 - s0) * k; y = y0 + (y1 - y0) * k
    return s * (1 + 0.012 * np.sin(t * 0.9)), y         # slow breathing so the frame is never static


def head_top(t):
    """y of the top of the hair in the base frame (base.py: zoom about 40 % height, +3 % push over the chunk)."""
    for g in SEG:
        a, b = g["out"]
        if a <= t < b or g is SEG[-1]:
            z = g["zoom"] * (1 + 0.03 * (t - a) / max(0.01, b - a)); return 768 - 518 * z
    return 250


def blur_at(t):
    r = 0.0
    for t1, *_ in SECT[1:]: r = max(r, 1 - abs(t - t1) / 0.085)
    return max(0.0, r) * 16


# soft fade of the left/right edges of the cutout (his shoulders are cropped by the phone frame)
ramp = np.ones(FW, np.float32); F = 90
ramp[:F] = np.linspace(0, 1, F) ** 1.5; ramp[-F:] = ramp[:F][::-1]


def person(rgba, t):
    a = rgba[..., 3].astype(np.float32) / 255
    flagged = a[:900, :24].max() > 0.4
    a = np.clip((a - 0.18) / 0.82, 0, 1)                           # tighten the matte a little
    # the matte sometimes keeps a strip of the purple monitor behind him: (1) an opening removes thin bars,
    # (2) saturated purple pixels are never him
    r, g, b = (rgba[..., k].astype(np.int16) for k in range(3))
    purple = (r > g + 14) & (b > g + 22)
    pm = Image.fromarray((purple * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(7)).filter(ImageFilter.GaussianBlur(1.5))
    a = a * (1 - np.asarray(pm, np.float32) / 255)
    half = Image.fromarray((a * 255).astype(np.uint8)).resize((FW // 2, FH // 2), Image.BILINEAR)
    op = half.filter(ImageFilter.MinFilter(27)).filter(ImageFilter.MaxFilter(33)).filter(ImageFilter.GaussianBlur(2))
    a = np.minimum(a, np.asarray(op.resize((FW, FH), Image.BILINEAR), np.float32) / 255)
    # frames where the raw matte reached the LEFT frame edge beside the head (the monitor's top edge was kept):
    # whatever sticks out of the smoothed head outline on that side is cut
    if flagged:
        left = np.array([int(np.argmax(a[y] > 0.5)) if a[y].max() > 0.5 else FW for y in range(1000)])
        pad = np.pad(left, 140, mode="edge"); med = np.array([np.median(pad[y:y + 281]) for y in range(1000)])
        for y in np.where(left < med - 14)[0]:
            x = int(med[y]) - 6; a[y, :max(0, x - 5)] = 0; a[y, max(0, x - 5):x + 5] *= np.linspace(0, 1, x + 5 - max(0, x - 5))
    a = a * ramp[None, :]
    im = Image.fromarray(np.dstack([rgba[..., :3], (a * 255).astype(np.uint8)]), "RGBA")
    s, pin = scale_at(t); w, h = round(FW * s), round(FH * s)
    im = im.resize((w, h), Image.LANCZOS)
    top = max(FH - h, round(pin - s * head_top(t)))               # hair line pinned, never a gap at the bottom
    return im, ((FW - w) // 2, top)


def frame(i, rgba):
    t = i / FPS
    bg = Image.open(f"{W}/back/{i:05d}.jpg").convert("RGBA")
    im, pos = person(rgba, t); bg.alpha_composite(im, pos if pos[1] >= 0 else (pos[0], 0), (0, max(0, -pos[1])))
    bg.alpha_composite(Image.open(f"{W}/front/{i:05d}.png").convert("RGBA"))
    r = blur_at(t)
    out = bg.convert("RGB")
    return out.filter(ImageFilter.GaussianBlur(r)) if r > 0.5 else out


def reader(start=0):
    return subprocess.Popen(["ffmpeg", "-v", "error", "-c:v", "libvpx-vp9", "-i", f"{W}/mat/fg.webm", "-vf", f"select=gte(n\\,{start})",
                             "-vsync", "0", "-f", "rawvideo", "-pix_fmt", "rgba", "-"], stdout=subprocess.PIPE)


if sys.argv[1] == "still":                      # cheap test stills (needs work/stills3/back_<t>.jpg + front_<t>.png)
    os.makedirs(f"{W}/stills3", exist_ok=True)
    for a in sys.argv[2:]:
        t = float(a); i = round(t * FPS)
        raw = subprocess.run(["ffmpeg", "-v", "error", "-c:v", "libvpx-vp9", "-i", f"{W}/mat/fg.webm", "-vf", f"select=eq(n\\,{i})",
                              "-frames:v", "1", "-f", "rawvideo", "-pix_fmt", "rgba", "-"], capture_output=True).stdout
        rgba = np.frombuffer(raw, np.uint8).reshape(FH, FW, 4)
        bg = Image.open(f"{W}/stills3/back_{a}.jpg").convert("RGBA"); im, pos = person(rgba, t)
        bg.alpha_composite(im, pos); bg.alpha_composite(Image.open(f"{W}/stills3/front_{a}.png").convert("RGBA"))
        bg.convert("RGB").resize((540, 960), Image.LANCZOS).save(f"{W}/stills3/comp_{a}.jpg", quality=90)
    sys.exit()

ver = sys.argv[1]; vid = f"{W}/v3_video.mp4"
enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{FW}x{FH}", "-r", str(FPS), "-i", "-",
                        "-c:v", "libx264", "-preset", "slow", "-crf", "17", "-profile:v", "high", "-pix_fmt", "yuv420p", vid], stdin=subprocess.PIPE)
rd = reader(); n = FW * FH * 4
for i in range(N):
    raw = rd.stdout.read(n)
    if len(raw) < n: print("cutout ended at frame", i); break
    enc.stdin.write(frame(i, np.frombuffer(raw, np.uint8).reshape(FH, FW, 4)).tobytes())
    if i % 300 == 0: print("frame", i, "/", N, flush=True)
enc.stdin.close(); enc.wait(); rd.kill()

# ---- audio: voice + music (ducked, silent in the two stops) + SFX ----
inp = ["-i", vid, "-i", f"{W}/voice.wav", "-i", f"{W}/snd/music.wav"]
names = sorted({s["name"] for s in c["sfx"]}); idx = {}; fc = []; labs = []
for nme in names: idx[nme] = 3 + len(idx); inp += ["-i", f"{W}/snd/{nme}.wav"]
for nme in names:
    use = [s for s in c["sfx"] if s["name"] == nme]; k = len(use)
    fc.append(f"[{idx[nme]}:a]asplit={k}" + "".join(f"[{nme}{j}]" for j in range(k)) if k > 1 else f"[{idx[nme]}:a]anull[{nme}0]")
    for j, s in enumerate(use):
        d = int(s["t"] * 1000); fc.append(f"[{nme}{j}]volume={s['gain']},adelay={d}|{d}[x{nme}{j}]"); labs.append(f"[x{nme}{j}]")
mute = "".join(f",volume=0:enable='between(t,{a:.3f},{b:.3f})'" for a, b in c["music_stops"])
fc.append("[1:a]asplit=2[vo][vk]")
fc.append(f"[2:a]volume=0.36{mute}[mu];[mu][vk]sidechaincompress=threshold=0.03:ratio=6:attack=20:release=350:makeup=1[mud]")
fc.append(f"{''.join(labs)}amix=inputs={len(labs)}:normalize=0[fx]")
fc.append("[vo][mud][fx]amix=inputs=3:normalize=0:duration=first,loudnorm=I=-14:TP=-1.5:LRA=8,aresample=48000[a]")
out = f"{H}/out/th03_followup_{ver}.mp4"
subprocess.run(["ffmpeg", "-v", "error", "-y", *inp, "-filter_complex", ";".join(fc), "-map", "0:v", "-map", "[a]", "-c:v", "copy",
                "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", "-shortest", out], check=True)
print(out)
