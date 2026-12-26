"""Bütün Türkiye: 20 m uydu karoları (webp) ve 10 m ağaç boyu/örtü/iğne yapraklı karoları -> paketler. Açık veri: ESA WorldCover S2 (CC BY 4.0), Meta/WRI CHM v2 (CC BY 4.0)."""
import os,sys,json,base64,subprocess,time,math,io,re,urllib.request,traceback
import numpy as np,cv2,rasterio
from rasterio.windows import Window
from rasterio.enums import Resampling
from concurrent.futures import ThreadPoolExecutor,ProcessPoolExecutor
from PIL import Image
os.environ.update(AWS_NO_SIGN_REQUEST='YES',GDAL_DISABLE_READDIR_ON_OPEN='EMPTY_DIR',GDAL_HTTP_MAX_RETRY='6',GDAL_HTTP_RETRY_DELAY='3',GDAL_CACHEMAX='256',VSI_CACHE='FALSE')
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from renk import *
cv2.setNumThreads(1);D='/tmp/is/';O='/tmp/cikti/';os.makedirs(O,exist_ok=True)
mz=lambda l:np.degrees(np.arcsinh(np.tan(np.radians(l))));M0=mz(39.918);X0,Z0=-6240,-2880
enl=lambda z:np.degrees(np.arctan(np.sinh(np.radians(M0-z/852))));boy=lambda x:x/852+32.853
OR=np.memmap(D+'oran.raw',np.uint8,'r',shape=(8400,20700,4));SU=np.memmap(D+'su.raw',np.uint8,'r',shape=(8400,20700));Kc=np.load(D+'cevre_rgb.npy',mmap_mode='r');Ks=np.load(D+'cevre_su.npy',mmap_mode='r')
def oku(url,W,E,S,N,w,h,b,bolge,nm=Resampling.average):
    """EPSG:4326 karo penceresi -> w x h; pencere karonun dışına taşarsa 0"""
    with rasterio.Env(AWS_REGION=bolge),rasterio.open(url) as r:
        t=r.transform;c0,c1=(W-t.c)/t.a,(E-t.c)/t.a;r0,r1=(N-t.f)/t.e,(S-t.f)/t.e
        a,b2=max(0,c0),min(r.width,c1);c,d=max(0,r0),min(r.height,r1)
        if b2-a<1 or d-c<1:return None
        v=r.read(b,window=Window(a,c,b2-a,d-c),out_shape=(len(b),max(1,round((d-c)/(r1-r0)*h)),max(1,round((b2-a)/(c1-c0)*w))),resampling=nm).astype(np.float32)
        o=np.zeros((len(b),h,w),np.float32);y=round((c-r0)/(r1-r0)*h);x=round((a-c0)/(c1-c0)*w);v=v[:,:h-y,:w-x];o[:,y:y+v.shape[1],x:x+v.shape[2]]=v;return o
def s2(tur,ek,W,E,S,N,w,h,b):
    o=np.zeros((len(b),h,w),np.float32)
    for la in range(math.floor(S),math.floor(N)+1):
        for ln in range(math.floor(W),math.floor(E)+1):
            u=f'/vsis3/esa-worldcover-s2/{tur}/2021/N{la:02d}/ESA_WorldCover_10m_2021_v200_N{la:02d}E{ln:03d}_{ek}.tif'
            for dn in range(3):
                try:v=oku(u,W,E,S,N,w,h,b,'eu-central-1');break
                except rasterio.errors.RasterioIOError as e:
                    v=None
                    if 'does not exist' in str(e) or '404' in str(e):break
                    time.sleep(2)
            if v is not None:o=np.where(o>0,o,v)
    return o
R=6378137.
def qk(x,y,z):return ''.join(str(((x>>i)&1)+2*((y>>i)&1)) for i in range(z-1,-1,-1))
def chm(tur,W,E,S,N,w,h):
    mx=lambda l:math.radians(l)*R;my=lambda l:R*math.asinh(math.tan(math.radians(l)));x0,x1,y0,y1=mx(W),mx(E),my(S),my(N);o=np.zeros((h,w),np.float32);C=2*math.pi*R
    g=lambda x,y,z:(int((x/C+.5)*2**z),int((.5-y/C)*2**z));say=0
    a,b=g(x0,y1,7);c,d=g(x1,y0,7)
    for X in range(a,c+1):
        for Y in range(b,d+1):
            u=f'/vsis3/dataforgood-fb-data/forests/v2/global/dinov3_global_chm_v2_ml3_10m_{tur}/chm/{qk(X,Y,7)}.tif'
            for dn in range(3):
                try:
                    v=oku(u,x0,x1,y0,y1,w,h,[1],'us-east-1',Resampling.bilinear);break
                except rasterio.errors.RasterioIOError as e:
                    v=None
                    if 'does not exist' in str(e) or '404' in str(e):break
                    time.sleep(2)
            if v is not None:v=v[0];v[v>=250]=0;o=np.maximum(o,v);say+=1
    return o,say
