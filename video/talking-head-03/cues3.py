#!/usr/bin/env python3
"""v003 (reference style, see README "v003"): text beats (thin lead-in + big lowercase key word behind the head),
white UI cards, camera sections, quiet SFX. Reads work/cues.json (caption word times) + work/timeline.json,
writes work/cues3.json."""
import json, os, re
H = os.path.dirname(os.path.abspath(__file__)); W = os.path.join(H, "work")
tl = json.load(open(f"{W}/timeline.json")); SEG = tl["segments"]; DUR = tl["duration"]
caps = json.load(open(f"{W}/cues.json"))["captions"]


def out(t):
    for g in SEG:
        s, e = g["src"]
        if t < s: return g["out"][0]
        if t <= e: return g["out"][0] + t - s
    return DUR


RED = {"sales", "2 din", "2 din baad", "attitude"}
PINK = {"phuppo", "ex", "outputdm.com"}
PURPLE = {"automation system"}
clean = lambda w: w.strip(",.?…!").lower()
is_key = lambda w: bool(re.search(r"[A-Z0-9]", w)) and w.upper() == w and (len(w.strip(",.?…!")) >= 2 or w.strip(",.?…!").isdigit())

beats = []
for c in caps:
    ws = c["words"]; ki = [i for i, w in enumerate(ws) if is_key(w["w"])]
    if ki:
        a, b = ki[0], ki[0]
        while b + 1 < len(ws) and is_key(ws[b + 1]["w"]): b += 1
        key = " ".join(clean(w["w"]) for w in ws[a:b + 1])
        col = "red" if key in RED else "pink" if key in PINK else "purple" if key in PURPLE else "green"
        beats.append({"t0": c["t0"], "t1": c["t1"], "lead": [{"w": clean(w["w"]), "t": w["t"]} for w in ws[:a]],
                      "key": {"w": key, "t": ws[a]["t"], "c": col},
                      "trail": [{"w": clean(w["w"]), "t": w["t"]} for w in ws[b + 1:]]})
    else:
        beats.append({"t0": c["t0"], "t1": c["t1"], "lead": [{"w": clean(w["w"]), "t": w["t"]} for w in ws], "key": None, "trail": []})

# ---- graphics, source seconds -> output seconds ----
o = lambda t: round(out(t), 3)
G = [
    # behind the presenter: mock cards that fan out from behind the shoulders
    {"type": "fan", "layer": "back", "in": o(9.05), "out": o(12.5), "cards": [
        {"k": "ad", "side": "L", "t": o(9.25), "title": "Sponsored", "line": "50% OFF"},
        {"k": "ad", "side": "L", "t": o(9.55), "title": "Sponsored", "line": "New Arrival"},
        {"k": "msg", "side": "R", "t": o(9.95), "title": "New message", "line": "Price?"},
        {"k": "msg", "side": "R", "t": o(10.3), "title": "New message", "line": "Rate kya hai?"}]},
    {"type": "pills", "in": o(14.72), "out": o(17.42), "y": 1400, "items": [
        ["check", "Ads", o(14.8)], ["check", "Inbox", o(15.7)], ["alert", "Replies", o(16.6)]]},
    {"type": "chat", "layer": "back", "in": o(18.9), "out": o(25.9), "y": 430, "name": "Customer",
     "msgs": [["in", "Assalam o alaikum, rate kya hai?", o(20.7)], ["in", "Hello??", o(22.35)]],
     "late": o(24.55), "late_text": "2 din baad", "reply": ["out", "Ji sir, rate 2500", o(24.95)]},
    {"type": "rating", "in": o(34.55), "out": o(41.25), "y": 1390, "name": "Aap ka customer", "sub": "izzat = repeat order",
     "stars_at": o(36.75)},
    {"type": "pills", "in": o(46.2), "out": o(53.36), "y": 1380, "items": [
        ["clock", "Waqt pe reply", o(47.95)], ["list", "Har lead track", o(50.4)], ["cash", "Lead → Sale", o(52.3)]]},
    {"type": "versus", "layer": "back", "in": o(59.62), "out": o(69.7), "y": 430, "rows": [
        ["Competitors", "reply", 5, "sec", 0.94, "green", o(59.9)], ["Aap", "reply", 2, "din", 0.10, "red", o(61.0)]],
     "note": "customers wahan ja rahe hain", "note_at": o(66.9)},
    {"type": "search", "in": o(71.7), "out": 99, "y": 1370, "text": "outputdm.com", "type_at": o(73.47), "type_dur": 0.9,
     "button": "Query daalein", "button_at": o(76.2)},
]
for g in G: g["out"] = round(min(g["out"], DUR), 3)

# ---- camera: presenter scale per section; a 4-frame blur dip on every section change ----
# [time, scale, y of the hair line]; hair line 585 = text-only sections, 800 = a card sits above/behind the head
SECT = [[0, .84, 585], [o(12.48), .90, 585], [o(13.6), .82, 585], [o(18.84), .72, 800], [o(26.19), .94, 585], [o(32.26), .84, 585],
        [o(34.47), .86, 585], [o(44.39), .82, 585], [o(59.58), .72, 800], [o(71.64), .84, 585]]

# ---- SFX (quiet; the user: effects were far too loud in v001) ----
S = []; GAIN = 0.34
def sfx(n, t, g): S.append({"name": n, "t": round(max(0, t), 3), "gain": round(g * GAIN, 3)})
for t, *_ in SECT[1:]: sfx("whoosh", t - 0.16, 0.30)
for b in beats:
    if b["key"]: sfx("swish", b["key"]["t"] - 0.08, 0.16)
for g in G:
    if g["type"] == "fan":
        for c in g["cards"]: sfx("pop", c["t"], 0.26)
    if g["type"] == "pills":
        for it in g["items"]: sfx("pop", it[2], 0.28)
    if g["type"] == "chat":
        for m in g["msgs"]: sfx("notif", m[2], 0.24)
        sfx("tick", g["late"], 0.4); sfx("notif", g["reply"][2], 0.2)
    if g["type"] == "rating": sfx("pop", g["in"], 0.26); sfx("ding", g["stars_at"], 0.22)
    if g["type"] == "versus":
        for r in g["rows"]: sfx("pop", r[6], 0.26)
    if g["type"] == "search": sfx("pop", g["in"], 0.26); sfx("tick", g["type_at"], 0.3); sfx("ding", g["button_at"], 0.26)
stops = [[o(26.19) - 0.3, o(26.19)], [o(73.43) - 0.3, o(73.43)]]
json.dump({"duration": DUR, "beats": beats, "graphics": G, "sections": SECT, "sfx": S, "music_stops": stops},
          open(f"{W}/cues3.json", "w"), ensure_ascii=False, indent=1)
print(len(beats), "beats,", sum(1 for b in beats if b["key"]), "keys,", len(G), "graphics,", len(S), "sfx")
for b in beats:
    if b["key"]: print(f'  {b["key"]["t"]:6.2f} {b["key"]["w"]} ({b["key"]["c"]})')
