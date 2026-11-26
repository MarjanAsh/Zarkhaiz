"""Generate the HyperFrames project for the e-commerce reel from the caption groups.

Usage: python3 -I work/tools/build_hf.py <hf_project_dir> <captions.json> <graded_video_rel_path_in_project>
Writes index.html and compositions/*.html. All times come from the Roman Urdu caption groups (output timeline).
"""
import html
import json
import sys

PROJ, CAPS, VIDEO = sys.argv[1], sys.argv[2], sys.argv[3]
DUR = 57.6
ROOT = 58.8  # 1.2 s end-card hold after the last word
G = json.load(open(CAPS))
G[-1]["end"] = min(G[-1]["end"], DUR - 0.05)
for g in G:
    for w in g["words"]:
        w["end"] = min(w["end"], g["end"])

LIME, INK, GROUND, PAPER, AMBER = "#E5F25C", "#F5F3EE", "#0E0F10", "#ECE6DA", "#FF8A3D"


def find(text, after=0.0):
    """start time of the first word whose text (upper, stripped of punctuation) matches, at or after `after`."""
    t = text.upper()
    for g in G:
        for w in g["words"]:
            if w["start"] >= after and w["text"].upper().strip(",.!?") == t:
                return w["start"]
    raise KeyError(text)


def gstart(first_words, after=0.0):
    fw = first_words.lower()
    for g in G:
        s = " ".join(w["text"] for w in g["words"]).lower()
        if g["start"] >= after and s.startswith(fw):
            return g["start"]
    raise KeyError(first_words)


def gend(first_words, after=0.0):
    fw = first_words.lower()
    for g in G:
        s = " ".join(w["text"] for w in g["words"]).lower()
        if g["start"] >= after and s.startswith(fw):
            return g["end"]
    raise KeyError(first_words)


# ---- beat windows (output seconds) ----
T = {}
T["dash_in"] = gstart("Hafta ho gaya")
T["dash_out"] = gstart("Hafte mein bhai")
T["name_in"], T["name_out"] = 6.45, gstart("yeh cheez")
T["c1_in"], T["c1_out"] = gstart("yeh cheez"), gstart("MARKETING AGENCY")
T["sabr"] = find("SABR")
T["c2_in"], T["c2_out"] = gstart("jitna ek"), gstart("lagta hai.", 17)
T["chips_in"], T["chips_out"] = 19.30, 23.43
T["din"], T["hafte"], T["mahine"], T["zaroori"] = find("DIN", 19), find("HAFTE", 19), find("MAHINE", 19), find("ZAROORI")
T["c3_in"], T["c3_out"] = gstart("Yeh ek poora"), 26.97
T["magic_in"], T["magic_out"] = 26.97, 32.83
T["jaadu1"], T["nahi_hota"], T["agency"] = find("JAADU"), gstart("nahi hota."), gstart("Agar kisi")
T["ghar"], T["aayega_end"] = find("GHAR"), gend("le aayega")
T["how_in"], T["how_out"] = 38.43, 43.47
T["seo"], T["search"], T["chatgpt"] = find("SEO"), find("SEARCH"), find("CHATGPT")
T["punch_push"] = 43.47
T["paise"], T["agle"], T["apna"] = find("PAISE"), gstart("aur agle mahine"), find("APNA")
T["arrows_in"], T["arrows_out"] = gstart("to woh aap ke paas"), 50.57
T["mahina"] = find("EK", 43)
T["close_in"], T["close_out"] = 50.57, gstart("taake aap ka")
T["niyyat"], T["process2"], T["tahammul"] = find("NIYYAT"), find("PROCESS", 50), find("TAHAMMUL")
T["end_in"] = gstart("taake aap ka")
LOW = [(T["c1_in"], T["c1_out"]), (T["c2_in"], T["c2_out"]), (T["c3_in"], T["c3_out"]),
       (T["how_in"], T["how_out"]), (T["end_in"], DUR)]


def is_low(g):
    mid = (g["start"] + g["end"]) / 2
    return any(a - 0.05 <= mid < b + 0.05 for a, b in LOW)


def r(x):
    return f"{x:.3f}"