def wp(a,q):b=io.BytesIO();Image.fromarray(a).save(b,'WEBP',quality=q,method=4);return b.getvalue()
def sat(k):
    tx,tz=k;p=32;n=2048+2*p;C=.2;x0=X0+tx*409.6-p*C;z0=Z0+tz*409.6-p*C;x1=x0+n*C;z1=z0+n*C;W,E,N,S=boy(x0),boy(x1),float(enl(z0)),float(enl(z1))
    v=s2('rgbnir','S2RGBNIR',W,E,S,N,n,n,[1,2,3])
    # enlem -> mercator
    lat=enl(z0+(np.arange(n)+.5)*C);yy=((N-lat)/(N-S)*n-.5).astype(np.float32);mx,my=np.meshgrid(np.arange(n,dtype=np.float32),yy);v=cv2.remap(np.moveaxis(v,0,2),mx,my,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
    b=(255*np.sqrt(np.clip(v/3600,0,1))).astype(np.uint8)[...,::-1];del v
    fl=cv2.INTER_LINEAR|cv2.WARP_INVERSE_MAP;f=C/.8;cx=(x0-X0)/.8;cy=(z0-Z0)/.8;ax,ay=max(0,int(cx)-3),max(0,int(cy)-3);bx,by=min(20700,ax+n//4+8),min(8400,ay+n//4+8)
    m=np.float32([[f,0,cx+f/2-.5-ax],[0,f,cy+f/2-.5-ay]]);o=cv2.warpAffine(np.array(OR[ay:by,ax:bx]),m,(n,n),flags=fl);t0=np.array(SU[ay:by,ax:bx]);t=cv2.warpAffine(t0,m,(n,n),flags=fl);kk0=cv2.warpAffine((t0>0).astype(np.uint8)*255,m,(n,n),flags=fl)
    g=C/3.2;cx=(x0+8217)/3.2;cy=(z0+4904)/3.2;ax,ay=int(cx)-3,int(cy)-3;w=n//16+9;m=np.float32([[g,0,cx+g/2-.5-ax],[0,g,cy+g/2-.5-ay]]);cr=cv2.warpAffine(np.array(Kc[ay:ay+w,ax:ax+w]),m,(n,n),flags=cv2.INTER_CUBIC|cv2.WARP_INVERSE_MAP);cs=cv2.warpAffine(np.array(Ks[ay:ay+w,ax:ax+w]),m,(n,n),flags=fl)/255.
    bos=(b.max(2)<9);kend=su_bul(b)
    sw=np.where(kk0>128,np.maximum(np.clip(t/255.*1.15,0,1)*np.where(cs>.2,1,1),(kend>0)*(cs>.6)),kend*(cs>.25)).astype(np.float32);sw=np.maximum(sw,(cs>.95)*1.);sw=np.where(bos,1.,sw).astype(np.float32)
    dd=cv2.distanceTransform((sw>.5).astype(np.uint8),cv2.DIST_L2,5);dn=cv2.GaussianBlur((1-np.exp(-dd/224.)).astype(np.float32),(0,0),6);sw=cv2.GaussianBlur(sw,(0,0),.9)
    r=renkle(b,o,sw,dn).astype(np.float32);q=(cs>.985)|bos;q=cv2.GaussianBlur(q.astype(np.float32),(0,0),20)[...,None];r=r*(1-q)+cr*q
    d2=renkle(b,None,sw,dn).astype(np.float32);k2=cv2.GaussianBlur((kk0/255.).astype(np.float32),(0,0),9)[...,None];k2=np.maximum(k2,q);r=r*k2+(d2*(1-q)+cr*q)*(1-k2);r=np.clip(r,0,255).astype(np.uint8)
    bl=cv2.GaussianBlur(r,(0,0),1.0);r=cv2.addWeighted(r,1.45,bl,-.45,0)[p:-p,p:-p];return k,wp(r,70)
def orman(k):
    """1024x1536 gri: üstte p95 boy (x6), altta solda örtü oranı 512², sağda iğne yapraklılık 512²"""
    tx,tz=k;n=1024;C=.1;x0=X0+tx*102.4;z0=Z0+tz*102.4;W,E,N,S=boy(x0),boy(x0+102.4),float(enl(z0)),float(enl(z0+102.4))
    a,s=chm('p95',W,E,S,N,n,n);m,_=chm('mean',W,E,S,N,n,n)
    if a.max()<2.5 or (a>2.5).mean()<.0004:return k,None,(s,)
    v=s2('rgbnir','S2RGBNIR',W,E,S,N,512,512,[4,1]);nd=s2('ndvi','NDVI',W,E,S,N,512,512,[1,2,3])
    lat=enl(z0+(np.arange(512)+.5)*C*2);yy=((N-lat)/(N-S)*512-.5).astype(np.float32);mx,my=np.meshgrid(np.arange(512,dtype=np.float32),yy);nir=cv2.remap(v[0],mx,my,cv2.INTER_LINEAR);nd=cv2.remap(np.moveaxis(nd,0,2),mx,my,cv2.INTER_LINEAR)
    h2=cv2.resize(a,(512,512),interpolation=cv2.INTER_AREA);w=(h2>3).astype(np.float32)+1e-3;bl=lambda q:cv2.GaussianBlur(q*w,(0,0),3)/cv2.GaussianBlur(w,(0,0),3)
    nir=bl(nir);yaz=bl(nd[...,0]);kis=bl(nd[...,2]);ig=np.clip((2950-nir)/900,0,1)*.65+np.clip((236-yaz)/20,0,1)*.35;ig*=np.clip((kis-120)/35,.25,1)
    ort=cv2.resize(np.clip(m/np.maximum(a,1),0,1)*(a>2),(512,512),interpolation=cv2.INTER_AREA)
    o=np.zeros((1536,1024),np.uint8);o[:1024]=np.clip(a*6,0,255);o[1024:,:512]=np.clip(ort*255,0,255);o[1024:,512:]=np.clip(ig*255,0,255);return k,wp(o,58),(s,float(nir.mean()),float(yaz.mean()),float(kis.mean()))
def mor(k):
    r=0
    for i in range(10):r|=((k[0]>>i)&1)<<(2*i)|((k[1]>>i)&1)<<(2*i+1)
    return r
def paketle(ad,G,sinir):
    I={};c={};b=0;n=0;top=0
    def yaz():
        nonlocal c,b,n
        if c:open(O+f'{ad}_{n}.json','w').write(json.dumps(c,separators=(',',':')));n+=1;c={};b=0
    for k in sorted(G,key=mor):
        s=base64.b64encode(G[k]).decode()
        if b+len(s)>sinir:yaz()
        c[f'{k[0]},{k[1]}']=s;b+=len(s)+20;top+=len(s);I[f'{k[0]},{k[1]}']=n
    yaz();json.dump(I,open(O+ad+'-dizin.json','w'),separators=(',',':'));return dict(karo=len(G),dosya=n,mb=round(top/1e6,1))
if __name__=='__main__':
    N={};ic=(np.array(SU[::16,::16])>0)
    def var(x,z,b):
        a=int((x-X0)/12.8);c=int((z-Z0)/12.8);w=int(math.ceil(b/12.8))+1;return ic[max(0,c-1):c+w,max(0,a-1):a+w].any()
    KO=[(a,b) for a in range(162) for b in range(66) if var(X0+a*102.4,Z0+b*102.4,102.4)];KS=[(a,b) for a in range(41) for b in range(17) if var(X0+a*409.6,Z0+b*409.6,409.6)]
    if os.environ.get('DENE'):
        yer=[(31.28,40.60),(32.65,40.47),(40.75,40.95),(30.35,36.95),(32.84,39.925),(29.0,41.03),(33.0,38.05)];xz=[((l-32.853)*852,-(mz(a)-M0)*852) for l,a in yer];KO=sorted({(int((x-X0)//102.4)+i,int((z-Z0)//102.4)+j) for x,z in xz for i in(-1,0,1) for j in(-1,0,1)});KS=sorted({(int((x-X0)//409.6),int((z-Z0)//409.6)) for x,z in xz})
    print(len(KO),len(KS),flush=True)
    for ad,f,L,c in(('or',orman,KO,2_300_000),('sa',sat,KS,2_300_000)):
        t=time.time();G={};h=0
        with ProcessPoolExecutor(int(os.environ.get('IS','4')) if ad=='or' else 3) as p:
            F=[(k,p.submit(f,k)) for k in L]
            for i,(k,q) in enumerate(F):
                try:
                    r=q.result();
                    if r[1]:G[r[0]]=r[1]
                    if i%200==0:print(ad,i,len(r[1] or b''),r[2:],round(time.time()-t),flush=True)
                except Exception as e:
                    h+=1;print('HATA',ad,k,repr(e)[:200],flush=True)
        N[ad]=paketle(ad,G,c);N[ad].update(hata=h,sn=round(time.time()-t));print(N,flush=True)
    json.dump(N,open(O+'ozet.json','w'))
