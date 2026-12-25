# desk_props.png (green screen) -> desk_key.png, despilled and warmed to match studio.png
import cv2,numpy as np,sys
D=sys.argv[1]; im=cv2.imread(D+"/desk_props.png").astype(np.float32); b,g,r=cv2.split(im)
sp=g-np.maximum(r,b); a=1-np.clip((sp-45)/90,0,1); a=np.clip((a-.15)/.8,0,1)
m=(r+b)/2; g2=np.where(g>m,m+np.minimum(g-m,3),g)
o=np.dstack([b*.90,g2*.955,r*1.0]); o=255*np.power(o.clip(0,255)/255,1.06)
cv2.imwrite(D+"/desk_key.png",np.dstack([o,a*255]).clip(0,255).astype(np.uint8))
