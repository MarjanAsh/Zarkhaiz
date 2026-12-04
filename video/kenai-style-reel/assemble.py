"""Cut the "Pehla Order" reel: Muse clips -> 1080x1920, 24 fps, push-ins, three graphics, sound.

Usage: python3 video/kenai-style-reel/assemble.py <edit.json> <out.mp4> [--still t1,t2,...]
edit.json: {"audio": "out/audio_v001.wav", "segments": [{"t0", "t1", "clip": "clips/x.mp4", "ss": 1.6,
            "zoom": [1.0, 1.07], "focus": [0.5, 0.42], "speed": 1, "lin": false}], "graphics": [{"kind": "stakes"|"order"|"endtag", "t0", "t1"}]}
Every frame is decoded with ffmpeg at the clip's own size, cropped for the push-in, scaled once to 1080x1920, drawn on
with PIL and piped back to ffmpeg. "speed" plays the clip faster from "ss" (2.6 = 2.6x); "lin" makes the push-in
linear, for one shot split into several segments. --still writes PNG frames at the given times instead of a video (cheap check).
Graphics follow the `animate` skill: enter with opacity 0 -> 1, scale 0.95 -> 1 and a short rise on
cubic-bezier(0.23, 1, 0.32, 1) in 0.28 s, leave the same way in 0.2 s; they sit on his chest (between the beard and the phone), never on face or hands.
"""
import json, subprocess, sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

HERE = Path(__file__).resolve().parent; ROOT = HERE.parents[1]
EDIT = json.loads(Path(sys.argv[1]).read_text()); OUT = sys.argv[2]
STILLS = [float(x) for x in sys.argv[sys.argv.index("--still") + 1].split(",")] if "--still" in sys.argv else None
W, H, FPS = 1080, 1920, 24
GOLD, INK, CREAM = (212, 162, 76), (16, 14, 12), (250, 244, 232)
FD = ROOT / "video/outputdm-reel-muse/fonts"
def font(name, size): return ImageFont.truetype(str(FD / name), size)
J5, J6, J8, PF = "jost-latin-500-normal.ttf", "jost-latin-600-normal.ttf", "jost-latin-800-normal.ttf", "playfair-display-latin-800-normal.ttf"
LOGO = Image.open(ROOT / "video/outputdm-reel/assets/logo_icon.png").convert("RGBA")


def bezier(p, x1=0.23, y1=1.0, x2=0.32, y2=1.0):
    """cubic-bezier(x1, y1, x2, y2) easing: y for progress p (bisection on x)."""
    p = min(1.0, max(0.0, p)); lo, hi = 0.0, 1.0
    for _ in range(30):
        t = (lo + hi) / 2; x = 3 * (1 - t) ** 2 * t * x1 + 3 * (1 - t) * t * t * x2 + t ** 3
        lo, hi = (t, hi) if x < p else (lo, t)
    t = (lo + hi) / 2
    return 3 * (1 - t) ** 2 * t * y1 + 3 * (1 - t) * t * t * y2 + t ** 3


def presence(t, t0, t1, tin=0.28, tout=0.20):
    """0..1 visibility of a graphic that enters at t0 and has left by t1."""
    if t < t0 or t > t1: return 0.0
    return min(bezier((t - t0) / tin), bezier((t1 - t) / tout))


def tracked(d, xy, text, f, fill, track):
    x, y = xy
    for ch in text:
        d.text((x, y), ch, font=f, fill=fill, anchor="lm"); x += d.textlength(ch, font=f) + track
def tracked_w(text, f, track):
    d = ImageDraw.Draw(Image.new("RGBA", (4, 4))); return sum(d.textlength(ch, font=f) + track for ch in text) - track


