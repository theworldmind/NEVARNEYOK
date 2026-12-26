import numpy as np,cv2,glob
from renk import *
c=cv2.imread('cevre.jpg.0');H,W=c.shape[:2]
o=np.memmap('oran.raw',np.uint8,'r',shape=(8400,20700,4));t=np.memmap('su.raw',np.uint8,'r',shape=(8400,20700))
# Türkiye penceresini 3,2'ye indir ve yerine koy
M=np.float32([[4,0,-(-8217+6240)/.8],[0,4,-(-4904+2880)/.8]])  # hedef->kaynak
def ind(a):
    a=cv2.resize(np.array(a),(5175,2100),interpolation=cv2.INTER_AREA);return cv2.warpAffine(a,np.float32([[1,0,(-6240+8217)/3.2],[0,1,(-2880+4904)/3.2]]),(W,H),flags=cv2.INTER_LINEAR)
O=ind(o);T=ind(t);tr=(ind((np.array(t)>0).astype(np.uint8)*255)/255.)
w=su_bul(c);n,l,s,_=cv2.connectedComponentsWithStats(w,connectivity=4);bk=s[:,4]>60;bk[0]=False;w=bk[l].astype(np.uint8)
nd=(c.max(2)<9).astype(np.uint8);nd=cv2.dilate(nd,np.ones((3,3),np.uint8))
w=np.maximum(w,nd);wf=np.where(tr>.5,np.clip(T/255.*1.1,0,1),w).astype(np.float32);wf=np.maximum(wf,(cv2.morphologyEx(nd,cv2.MORPH_OPEN,np.ones((9,9),np.uint8))>0)*1.)
sert=(wf>.5).astype(np.uint8);D=cv2.distanceTransform(sert,cv2.DIST_L2,5);dd=1-np.exp(-D/14.);dd=cv2.GaussianBlur(dd.astype(np.float32),(0,0),2)
wf=cv2.GaussianBlur(wf.astype(np.float32),(0,0),.6)
a=renkle(c,O,wf,dd).astype(np.float32);b=renkle(c,None,wf,dd).astype(np.float32);k=cv2.GaussianBlur(tr.astype(np.float32),(0,0),2)[...,None]
r=(a*k+b*(1-k)).astype(np.uint8);np.save('cevre_rgb.npy',r);np.save('cevre_su.npy',(wf*255).astype(np.uint8));cv2.imwrite('/tmp/c.jpg',cv2.resize(r[...,::-1],(1800,1015),interpolation=3))

# gece ışıkları aynı çerçevede
g=np.hstack([cv2.imread(f'gece-VIIRS_Black_Marble-{i}.png') for i in(0,1)]).astype(np.float32);gh,gw=g.shape[:2]
mz=lambda l:np.degrees(np.arcsinh(np.tan(np.radians(l))));M0=mz(39.918)
W2,H2=4096,2310;kx=W*3.2/W2;lng=((-8217+(np.arange(W2)+.5)*kx)/852+32.853);lat=np.degrees(np.arctan(np.sinh(np.radians(M0-(-4904+(np.arange(H2)+.5)*kx)/852))))
mx,my=np.meshgrid(((lng-23.2)/24.4*gw-.5).astype(np.float32),((44.6-lat)/11.6*gh-.5).astype(np.float32));e=cv2.remap(g,mx,my,cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
v=e[...,2]*.6+e[...,1]*.4;v=np.clip((v-52)/203,0,1)**1.15;bl=cv2.GaussianBlur(v,(0,0),7);v2=np.clip(v*.92+bl*.30,0,1);n=np.dstack([v2*255,np.clip(bl*2.2,0,1)*255,cv2.resize(np.load('cevre_su.npy'),(W2,H2),interpolation=cv2.INTER_AREA)]).astype(np.uint8)
from PIL import Image
import os
os.makedirs('cik',exist_ok=True)
Image.fromarray(cv2.resize(r,(W2,H2),interpolation=cv2.INTER_AREA)).save('cik/b.webp',quality=86,method=5);Image.fromarray(n).save('cik/n.webp',quality=80,method=5)
print({f:os.path.getsize('cik/'+f) for f in os.listdir('cik')});cv2.imwrite('/tmp/n.jpg',cv2.resize(n,(1600,902)))
