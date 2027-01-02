# bir parseli (85x85 km) Sentinel-2 ile okur: 2022 ve 2026 yazı, 20 m yapılaşma olasılığı
import sys,json,math,gzip,time,os,urllib.request,numpy as np,rasterio,concurrent.futures as cf
from rasterio.vrt import WarpedVRT
from rasterio.transform import from_origin
from rasterio.enums import Resampling
from scipy.ndimage import uniform_filter,zoom
from sklearn.ensemble import HistGradientBoostingClassifier
from PIL import Image
os.environ.update(AWS_NO_SIGN_REQUEST='YES',GDAL_DISABLE_READDIR_ON_OPEN='EMPTY_DIR',GDAL_HTTP_MAX_RETRY='6',GDAL_HTTP_RETRY_DELAY='3',VSI_CACHE='TRUE',GDAL_HTTP_MULTIPLEX='YES')
A,B=int(sys.argv[1]),int(sys.argv[2]);O='cikti';os.makedirs(O,exist_ok=True);N=4260;D=111319.49079327358/852
mz=lambda l:math.degrees(math.asinh(math.tan(math.radians(l))));M0=mz(39.918);en=lambda z:math.degrees(math.atan(math.sinh(math.radians(M0-z/852))))
X0=(A*852+32.853*852)*D;Y0=(M0*852-B*852)*D;L=[32.853+A,en(B*852+852),32.853+A+1,en(B*852)]
T10=from_origin(X0,Y0,D*.1,D*.1);N10=N*2
lab=np.frombuffer(gzip.open(f'par/b_{A}_{B}.gz').read(),np.uint8).reshape(N,N)
def ara(y):
    R=[];q=json.dumps(dict(collections=['sentinel-2-l2a'],bbox=L,datetime=f'{y}-06-01T00:00:00Z/{y}-09-20T00:00:00Z',query={'eo:cloud_cover':{'lt':12}},limit=200)).encode()
    for k in range(5):
        try:R=json.load(urllib.request.urlopen(urllib.request.Request('https://earth-search.aws.element84.com/v1/search',q,{'Content-Type':'application/json'}),timeout=60))['features'];break
        except Exception as e:print('ara',e);time.sleep(5*k+3)
    return sorted(R,key=lambda f:f['properties']['eo:cloud_cover']+f['properties'].get('s2:nodata_pixel_percentage',0)*.25)
def al(u,n,rs,dt):
    for k in range(4):
        try:
            with rasterio.open('/vsicurl/'+u) as s,WarpedVRT(s,crs='EPSG:3857',transform=from_origin(X0,Y0,D*.2*N/n,D*.2*N/n),width=n,height=n,resampling=rs,nodata=0) as v:return v.read(1).astype(dt)
        except Exception as e:print('oku',u[-60:],e);time.sleep(4)
    return np.zeros((n,n),dt)
BN=['blue','green','red','nir','swir16','swir22']
def yil(y):
    F=ara(y);print(y,'sahne',len(F),flush=True);V=np.zeros((N,N,10),np.float32);dolu=np.zeros((N,N),bool);say={};kul=[]
    for f in F:
        g=f['properties'].get('grid:code',f['id'][4:9])
        if say.get(g,0)>=3 or dolu.mean()>.9985:continue
        a=f['assets'];c=al(a['scl']['href'],N,Resampling.nearest,np.uint8);ok=np.isin(c,(2,4,5,6,7,11))&~dolu
        if ok.sum()<2000:continue
        say[g]=say.get(g,0)+1;of=0 if f['properties'].get('earthsearch:boa_offset_applied') or f['properties'].get('s2:processing_baseline','04')<'04' else 1000
        with cf.ThreadPoolExecutor(6) as e:I=list(e.map(lambda b:al(a[b]['href'],N10 if b in BN[:4] else N,Resampling.bilinear,np.float32),BN))
        for j,i in enumerate(I):
            i=np.maximum(i-of,1)
            if j<4:
                q=i.reshape(N,2,N,2);m=q.mean((1,3));V[...,j][ok]=m[ok];s=q.std((1,3))
                V[...,6+j][ok]=s[ok]
            else:V[...,j][ok]=i[ok]
        dolu|=ok;kul.append((f['id'],round(f['properties']['eo:cloud_cover'],1)))
    print(y,'dolu',dolu.mean(),kul,flush=True);return V,dolu,kul
def oz(V):
    b,g,r,n,s,t=[V[...,k] for k in range(6)];F=[V[...,k] for k in range(10)]+[(n-r)/(n+r+1),(s-n)/(s+n+1),(g-n)/(g+n+1),(t-s)/(t+s+1),(r-b)/(r+b+1)]
    for k in(2,3,4):
        m=uniform_filter(V[...,k],7);F+=[m,np.sqrt(np.maximum(0,uniform_filter(V[...,k]**2,7)-m*m))]
    F.append(uniform_filter(F[10],15));return F
