"""Assemble the Muse-look founder reel: shots + cards + captions + a few graphics -> 1080x1920, 25 fps (Dec 1, 2026).

Usage: ~/.video-pipeline/venvs/char3d/bin/python video/outputdm-reel-muse/assemble.py <edit.json> <out.mp4>
edit.json: {"segments": [{"t0", "t1", "clip": "sync/s1.mp4"} | {"t0", "t1", "card": "since"|"system"}], "audio": "out/audio.wav"}
Every frame is decoded with ffmpeg, drawn on with PIL (captions from video/outputdm-reel/timeline.json, name tag, end
card) and piped back to ffmpeg. 25 fps because LatentSync returns 25 fps. Captions: Roman Urdu, the spoken word in a
gold chip. Graphics stay off his face and hands: name tag and end card only (the other storyboard graphics need a
layout decision, see storyboard_v001.md). The reel ends on a full-screen end card.
"""
import json, subprocess, sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

HERE = Path(__file__).resolve().parent; ROOT = HERE.parents[1]
EDIT = json.loads(Path(sys.argv[1]).read_text()); OUT = sys.argv[2]
W, H, FPS = 1080, 1920, 25
TL = json.loads((ROOT / "video/outputdm-reel/timeline.json").read_text())
GOLD, INK, CREAM = (212, 162, 76), (16, 14, 12), (250, 244, 232)
def font(name, size): return ImageFont.truetype(str(HERE / "fonts" / name), size)
JB, JX, PF = "jost-latin-700-normal.ttf", "jost-latin-800-normal.ttf", "playfair-display-latin-800-normal.ttf"
LOGO = Image.open(ROOT / "video/outputdm-reel/assets/logo_icon.png").convert("RGBA")
LOGOT = Image.open(ROOT / "video/outputdm-reel/assets/logo_text.png").convert("RGBA")


def ease(x): x = min(1.0, max(0.0, x)); return 1 - (1 - x) ** 3


def frames_of(path, n, ss=0.0):
    """n frames of a clip from second ss, resampled to 25 fps and scaled to 1080x1920."""
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-ss", f"{ss:.3f}", "-i", str(path), "-vf", f"fps={FPS},scale={W}:{H}:flags=lanczos",
                          "-frames:v", str(n), "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
    last = None
    for _ in range(n):
        b = p.stdout.read(W * H * 3)
        if len(b) == W * H * 3: last = np.frombuffer(b, np.uint8).reshape(H, W, 3)
        yield last
    p.stdout.close(); p.wait()


