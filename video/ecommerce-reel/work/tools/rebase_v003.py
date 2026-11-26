"""Rebase clip word timings onto the v003 cut timeline (source-aware). Writes ecom_reel_v003.rebased.words.json.
Ids are prefixed by clip: c1:w12 / c2:w389."""
import json
tl=json.load(open('work/renders/ecom_reel_v003_base.mp4.timeline.json'))
W={'raw footage/clip01_CCA9FE87.mp4':('c1',json.load(open('work/transcripts/clip01_CCA9FE87.words.json'))),
   'raw footage/clip02_E2AF3BE1.mp4':('c2',json.load(open('work/transcripts/clip02_E2AF3BE1.words.json')))}
out=[]
for s in tl['segments']:
    p,ws=W[s['source']]
    for w in ws:
        mid=(w['start']+w['end'])/2
        if s['src_in']<=mid<s['src_out']:
            st=max(w['start'],s['src_in'])-s['src_in']+s['out_in'];en=min(w['end'],s['src_out'])-s['src_in']+s['out_in']
            out.append({'id':f"{p}:{w['id']}",'text':w['text'],'start':round(st,3),'end':round(en,3),'segment':s['id']})
json.dump(out,open('work/transcripts/ecom_reel_v003.rebased.words.json','w'),ensure_ascii=False,indent=0)
print(len(out))