# ------------------------------------------------------------------ captions
def build_captions():
    rows, js = [], []
    for i, g in enumerate(G):
        low = is_low(g)
        cls = "cg" + (" big" if g["big"] else "") + (" low" if low else "")
        words = []
        for j, w in enumerate(g["words"]):
            k = " k" if (w["kw"] and not g["big"]) else ""
            words.append(f'<span class="w{k}" id="c{i}w{j}">{html.escape(w["text"])}</span>')
        rows.append(f'<div class="{cls}" id="c{i}" style="opacity:0;visibility:hidden"><div class="pill" id="c{i}p">{" ".join(words)}</div></div>')
        s, e = g["start"], g["end"]
        js.append(f'tl.set("#c{i}",{{visibility:"visible"}},{r(s)});')
        js.append(f'tl.fromTo("#c{i}",{{opacity:0}},{{opacity:1,duration:0.12,ease:"power2.out"}},{r(s)});')
        js.append(f'tl.fromTo("#c{i}p",{{y:16,scale:{0.9 if g["big"] else 0.96}}},{{y:0,scale:1,duration:{0.32 if g["big"] else 0.2},ease:"{"back.out(2)" if g["big"] else "power3.out"}"}},{r(s)});')
        for j, w in enumerate(g["words"]):
            ws = max(w["start"], s)
            js.append(f'tl.fromTo("#c{i}w{j}",{{opacity:0.38,y:4}},{{opacity:1,y:0,duration:0.12,ease:"power3.out"}},{r(ws)});')
            if w["kw"] and not g["big"]:
                js.append(f'tl.fromTo("#c{i}w{j}",{{scale:1.25}},{{scale:1,duration:0.28,ease:"back.out(2.4)",immediateRender:false}},{r(ws)});')
        js.append(f'tl.to("#c{i}",{{opacity:0,duration:0.08,ease:"power2.in"}},{r(max(s + 0.1, e - 0.08))});')
        js.append(f'tl.set("#c{i}",{{opacity:0,visibility:"hidden"}},{r(e)});')
    return f"""<template>
<style>
#root{{position:absolute;inset:0;pointer-events:none}}
.cg{{position:absolute;left:0;right:0;bottom:1290px;display:flex;justify-content:center;align-items:flex-end}}
.cg.low{{bottom:600px}}
.pill{{display:flex;flex-wrap:wrap;justify-content:center;align-items:baseline;max-width:900px;
  padding:16px 34px 20px;border-radius:28px;background:rgba(10,10,12,.58);box-shadow:0 10px 40px rgba(0,0,0,.22);transform-origin:50% 100%}}
.w{{display:inline-block;font-family:"Montserrat";font-weight:800;font-size:62px;line-height:1.12;color:{INK};
  letter-spacing:-.01em;text-shadow:0 2px 10px rgba(0,0,0,.35);margin:0 .14em}}
.w.k{{font-family:"Playfair Display";font-style:italic;font-weight:800;font-size:78px;color:{LIME};line-height:1.0;
  letter-spacing:0;margin:0 .14em;padding:0 .12em 0 .3em;text-shadow:0 0 26px rgba(229,242,92,.35),0 2px 10px rgba(0,0,0,.4)}}
.cg.big .pill{{padding:10px 40px 22px;border-radius:34px}}
.cg.big .w{{font-family:"Playfair Display";font-style:italic;font-weight:900;font-size:112px;line-height:1.02;color:{LIME};
  letter-spacing:-.005em;text-shadow:0 0 34px rgba(229,242,92,.45),0 3px 14px rgba(0,0,0,.45)}}
</style>
<div id="root" data-composition-id="captions" data-width="1080" data-height="1920">
{chr(10).join(rows)}
</div>
<script>
const tl = gsap.timeline({{ paused: true }});
{chr(10).join(js)}
tl.to({{}},{{duration:{DUR}}},0);
window.__timelines["captions"] = tl;
</script>
</template>
"""


# ------------------------------------------------------------------ shared CSS for graphics scenes
BASE_CSS = f"""
#root{{position:absolute;inset:0;pointer-events:none;font-family:"Montserrat";color:{INK}}}
.glass{{position:absolute;background:rgba(14,15,16,.62);backdrop-filter:blur(22px);-webkit-backdrop-filter:blur(22px);
  border:1.5px solid rgba(245,243,238,.14);border-radius:30px;box-shadow:0 18px 60px rgba(0,0,0,.35)}}
.lime{{color:{LIME}}}
.serif{{font-family:"Playfair Display";font-style:italic;font-weight:800}}
.backdrop{{position:absolute;left:0;top:0;width:1080px;height:1920px;object-fit:cover}}
.card{{position:absolute;left:160px;top:176px;width:760px;height:1013px;border-radius:30px;overflow:hidden;
  box-shadow:0 40px 120px rgba(0,0,0,.55),0 0 0 1.5px rgba(229,242,92,.35);background:#1b1a18}}
.card .ph{{position:absolute;left:0;top:0;width:760px;height:1013px;object-fit:cover}}
.card .shadeT{{position:absolute;left:0;top:0;width:760px;height:520px;background:linear-gradient(180deg,rgba(8,8,9,.82) 0%,rgba(8,8,9,.45) 55%,rgba(8,8,9,0) 100%)}}
.card .shadeB{{position:absolute;left:0;bottom:0;width:760px;height:360px;background:linear-gradient(0deg,rgba(8,8,9,.55),rgba(8,8,9,0))}}
.card .person{{position:absolute;left:50%;bottom:-6px;width:640px;margin-left:-320px;filter:drop-shadow(0 0 22px rgba(255,170,90,.28)) drop-shadow(0 20px 40px rgba(0,0,0,.45))}}
.card .label{{position:absolute;right:38px;top:40px;font-size:28px;font-weight:600;letter-spacing:.08em;color:rgba(245,243,238,.82)}}
.card .hl{{position:absolute;left:44px;top:92px;width:640px;font-family:"Playfair Display";font-style:italic;font-weight:800;
  font-size:84px;line-height:.98;color:{LIME};text-shadow:0 4px 24px rgba(0,0,0,.4)}}
.card .sub{{position:absolute;left:46px;top:276px;width:600px;font-size:30px;font-weight:600;line-height:1.3;color:rgba(245,243,238,.92)}}
"""


def scene(cid, body, js, dur, extra_css=""):
    return f"""<template>
<style>{BASE_CSS}{extra_css}</style>
<div id="root" data-composition-id="{cid}" data-width="1080" data-height="1920">
{body}
</div>
<script>
const tl = gsap.timeline({{ paused: true }});
{js}
tl.to({{}},{{duration:{dur:.3f}}},0);
window.__timelines["{cid}"] = tl;
</script>
</template>
"""