def card(kind, x):
    """Full-screen brand card; x = 0..1 through the card."""
    im = Image.new("RGB", (W, H), INK); d = ImageDraw.Draw(im)
    for i in range(0, H, 4):                                   # soft gold glow from the top
        a = max(0, 1 - i / 900) * 38; d.rectangle((0, i, W, i + 4), fill=(16 + int(a * 1.6), 14 + int(a * 1.1), 12 + int(a * 0.3)))
    e = ease(x * 2.2)
    if kind == "end":
        lt = LOGOT.resize((760, 72), Image.LANCZOS); im.paste(lt, ((W - 760) // 2, 470), lt)
        lg = LOGO.resize((230, 227), Image.LANCZOS); im.paste(lg, ((W - 230) // 2, 190), lg)
        d.text((W / 2, 700 - 30 * (1 - e)), "outputdm.com", font=font(PF, 120), fill=GOLD, anchor="mm")
        d.rectangle((W / 2 - 260 * e, 800, W / 2 + 260 * e, 806), fill=GOLD)
        d.text((W / 2, 900), "Free Digital Growth Review", font=font(JX, 64), fill=CREAM, anchor="mm")
        d.rounded_rectangle((90, 990, W - 90, 1130), 70, fill=GOLD)
        d.text((W / 2, 1060), "WhatsApp  +92 344 4441724", font=font(JX, 50), fill=INK, anchor="mm")
        d.text((W / 2, 1220), "@outputdm", font=font(JB, 52), fill=CREAM, anchor="mm")
    elif kind == "since":
        d.text((W / 2, 700 - 30 * (1 - e)), "Since", font=font(PF, 110), fill=CREAM, anchor="mm")
        d.text((W / 2, 900 - 30 * (1 - e)), "2018", font=font(PF, 300), fill=GOLD, anchor="mm")
        d.rectangle((W / 2 - 220 * e, 1045, W / 2 + 220 * e, 1051), fill=GOLD)
        d.text((W / 2, 1110), "Lahore  \u00b7  Pakistan  \u00b7  UAE", font=font(JB, 62), fill=CREAM, anchor="mm")
    else:
        d.text((W / 2, 330), "Ek connected", font=font(PF, 96), fill=CREAM, anchor="mm")
        d.text((W / 2, 460), "system", font=font(PF, 150), fill=GOLD, anchor="mm")
        for i, t in enumerate(("Content", "Ads", "Website", "SEO", "Automation")):
            k = ease(x * 3.0 - i * 0.18); y = 610 + i * 110
            d.rounded_rectangle((W / 2 - 330, y, W / 2 + 330, y + 94), 47, outline=GOLD, width=5, fill=(30, 25, 18))
            d.text((W / 2 + 60 * (1 - k), y + 47), t, font=font(JX, 52), fill=CREAM, anchor="mm")
    return np.asarray(im)


def caption(d, t):
    ch = next((c for c in TL["chunks"] if c["t0"] - 0.05 <= t < c["t1"] + 0.12), None)
    if not ch: return
    f = font(JX, 78); words = [w["w"] for w in ch["words"]]; sp = 22
    ws = [d.textlength(w, font=f) for w in words]; total = sum(ws) + sp * (len(words) - 1)
    x = (W - total) / 2; y = 1250          # inside the 168-1330 safe band
    d.rounded_rectangle((x - 40, y - 64, x + total + 40, y + 64), 30, fill=(10, 9, 8, 205))
    for w, wd, info in zip(words, ws, ch["words"]):
        on = info["t0"] <= t < info["t1"] + 0.04
        if on: d.rounded_rectangle((x - 14, y - 50, x + wd + 14, y + 50), 20, fill=GOLD + (255,))
        d.text((x, y), w, font=f, fill=INK + (255,) if on else CREAM + (255,), anchor="lm"); x += wd + sp


def name_tag(ov, d, t):
    a = ease((t - 4.75) / 0.45) * (1 - ease((t - 7.25) / 0.3))
    if a <= 0: return
    x0 = int(-720 * (1 - a) + 60); y0 = 1540
    d.rounded_rectangle((x0, y0, x0 + 640, y0 + 170), 28, fill=(10, 9, 8, 225), outline=GOLD + (255,), width=4)
    lg = LOGO.resize((110, 109), Image.LANCZOS); ov.alpha_composite(lg, (x0 + 26, y0 + 30))
    d.text((x0 + 160, y0 + 62), "Zarkhaiz", font=font(PF, 70), fill=CREAM + (255,), anchor="lm")
    d.text((x0 + 162, y0 + 126), "Founder, OutputDM", font=font(JB, 40), fill=GOLD + (255,), anchor="lm")


def end_card(ov, d, t):
    a = ease((t - 35.9) / 0.6)
    if a <= 0: return
    y0 = int(70 - 60 * (1 - a)); al = int(235 * a)
    d.rounded_rectangle((60, y0, W - 60, y0 + 470), 40, fill=(10, 9, 8, al), outline=GOLD + (int(255 * a),), width=5)
    lt = LOGOT.resize((620, 59), Image.LANCZOS); lt.putalpha(lt.getchannel("A").point(lambda v: int(v * a))); ov.alpha_composite(lt, ((W - 620) // 2, y0 + 60))
    d.text((W / 2, y0 + 205), "outputdm.com", font=font(PF, 92), fill=GOLD + (int(255 * a),), anchor="mm")
    d.text((W / 2, y0 + 315), "WhatsApp  +92 344 4441724", font=font(JX, 52), fill=CREAM + (int(255 * a),), anchor="mm")
    d.text((W / 2, y0 + 400), "Free Digital Growth Review  ·  @outputdm", font=font(JB, 38), fill=CREAM + (int(230 * a),), anchor="mm")


enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                        "-i", str(HERE / EDIT["audio"]), "-map", "0:v", "-map", "1:a", "-c:v", "libx264", "-preset", "medium", "-crf", "17",
                        "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-shortest", "-movflags", "+faststart", OUT], stdin=subprocess.PIPE)
fi = 0
for seg in EDIT["segments"]:
    f0, f1 = round(seg["t0"] * FPS), round(seg["t1"] * FPS); n = f1 - f0
    src = frames_of(HERE / seg["clip"], n, seg.get("ss", 0.0)) if "clip" in seg else None
    for k in range(n):
        t = (f0 + k) / FPS
        base = next(src) if src else card(seg["card"], k / max(1, n - 1))
        im = Image.fromarray(base).convert("RGBA"); ov = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
        caption(d, t)          # name tag and end overlay are off: in these framings they cover his hand or his head
        im.alpha_composite(ov); enc.stdin.write(np.asarray(im.convert("RGB")).tobytes()); fi += 1
enc.stdin.close(); enc.wait(); print("frames", fi, "seconds", fi / FPS, OUT)