t0=time.time();V2,d2,k2=yil(2022);V6,d6,k6=yil(2026)
# 2026'yı 2022'ye bant bant eşitle (sağlam: yüzdelikler)
or_=d2&d6
for k in range(10):
    p,q=V2[...,k][or_][::37],V6[...,k][or_][::37];P=np.percentile(p,(10,50,90));Q=np.percentile(q,(10,50,90));g=(P[2]-P[0])/(Q[2]-Q[0]+1e-6);V6[...,k]=(V6[...,k]-Q[1])*g+P[1]
F2=oz(V2);F6=oz(V6);y=lab>=4;temiz=(lab==0)&(uniform_filter((lab>0).astype(np.float32),5)==0);rs=np.random.RandomState(1)
# iki katlı: eğitimde görülmeyen yarıda ölç
ii,jj=np.mgrid[0:N,0:N];kat=((ii//213)+(jj//213))%2;pos=np.flatnonzero((y&d2).ravel());neg=np.flatnonzero((temiz&d2).ravel())
al_=lambda s,n:rs.choice(s,min(n,len(s)),replace=False);pos,neg=al_(pos,250000),al_(neg,500000);ix=np.r_[pos,neg];Yt=np.r_[np.ones(len(pos)),np.zeros(len(neg))];zor=al_(np.flatnonzero(((lab==0)&~temiz&d2).ravel()),220000);ix=np.r_[ix,zor];Yt=np.r_[Yt,np.zeros(len(zor))];W=np.r_[np.ones(len(pos)+len(neg)),np.full(len(zor),.5)];X=np.stack([f.ravel()[ix] for f in F2],1);kk=kat.ravel()[ix]
ol={}
m=HistGradientBoostingClassifier(max_iter=180,learning_rate=.1,max_leaf_nodes=47,l2_regularization=1.).fit(X[kk==0],Yt[kk==0],sample_weight=W[kk==0]);p=m.predict_proba(X[kk==1])[:,1];t=Yt[kk==1]>0
for e in(.5,.7,.9):s=p>=e;ol[str(e)]=dict(kesinlik=round(float((s&t).sum()/max(1,s.sum())),4),bulma=round(float((s&t).sum()/t.sum()),4))
m=HistGradientBoostingClassifier(max_iter=220,learning_rate=.1,max_leaf_nodes=47,l2_regularization=1.).fit(X,Yt,sample_weight=W)
def tah(F,d):
    P=np.zeros(N*N,np.uint8)
    for i in range(0,N*N,1500000):P[i:i+1500000]=np.round(m.predict_proba(np.stack([f.ravel()[i:i+1500000] for f in F],1))[:,1]*100)
    P=P.reshape(N,N);P[~d]=255;return P
P2,P6=tah(F2,d2),tah(F6,d6)
def kis(P):Q=np.where(P==255,255,(np.round(P/5)*5)).astype(np.uint8);Q[P<15]=0;return Q
for a,P in(('22',P2),('26',P6)):Image.fromarray(kis(P)).save(f'{O}/p{a}_{A}_{B}.png',optimize=True)
# yapılı alanda değişim: bantların 3x3 ortalama farkı, parselin kendi oynamasına göre
ol_=np.stack([uniform_filter(V6[...,k]-V2[...,k],3) for k in range(6)],0);sg=[np.subtract(*np.percentile(o[or_][::37],(75,25)))/1.35+1 for o in ol_];dg=np.sqrt(sum((o/g)**2 for o,g in zip(ol_,sg))/6)
yk=uniform_filter(((lab>=2)|(P2>=50)|(P6>=50)).astype(np.float32),5)>.1;Image.fromarray(np.where(yk,np.clip(np.round(dg*2)*5,0,250),0).astype(np.uint8)).save(f'{O}/c_{A}_{B}.png',optimize=True)
nd=lambda V:(V[...,1]-V[...,3])/(V[...,1]+V[...,3]+1);ve=lambda V:(V[...,3]-V[...,2])/(V[...,3]+V[...,2]+1)
Image.fromarray(((nd(V2)>.03)*1+(nd(V6)>.03)*2+(ve(V2)>.45)*4+(ve(V6)>.45)*8).astype(np.uint8)).save(f'{O}/m_{A}_{B}.png',optimize=True)
R=np.stack([V6[...,2],V6[...,1],V6[...,0]],-1);R=np.clip(R/3000,0,1)**.8*255;Image.fromarray(R.astype(np.uint8)).save(f'{O}/r26_{A}_{B}.jpg',quality=72)
json.dump(dict(a=A,b=B,sahne22=k2,sahne26=k6,dolu=[float(d2.mean()),float(d6.mean())],olcum=ol,sure=round(time.time()-t0)),open(f'{O}/o_{A}_{B}.json','w'));print(ol,round(time.time()-t0),'sn')
