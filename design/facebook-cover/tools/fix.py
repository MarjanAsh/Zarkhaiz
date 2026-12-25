import sys,cv2,numpy as np
S=sys.argv[1]
def rd(i): return cv2.imread(f"{S}/cut/c{i}.png",-1).astype(np.float32)
c=rd(5); P=[(340,200),(275,290),(250,330),(250,420),(240,430),(238,560),(215,690),(180,755),(400,812),(640,828),(745,832),(765,690),(640,640),(605,595),(578,560),(574,500),(535,505),(515,470),(535,440),(575,428),(572,200)]
m=np.zeros(c.shape[:2],np.uint8); cv2.fillPoly(m,[np.array([(600+x/3,560+y/3) for x,y in P]).round().astype(np.int32)],255)
c[...,3]*=1-cv2.GaussianBlur(m,(0,0),1)/255.; cv2.imwrite(f"{S}/cut/c5.png",c.astype(np.uint8))
c=rd(8); a=c[...,3]/255; h,w=a.shape
d=cv2.distanceTransform((a>.5).astype(np.uint8),cv2.DIST_L2,5)
v=cv2.GaussianBlur(c[...,2],(0,0),2)
y=np.arange(h)[:,None]; zone=np.clip((720-y)/60,0,1)*np.clip((46-d)/14,0,1)
bright=np.clip((v-52)/34,0,1)
a2=a*(1-zone*bright); a2=np.minimum(a2,cv2.GaussianBlur(a2,(0,0),1.6)*1.05)
g=c[...,:3].mean(2,keepdims=True); k=(zone*.8)[...,None]
c[...,:3]=c[...,:3]*(1-k)+np.minimum(g*np.array([.75,.9,1.1]),60)*k
n,l,st,_=cv2.connectedComponentsWithStats((a2>.25).astype(np.uint8)); a2*=(cv2.dilate((l==1+st[1:,4].argmax()).astype(np.uint8),np.ones((5,5))))
c[...,3]=a2*255; cv2.imwrite(f"{S}/cut/c8.png",c.clip(0,255).astype(np.uint8))
c=rd(6); m=np.zeros(c.shape[:2],np.uint8); cv2.fillPoly(m,[np.array([(170,880),(335,880),(352,945),(300,985),(180,1060)])],255); c[...,3]*=1-m/255.; cv2.imwrite(f"{S}/cut/c6.png",c.astype(np.uint8))
o=[]
for i,(x0,y0,x1,y1) in {5:(250,480,1080,1300),8:(300,180,1140,1020),6:(0,250,1080,1330)}.items():
    c=rd(i)[y0:y1,x0:x1]; al=c[...,3:]/255; o.append(cv2.resize(c[...,:3]*al+240*(1-al),(680,680),interpolation=cv2.INTER_AREA))
cv2.imwrite(f"{S}/cut/z.jpg",np.hstack(o).astype(np.uint8))