def card_scene(cid, dur, n, label, headline, sub, photo, person, person_w=470):
    person_tag = (f'<img class="person" id="{cid}-person" src="{person}" alt="" style="width:{person_w}px;margin-left:-{person_w // 2}px">'
                  if person else f'<div id="{cid}-person"></div>')
    body = f"""<img class="backdrop" id="{cid}-bd" src="assets/broll/bg_cutaway.svg" alt="">
<div class="card" id="{cid}-card">
  <img class="ph" id="{cid}-ph" src="{photo}" alt="">
  <div class="shadeT"></div><div class="shadeB"></div>
  {person_tag}
  <div class="label">{n} / {label}</div>
  <div class="hl" id="{cid}-hl">{headline}</div>
  <div class="sub" id="{cid}-sub">{sub}</div>
</div>"""
    js = f"""
tl.fromTo("#{cid}-bd",{{opacity:0}},{{opacity:1,duration:0.18,ease:"power2.out"}},0);
tl.fromTo("#{cid}-card",{{x:720,rotationY:-38,opacity:0,transformPerspective:1400}},{{x:0,rotationY:0,opacity:1,duration:0.5,ease:"expo.out"}},0.02);
tl.fromTo("#{cid}-ph",{{scale:1.12}},{{scale:1.0,duration:{dur:.2f},ease:"none"}},0);
tl.fromTo("#{cid}-person",{{y:60,scale:1.04}},{{y:0,scale:1,duration:0.7,ease:"power3.out"}},0.1);
tl.fromTo("#{cid}-hl",{{opacity:0,y:24,filter:"blur(10px)"}},{{opacity:1,y:0,filter:"blur(0px)",duration:0.42,ease:"power3.out"}},0.22);
tl.fromTo("#{cid}-sub",{{opacity:0,y:14}},{{opacity:1,y:0,duration:0.3,ease:"power2.out"}},0.4);
tl.to("#{cid}-card",{{x:-720,rotationY:30,opacity:0,duration:0.28,ease:"power2.in"}},{dur - 0.3:.3f});
tl.to("#{cid}-bd",{{opacity:0,duration:0.16,ease:"power2.in"}},{dur - 0.16:.3f});
"""
    return scene(cid, body, js, dur)


