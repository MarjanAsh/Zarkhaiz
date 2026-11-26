"""Build Roman Urdu caption groups (with keyword flags) from the rebased Whisper words.

Spec lines: <first id>-<last id> | roman tokens, one per Whisper word.
  *WORD*  keyword (lime serif);  +  merge this Whisper word into the previous token.
Output: work/transcripts/ecom_reel_v001.roman.captions.json and .roman.srt (output timeline).
Usage: python3 -I work/tools/build_captions.py [--offsets offsets.json]
"""
import json
import sys

WORDS = 'work/transcripts/ecom_reel_v002.rebased.words.json'
OUT = 'work/transcripts/ecom_reel_v002.roman'

SPEC = """
w389-w393 | Client kyun nahi aa raha?
w394-w396 | Is ke baad
w397-w400 | bik kyun nahi raha?
w401-w404 | Bhai, *KAB* *BIKEGA?* +
w410-w413 | Hafta ho gaya hai,
w414-w418 | ek bhi *ORDER* nahi aaya
w419-w421 | Hafte mein bhai
w422-w425 | *KOI* *ORDER* *NAHI* *AATA*
w102-w105 | E-commerce + *BUSINESS* *OWNER*
w106-w108 | main aap ko
w109-w113 | yeh cheez bata raha hoon
w114-w115 | ke hamari
w116-w118 | *MARKETING* *AGENCY* hai
w308-w310 | Is ke liye
w311-w311 | *SABR*
w312-w315 | utna hi lagta hai
w316-w317 | jitna ek
w318-w320 | new business ko
w321-w323 | grow karte hue
w329-w330 | lagta hai.
w486-w489 | Bikna shuru ho jaye
w490-w492 | pehle *DIN* hi,
w493-w495 | pehle *HAFTE* hi,
w496-w498 | pehle *MAHINE* hi,
w503-w505 | *ZAROORI* *NAHI* *HAI*
w506-w508 | Time lagta hai.
w509-w511 | Yeh ek poora
w512-w514 | *PROCESS* hota hai
w524-w526 | Aisa kabhi bhi
w527-w528 | koi bhi
w529-w531 | *JAADU* *KA* *CHIRAGH*
w532-w534 | kisi ke paas
w535-w536 | nahi hota.
w542-w545 | Agar kisi *AGENCY* ko
w546-w548 | hire kar liya,
w600-w603 | to is ka matlab
w604-w607 | yeh nahi hai ke
w608-w610 | woh *DOOSRE* *DIN*
w611-w612 | customer ko
w613-w616 | *GHAR* *SE* *PAKAR* *KE*
w617-w619 | le aayega! +
w644-w647 | *SEO* + karni hai,
w664-w665 | aap *SEARCH*
w666-w668 | mein bhi aayein,
w680-w684 | *CHATGPT* + + + bhi
w685-w687 | aap ko suggestions
w688-w691 | mein de raha ho.
w790-w793 | Agar us ke paas
w794-w797 | itna hi aisa koi
w798-w799 | *JAADU* hota,
w800-w804 | to woh aap ke paas
w805-w807 | *EK* *MAHINA* aata,
w808-w811 | aap se *PAISE* leta,
w812-w814 | aur agle mahine
w815-w816 | *APNA* *BUSINESS*
w817-w819 | shuru kar leta!
w270-w272 | Aap ki apni
w273-w275 | *NIYYAT* achhi rakhein,
w276-w278 | ek *PROCESS* ko
w279-w280 | follow karein,
w281-w283 | aur thora sa
w284-w285 | *TAHAMMUL* rakhein,
w286-w289 | taake aap ka business
w290-w292 | *GROW* kar sake.
"""


def main():
    words = json.load(open(WORDS))
    # 'utna' (w312) straddles the C1/C2 cut: keep only the C2 copy
    words = [w for w in words if not (w['id'] == 'w312' and w['segment'] == 'C1')]
    by_id = {w['id']: w for w in words}
    order = [w['id'] for w in words]
    offsets = {}
    if '--offsets' in sys.argv:  # manual timing fixes per group index: {"12": 0.15}
        offsets = json.load(open(sys.argv[sys.argv.index('--offsets') + 1]))
    groups = []
    for line in SPEC.strip().splitlines():
        rng, txt = [s.strip() for s in line.split('|')]
        a, b = rng.split('-')
        ids = order[order.index(a):order.index(b) + 1]
        toks = txt.split()
        assert len(toks) == len(ids), (line, len(toks), len(ids))
        ws = []
        for i, t in zip(ids, toks):
            w = by_id[i]
            if t == '+':
                ws[-1]['end'] = w['end']
                continue
            kw = t.startswith('*') and t.endswith('*')
            ws.append({'id': i, 'text': t.strip('*'), 'kw': kw, 'start': w['start'], 'end': w['end']})
        groups.append({'words': ws, 'big': all(x['kw'] for x in ws)})
    for i, g in enumerate(groups):
        off = float(offsets.get(str(i), 0))
        for w in g['words']:
            w['start'] += off
            w['end'] += off
    for i, g in enumerate(groups):
        g['start'] = g['words'][0]['start']
        last_end = g['words'][-1]['end']
        nxt = groups[i + 1]['words'][0]['start'] + float(offsets.get(str(i + 1), 0)) * 0 if i + 1 < len(groups) else last_end + 0.6
        g['end'] = min(nxt, last_end + 0.35)
        if g['end'] - g['start'] < 0.25:
            g['end'] = g['start'] + 0.25
    for i in range(len(groups) - 1):
        if groups[i]['end'] > groups[i + 1]['start']:
            groups[i]['end'] = groups[i + 1]['start']
    groups[0]['start'] = max(groups[0]['start'], 0.1)
    for g in groups:
        prev = g['start']
        for w in g['words']:
            w['start'] = round(max(w['start'], prev), 3)
            w['end'] = round(min(max(w['end'], w['start'] + 0.05), g['end']), 3)
            prev = w['start']
        g['start'], g['end'] = round(g['start'], 3), round(g['end'], 3)
    json.dump(groups, open(OUT + '.captions.json', 'w'), indent=1)

    def ts(t):
        return f"{int(t // 3600):02}:{int(t % 3600 // 60):02}:{int(t % 60):02},{int(round(t % 1 * 1000)) % 1000:03}"
    with open(OUT + '.srt', 'w') as f:
        for i, g in enumerate(groups, 1):
            f.write(f"{i}\n{ts(g['start'])} --> {ts(g['end'])}\n{' '.join(w['text'] for w in g['words'])}\n\n")
    print(len(groups), 'groups; first start', groups[0]['start'], 'last end', groups[-1]['end'])


if __name__ == '__main__':
    main()