def el_stakes():
    f = font(J6, 52); txt = "LAUNCH NIGHT  ·  11:47 PM"; tw = int(tracked_w(txt, f, 5))
    im = Image.new("RGBA", (tw + 80, 120), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rectangle((40, 12, 40 + 84, 17), fill=GOLD + (255,))
    tracked(d, (40, 70), txt, f, CREAM + (255,), 5)
    return im

def el_order():
    f = font(J8, 58); fl = font(J6, 30); main = "Pehla order aa gaya!"; label = "ORDER #001"
    d0 = ImageDraw.Draw(Image.new("RGBA", (4, 4))); tw = int(d0.textlength(main, font=f))
    w, h = tw + 230, 176
    im = Image.new("RGBA", (w + 40, h + 60), (0, 0, 0, 0))
    sh = Image.new("RGBA", im.size, (0, 0, 0, 0)); ImageDraw.Draw(sh).rounded_rectangle((20, 34, 20 + w, 34 + h), 50, fill=(0, 0, 0, 150))
    im = Image.alpha_composite(im, sh.filter(ImageFilter.GaussianBlur(14))); d = ImageDraw.Draw(im)
    d.rounded_rectangle((20, 20, 20 + w, 20 + h), 50, fill=INK + (242,), outline=GOLD + (255,), width=3)
    cx, cy = 20 + 88, 20 + h // 2
    d.ellipse((cx - 46, cy - 46, cx + 46, cy + 46), fill=GOLD + (255,))
    d.line((cx - 20, cy + 2, cx - 6, cy + 17, cx + 22, cy - 15), fill=INK + (255,), width=10, joint="curve")
    tracked(d, (20 + 160, 20 + 56), label, fl, GOLD + (255,), 4)
    d.text((20 + 160, 20 + 112), main, font=f, fill=CREAM + (255,), anchor="lm")
    return im

def el_endtag():
    f = font(PF, 80); txt = "outputdm.com"; d0 = ImageDraw.Draw(Image.new("RGBA", (4, 4))); tw = int(d0.textlength(txt, font=f))
    lg = LOGO.resize((104, int(104 * LOGO.height / LOGO.width)), Image.LANCZOS)
    w, h = 104 + 28 + tw + 100, 164
    im = Image.new("RGBA", (w + 40, h + 40), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((20, 20, 20 + w, 20 + h), h // 2, fill=INK + (225,), outline=GOLD + (200,), width=2)
    im.alpha_composite(lg, (20 + 42, 20 + (h - lg.height) // 2))
    d.text((20 + 42 + 104 + 28, 20 + h // 2 - 5), txt, font=f, fill=GOLD + (255,), anchor="lm")
    return im

ELS = {"stakes": (el_stakes(), 1470), "order": (el_order(), 1425), "endtag": (el_endtag(), 1460)}


def draw_graphics(frame, t):
    for g in EDIT.get("graphics", []):
        a = presence(t, g["t0"], g["t1"])
        if a <= 0.001: continue
        el, cy = ELS[g["kind"]]; cy = g.get("y", cy)
        s = 0.95 + 0.05 * a; rise = (1 - a) * 46
        e = el.resize((max(2, int(el.width * s)), max(2, int(el.height * s))), Image.LANCZOS)
        if a < 0.999: e.putalpha(e.getchannel("A").point(lambda v: int(v * a)))
        frame.paste(e, ((W - e.width) // 2, int(cy - e.height / 2 + rise)), e)
    return frame


def source_frames(seg):
    n = round(seg["t1"] * FPS) - round(seg["t0"] * FPS)
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-ss", f"{seg.get('ss', 0):.3f}", "-i", str(HERE / seg["clip"]), "-vf", f"setpts=PTS/{seg.get('speed', 1)},fps={FPS}",
                          "-frames:v", str(n), "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
    info = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height", "-of", "csv=p=0",
                           str(HERE / seg["clip"])], capture_output=True, text=True).stdout.strip().split(",")
    sw, sh = int(info[0]), int(info[1]); last = None
    z0, z1 = seg.get("zoom", [1.0, 1.0]); fx, fy = seg.get("focus", [0.5, 0.45])
    for i in range(n):
        b = p.stdout.read(sw * sh * 3)
        if len(b) == sw * sh * 3: last = Image.frombuffer("RGB", (sw, sh), b, "raw", "RGB", 0, 1)
        u = i / max(1, n - 1); z = z0 + (z1 - z0) * (u if seg.get("lin") else u * u * (3 - 2 * u))   # push-in, eased at both ends unless "lin"
        cw, ch = sw / z, sh / z; x0 = min(max(fx * sw - cw / 2, 0), sw - cw); y0 = min(max(fy * sh - ch / 2, 0), sh - ch)
        yield last.resize((W, H), Image.LANCZOS, box=(x0, y0, x0 + cw, y0 + ch)).filter(ImageFilter.UnsharpMask(1.6, 45, 2))
    p.stdout.close(); p.wait()


def main():
    segs = EDIT["segments"]; total = round(segs[-1]["t1"] * FPS)
    if STILLS is None:
        cmd = ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-"]
        if EDIT.get("audio"): cmd += ["-i", str(HERE / EDIT["audio"])]
        cmd += ["-c:v", "libx264", "-preset", "slow", "-crf", "15", "-pix_fmt", "yuv420p", "-r", str(FPS),
                "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709"]
        if EDIT.get("audio"): cmd += ["-c:a", "aac", "-b:a", "256k", "-ar", "48000", "-shortest"]
        enc = subprocess.Popen(cmd + ["-movflags", "+faststart", OUT], stdin=subprocess.PIPE)
    k = 0
    for seg in segs:
        for fr in source_frames(seg):
            t = k / FPS
            if STILLS is None: enc.stdin.write(draw_graphics(fr, t).tobytes())
            elif any(abs(t - s) < 0.5 / FPS for s in STILLS): draw_graphics(fr, t).save(f"{OUT}_{t:05.2f}.jpg", quality=90)
            k += 1
    if STILLS is None: enc.stdin.close(); enc.wait()
    print("frames", k, "of", total, "=", k / FPS, "s")


main()
