#!/usr/bin/env python3
"""Casual talking-head edit (ffmpeg only).

For each clip: cut long pauses, add jump zooms (punch-in on the punchline),
Roman Urdu captions (ASS, burnt in), one low boom on the punchline and a very
quiet synthesized music bed. Output 1080x1920, 30 fps, -14 LUFS.

usage: python3 build.py A|B [version]   (e.g. python3 build.py A v001)
"""
import json, subprocess, sys, os

HERE = os.path.dirname(os.path.abspath(__file__))
CLIPS = json.load(open(os.path.join(HERE, "clips.json")))


def sh(cmd):
    print("+", " ".join(cmd)[:300]); subprocess.run(cmd, check=True)


def keep_segments(c):
    """Speech parts to keep: every pause longer than MAXP is shortened."""
    keeps, t = [], c["start"]
    for s, e in c["silences"]:
        if e - s < 0.45:
            continue
        hold = c.get("hold", {}).get(f"{s}", None)  # a pause kept longer on purpose
        a = s + (hold if hold else 0.15)
        b = e - 0.10
        if b <= a:
            continue
        keeps.append([t, a]); t = b
    keeps.append([t, c["end"]])
    # extra jump-cut points that remove nothing (for zoom changes)
    out = []
    for a, b in keeps:
        pts = [p for p in c.get("splits", []) if a < p < b]
        edges = [a] + pts + [b]
        out += [[edges[i], edges[i + 1]] for i in range(len(edges) - 1)]
    return out


def src_to_out(segs, t):
    acc = 0.0
    for a, b in segs:
        if t < a:
            return acc
        if t <= b:
            return acc + t - a
        acc += b - a
    return acc


