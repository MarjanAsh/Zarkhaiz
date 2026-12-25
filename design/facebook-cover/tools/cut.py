import sys,cv2,numpy as np
from concurrent.futures import ThreadPoolExecutor
S=sys.argv[1]
TXT={5:(150,1160,640,1235),6:(130,1115,625,1185),7:(410,1405,720,1475)}
def one(i):
    im=cv2.imread(f"{S}/src/p{i}.png"); h,w=im.shape[:2]
    if i in TXT:
        x0,y0,x1,y1=TXT[i]; r=im[y0:y1,x0:x1]; g=r.min(2).astype(np.float32)
        bg=cv2.medianBlur(r,41).min(2).astype(np.float32)
        m=((g-bg)>28).astype(np.uint8)*255; m=cv2.dilate(m,np.ones((7,7)))
        full=np.zeros((h,w),np.uint8); full[y0:y1,x0:x1]=m
        out=cv2.inpaint(im,full,7,cv2.INPAINT_TELEA)
        n=np.random.default_rng(1).normal(0,7,(h,w,1)); k=(cv2.GaussianBlur(full,(0,0),1.5)/255.)[...,None]
        im=np.clip(out+n*k,0,255).astype(np.uint8)
    cv2.imwrite(f"{S}/cut/full{i}.jpg",im,[1,95])
    src="person" if i in(3,7) else "fg1"
    a=cv2.resize(cv2.imread(f"{S}/cut/p{i}_{src}.png",0),(w,h),interpolation=cv2.INTER_CUBIC).astype(np.float32)/255
    if i in(6,):
        b=cv2.resize(cv2.imread(f"{S}/cut/p{i}_person.png",0),(w,h)).astype(np.float32)/255
        a=np.where(np.arange(h)[:,None]>1000,np.minimum(1,np.maximum(a,b)),a); a[:900,:230]=0
    if i==7: a[950:1120,:300]=np.minimum(a[950:1120,:300],cv2.resize(cv2.imread(f"{S}/cut/p7_fg1.png",0),(w,h))[950:1120,:300]/255.)
    a=np.clip((a-.12)/.80,0,1)          # tighten the matte
    n,l,st,_=cv2.connectedComponentsWithStats((a>.3).astype(np.uint8)); big=1+st[1:,4].argmax()
    a*=cv2.dilate((l==big).astype(np.uint8),np.ones((9,9)))
    # colour decontamination: pull edge colours from the solid interior
    solid=(cv2.erode((a>.97).astype(np.uint8),np.ones((5,5)))).astype(np.float32)
    num=im.astype(np.float32)*solid[...,None]; acc=np.zeros_like(num); ww=np.zeros((h,w),np.float32)
    for s in(3,8):
        d=cv2.GaussianBlur(solid,(0,0),s); c=cv2.GaussianBlur(num,(0,0),s)/np.maximum(d,1e-4)[...,None]
        u=(ww==0)&(d>.02); acc[u]=c[u]; ww[u]=1
    e=((1-solid)*ww)[...,None]*np.clip(1.3-a,0,1)[...,None]
    rgb=im*(1-e)+acc*e
    cv2.imwrite(f"{S}/cut/c{i}.png",np.dstack([rgb,a*255]).clip(0,255).astype(np.uint8))
with ThreadPoolExecutor(4) as e: list(e.map(one,range(2,10)))
W=[]
for i in range(2,10):
    c=cv2.imread(f"{S}/cut/c{i}.png",-1).astype(np.float32); al=c[...,3:]/255; o=c[...,:3]*al+np.array([238,240,242])*(1-al)
    W.append(cv2.resize(o,(int(o.shape[1]*800/o.shape[0]),800),interpolation=cv2.INTER_AREA))
cv2.imwrite(f"{S}/cut/white1.jpg",np.hstack(W[:4])); cv2.imwrite(f"{S}/cut/white2.jpg",np.hstack(W[4:]))
