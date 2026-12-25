"""Bütün Türkiye: uydudan bitki örtüsü (20 m), Sentinel-2 görüntüsü (80 m; çevre 320 m), yerleşim yoğunluğu ve NASA gece ışıkları. Açık veri."""
import os,json,gzip,subprocess,traceback,collections,time,re,urllib.request
import numpy as np,rasterio,cv2
from concurrent.futures import ThreadPoolExecutor
O='/tmp/cikti/';os.makedirs(O,exist_ok=True)
os.environ.update(AWS_NO_SIGN_REQUEST='YES',GDAL_DISABLE_READDIR_ON_OPEN='EMPTY_DIR',GDAL_HTTP_MAX_RETRY='5',GDAL_HTTP_RETRY_DELAY='3',AWS_REGION='eu-central-1')
NOT={}
def dene(f):
    t=time.time()
    try:NOT[f.__name__]=f() or 'tamam'
    except Exception as e:traceback.print_exc();NOT[f.__name__]='HATA '+repr(e)[:300]
    print(f.__name__,NOT[f.__name__],round(time.time()-t),'sn',flush=True);open(O+'ozet3.json','w').write(json.dumps(NOT,ensure_ascii=False,indent=1,default=str))
mz=lambda l:np.degrees(np.arcsinh(np.tan(np.radians(l))));M0=mz(39.918)
X0,X1,Z0,Z1=-6240,10320,-2880,3840
enl=lambda z:np.degrees(np.arctan(np.sinh(np.radians(M0-z/852))));boy=lambda x:x/852+32.853
al=lambda u,z=120:urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'NeVarNeYokBot'}),timeout=z).read()
def boluk(ad,b):
    for k in range(0,len(b),90_000_000):open(O+f'{ad}.{k//90_000_000}','wb').write(b[k:k+90_000_000])
    return round(len(b)/1e6,1)
def uydu():
    x=al('https://esa-worldcover-s2.s3.eu-central-1.amazonaws.com/?list-type=2&prefix=rgbnir/2021/N39/&max-keys=60').decode();L=re.findall(r'<Key>([^<]+)',x);NOT['liste']=L[:4]
    ka=[k for k in L if 'E032' in k][0]
    def karo(q,W,H,x0,z0,C,n):
        a,b=q;k=ka.replace('/N39/',f'/N{a:02d}/').replace('N39E032',f'N{a:02d}E{b:03d}')
        try:
            with rasterio.open('/vsis3/esa-worldcover-s2/'+k) as r:v=r.read([1,2,3],out_shape=(3,n,n),resampling=rasterio.enums.Resampling.average).astype(np.float32);t=r.bounds
        except Exception as e:return q,None,0,0,str(e)[:90]
        j=np.arange(max(0,int(((t.left-32.853)*852-x0)/C)),min(W,int(((t.right-32.853)*852-x0)/C)+1));zt,zb=[-(mz(l)-M0)*852 for l in(t.top,t.bottom)];i=np.arange(max(0,int((zt-z0)/C)),min(H,int((zb-z0)/C)+1))
        if not len(i) or not len(j):return q,None,0,0,'dışarıda'
        lng=boy(x0+(j+.5)*C);lat=enl(z0+(i+.5)*C);mx,my=np.meshgrid(((lng-t.left)/(t.right-t.left)*n-.5).astype(np.float32),((t.top-lat)/(t.top-t.bottom)*n-.5).astype(np.float32))
        d=cv2.remap(np.moveaxis(v,0,2),mx,my,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE);ok=(lng>=t.left)&(lng<t.right);ok2=(lat>t.bottom)&(lat<=t.top)
        return q,d,(i,ok2),(j,ok),float(np.percentile(v,98))
    R={}
    for ad,W,H,x0,z0,C,n,T in(('uydu',20700,8400,X0,Z0,.8,1200,[(a,b) for a in range(35,43) for b in range(25,45)]),('cevre',6496,3664,round((35.4-32.853)*852-20774/2),round(-(mz(39.05)-M0)*852-11725/2),3.2,320,[(a,b) for a in range(32,46) for b in range(22,49)])):
        M=np.zeros((H,W,3),np.uint8);s=0;h=[];P=[]
        with ThreadPoolExecutor(8) as p:
            for q,d,i,j,e in p.map(lambda q:karo(q,W,H,x0,z0,C,n),T):
                if d is None:h.append((q,e));continue
                s+=1;P.append(e);i,oi=i;j,oj=j;v=(255*np.sqrt(np.clip(d/3600,0,1))).astype(np.uint8)[np.ix_(oi,oj)];M[np.ix_(i[oi],j[oj])]=v[...,::-1]
        cv2.imwrite(O+ad+'.jpg',M,[1,93]);b=open(O+ad+'.jpg','rb').read();os.remove(O+ad+'.jpg');R[ad]=dict(karo=s,x0=x0,z0=z0,W=W,H=H,yuzde98=np.median(P),hata=h[:3],mb=boluk(ad+'.jpg',b));del M
    return R
