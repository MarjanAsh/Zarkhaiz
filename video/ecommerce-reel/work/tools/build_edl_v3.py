"""EDL v003: logical order + automatic filler/pause trimming (fillers from find_fillers.py, pauses from silencedetect -27 dB)."""
import json
C2,C1="raw footage/clip02_E2AF3BE1.mp4","raw footage/clip01_CCA9FE87.mp4"
beats=[ # (id, source, in, out, why)
 ("HOOK",C2,142.50,149.04,"hook: client kyun nahi aa raha ... hafta ho gaya, ek bhi order nahi aaya"),
 ("INTRO",C1,40.48,46.66,"intro: e-commerce business owner, hamari marketing agency hai"),
 ("SETUP1",C2,56.28,68.48,"shop: lakhon ki shop ya rent + advance, online store pe itna nahi"),
 ("TURN",C2,107.82,121.86,"lekin log samajhte hain itna hi paisa... sabr utna hi lagta hai jitna new business"),
 ("PROB",C2,136.60,142.50,"aksar logon ka maine dekha: website banayi, stock le liya, aur us ke baad"),
 ("ANS",C2,149.02,150.95,"hafte mein bhai koi order nahi aata"),
 ("TRUTH",C2,172.20,184.94,"pehle din, hafte, mahine, do mahine zaroori nahi; time lagta hai, poora process"),
 ("MAGIC",C2,185.80,189.12,"jaadu ka chiragh kisi ke paas nahi hota"),
 ("AGENCY",C2,191.94,194.48,"agar kisi agency ko hire kar liya"),
 ("DOOR",C2,207.36,212.95,"doosre din customer ghar se pakar ke nahi laye ga"),
 ("SEO1",C2,224.05,225.12,"SEO karni hai"),("SEO2",C2,234.12,235.20,"search mein bhi aayein"),("SEO3",C2,240.88,243.76,"ChatGPT suggestions"),
 ("PUNCH",C2,277.10,284.78,"agar jaadu hota: ek mahina aata, paise leta, apna business shuru kar leta"),
 ("HALAL",C1,82.58,86.32,"halal kaam mein waise bhi time lagta hai, halal ki shaan hai"),
 ("CLOSE",C1,92.26,102.30,"niyyat achhi rakhein, process follow karein, tahammul rakhein, business grow"),
]
def load(stem):
    f=json.load(open(f"work/analysis/{stem[:6]}_fillers.json"))["runs"]
    s=[tuple(map(float,l.split())) for l in open(f"work/analysis/{stem}.sil-27.tsv") if len(l.split())==2]
    return [(r["start"]+0.08,r["end"]-0.02) for r in f]+[(a+0.1,b-0.08) for a,b in s if b-a>0.3]
CUT={C2:load("clip02_E2AF3BE1"),C1:load("clip01_CCA9FE87")}
segs=[];tot=0
for bid,src,a,b,why in beats:
    holes=sorted((x,y) for x,y in CUT[src] if x<b and y>a and y-x>0.12)
    t=a;k=0
    for x,y in holes+[(b,b)]:
        x=max(x,a); 
        if x-t>=0.2:
            segs.append({"id":f"{bid}{k}","source":src,"src_in":round(round(t*30)/30,4),"src_out":round(round(x*30)/30,4),"why":why if k==0 else f"{bid} cont. (filler/pause cut)"}); k+=1
            tot+=round(x*30)/30-round(t*30)/30
        t=max(t,y)
json.dump({"width":1080,"height":1920,"fps":30,"fit":"cover","segments":segs},open("work/storyboards/ecom_reel_edl_v003.json","w"),indent=1,ensure_ascii=False)
print(len(segs),"segments, total",round(tot,2),"s")
