"""Bütün Türkiye: 125 m yükselti, şehirlerin 10 m yeşili, bizde olmayan binalar ve OpenStreetMap'te yazan bina boyları (açık veri)."""
import os,json,gzip,math,subprocess,traceback,collections,time,re,urllib.request
import numpy as np,rasterio,cv2
from concurrent.futures import ThreadPoolExecutor
O='/tmp/cikti/';os.makedirs(O,exist_ok=True)
os.environ.update(AWS_NO_SIGN_REQUEST='YES',GDAL_DISABLE_READDIR_ON_OPEN='EMPTY_DIR',GDAL_HTTP_MAX_RETRY='5',GDAL_HTTP_RETRY_DELAY='3')
NOT={}
def dene(f):
    t=time.time()
    try:NOT[f.__name__]=f() or 'tamam'
    except Exception as e:traceback.print_exc();NOT[f.__name__]='HATA '+repr(e)[:300]
    print(f.__name__,NOT[f.__name__],round(time.time()-t),'sn',flush=True)
mz=lambda l:np.degrees(np.arcsinh(np.tan(np.radians(l))));M0=mz(39.918)
X0,X1,Z0,Z1=-6240,10320,-2880,3840
enl=lambda z:np.degrees(np.arctan(np.sinh(np.radians(M0-z/852))))
def yaz(ad,b):
    s=gzip.compress(b,6)
    for k in range(0,len(s),90_000_000):open(O+f'{ad}-{k//90_000_000}.gz','wb').write(s[k:k+90_000_000])
    return len(s)/1e6
def yukselti():
    C=1.25;W=int((X1-X0)/C);H=int((Z1-Z0)/C)
    lng=(X0+(np.arange(W)+.5)*C)/852+32.853;lat=enl(Z0+(np.arange(H)+.5)*C)
    D=np.full((H,W),-1,np.int16);T=[(a,b) for a in range(35,43) for b in range(25,45)]
    def al(q):
        a,b=q;n=f'Copernicus_DSM_COG_30_N{a:02d}_00_E{b:03d}_00_DEM'
        try:
            with rasterio.open(f'/vsis3/copernicus-dem-90m/{n}/{n}.tif') as r:return q,r.read(1),r.transform
        except Exception as e:return q,None,str(e)[:80]
    say=0
    with ThreadPoolExecutor(12) as p:
        for (a,b),v,t in p.map(al,T):
            if v is None:continue
            say+=1;i=np.where((lat>=a)&(lat<a+1))[0];j=np.where((lng>=b)&(lng<b+1))[0]
            if not len(i) or not len(j):continue
            v=cv2.copyMakeBorder(v.astype(np.float32),3,3,3,3,cv2.BORDER_REPLICATE);v=cv2.GaussianBlur(v,(0,0),.7)
            mx,my=np.meshgrid(((lng[j]-t.c)/t.a-.5+3).astype(np.float32),((lat[i]-t.f)/t.e-.5+3).astype(np.float32));D[i[0]:i[-1]+1,j[0]:j[-1]+1]=np.round(np.maximum(0,cv2.remap(v,mx,my,cv2.INTER_CUBIC))).astype(np.int16)
    d=np.diff(D.astype(np.int32),axis=1,prepend=0).astype('<i2').tobytes()
    return dict(W=W,H=H,parca=say,en=int(D.max()),mb=yaz('yuk125',d[0::2]+d[1::2]))
