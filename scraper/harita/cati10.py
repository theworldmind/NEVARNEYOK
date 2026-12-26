"""Şehirlerin 10 m gerçek uydu rengi: bina çatılarının rengi buradan okunur. ESA WorldCover S2 2021 (CC BY 4.0)."""
import os,sys,json,base64,math,io,time
import numpy as np,cv2,rasterio
from rasterio.windows import Window
from rasterio.enums import Resampling
from concurrent.futures import ProcessPoolExecutor
from PIL import Image
os.environ.update(AWS_NO_SIGN_REQUEST='YES',GDAL_DISABLE_READDIR_ON_OPEN='EMPTY_DIR',GDAL_HTTP_MAX_RETRY='6',GDAL_HTTP_RETRY_DELAY='3',GDAL_CACHEMAX='256')
cv2.setNumThreads(1);O='/tmp/cikti/';os.makedirs(O,exist_ok=True)
mz=lambda l:np.degrees(np.arcsinh(np.tan(np.radians(l))));M0=mz(39.918);X0,Z0=-6240,-2880
enl=lambda z:np.degrees(np.arctan(np.sinh(np.radians(M0-z/852))));boy=lambda x:x/852+32.853
H=json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'cati-hucre.json')))
def oku(url,W,E,S,N,w,h,b):
    with rasterio.Env(AWS_REGION='eu-central-1'),rasterio.open(url) as r:
        t=r.transform;c0,c1=(W-t.c)/t.a,(E-t.c)/t.a;r0,r1=(N-t.f)/t.e,(S-t.f)/t.e;a,b2=max(0,c0),min(r.width,c1);c,d=max(0,r0),min(r.height,r1)
        if b2-a<1 or d-c<1:return None
        v=r.read(b,window=Window(a,c,b2-a,d-c),out_shape=(len(b),max(1,round((d-c)/(r1-r0)*h)),max(1,round((b2-a)/(c1-c0)*w))),resampling=Resampling.cubic).astype(np.float32)
        o=np.zeros((len(b),h,w),np.float32);y=round((c-r0)/(r1-r0)*h);x=round((a-c0)/(c1-c0)*w);v=v[:,:h-y,:w-x];o[:,y:y+v.shape[1],x:x+v.shape[2]]=v;return o
def karo(g):
    k,M=g;tx,tz=k;n=1024;C=.1;x0=X0+tx*102.4;z0=Z0+tz*102.4;W,E,N,S=boy(x0),boy(x0+102.4),float(enl(z0)),float(enl(z0+102.4));o=np.zeros((3,n,n),np.float32)
    for la in range(math.floor(S),math.floor(N)+1):
        for ln in range(math.floor(W),math.floor(E)+1):
            u=f'/vsis3/esa-worldcover-s2/rgbnir/2021/N{la:02d}/ESA_WorldCover_10m_2021_v200_N{la:02d}E{ln:03d}_S2RGBNIR.tif';v=None
            for dn in range(4):
                try:v=oku(u,W,E,S,N,n,n,[1,2,3]);break
                except rasterio.errors.RasterioIOError as e:
                    if 'does not exist' in str(e) or '404' in str(e):break
                    time.sleep(3)
            if v is not None:o=np.where(o>0,o,v)
    lat=enl(z0+(np.arange(n)+.5)*C);yy=((N-lat)/(N-S)*n-.5).astype(np.float32);mx,my=np.meshgrid(np.arange(n,dtype=np.float32),yy);v=cv2.remap(np.moveaxis(o,0,2),mx,my,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
    # yansıtım 0..0,45 -> karekök; hafif keskinleştirme küçük çatıları ayırır
    a=255*np.sqrt(np.clip(v/4500,0,1));a=np.clip(a+(a-cv2.GaussianBlur(a,(0,0),1.6))*.55,0,255)
    m=np.zeros((n,n),np.uint8)
    for x,z in M:
        p=int((x*20-x0)/C);q=int((z*20-z0)/C);m[max(0,q-4):max(0,q+204),max(0,p-4):max(0,p+204)]=1
    a=np.where(m[...,None]>0,a,90).astype(np.uint8);b=io.BytesIO();Image.fromarray(a).save(b,'WEBP',quality=46,method=5);return k,b.getvalue()
def mor(k):
    r=0
    for i in range(10):r|=((k[0]>>i)&1)<<(2*i)|((k[1]>>i)&1)<<(2*i+1)
    return r
if __name__=='__main__':
    G={}
    for x,z in H:
        for dx in(0.01,19.99):
            for dz in(0.01,19.99):G.setdefault((int((x*20+dx-X0)//102.4),int((z*20+dz-Z0)//102.4)),set()).add((x,z))
    G=sorted(G.items(),key=lambda g:-len(g[1]));print('karo',len(G),flush=True);R={};t=time.time()
    with ProcessPoolExecutor(8) as p:
        for i,(k,b) in enumerate(p.map(karo,G,chunksize=2)):
            R[k]=b
            if i%50==0:print(i,round(time.time()-t),sum(map(len,R.values()))/1e6,flush=True)
    I={};c={};b=n=0
    def yaz():
        global c,b,n
        if c:open(O+f'ca_{n}.json','w').write(json.dumps(c,separators=(',',':')));n+=1;c={};b=0
    for k in sorted(R,key=mor):
        s=base64.b64encode(R[k]).decode()
        if b+len(s)>1100000:yaz()
        c[f'{k[0]},{k[1]}']=s;I[f'{k[0]},{k[1]}']=n;b+=len(s)
    yaz();json.dump(I,open(O+'ca-dizin.json','w'),separators=(',',':'));print('paket',n,sum(map(len,R.values()))/1e6)