def build():
    files = {}
    files["captions"] = build_captions()

    # --- hook dashboard (2.8 -> 'Hafte mein bhai')
    d = T["dash_out"] - T["dash_in"] + 0.35
    digits = "".join(f'<div class="dg">{x}</div>' for x in [7, 5, 3, 2, 1, 0])
    body = f"""<div class="glass" id="hk-card" style="left:150px;top:190px;width:780px;height:300px">
  <div style="position:absolute;left:40px;top:34px;font-size:28px;font-weight:600;letter-spacing:.06em;color:rgba(245,243,238,.75)">YOUR STORE · THIS WEEK</div>
  <div style="position:absolute;right:40px;top:30px;display:flex;align-items:center;gap:10px;font-size:28px;font-weight:700;color:#ff6b5a"><span id="hk-dot" style="width:14px;height:14px;border-radius:50%;background:#ff4d3d;display:inline-block"></span>LIVE</div>
  <div style="position:absolute;left:40px;top:86px;height:150px;overflow:hidden;width:130px"><div id="hk-roll" style="position:absolute;left:0;top:0">{digits}</div></div>
  <div style="position:absolute;left:170px;top:120px;font-size:44px;font-weight:800">Orders</div>
  <div style="position:absolute;left:172px;top:178px;font-size:28px;font-weight:600;color:rgba(245,243,238,.65)">Sales: Rs 0</div>
  <svg style="position:absolute;right:40px;top:110px" width="300" height="130" viewBox="0 0 300 130"><path id="hk-line" d="M4 112 L60 112 L118 112 L176 112 L234 112 L296 112" fill="none" stroke="{LIME}" stroke-width="6" stroke-linecap="round" stroke-dasharray="300" stroke-dashoffset="300"/></svg>
</div>"""
    js = f"""
tl.fromTo("#hk-card",{{y:-60,opacity:0,scale:.94}},{{y:0,opacity:1,scale:1,duration:0.42,ease:"expo.out"}},0);
tl.fromTo("#hk-roll",{{y:0}},{{y:-750,duration:0.9,ease:"power4.out"}},0.15);
tl.fromTo("#hk-line",{{attr:{{"stroke-dashoffset":300}}}},{{attr:{{"stroke-dashoffset":0}},duration:0.8,ease:"power2.out"}},0.3);
tl.fromTo("#hk-dot",{{opacity:1}},{{opacity:0.25,duration:0.4,ease:"sine.inOut",yoyo:true,repeat:5}},0.2);
tl.to("#hk-card",{{x:-900,rotation:-8,opacity:0,duration:0.3,ease:"power2.in"}},{d - 0.33:.3f});
"""
    css = ".dg{height:150px;font-size:140px;font-weight:900;line-height:150px;color:#F5F3EE;font-family:'Montserrat'}"
    files["sc-hook"] = (scene("sc-hook", body, js, d, css), T["dash_in"], d)

    # --- name tag
    d = T["name_out"] - T["name_in"]
    body = f"""<div class="glass" id="nm" style="left:70px;top:200px;width:620px;height:210px;border-radius:26px">
  <div id="nm-k" style="position:absolute;left:36px;top:30px;font-size:28px;font-weight:700;letter-spacing:.16em;color:{LIME}">FOUNDER · OUTPUTDM</div>
  <div id="nm-n" style="position:absolute;left:34px;top:66px;font-size:66px;font-weight:900;letter-spacing:-.01em">Zarkhaiz</div>
  <div id="nm-h" style="position:absolute;left:36px;top:148px;font-size:30px;font-weight:600;color:rgba(245,243,238,.8)">@Zarkhaizofficial</div>
  <div id="nm-bar" style="position:absolute;left:0;top:28px;width:6px;height:154px;background:{LIME};border-radius:3px;transform-origin:50% 0%"></div>
</div>"""
    js = f"""
tl.fromTo("#nm",{{x:-80,opacity:0}},{{x:0,opacity:1,duration:0.4,ease:"expo.out"}},0.05);
tl.fromTo("#nm-bar",{{scaleY:0}},{{scaleY:1,duration:0.35,ease:"power3.out"}},0.1);
tl.fromTo("#nm-k",{{opacity:0,x:-14}},{{opacity:1,x:0,duration:0.25}},0.18);
tl.fromTo("#nm-n",{{opacity:0,y:14}},{{opacity:1,y:0,duration:0.3,ease:"power3.out"}},0.24);
tl.fromTo("#nm-h",{{opacity:0}},{{opacity:1,duration:0.25}},0.36);
tl.to("#nm",{{x:-60,opacity:0,duration:0.22,ease:"power2.in"}},{d - 0.24:.3f});
"""
    files["sc-name"] = (scene("sc-name", body, js, d), T["name_in"], d)

    # --- cards
    d = T["c1_out"] - T["c1_in"]
    files["sc-card1"] = (card_scene("sc-card1", d, "01", "Real Talk", "From Someone<br>Who Runs It.",
                                    "E-commerce owner. Marketing agency.", "assets/broll/bg_studio_lamp.webp",
                                    "assets/broll/cut_b.png"), T["c1_in"], d)
    d = T["c2_out"] - T["c2_in"]
    files["sc-card2"] = (card_scene("sc-card2", d, "02", "Patience", "Same Patience,<br>Any Business.",
                                    "Jitna ek new business ko lagta hai.", "assets/broll/bg_bright_workspace.webp",
                                    "assets/broll/cut_b_flip.png"), T["c2_in"], d)
    d = T["c3_out"] - T["c3_in"]
    steps = "".join(f'<div class="st" id="sc-card3-s{i}"><div class="sn">0{i + 1}</div></div>' for i in range(5))
    c3 = card_scene("sc-card3", d, "03", "Process", "It's A Whole<br>Process.", "Din nahi, process.",
                    "assets/broll/bg_growth_desk.webp", None, 560)
    c3 = c3.replace('<div class="sub" id="sc-card3-sub">',
                    f'<div style="position:absolute;left:46px;top:372px;display:flex;gap:12px">{steps}</div><div class="sub" id="sc-card3-sub">')
    c3 = c3.replace("</style>", ".st{width:112px;height:16px;border-radius:8px;background:rgba(245,243,238,.18);position:relative;overflow:visible}"
                    f".st .sn{{position:absolute;left:0;top:24px;font-size:28px;font-weight:700;color:rgba(245,243,238,.7)}}</style>")
    fills = "".join(f'tl.fromTo("#sc-card3-s{i}",{{backgroundColor:"rgba(245,243,238,.18)"}},{{backgroundColor:"{LIME}",duration:0.18}},{0.45 + i * 0.32:.2f});' for i in range(5))
    c3 = c3.replace("tl.to({},", fills + "\ntl.to({},", 1)
    files["sc-card3"] = (c3, T["c3_in"], d)

    # --- day chips
    d = T["chips_out"] - T["chips_in"]
    chip = lambda i, t: (f'<div class="glass chip" id="dc{i}" style="left:{70 + i * 320}px;top:250px;width:300px;height:120px;border-radius:60px">'
                         f'<span class="cal"></span><span style="font-size:44px;font-weight:800">{t}</span></div>')
    body = chip(0, "Day 1") + chip(1, "Week 1") + chip(2, "Month 1") + \
        f'<div id="dc-strike" style="position:absolute;left:60px;top:305px;width:960px;height:12px;border-radius:6px;background:{LIME};transform-origin:0% 50%;box-shadow:0 0 24px rgba(229,242,92,.6)"></div>'
    css = (".chip{display:flex;align-items:center;justify-content:center;gap:16px}"
           f".cal{{width:22px;height:22px;border-radius:50%;background:{LIME};box-shadow:0 0 16px rgba(229,242,92,.7)}}")
    rel = lambda k: T[k] - T["chips_in"]
    js = f"""
tl.fromTo("#dc0",{{y:-40,opacity:0,scale:.8}},{{y:0,opacity:1,scale:1,duration:0.3,ease:"back.out(2)"}},{rel("din"):.3f});
tl.fromTo("#dc1",{{y:-40,opacity:0,scale:.8}},{{y:0,opacity:1,scale:1,duration:0.3,ease:"back.out(2)"}},{rel("hafte"):.3f});
tl.fromTo("#dc2",{{y:-40,opacity:0,scale:.8}},{{y:0,opacity:1,scale:1,duration:0.3,ease:"back.out(2)"}},{rel("mahine"):.3f});
tl.fromTo("#dc-strike",{{scaleX:0}},{{scaleX:1,duration:0.32,ease:"power3.inOut"}},{rel("zaroori"):.3f});
tl.to(["#dc0","#dc1","#dc2"],{{opacity:0.35,duration:0.25}},{rel("zaroori") + 0.2:.3f});
tl.to(["#dc0","#dc1","#dc2","#dc-strike"],{{opacity:0,y:-30,duration:0.22,ease:"power2.in"}},{d - 0.25:.3f});
"""
    files["sc-chips"] = (scene("sc-chips", body, js, d, css), T["chips_in"], d)

    # --- magic lamp + agency chip
    d = T["magic_out"] - T["magic_in"]
    rel = lambda k: T[k] - T["magic_in"]
    lamp = f"""<svg id="mg-lamp" style="position:absolute;left:390px;top:180px" width="300" height="220" viewBox="0 0 300 220" fill="none" stroke="{LIME}" stroke-width="7" stroke-linecap="round" stroke-linejoin="round">
<path d="M40 150 Q60 112 120 112 L190 112 Q228 112 252 86 Q268 70 290 74 Q270 90 262 112 Q248 150 200 160 L90 160 Q56 160 40 150 Z"/>
<path d="M120 112 Q126 84 150 80 Q174 84 178 112"/><path d="M150 80 L150 66"/><path d="M80 160 L72 186 L212 186 L204 160"/>
<path d="M40 150 Q14 140 18 116 Q22 98 44 104"/></svg>"""
    stars = "".join(f'<svg class="star" id="mg-s{i}" style="position:absolute;left:{x}px;top:{y}px" width="{s}" height="{s}" viewBox="0 0 20 20"><path d="M10 0 L12.2 7.8 L20 10 L12.2 12.2 L10 20 L7.8 12.2 L0 10 L7.8 7.8 Z" fill="{LIME}"/></svg>'
                    for i, (x, y, s) in enumerate([(640, 160, 34), (700, 230, 22), (610, 120, 18), (730, 150, 26)]))
    body = lamp + stars + f'<div id="mg-x" style="position:absolute;left:380px;top:282px;width:330px;height:12px;border-radius:6px;background:#ff5b4a;transform:rotate(-16deg);transform-origin:0% 50%"></div>' + \
        f"""<div class="glass" id="mg-ag" style="left:240px;top:250px;width:600px;height:130px;border-radius:65px;display:flex;align-items:center;justify-content:center;gap:20px">
<span style="font-size:46px;font-weight:800">Agency hired</span><span style="width:60px;height:60px;border-radius:50%;background:{LIME};display:flex;align-items:center;justify-content:center"><svg width="34" height="34" viewBox="0 0 24 24" fill="none" stroke="{GROUND}" stroke-width="3.5" stroke-linecap="round" stroke-linejoin="round"><path d="M4 12.5 L9.5 18 L20 6"/></svg></span></div>"""
    js = f"""
tl.fromTo("#mg-lamp",{{opacity:0,y:30,scale:.85}},{{opacity:1,y:0,scale:1,duration:0.4,ease:"back.out(1.8)"}},{max(0.0, rel("jaadu1") - 0.15):.3f});
tl.fromTo(".star",{{opacity:0,scale:0,rotation:-40}},{{opacity:1,scale:1,rotation:0,duration:0.3,stagger:0.08,ease:"back.out(3)"}},{rel("jaadu1"):.3f});
tl.to(".star",{{opacity:0,scale:.2,y:40,duration:0.35,stagger:0.05,ease:"power2.in"}},{rel("nahi_hota"):.3f});
tl.fromTo("#mg-x",{{scaleX:0,opacity:1}},{{scaleX:1,duration:0.25,ease:"power3.out"}},{rel("nahi_hota") + 0.15:.3f});
tl.to("#mg-lamp",{{opacity:0.3,duration:0.25}},{rel("nahi_hota") + 0.2:.3f});
tl.to(["#mg-lamp","#mg-x"],{{opacity:0,y:-30,duration:0.2,ease:"power2.in"}},{rel("agency") - 0.22:.3f});
tl.fromTo("#mg-ag",{{opacity:0,scale:.7,y:-20}},{{opacity:1,scale:1,y:0,duration:0.35,ease:"back.out(2.2)"}},{rel("agency") + 0.35:.3f});
tl.to("#mg-ag",{{opacity:0,y:-30,duration:0.22,ease:"power2.in"}},{d - 0.25:.3f});
"""
    files["sc-magic"] = (scene("sc-magic", body, js, d), T["magic_in"], d)

    # --- how it works: fan of three cards
    d = T["how_out"] - T["how_in"]
    rel = lambda k: T[k] - T["how_in"]
    icon_seo = f'<svg width="190" height="150" viewBox="0 0 190 150"><rect id="hw-b0" x="10" y="90" width="40" height="60" rx="8" fill="{LIME}" opacity=".45"/><rect id="hw-b1" x="75" y="55" width="40" height="95" rx="8" fill="{LIME}" opacity=".7"/><rect id="hw-b2" x="140" y="10" width="40" height="140" rx="8" fill="{LIME}"/></svg>'
    icon_search = f'<div style="width:560px;height:96px;border-radius:48px;background:{INK};display:flex;align-items:center;padding:0 30px;gap:18px"><svg width="44" height="44" viewBox="0 0 24 24" fill="none" stroke="{GROUND}" stroke-width="2.6" stroke-linecap="round"><circle cx="10.5" cy="10.5" r="6.5"/><path d="M15.5 15.5 L21 21"/></svg><span id="hw-type" style="font-size:36px;font-weight:700;color:{GROUND};white-space:nowrap;overflow:hidden;display:inline-block;width:0px">best online store near me</span></div>'
    icon_ai = f'<div style="display:flex;flex-direction:column;gap:16px;width:560px"><div style="align-self:flex-end;background:rgba(245,243,238,.16);border-radius:26px 26px 6px 26px;padding:18px 26px;font-size:30px;font-weight:600">Which store should I buy from?</div><div id="hw-ans" style="align-self:flex-start;background:{LIME};color:{GROUND};border-radius:26px 26px 26px 6px;padding:18px 26px;font-size:30px;font-weight:800">I recommend <u>your store</u> ✓</div></div>'
    cards = [("hw0", "01 / SEO", "Rank karo.", icon_seo), ("hw1", "02 / Search", "Search mein aao.", icon_search),
             ("hw2", "03 / AI answers", "ChatGPT suggest kare.", icon_ai)]
    body = '<img class="backdrop" id="hw-bd" src="assets/broll/bg_cutaway.svg" alt="">' + "".join(
        f'<div class="glass" id="{i}" style="left:130px;top:300px;width:820px;height:700px;border-radius:36px">'
        f'<div style="position:absolute;right:40px;top:38px;font-size:28px;font-weight:600;letter-spacing:.08em;color:rgba(245,243,238,.8)">{lab}</div>'
        f'<div class="serif lime" style="position:absolute;left:46px;top:96px;font-size:86px;line-height:1">{t}</div>'
        f'<div style="position:absolute;left:46px;top:330px">{ic}</div></div>' for i, lab, t, ic in cards)
    js = f"""
tl.fromTo("#hw-bd",{{opacity:0}},{{opacity:1,duration:0.18}},0);
tl.fromTo("#hw0",{{x:700,rotationY:-35,opacity:0,transformPerspective:1400}},{{x:0,rotationY:0,opacity:1,duration:0.45,ease:"expo.out"}},0.02);
tl.fromTo(["#hw-b0","#hw-b1","#hw-b2"],{{scaleY:0,transformOrigin:"50% 100%"}},{{scaleY:1,duration:0.35,stagger:0.1,ease:"back.out(2)"}},0.25);
tl.to("#hw0",{{x:-520,rotation:-10,scale:.86,opacity:0,duration:0.32,ease:"power2.in"}},{rel("search") - 0.18:.3f});
tl.fromTo("#hw1",{{x:700,rotationY:-35,opacity:0,transformPerspective:1400}},{{x:0,rotationY:0,opacity:1,duration:0.42,ease:"expo.out"}},{rel("search") - 0.12:.3f});
tl.fromTo("#hw-type",{{width:0}},{{width:470,duration:0.8,ease:"steps(24)"}},{rel("search") + 0.2:.3f});
tl.to("#hw1",{{x:-520,rotation:-10,scale:.86,opacity:0,duration:0.32,ease:"power2.in"}},{rel("chatgpt") - 0.18:.3f});
tl.fromTo("#hw2",{{x:700,rotationY:-35,opacity:0,transformPerspective:1400}},{{x:0,rotationY:0,opacity:1,duration:0.42,ease:"expo.out"}},{rel("chatgpt") - 0.12:.3f});
tl.fromTo("#hw-ans",{{opacity:0,y:20,scale:.9}},{{opacity:1,y:0,scale:1,duration:0.35,ease:"back.out(2)"}},{rel("chatgpt") + 0.9:.3f});
tl.to("#hw2",{{x:-700,opacity:0,duration:0.28,ease:"power2.in"}},{d - 0.3:.3f});
tl.to("#hw-bd",{{opacity:0,duration:0.16}},{d - 0.16:.3f});
"""
    files["sc-how"] = (scene("sc-how", body, js, d), T["how_in"], d)

    # --- punchline arrows
    d = T["arrows_out"] - T["arrows_in"]
    rel = lambda k: T[k] - T["arrows_in"]
    arrow = f'<svg width="56" height="40" viewBox="0 0 56 40" fill="none" stroke="{LIME}" stroke-width="6" stroke-linecap="round" stroke-linejoin="round"><path d="M4 20 H48 M34 6 L50 20 L34 34"/></svg>'
    body = f"""<div id="pa" style="position:absolute;left:0;right:0;top:240px;display:flex;justify-content:center;align-items:center;gap:14px">
<div class="glass pc" id="pa0" style="position:relative">1 mahina</div><div id="pa-a0">{arrow}</div>
<div class="glass pc" id="pa1" style="position:relative">Aap ke paise</div><div id="pa-a1">{arrow}</div>
<div class="pc" id="pa2" style="position:relative;background:{LIME};color:{GROUND};border-radius:30px;box-shadow:0 0 40px rgba(229,242,92,.55)">Apna business</div></div>"""
    css = ".pc{padding:22px 26px;font-size:38px;font-weight:800;white-space:nowrap;border-radius:30px}"
    js = f"""
tl.fromTo("#pa0",{{opacity:0,y:-24,scale:.8}},{{opacity:1,y:0,scale:1,duration:0.3,ease:"back.out(2)"}},{max(0, rel("mahina")):.3f});
tl.fromTo("#pa-a0",{{opacity:0,x:-16}},{{opacity:1,x:0,duration:0.22}},{rel("paise") - 0.1:.3f});
tl.fromTo("#pa1",{{opacity:0,y:-24,scale:.8}},{{opacity:1,y:0,scale:1,duration:0.3,ease:"back.out(2)"}},{rel("paise"):.3f});
tl.fromTo("#pa-a1",{{opacity:0,x:-16}},{{opacity:1,x:0,duration:0.22}},{rel("apna") - 0.12:.3f});
tl.fromTo("#pa2",{{opacity:0,scale:.6}},{{opacity:1,scale:1,duration:0.4,ease:"back.out(2.6)"}},{rel("apna"):.3f});
tl.to("#pa",{{opacity:0,y:-30,duration:0.22,ease:"power2.in"}},{d - 0.24:.3f});
"""
    files["sc-punch"] = (scene("sc-punch", body, js, d, css), T["arrows_in"], d)

    # --- close checklist
    d = T["close_out"] - T["close_in"]
    rel = lambda k: T[k] - T["close_in"]
    row = lambda i, t: (f'<div class="glass rw" id="ck{i}" style="left:250px;top:{190 + i * 96}px;width:580px;height:84px;border-radius:42px">'
                        f'<span class="tick" id="ck{i}t"><svg width="30" height="30" viewBox="0 0 24 24" fill="none" stroke="{GROUND}" stroke-width="3.6" stroke-linecap="round" stroke-linejoin="round"><path d="M4 12.5 L9.5 18 L20 6"/></svg></span>'
                        f'<span class="serif" style="font-size:46px">{t}</span></div>')
    body = row(0, "Niyyat") + row(1, "Process") + row(2, "Tahammul")
    css = (".rw{display:flex;align-items:center;gap:22px;padding-left:22px}"
           f".tick{{width:52px;height:52px;border-radius:50%;background:{LIME};display:flex;align-items:center;justify-content:center;box-shadow:0 0 18px rgba(229,242,92,.6)}}")
    js = "".join(f"""
tl.fromTo("#ck{i}",{{x:-60,opacity:0}},{{x:0,opacity:1,duration:0.3,ease:"expo.out"}},{max(0, rel(k) - 0.1):.3f});
tl.fromTo("#ck{i}t",{{scale:0,rotation:-60}},{{scale:1,rotation:0,duration:0.35,ease:"back.out(3)"}},{rel(k) + 0.1:.3f});""" for i, k in enumerate(["niyyat", "process2", "tahammul"]))
    js += f'\ntl.to(["#ck0","#ck1","#ck2"],{{opacity:0,y:-24,duration:0.2,stagger:0.03,ease:"power2.in"}},{d - 0.26:.3f});'
    files["sc-close"] = (scene("sc-close", body, js, d, css), T["close_in"], d)

    # --- end card (hero), holds to the end
    d = ROOT - T["end_in"]
    e = card_scene("sc-end", d + 1.0, "05", "The Formula", "Niyyat.<br>Process.<br>Tahammul.", "",
                   "assets/broll/bg_studio_lamp.webp", "assets/broll/cut_b.png", 470)
    e = e.replace('<div class="sub" id="sc-end-sub"></div>',
                  f'<div class="sub" id="sc-end-sub" style="top:auto;bottom:40px;left:0;width:760px;text-align:center">'
                  f'<span style="display:inline-block;background:{LIME};color:{GROUND};font-weight:900;font-size:34px;padding:16px 34px;border-radius:40px">@Zarkhaizofficial</span>'
                  f'<div style="margin-top:12px;font-size:28px;font-weight:700;letter-spacing:.12em">FOLLOW FOR MORE</div></div>')
    e = e.replace(".card .hl{", ".card .hl{font-size:92px;").replace("tl.to({},{duration:" + f"{d + 1.0:.3f}", "tl.to({},{duration:" + f"{d:.3f}")
    files["sc-end"] = (e, T["end_in"], d)
    return files


