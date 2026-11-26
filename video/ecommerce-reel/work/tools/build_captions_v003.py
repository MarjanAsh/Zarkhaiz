"""Build Roman Urdu caption groups (with keyword flags) from the rebased Whisper words.

Spec lines: <first id>-<last id> | roman tokens, one per Whisper word.
  *WORD*  keyword (lime serif);  +  merge this Whisper word into the previous token.
Output: work/transcripts/ecom_reel_v001.roman.captions.json and .roman.srt (output timeline).
Usage: python3 -I work/tools/build_captions.py [--offsets offsets.json]
"""
import json
import sys

WORDS = 'work/transcripts/ecom_reel_v003.rebased.words.json'
OUT = 'work/transcripts/ecom_reel_v003.roman'

SPEC = """
c2:w389-c2:w393 | Client kyun nahi aa raha?
c2:w394-c2:w396 | Is ke baad
c2:w397-c2:w400 | bik kyun nahi raha?
c2:w401-c2:w404 | Bhai, *KAB* *BIKEGA?* +
c2:w406-c2:w409 | Din ho gaye hain,
c2:w410-c2:w413 | Hafta ho gaya hai,
c2:w414-c2:w418 | ek bhi *ORDER* nahi aaya
c1:w103-c1:w105 | E-commerce *BUSINESS* *OWNER*
c1:w107-c1:w110 | aap ko yeh cheez
c1:w111-c1:w113 | bata raha hoon
c1:w114-c1:w115 | ke hamari
c1:w116-c1:w118 | *MARKETING* *AGENCY* hai
c2:w149-c2:w152 | hai ke aap ko
c2:w153-c2:w157 | *SHOP* buy nahi karni padti,
c2:w158-c2:w162 | shop buy karni padti hai,
c2:w163-c2:w167 | aap ko *LAKHON* *RUPAY* lagenge
c2:w168-c2:w172 | ya *RENT* karni padti hai
c2:w173-c2:w177 | jis mein aap ko advance
c2:w178-c2:w182 | dene padte hain *HAZARON* rupay,
c2:w183-c2:w188 | jabke aap ko *ONLINE* + *STORE*
c2:w189-c2:w191 | ke upar itna...
c2:w291-c2:w296 | Lekin jo log yeh samajhte hain
c2:w297-c2:w303 | ke shayad itna hi paisa lagta hai
c2:w304-c2:w306 | *AISA* *NAHI* hai.
c2:w307-c2:w310 | Lekin is ke liye
c2:w311-c2:w315 | *SABR* hi lagta hai
c2:w316-c2:w317 | jitna ek
c2:w318-c2:w320 | *NEW* *BUSINESS* ko
c2:w321-c2:w323 | grow karte hue
c2:w324-c2:w328 | ya usay stand lete hue
c2:w329-c2:w330 | lagta hai.
c2:w370-c2:w375 | Aksar logon ka maine + dekha
c2:w376-c2:w380 | ke *WEBSITE* + banayi hai,
c2:w381-c2:w384 | *STOCK* le liya hai,
c2:w385-c2:w388 | aur us ke baad
c2:w419-c2:w421 | Hafte mein bhai
c2:w422-c2:w425 | *KOI* *ORDER* *NAHI* *AATA*
c2:w486-c2:w489 | Bikna shuru ho jaye
c2:w490-c2:w492 | pehle *DIN* hi,
c2:w494-c2:w495 | *HAFTE* hi,
c2:w496-c2:w498 | pehle *MAHINE* hi,
c2:w499-c2:w502 | pehle *DO* *MAHINE* hi,
c2:w503-c2:w505 | *ZAROORI* *NAHI* *HAI*
c2:w506-c2:w508 | Time lagta hai.
c2:w509-c2:w511 | Yeh ek poora
c2:w512-c2:w514 | *PROCESS* hota hai
c2:w515-c2:w519 | is ke baad ja ke
c2:w520-c2:w523 | yeh cheez chalti hai
c2:w524-c2:w526 | Aisa kabhi bhi
c2:w527-c2:w528 | koi bhi
c2:w529-c2:w531 | *JAADU* *KA* *CHIRAGH*
c2:w532-c2:w534 | kisi ke paas
c2:w535-c2:w536 | nahi hota.
c2:w542-c2:w545 | Agar kisi *AGENCY* ko
c2:w546-c2:w548 | hire kar liya,
c2:w600-c2:w603 | to is ka matlab
c2:w604-c2:w607 | yeh nahi hai ke
c2:w608-c2:w610 | woh *DOOSRE* *DIN*
c2:w611-c2:w612 | customer ko
c2:w613-c2:w616 | *GHAR* *SE* *PAKAR* *KE*
c2:w617-c2:w619 | le aayega! +
c2:w644-c2:w647 | *SEO* + karni hai,
c2:w665-c2:w668 | *SEARCH* mein bhi aayein,
c2:w681-c2:w684 | *CHATGPT* + + bhi
c2:w685-c2:w687 | aap ko suggestions
c2:w688-c2:w690 | mein de raha
c2:w790-c2:w793 | Agar us ke paas
c2:w794-c2:w797 | itna hi aisa koi
c2:w798-c2:w799 | *JAADU* hota,
c2:w800-c2:w804 | to woh aap ke paas
c2:w805-c2:w807 | *EK* *MAHINA* aata,
c2:w808-c2:w811 | aap se *PAISE* leta,
c2:w812-c2:w814 | aur agle mahine
c2:w815-c2:w816 | *APNA* *BUSINESS*
c2:w817-c2:w819 | shuru kar leta!
c1:w237-c1:w241 | *HALAL* kaam mein waise bhi
c1:w242-c1:w244 | *TIME* lagta hai,
c1:w245-c1:w248 | *HALAL* ki shaan hai
c1:w270-c1:w272 | Aap ki apni
c1:w273-c1:w275 | *NIYYAT* achhi rakhein,
c1:w276-c1:w278 | ek *PROCESS* ko
c1:w279-c1:w280 | follow karein,
c1:w281-c1:w283 | aur thora sa
c1:w284-c1:w285 | *TAHAMMUL* rakhein,
c1:w287-c1:w289 | aap ka business
c1:w290-c1:w292 | *GROW* kar sake.
"""


def main():
    words = json.load(open(WORDS))
    # 'utna' (w312) straddles the C1/C2 cut: keep only the C2 copy
    pass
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