def ortu():
    import shapely
    N=200;G={};S=collections.Counter();YR=np.zeros((8400,20700),np.uint8)
    tx=al('https://download.geofabrik.de/europe/turkey.poly').decode();P=[];h=[]
    for l in tx.split('\n')[2:]:
        p=l.split()
        if len(p)==2:h.append((float(p[0]),float(p[1])))
        elif l.strip()=='END' and h:P.append(shapely.Polygon(h));h=[]
    TR=shapely.union_all([r.buffer(0) for r in P]);shapely.prepare(TR)
    LU=np.zeros(256,np.uint8)
    for k,v in{10:2,95:2,20:4,30:1,100:1,90:1,40:5,80:3}.items():LU[k]=v
    for a in(33,36,39,42):
        for b in range(24,45,3):
            try:
                with rasterio.open(f'/vsis3/esa-worldcover/v200/2021/map/ESA_WorldCover_10m_2021_v200_N{a:02d}E{b:03d}_Map.tif') as r:v=r.read(1);t=r.transform
            except Exception as e:print(a,b,str(e)[:80]);continue
            S['karo']+=1
            for cz in range(Z0//20,Z1//20):
                la=enl(cz*20+(np.arange(N)+.5)*.1)
                if la[0]<a or la[-1]>=a+3:continue
                iy=((la-t.f)/t.e).astype(int);ok=(iy>=0)&(iy<v.shape[0])
                if not ok.any():continue
                for cx in range(max(X0//20,int((b-.03-32.853)*852//20)),min(X1//20,int((b+3-32.853)*852//20)+1)):
                    if not shapely.contains_xy(TR,boy(cx*20+np.array([10,2,18,2,18])),enl(cz*20+np.array([10,2,2,18,18]))).any():continue
                    ix=((boy(cx*20+(np.arange(N)+.5)*.1)-t.c)/t.a).astype(int);k=(ix>=0)&(ix<v.shape[1])
                    if not k.any():continue
                    w=np.zeros((N,N),np.uint8);w[np.ix_(ok,k)]=v[np.ix_(iy[ok],ix[k])];e=G.get((cx,cz));G[(cx,cz)]=w if e is None else np.where(e>0,e,w)
    A=[];B=[]
    # N42 karosu da
    for k in sorted(G):
        w=G[k];y=LU[w];x,z=k;yy=cv2.resize((w==50).astype(np.uint8)*255,(25,25),interpolation=cv2.INTER_AREA);r0=int((z*20-Z0)/.8);c0=int((x*20-X0)/.8);YR[r0:r0+25,c0:c0+25]=yy
        q=np.stack([(y==c) for c in range(6)]).reshape(6,100,2,100,2).sum((2,4)).astype(np.int16)*10;q[2]+=6;q[1]+=2;q[4]+=3;q[5]+=1;m=q.argmax(0).astype(np.uint8)
        for c,n in zip(*np.unique(m,return_counts=True)):S[int(c)]+=int(n)
        if (m==3).all():continue
        A.append(k);B.append(m.tobytes())
    open('/tmp/o.raw','wb').write(np.array(A,'<i4').tobytes()+b''.join(B));c=lambda s:subprocess.check_output(s,shell=True,text=True)
    print(c('cd scraper/harita && g++ -O3 -march=native -std=c++20 orman.cpp -o /tmp/orman -lz && cd /tmp && ./orman o.raw '+str(len(A))));import shutil;shutil.copy('/tmp/ortu.mod',O)
    cv2.imwrite(O+'yerlesim.png',YR);return dict(say=S,hucre=len(A),mb=boluk('ortu.kod',open('/tmp/ortu.kod','rb').read()))
def gece():
    R={}
    for L,T in(('VIIRS_Black_Marble','2016-01-01'),('VIIRS_Night_Lights','2016-01-01'),('VIIRS_CityLights_2012','')):
        for k,(a,b) in enumerate(((23.2,35.4),(35.4,47.6))):
            u=f'https://gibs.earthdata.nasa.gov/wms/epsg4326/best/wms.cgi?SERVICE=WMS&REQUEST=GetMap&VERSION=1.1.1&LAYERS={L}&SRS=EPSG:4326&BBOX={a},33,{b},44.6&WIDTH=3660&HEIGHT=3480&FORMAT=image/png'+(f'&TIME={T}' if T else '')
            try:d=al(u);open(O+f'gece-{L}-{k}.png','wb').write(d);R[f'{L}{k}']=(len(d),str(d[:60]) if d[:4]!=b'\x89PNG' else 'png')
            except Exception as e:R[f'{L}{k}']=str(e)[:120]
    return R
for f in(gece,uydu,ortu):dene(f)
