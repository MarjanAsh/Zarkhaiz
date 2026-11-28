"""Generate the HyperFrames project for the e-commerce reel from the caption groups.

Usage: python3 -I work/tools/build_hf.py <hf_project_dir> <captions.json> <graded_video_rel_path_in_project>
Writes index.html and compositions/*.html. All times come from the Roman Urdu caption groups (output timeline).
"""
import html
import json
import sys

PROJ, CAPS, VIDEO = sys.argv[1], sys.argv[2], sys.argv[3]
DUR = 89.93
ROOT = 91.1  # 1.2 s end-card hold after the last word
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


# ---- beat windows (output seconds), v003 cut
T = {}
T["c1_in"], T["c1_out"] = gstart("Din ho gaye"), gstart("E-commerce")
T["name_in"], T["name_out"] = gstart("E-commerce"), gstart("bata raha")
T["c2_in"], T["c2_out"] = gstart("SHOP buy"), gstart("ya RENT")
T["sabr"] = find("SABR")
T["c3_in"], T["c3_out"] = gstart("pehle DIN"), gstart("Time lagta")
T["c6_in"], T["c6_out"] = gstart("Yeh ek poora"), gstart("is ke baad ja")
T["c4_in"], T["c4_out"] = gstart("Aisa kabhi"), gstart("Agar kisi")
T["ghar"], T["aayega_end"] = find("GHAR"), gend("le aayega")
T["c5_in"], T["c5_out"] = gstart("SEO karni"), gstart("Agar us ke")
T["paise"], T["agle"], T["apna"] = find("PAISE"), gstart("aur agle mahine"), find("APNA")
T["arrows_in"], T["arrows_out"] = gstart("to woh aap ke paas"), gstart("HALAL kaam")
T["mahina"] = find("EK", 70)
T["close_in"], T["close_out"] = gstart("Aap ki apni"), gstart("aap ka business")
T["niyyat"], T["process2"], T["tahammul"] = find("NIYYAT"), find("PROCESS", 80), find("TAHAMMUL")
T["end_in"] = gstart("aap ka business")
LOW = [(T[k + "_in"], T[k + "_out"]) for k in ("c1", "c2", "c3", "c6", "c4", "c5")] + [(T["end_in"], DUR)]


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
.card .person{{position:absolute;left:50%;bottom:-6px;width:640px;margin-left:-320px;-webkit-mask-image:radial-gradient(ellipse 50% 62% at 50% 38%,#000 72%,transparent 100%);mask-image:radial-gradient(ellipse 50% 62% at 50% 38%,#000 72%,transparent 100%);filter:brightness(1.04) saturate(1.05) drop-shadow(0 0 22px rgba(255,170,90,.28)) drop-shadow(0 20px 40px rgba(0,0,0,.45))}}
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
  <video class="ph clip" id="{cid}-ph" src="{photo}" data-start="0" data-duration="{dur:.3f}" data-track-index="0" muted playsinline></video>
  <div class="shadeT"></div><div class="shadeB"></div>
  {person_tag}
  <div class="label">{n} / {label}</div>
  <div class="hl" id="{cid}-hl">{headline}</div>
  <div class="sub" id="{cid}-sub">{sub}</div>
</div>"""
    js = f"""
tl.fromTo("#{cid}-bd",{{opacity:0}},{{opacity:1,duration:0.18,ease:"power2.out"}},0);
tl.fromTo("#{cid}-card",{{x:720,rotationY:-38,opacity:0,transformPerspective:1400}},{{x:0,rotationY:0,opacity:1,duration:0.5,ease:"expo.out"}},0.02);
tl.fromTo("#{cid}-ph",{{scale:1.06}},{{scale:1.0,duration:{dur:.2f},ease:"none"}},0);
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

    # --- six Muse scene cards with the speaker's cutout
    CARDS = [("c1", "01", "Reality Check", "Hafta Gaya,<br>0 Orders.", "Din ho gaye, ek bhi order nahi.", "cut_b.png"),
             ("c2", "02", "Shop vs Online", "Lakhon Ki<br>Dukaan?", "Online store ka kharcha kam, sabr zyada.", "cut_b_flip.png"),
             ("c3", "03", "Patience", "Din. Hafta.<br>Mahina.", "Pehle din bikna zaroori nahi.", "cut_b.png"),
             ("c6", "04", "Process", "It's A Whole<br>Process.", "Is ke baad ja ke cheez chalti hai.", "cut_b_flip.png"),
             ("c4", "05", "No Magic", "Koi Jaadu Ka<br>Chiragh Nahi.", "Na agency ke paas, na kisi aur ke.", "cut_b.png"),
             ("c5", "06", "How It Works", "SEO. Search.<br>ChatGPT.", "Aap ka store har jagah nazar aaye.", "cut_b_flip.png")]
    for k, n, lab, hl, sub, person in CARDS:
        d = T[k + "_out"] - T[k + "_in"]
        files["sc-" + k] = (card_scene("sc-" + k, d, n, lab, hl, sub, f"assets/broll/cards/face{k[1]}_v001.mp4",
                                       None, 430), T[k + "_in"], d)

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
    e = card_scene("sc-end", d + 1.0, "07", "The Formula", "Niyyat.<br>Process.<br>Tahammul.", "",
                   "assets/broll/cards/face6_v001.mp4", None, 470)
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
    order = ["sc-c1", "sc-name", "sc-c2", "sc-c3", "sc-c6", "sc-c4", "sc-c5", "sc-punch", "sc-close", "sc-end"]
    for i, k in enumerate(order):
        _, st, du = files[k]
        hosts.append(f'<div id="{k}" data-composition-id="{k}" data-composition-src="compositions/{k}.html" data-start="{st:.3f}" '
                     f'data-duration="{du:.3f}" data-track-index="{2 + i % 2}" data-track-kind="graphics" data-width="1080" data-height="1920" '
                     f'style="position:absolute;inset:0;z-index:{z}"></div>')
    # light overlays
    ov = [("fx-flash0", "editorial-flash-overlay", 0.0, 0.9), ("fx-leak1", "organic-light-leak-overlay", T["c2_in"] - 0.3, 2.2),
          ("fx-leak2", "organic-light-leak-overlay", T["c6_in"] - 0.3, 2.2), ("fx-flash1", "editorial-flash-overlay", T["apna"] - 0.05, 0.9),
          ("fx-leak3", "organic-light-leak-overlay", T["close_in"] - 0.3, 2.4)]
    for i, (hid, comp, st, du) in enumerate(ov):
        hosts.append(f'<div id="{hid}" data-composition-id="{comp}" data-composition-src="compositions/{comp}.html" data-start="{st:.3f}" '
                     f'data-duration="{du:.3f}" data-track-index="{4 + i % 2}" data-track-kind="graphics" data-width="1080" data-height="1920" '
                     f'style="position:absolute;inset:0;z-index:40;opacity:{0.55 if "leak" in hid else 0.85}"></div>')
    # sound effects: (file, time, volume)
    sfx = [("lib_impact-bass-1.mp3", 0.0, 0.42), ("lib_pop.mp3", find("KAB"), 0.32),
           ("lib_whoosh-short.mp3", T["name_in"], 0.22), ("lib_impact-bass-2.mp3", T["sabr"] - 0.35, 0.22),
           ("lib_whoosh.mp3", T["ghar"] - 0.05, 0.26), ("lib_riser.mp3", T["apna"] - 10.03, 0.22),
           ("lib_impact-bass-1.mp3", T["apna"], 0.45), ("lib_pop.mp3", T["paise"], 0.26),
           ("lib_click-soft.mp3", T["niyyat"] + 0.1, 0.4), ("lib_click-soft.mp3", T["process2"] + 0.1, 0.4),
           ("lib_click-soft.mp3", T["tahammul"] + 0.1, 0.4), ("lib_whoosh.mp3", T["end_in"], 0.3),
           ("lib_sparkle.mp3", T["end_in"] + 0.5, 0.22)]
    for k in ("c1", "c2", "c3", "c6", "c4", "c5"):
        sfx += [("lib_whoosh.mp3", T[k + "_in"], 0.3), ("lib_whoosh-short.mp3", T[k + "_out"] - 0.3, 0.22)]
    sfx.append(("lib_sparkle.mp3", T["c4_in"] + 0.4, 0.28))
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
        {"t": 0, "v": 0.15}, {"t": T["arrows_in"], "v": 0.15}, {"t": T["arrows_in"] + 0.6, "v": 0.08},
        {"t": T["apna"] - 0.05, "v": 0.08}, {"t": T["apna"] + 0.1, "v": 0.18}, {"t": DUR - 0.2, "v": 0.18}, {"t": DUR + 0.2, "v": 0.34}]}]}
    aud.append(f'<audio id="bgm" class="clip" src="assets/music/bgm.wav" data-start="0" data-duration="{ROOT}" data-media-start="2.0" '
               f'data-track-index="20" data-volume="1" data-fade-out="1.0" data-timeline-role="music" '
               f"data-automation='{json.dumps(lane)}'></audio>")
    # camera: punch-ins / zoom steps on the footage wrapper
    cam = []
    seg = json.load(open(VIDEO_TIMELINE))["segments"]
    S = {s["id"]: s["out_in"] for s in seg}
    E = {s["id"]: s["out_out"] for s in seg}
    cam.append('tl.set("#cam",{scale:1.12},0); tl.to("#cam",{scale:1.0,duration:0.42,ease:"power3.out"},0);')
    for i, sg in enumerate(seg[1:], 1):
        cam.append(f'tl.set("#cam",{{scale:{(1.0, 1.05, 1.0, 1.08)[i % 4]}}},{sg["out_in"]:.3f});')
    cam.append(f'tl.set("#cam",{{scale:1.14}},{T["ghar"]:.3f}); tl.fromTo("#cam",{{x:-8}},{{x:0,duration:0.24,ease:"elastic.out(1.2,0.3)"}},{T["ghar"]:.3f});')
    cam.append(f'tl.set("#cam",{{scale:1.0}},{T["aayega_end"]:.3f});')
    cam.append(f'tl.fromTo("#cam",{{scale:1.0}},{{scale:1.12,duration:{T["agle"] - T["arrows_in"]:.3f},ease:"power1.inOut"}},{T["arrows_in"]:.3f});')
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
