# derived assets: shelf-free studio wall, desk pulled into the safe zone, head-only cutout, cleaner hair edge
import cv2,numpy as np,sys
D=sys.argv[1]
s=cv2.imread(D+"/studio.png").astype(np.float32); h,w=s.shape[:2]
y0,y1=int(.335*h),int(.70*h); wall=s[y0:y1,int(.17*w):int(.94*w)]
wall=cv2.resize(wall[::-1],(w,y0+30),interpolation=cv2.INTER_CUBIC)     # mirrored so tone meets at the seam
m=np.zeros((h,w),np.float32); m[:y0+10,int(.148*w):]=1; m=cv2.GaussianBlur(m,(0,0),7)
full=np.zeros_like(s); full[:y0+30]=wall; full[y0+30:]=s[y0+30:]
cv2.imwrite(D+"/studio_clean.png",(s*(1-m[...,None])+full*m[...,None]).clip(0,255).astype(np.uint8))
k=cv2.imread(D+"/desk_key.png",-1); kh,kw=k.shape[:2]; f=.872; n=cv2.resize(k,(int(kw*f),int(kh*f)),interpolation=cv2.INTER_AREA)
side=(kw-n.shape[1])//2; L=cv2.resize(n[:,14:38],(side+14,n.shape[0])); R=cv2.resize(n[:,-38:-14],(kw-side-n.shape[1]+14,n.shape[0]))
cv2.imwrite(D+"/desk_safe.png",np.hstack([L,n[:,14:-14],R]))
c=cv2.imread(D+"/cut3.png",-1); H,W=c.shape[:2]
P=np.array([(0,0),(W,0),(W,560),(775,585),(752,650),(722,725),(680,795),(625,860),(565,912),(500,936),(435,926),(382,885),(338,822),(300,752),(262,692),(225,640),(150,600),(0,600)],np.float32)
q=[];N=len(P)
for i in range(N):
    a,b,d,e=P[i-1],P[i],P[(i+1)%N],P[(i+2)%N]
    for t in np.linspace(0,1,14,endpoint=False): q.append(.5*((2*b)+(-a+d)*t+(2*a-5*b+4*d-e)*t*t+(-a+3*b-3*d+e)*t**3) if 3<=i<=15 else b*(1-t)+d*t)
m=np.zeros((H,W),np.uint8); cv2.fillPoly(m,[np.array(q).round().astype(np.int32)],255); m=cv2.GaussianBlur(m,(0,0),1.6)/255.
c[...,3]=(c[...,3]*m).astype(np.uint8); cv2.imwrite(D+"/cut3head.png",c)
c=cv2.imread(sys.argv[2],-1); a=c[...,3]/255.; z=np.clip((760-np.arange(a.shape[0]))/60,0,1)[:,None]
a2=np.clip((cv2.GaussianBlur(a,(0,0),2)-.42)/.5,0,1); c[...,3]=((a*(1-z)+np.minimum(a,a2)*z)*255).astype(np.uint8); cv2.imwrite(D+"/cut8.png",c)