def ass_time(t):
    h = int(t // 3600); m = int(t % 3600 // 60); s = t % 60
    return f"{h}:{m:02d}:{s:05.2f}"


def captions(c, segs, path):
    head = """[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 0

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Cap,Inter ExtraBold,78,&H00FFFFFF,&H00FFFFFF,&H00000000,&H64000000,-1,0,0,0,100,100,0,0,1,7,3,2,90,90,560,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    lines = []
    for s, e, text in c["captions"]:
        a, b = src_to_out(segs, s), src_to_out(segs, e)
        if b - a < 0.12:
            continue
        # words in CAPS are the key words: yellow
        words = []
        for w in text.split():
            core = w.strip("?,.!…")
            if len(core) > 1 and core.isupper():
                words.append("{\\c&H00D7FF&}" + w + "{\\c&HFFFFFF&}")
            else:
                words.append(w)
        pop = "{\\fscx88\\fscy88\\t(0,90,\\fscx100\\fscy100)}"
        lines.append(f"Dialogue: 0,{ass_time(a)},{ass_time(b)},Cap,,0,0,0,,{pop}{' '.join(words)}")
    open(path, "w").write(head + "\n".join(lines) + "\n")


def music_bed(dur, path):
    """A soft, slow chord pad (sines, tremolo) with low warm noise. Synthesized, no licence needed."""
    chords = [[220.0, 277.18, 329.63], [196.0, 246.94, 293.66], [174.61, 220.0, 261.63], [196.0, 246.94, 329.63]]
    bar = 4.0
    expr = []
    for i, ch in enumerate(chords):
        env = f"(gte(mod(t,{bar*4}),{i*bar})*lt(mod(t,{bar*4}),{(i+1)*bar}))"
        tones = "+".join(f"sin(2*PI*{f}*t)" for f in ch)
        expr.append(f"{env}*({tones})")
    e = "0.06*(" + "+".join(expr) + ")*(0.75+0.25*sin(2*PI*0.5*t))"
    sh(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", f"aevalsrc='{e}':s=48000:d={dur}",
        "-f", "lavfi", "-i", f"anoisesrc=color=brown:amplitude=0.02:d={dur}:r=48000",
        "-filter_complex", "[0]lowpass=f=1800,aecho=0.8:0.6:60:0.3[p];[1]lowpass=f=400[n];"
        "[p][n]amix=inputs=2:weights=1 0.5,afade=t=in:d=1.5,"
        f"afade=t=out:st={max(dur-1.5,0)}:d=1.5,loudnorm=I=-34:TP=-6", "-ac", "2", path])


def boom(path):
    """Low comedic boom: falling sine + a bit of noise, 0.7 s."""
    sh(["ffmpeg", "-v", "error", "-y", "-f", "lavfi",
        "-i", "aevalsrc='0.9*sin(2*PI*(45+110*exp(-9*t))*t)*exp(-4.5*t)':s=48000:d=0.8",
        "-f", "lavfi", "-i", "anoisesrc=color=brown:amplitude=0.4:d=0.8:r=48000",
        "-filter_complex", "[1]lowpass=f=200,afade=t=out:st=0:d=0.35[n];[0][n]amix=inputs=2:weights=1 0.6,"
        "afade=t=in:d=0.004,alimiter=limit=0.9", "-ac", "2", path])


def build(key, ver):
    c = CLIPS[key]
    out_dir = os.path.join(HERE, "out"); work = os.path.join(HERE, "work", key); os.makedirs(out_dir, exist_ok=True); os.makedirs(work, exist_ok=True)
    src = os.path.join(HERE, "raw", c["file"])
    segs = keep_segments(c)
    dur = sum(b - a for a, b in segs)
    json.dump({"segments": segs, "duration": dur}, open(os.path.join(work, "edl.json"), "w"), indent=1)
    ass = os.path.join(work, "captions.ass"); captions(c, segs, ass)
    bed = os.path.join(work, "bed.wav"); music_bed(dur + 0.5, bed)
    bm = os.path.join(work, "boom.wav"); boom(bm)

    fc = []
    for i, (a, b) in enumerate(segs):
        z = c.get("zoom", {}).get(str(i), 1.0 if i % 2 == 0 else 1.07)
        mid = (a + b) / 2
        for pz in c.get("punch", []):
            if a <= pz < b:
                z = 1.18
        fc.append(f"[0:v]trim={a}:{b},setpts=PTS-STARTPTS,"
                  f"crop=iw/{z}:ih/{z}:(iw-iw/{z})/2:(ih-ih/{z})*0.35,scale=1080:1920:flags=lanczos,setsar=1,fps=30[v{i}]")
        fc.append(f"[0:a]atrim={a}:{b},asetpts=PTS-STARTPTS,afade=t=in:d=0.008,afade=t=out:st={b-a-0.008:.3f}:d=0.008[a{i}]")
    n = len(segs)
    fc.append("".join(f"[v{i}][a{i}]" for i in range(n)) + f"concat=n={n}:v=1:a=1[vc][vo]")
    fc.append(f"[vc]ass='{ass}'[v]")
    t_boom = src_to_out(segs, c["boom_at"])
    fc.append(f"[3]adelay={int(t_boom*1000)}|{int(t_boom*1000)},volume=0.55[bm]")
    fc.append("[vo]aresample=48000,highpass=f=80,acompressor=threshold=0.1:ratio=3:attack=5:release=120,volume=1.0[vox]")
    fc.append("[2]volume=1.0[bed]")
    fc.append("[vox][bed][bm]amix=inputs=3:normalize=0:duration=first,loudnorm=I=-14:TP=-1.5:LRA=9[a]")
    out = os.path.join(out_dir, f"{c['name']}_{ver}.mp4")
    sh(["ffmpeg", "-v", "error", "-y", "-i", src, "-i", src, "-i", bed, "-i", bm,
        "-filter_complex", ";".join(fc), "-map", "[v]", "-map", "[a]",
        "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p", "-profile:v", "high",
        "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-movflags", "+faststart", out])
    print(f"{out}  {dur:.2f}s  {n} segments")


if __name__ == "__main__":
    build(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else "v001")
