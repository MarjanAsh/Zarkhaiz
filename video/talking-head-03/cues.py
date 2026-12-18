#!/usr/bin/env python3
"""Stage 1b: everything placed on the OUTPUT timeline: caption words, graphics, SFX, music stops.
Graphics and SFX are written in SOURCE seconds below and mapped through work/timeline.json."""
import json, os
H = os.path.dirname(os.path.abspath(__file__)); W = os.path.join(H, "work")
tl = json.load(open(os.path.join(W, "timeline.json")))
SEG = tl["segments"]; DUR = tl["duration"]


def out(t):
    """source second -> output second (inside a kept chunk; else snapped to the next chunk start)."""
    for g in SEG:
        s, e = g["src"]
        if t < s: return g["out"][0]
        if t <= e: return g["out"][0] + t - s
    return DUR


# ---- captions: groups of words, timed by syllable weight across the spoken part of the chunk ----
caps = []
for g in SEG:
    a, b = g["src"][0] + 0.04, g["src"][1] - 0.05
    groups = [x.strip().split() for x in g["text"].split("|")]
    words = [w for gr in groups for w in gr]
    wt = [max(2, len(w.strip(",.?…"))) for w in words]; tot = sum(wt); t = a; i = 0
    for gr in groups:
        ws = []
        for w in gr:
            d = (b - a) * wt[i] / tot; ws.append({"w": w, "t": round(out(t), 3)}); t += d; i += 1
        caps.append({"t0": ws[0]["t"], "t1": round(out(min(t, b)), 3), "words": ws})
for k in range(len(caps) - 1):  # one group visible at a time, no gaps
    caps[k]["t1"] = caps[k + 1]["t0"]
caps[-1]["t1"] = round(DUR, 3)

# ---- graphics (source seconds) ----
G = [
    {"type": "check", "in": 9.10, "out": 13.30, "items": [["Ads chal rahi hain", "ok", 9.30], ["Messages aa rahe hain", "ok", 10.0], ["Sales", "no", 12.55]]},
    {"type": "stamp", "in": 14.72, "out": 17.42, "text": "AUDIT", "emoji": "🔍"},
    {"type": "chat", "in": 18.20, "out": 25.90, "msgs": [["in", "Assalam o alaikum, rate kya hai?", 19.4], ["in", "Hello?? 🙄", 22.35]],
     "late": 24.55, "late_text": "2 DIN BAAD…", "reply": ["out", "Ji sir, rate 2500 😊", 24.95], "gone": ["in", "Le liya kahin aur 👋", 25.45]},
    {"type": "pop", "in": 26.27, "out": 27.98, "text": "PHUPPO KA GHAR?", "emoji": "🏠", "color": "#FFD23F"},
    {"type": "pop", "in": 28.22, "out": 29.45, "text": "EX?", "emoji": "💔", "color": "#FF4D6D"},
    {"type": "chip", "in": 29.45, "out": 31.80, "text": "Attitude 😏 2 din baad reply"},
    {"type": "chip", "in": 32.32, "out": 34.20, "text": "Let's see… 🙄"},
    {"type": "equation", "in": 34.55, "out": 39.05, "left": "CUSTOMER", "right": "IZZAT", "emoji": "🤝", "eq_at": 36.75},
    {"type": "chip", "in": 39.42, "out": 41.30, "text": "🏪 Apni shop jaisi izzat"},
    {"type": "pop", "in": 44.45, "out": 45.90, "text": "SOLUTION", "emoji": "💡", "color": "#3DDC97"},
    {"type": "system", "in": 46.18, "out": 53.36, "title": "AUTOMATION SYSTEM", "items": [["⏱", "Waqt pe auto-reply", 47.95], ["📋", "Har lead track", 50.4], ["💰", "Lead → Sale", 52.3]]},
    {"type": "versus", "in": 59.00, "out": 69.70, "rows": [["⚡ Competitors", "5 sec mein reply", 0.96, 59.6], ["😴 Aap", "2 din baad", 0.08, 60.9]],
     "flow_at": 66.12, "flow": "Customers 👥 → Competitors"},
    {"type": "cta", "in": 71.13, "out": 99, "pre": "Aisa system chahiye?", "url": "OutputDM.com", "url_at": 73.47, "button": "Query daalein 👉", "button_at": 76.20},
]
graphics = []
for g in G:
    h = dict(g); h["in"] = round(out(g["in"]), 3); h["out"] = round(min(out(g["out"]), DUR), 3)
    for key in ("items", "msgs", "rows"):
        if key in h: h[key] = [[*x[:-1], round(out(x[-1]), 3)] for x in h[key]]
    for key in ("late", "eq_at", "flow_at", "url_at", "button_at"):
        if key in h: h[key] = round(out(h[key]), 3)
    for key in ("reply", "gone"):
        if key in h: h[key] = [h[key][0], h[key][1], round(out(h[key][2]), 3)]
    graphics.append(h)

# ---- SFX (output seconds), light ----
S = []
SFX_GAIN = 0.38  # v002: the user found the effects far too loud
def sfx(name, t, gain): S.append({"name": name, "t": round(t, 3), "gain": round(gain * SFX_GAIN, 3)})
for g in graphics:
    ty = g["type"]
    if ty in ("check", "chat", "system", "versus", "equation", "chip", "stamp"): sfx("whoosh", g["in"] - 0.12, 0.32)
    if ty == "check":
        for _, k, t in g["items"]: sfx("ding" if k == "ok" else "error", t, 0.30 if k == "ok" else 0.38)
    if ty == "stamp": sfx("boom", g["in"], 0.25)
    if ty == "chat":
        for m in g["msgs"]: sfx("notif", m[2], 0.30)
        sfx("tick", g["late"], 0.5); sfx("notif", g["reply"][2], 0.22); sfx("pop", g["gone"][2], 0.35)
    if ty == "pop": sfx("boom", g["in"], 0.55); sfx("swish", g["in"] - 0.10, 0.30)
    if ty == "equation": sfx("pop", g["eq_at"], 0.4)
    if ty == "system":
        for it in g["items"]: sfx("pop", it[2], 0.35)
    if ty == "versus":
        for r in g["rows"]: sfx("swish", r[3], 0.25)
        sfx("whoosh", g["flow_at"], 0.3)
    if ty == "cta":
        sfx("riser", g["url_at"] - 1.6, 0.30); sfx("boom", g["url_at"], 0.5); sfx("ding", g["button_at"], 0.32)
# soft swish on the bigger zoom changes between chunks (not on every cut)
busy = [(x["t"] - 0.35, x["t"] + 0.35) for x in S]
for p, q in zip(SEG, SEG[1:]):
    t = q["out"][0]
    if abs(q["zoom"] - p["zoom"]) >= 0.12 and (q["out"][0] - p["out"][0]) > 1.0 and not any(a < t < b for a, b in busy):
        sfx("swish", t - 0.13, 0.13)

# music stops before the two punchlines and the URL
stops = [[out(26.27) - 0.30, out(26.27)], [out(73.47) - 0.35, out(73.47)]]
json.dump({"duration": DUR, "captions": caps, "graphics": graphics, "sfx": S, "music_stops": stops},
          open(os.path.join(W, "cues.json"), "w"), ensure_ascii=False, indent=1)
print(f"{len(caps)} caption groups, {len(graphics)} graphics, {len(S)} sfx, {DUR:.2f}s")