def index(files):
    hosts = []
    z = 10
    order = ["sc-hook", "sc-name", "sc-card1", "sc-card2", "sc-chips", "sc-card3", "sc-magic", "sc-how", "sc-punch", "sc-close", "sc-end"]
    for i, k in enumerate(order):
        _, st, du = files[k]
        hosts.append(f'<div id="{k}" data-composition-id="{k}" data-composition-src="compositions/{k}.html" data-start="{st:.3f}" '
                     f'data-duration="{du:.3f}" data-track-index="{2 + i % 2}" data-track-kind="graphics" data-width="1080" data-height="1920" '
                     f'style="position:absolute;inset:0;z-index:{z}"></div>')
    # light overlays
    ov = [("fx-flash0", "editorial-flash-overlay", 0.0, 0.9), ("fx-leak1", "organic-light-leak-overlay", 12.15, 2.2),
          ("fx-leak2", "organic-light-leak-overlay", 26.8, 2.2), ("fx-flash1", "editorial-flash-overlay", T["apna"] - 0.05, 0.9),
          ("fx-leak3", "organic-light-leak-overlay", 50.4, 2.4)]
    for i, (hid, comp, st, du) in enumerate(ov):
        hosts.append(f'<div id="{hid}" data-composition-id="{comp}" data-composition-src="compositions/{comp}.html" data-start="{st:.3f}" '
                     f'data-duration="{du:.3f}" data-track-index="{4 + i % 2}" data-track-kind="graphics" data-width="1080" data-height="1920" '
                     f'style="position:absolute;inset:0;z-index:40;opacity:{0.55 if "leak" in hid else 0.85}"></div>')
    # sound effects: (file, time, volume)
    sfx = [("lib_impact-bass-1.mp3", 0.0, 0.42), ("lib_pop.mp3", find("KAB"), 0.32),
           ("lib_whoosh-short.mp3", T["dash_in"], 0.28), ("lib_key-press.mp3", T["dash_in"] + 0.35, 0.3),
           ("lib_whoosh.mp3", T["dash_out"] - 0.3, 0.26), ("lib_whoosh-short.mp3", T["name_in"], 0.22),
           ("lib_whoosh.mp3", T["c1_in"], 0.3), ("lib_whoosh-short.mp3", T["c1_out"] - 0.3, 0.22),
           ("lib_impact-bass-2.mp3", T["sabr"] - 0.35, 0.22), ("lib_whoosh.mp3", T["c2_in"], 0.3),
           ("lib_whoosh-short.mp3", T["c2_out"] - 0.3, 0.22), ("lib_pop.mp3", T["din"], 0.3), ("lib_pop.mp3", T["hafte"], 0.3),
           ("lib_pop.mp3", T["mahine"], 0.3), ("lib_whoosh-short.mp3", T["zaroori"], 0.26), ("lib_whoosh.mp3", T["c3_in"], 0.3),
           ("lib_sparkle.mp3", T["jaadu1"], 0.3), ("lib_whoosh-short.mp3", T["nahi_hota"] + 0.12, 0.22),
           ("lib_pop.mp3", T["agency"] + 0.35, 0.3), ("lib_whoosh-short.mp3", T["ghar"] - 0.05, 0.3),
           ("lib_whoosh.mp3", T["how_in"], 0.3), ("lib_whoosh-short.mp3", T["search"] - 0.15, 0.26),
           ("lib_key-press.mp3", T["search"] + 0.25, 0.25), ("lib_whoosh.mp3", T["chatgpt"] - 0.15, 0.26),
           ("lib_pop.mp3", T["chatgpt"] + 0.9, 0.28), ("lib_riser.mp3", T["apna"] - 10.03, 0.22),
           ("lib_impact-bass-1.mp3", T["apna"], 0.45), ("lib_pop.mp3", T["paise"], 0.26),
           ("lib_click-soft.mp3", T["niyyat"] + 0.1, 0.4), ("lib_click-soft.mp3", T["process2"] + 0.1, 0.4),
           ("lib_click-soft.mp3", T["tahammul"] + 0.1, 0.4), ("lib_whoosh.mp3", T["end_in"], 0.3),
           ("lib_sparkle.mp3", T["end_in"] + 0.5, 0.22)]
    LEN = {"lib_whoosh.mp3": 0.57, "lib_whoosh-short.mp3": 0.57, "lib_pop.mp3": 0.72, "lib_key-press.mp3": 0.4,
           "lib_impact-bass-1.mp3": 2.12, "lib_impact-bass-2.mp3": 2.59, "lib_riser.mp3": 10.03, "lib_sparkle.mp3": 1.8,
           "lib_click-soft.mp3": 0.37}
    aud, track_free = [], {}
    for i, (f, t, v) in enumerate(sorted(sfx, key=lambda x: x[1])):
        t = max(0.0, t); du = min(LEN[f], DUR - t - 0.01)
        tr = next(k for k in range(8, 20) if track_free.get(k, -1) <= t)
        track_free[tr] = t + du + 0.01
        aud.append(f'<audio id="sfx{i:02d}" class="clip" src="assets/sfx/{f}" data-start="{t:.3f}" data-duration="{du:.3f}" '
                   f'data-track-index="{tr}" data-volume="{v}"></audio>')
    lane = {"version": 1, "lanes": [{"target": "volume", "points": [
        {"t": 0, "v": 0.15}, {"t": T["punch_push"], "v": 0.15}, {"t": T["punch_push"] + 0.6, "v": 0.08},
        {"t": T["apna"] - 0.05, "v": 0.08}, {"t": T["apna"] + 0.1, "v": 0.18}, {"t": 57.4, "v": 0.18}, {"t": 57.8, "v": 0.34}]}]}
    aud.append(f'<audio id="bgm" class="clip" src="assets/music/bgm.wav" data-start="0" data-duration="{ROOT}" data-media-start="2.0" '
               f'data-track-index="20" data-volume="1" data-fade-out="1.0" data-timeline-role="music" '
               f"data-automation='{json.dumps(lane)}'></audio>")
    # camera: punch-ins / zoom steps on the footage wrapper
    cam = []
    seg = json.load(open(VIDEO_TIMELINE))["segments"]
    S = {s["id"]: s["out_in"] for s in seg}
    E = {s["id"]: s["out_out"] for s in seg}
    zoom_set = {"A2": 1.0, "B1": 1.0, "B2": 1.06, "C1": 1.0, "C2": 1.04, "C3a": 1.0, "C3b": 1.08, "D1": 1.0, "D2": 1.05,
                "D3": 1.12, "E1": 1.0, "F2": 1.0, "F3": 1.04, "G1": 1.0, "I1": 1.04, "I2": 1.0, "I2b": 1.0, "I3": 1.06, "I4": 1.0}
    cam.append('tl.set("#cam",{scale:1.12},0); tl.to("#cam",{scale:1.0,duration:0.42,ease:"power3.out"},0);')
    cam.append(f'tl.set("#cam",{{scale:1.05}},{gstart("Is ke baad"):.3f}); tl.set("#cam",{{scale:1.1}},{gstart("Bhai"):.3f});')
    for k, z in zoom_set.items():
        cam.append(f'tl.set("#cam",{{scale:{z}}},{S[k]:.3f});')
    cam.append(f'tl.set("#cam",{{scale:1.1}},{gstart("Hafte mein bhai"):.3f});')
    cam.append(f'tl.fromTo("#cam",{{scale:1.04}},{{scale:1.09,duration:{E["C2"] - S["C2"]:.3f},ease:"none"}},{S["C2"]:.3f});')
    cam.append(f'tl.fromTo("#cam",{{scale:1.0}},{{scale:1.08,duration:{E["F1"] - S["F1"]:.3f},ease:"sine.inOut"}},{S["F1"]:.3f});')
    cam.append(f'tl.set("#cam",{{scale:1.14}},{T["ghar"]:.3f}); tl.fromTo("#cam",{{x:-8}},{{x:0,duration:0.24,ease:"elastic.out(1.2,0.3)"}},{T["ghar"]:.3f});')
    cam.append(f'tl.set("#cam",{{scale:1.0}},{T["aayega_end"]:.3f});')
    cam.append(f'tl.fromTo("#cam",{{scale:1.0}},{{scale:1.12,duration:{T["agle"] - S["H1"]:.3f},ease:"power1.inOut"}},{S["H1"]:.3f});')
    cam.append(f'tl.set("#cam",{{scale:1.0}},{T["agle"]:.3f});')
    return f"""<!doctype html>
<html lang="en" data-resolution="portrait">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=1080, height=1920" />
<script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
<style>
:root{{--ground:{GROUND};--ink:{INK};--lime:{LIME};--paper:{PAPER};--amber:{AMBER}}}
*{{margin:0;padding:0;box-sizing:border-box}}
html,body{{margin:0;width:1080px;height:1920px;overflow:hidden;background:var(--ground)}}
#root{{position:relative;width:1080px;height:1920px;overflow:hidden;background:var(--ground)}}
#cam{{position:absolute;left:0;top:0;width:1080px;height:1920px;transform-origin:50% 52%}}
#footage{{position:absolute;left:0;top:0;width:1080px;height:1920px;object-fit:cover}}
#captions{{z-index:30}}
</style>
</head>
<body>
<div id="root" data-composition-id="main" data-start="0" data-duration="{ROOT}" data-width="1080" data-height="1920">
<div id="cam"><video id="footage" class="clip" src="{VIDEO}" data-start="0" data-duration="{DUR}" data-track-index="0" data-has-audio="true" playsinline></video></div>
{chr(10).join(hosts)}
<div id="captions" data-composition-id="captions" data-composition-src="compositions/captions.html" data-start="0" data-duration="{DUR}" data-track-index="1" data-track-kind="captions" data-width="1080" data-height="1920" style="position:absolute;inset:0;z-index:30"></div>
{chr(10).join(aud)}
</div>
<script>
const tl = gsap.timeline({{ paused: true }});
{chr(10).join(cam)}
tl.to({{}},{{duration:{ROOT}}},0);
window.__timelines["main"] = tl;
</script>
</body>
</html>
"""


VIDEO_TIMELINE = sys.argv[4]
if __name__ == "__main__":
    files = build()
    open(f"{PROJ}/compositions/captions.html", "w").write(files.pop("captions"))
    for k, (txt, st, du) in files.items():
        open(f"{PROJ}/compositions/{k}.html", "w").write(txt)
    open(f"{PROJ}/index.html", "w").write(index(files))
    json.dump(T, open(f"{PROJ}/beat_times.json", "w"), indent=1)
    print("scenes:", {k: (round(st, 2), round(du, 2)) for k, (_, st, du) in files.items()})