def yesil():
    # 20 birimlik (2 km) hücre, 200x200 nokta (10 m): 0 yok, 1 çim, 2 ağaç, 3 su. Yalnızca yerleşimi olan hücreler.
    N=200;G={};S=collections.Counter()
    def karo(q):
        a,b=q
        try:
            with rasterio.open(f'/vsis3/esa-worldcover/v200/2021/map/ESA_WorldCover_10m_2021_v200_N{a:02d}E{b:03d}_Map.tif') as r:return q,r.read(1),r.transform
        except Exception as e:return q,None,str(e)[:80]
    T=[(a,b) for a in(33,36,39,42) for b in range(24,45,3)];L=np.zeros(256,np.uint8);L[[20,30,100,90]]=1;L[[10,95]]=2;L[80]=3
    say=0
    for q in T:
        q,v,t=karo(q)
        if v is None:continue
        say+=1;a,b=q
        for cz in range(Z0//20,Z1//20):
            la=enl(cz*20+(np.arange(N)+.5)*.1)
            if la[0]<a or la[-1]>=a+3:continue
            iy=((la-t.f)/t.e).astype(int);ok=(iy>=0)&(iy<v.shape[0])
            for cx in range(max(X0//20,int((b-.03-32.853)*852//20)),int((b+3-32.853)*852//20)+1):
                ix=(((cx*20+(np.arange(N)+.5)*.1)/852+32.853-t.c)/t.a).astype(int);k=(ix>=0)&(ix<v.shape[1])
                if not k.any() or not ok.any():continue
                m=v[np.ix_(np.where(ok)[0][[0,-1]],np.where(k)[0][[0,-1]])] if 0 else None
                w=np.zeros((N,N),np.uint8);w[np.ix_(ok,k)]=v[np.ix_(iy[ok],ix[k])]
                if (w==50).mean()<.01:continue
                e=G.get((cx,cz));w=np.where(e>0,e,w) if e is not None else w;G[(cx,cz)]=w
    A=[];B=[]
    for k in sorted(G):
        w=G[k];s=(w==50).mean()
        if s<.02:continue
        for c,n in zip(*np.unique(w,return_counts=True)):S[int(c)]+=int(n)
        y=L[w].reshape(-1,4);A.append(k);B.append((y[:,0]|y[:,1]<<2|y[:,2]<<4|y[:,3]<<6).tobytes())
    return dict(karo=say,hucre=len(A),sinif=S,mb=yaz('yesil',np.array(A,'<i4').tobytes()+b''.join(B)))
def binalar():
    import duckdb,shapely
    c=lambda s:subprocess.run(s,shell=True,check=True)
    c('mkdir -p /tmp/b && cd /tmp/b && git clone -q --depth 1 -b beraber-bina https://github.com/$GITHUB_REPOSITORY bin && sudo mkdir -p /home/claude/binatum && sudo ln -sfn $(dirname $(find /tmp/b/bin -type d -name 1170 | head -1)) /home/claude/binatum/11')
    s=open('scraper/harita/p.cpp').read().replace('recursive_directory_iterator("/home/claude/binatum/11")','recursive_directory_iterator("/home/claude/binatum/11/")').replace('t<2;t++','t<4;t++');open('/tmp/b/p.cpp','w').write(s)
    c('cp scraper/harita/den.cpp /tmp/b/ && cd /tmp/b && g++ -O3 -march=native -std=c++20 p.cpp -o p -lz -pthread && g++ -O3 -march=native -std=c++20 den.cpp -o den && ./p && ls -la hucre.bin')
    d=duckdb.connect();d.execute("install httpfs;load httpfs;install spatial;load spatial;set s3_region='us-west-2';set memory_limit='9GB';set temp_directory='/tmp/dk'")
    x=urllib.request.urlopen('https://overturemaps-us-west-2.s3.us-west-2.amazonaws.com/?list-type=2&prefix=release/&delimiter=/').read().decode();s=sorted(re.findall(r'release/(\d{4}[^/<]+)/',x))[-1]
    d.execute(f"copy (select st_aswkb(geometry) g,coalesce(height,0)::float h,coalesce(num_floors,0)::int k,coalesce(class,'') c,(sources[1].dataset='OpenStreetMap')::int o from read_parquet('s3://overturemaps-us-west-2/release/{s}/theme=buildings/type=building/*',hive_partitioning=1) where bbox.xmin>25.4 and bbox.xmax<45.1 and bbox.ymin>35.6 and bbox.ymax<42.3) to '/tmp/b/ov.parquet' (format parquet)")
    tx=urllib.request.urlopen(urllib.request.Request('https://download.geofabrik.de/europe/turkey.poly',headers={'User-Agent':'NeVarNeYokBot'})).read().decode();R=[];h=[]
    for l in tx.split('\n')[2:]:
        p=l.split()
        if len(p)==2:h.append((float(p[0]),float(p[1])))
        elif l.strip()=='END' and h:R.append(shapely.Polygon(h));h=[]
    TR=shapely.union_all([r.buffer(0) for r in R]);shapely.prepare(TR)
    import pyarrow.parquet as pq
    F=pq.ParquetFile('/tmp/b/ov.parquet');S=collections.Counter();E=gzip.open(O+'bina-eksik.gz','wb',6);BY=[]
    for bt in F.iter_batches(1_500_000):
        g=shapely.from_wkb(bt['g'].to_numpy(zero_copy_only=False));h=bt['h'].to_numpy();k=bt['k'].to_numpy();o=bt['o'].to_numpy();cl=np.array(bt['c'].to_pylist(),object)
        p=shapely.centroid(g);x,y=shapely.get_x(p),shapely.get_y(p);ic=shapely.contains_xy(TR,x,y);g,h,k,o,cl,x,y=[a[ic] for a in(g,h,k,o,cl,x,y)];S['toplam']+=len(g)
        if not len(g):continue
        X=(x-32.853)*852;Z=-(mz(y)-M0)*852;np.stack([X,Z],1).astype('<f4').tofile('/tmp/b/nokta.bin');c('cd /tmp/b && ./den hucre.bin nokta.bin');U=np.fromfile('/tmp/b/uzak.bin','<f4');Bh=np.fromfile('/tmp/b/bizboy.bin',np.uint8)
        al=shapely.area(g)*852*852/np.cos(np.radians(y));e=U>.04;S['eksik']+=int(e.sum());S['eksik osm']+=int((e&(o>0)).sum())
        for q in(20,28,40,60,100,200,500,1000):S[f'eksik>{q} m2']+=int((e&(al>q/1e4)).sum())
        m=(~e)&((h>0)|(k>0))&(o>0);S['boyu yazan']+=int(m.sum());H=np.where(h>0,h,k*3.1);S['boyu bizden 6 m farklı']+=int((m&(np.abs(H-Bh)>6)).sum());BY.append(np.stack([X[m],Z[m],H[m],al[m]],1).astype('<f4'))
        for i in np.where(e&(al>.002))[0]:
            q=g[i]
            if q.geom_type=='MultiPolygon':q=max(q.geoms,key=lambda r:r.area)
            r=shapely.get_coordinates(q.exterior)[:-1]
            if len(r)>250:continue
            r=np.stack([(r[:,0]-32.853)*852,-(mz(r[:,1])-M0)*852],1).astype('<f4');E.write(np.array([len(r)],'<u2').tobytes()+bytes([int(o[i]),min(255,int(k[i])),min(255,int(round(h[i])))])+r.tobytes());S['yazılan']+=1
        for q,n in collections.Counter(cl[e]).items():S['tür '+q]+=n
        print(dict(S.most_common(14)),flush=True)
    E.close();return dict(surum=s,boy_mb=yaz('bina-boy',np.concatenate(BY).tobytes()),say=S.most_common(60))
for f in(yukselti,yesil,binalar):
    dene(f);open(O+'ozet2.json','w').write(json.dumps(NOT,ensure_ascii=False,indent=1,default=str))
