# photo 4 (red light selfie): the matte loses the dark right shoulder, so it is filled from a hand-set shoulder line
import cv2,numpy as np,sys
S,D=sys.argv[1:3]; c=cv2.imread(S+"/cut/c4.png",-1); im=cv2.imread(S+"/src/p4.png"); h,w=im.shape[:2]
m=np.zeros((h,w),np.uint8); cv2.fillPoly(m,[np.array([(700,1130),(780,1147),(850,1172),(920,1195),(1000,1232),(1065,1272),(w,1325),(w,h),(560,h),(560,1300)])],255)
m=cv2.GaussianBlur(m,(0,0),1.5)/255.; a=np.maximum(c[...,3]/255.,m)
y,x=np.mgrid[0:h,0:w]; line=np.interp(np.arange(w),[780,850,920,1000,1065,w],[1147,1172,1195,1232,1272,1325]); a[(x>780)&(y<line[None]-3)]=0
k=m[...,None]; o=c[...,:3]*(1-k)+im*k
cv2.imwrite(D+"/cut4.png",np.dstack([o,a*255]).clip(0,255).astype(np.uint8))
