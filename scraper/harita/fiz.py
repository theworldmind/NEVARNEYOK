"""Haritanın gerçek yüzeyi (hepsi açık veri):
yuk-tr.gz     : Türkiye yükseltisi, Copernicus GLO-90, 250 m aralık, int16 metre (satır satır fark)
s-yuk.npy     : Samsun merkez, Copernicus GLO-30
s-cover.npy   : Samsun merkez, ESA WorldCover 2021 (CC BY 4.0)
s-agac.npy    : Samsun merkez ağaç boyu, Meta/WRI 1 m (CC BY 4.0)
s-osm.geojson : Samsun merkez OpenStreetMap ayrıntısı (ODbL); s-ov.json: Overture binaları (ODbL)
ozel.json.gz  : bütün Türkiye'de cami, minare, anıt, kule, stat, kale… (OpenStreetMap, ODbL)"""
import os,json,gzip,math,subprocess,traceback,collections
import numpy as np,rasterio
from rasterio.vrt import WarpedVRT
from rasterio.windows import from_bounds
O='/tmp/cikti/';os.makedirs(O,exist_ok=True)
os.environ.update(AWS_NO_SIGN_REQUEST='YES',GDAL_DISABLE_READDIR_ON_OPEN='EMPTY_DIR',GDAL_HTTP_MAX_RETRY='5',GDAL_HTTP_RETRY_DELAY='3')
B=(36.295,41.262,36.375,41.318);NOT={}
def dene(f):
    try:NOT[f.__name__]=f() or 'tamam'
    except Exception as e:traceback.print_exc();NOT[f.__name__]='HATA '+repr(e)[:300]
    print(f.__name__,NOT[f.__name__],flush=True)
mz=lambda l:np.degrees(np.arcsinh(np.tan(np.radians(l))));M0=mz(39.918)
def yukselti():
    from concurrent.futures import ThreadPoolExecutor
    C=2.5;X0,X1,Z0,Z1=-6240,10320,-2880,3840;W=int((X1-X0)/C);H=int((Z1-Z0)/C);N=3601//3
    lng=(X0+(np.arange(W)+.5)*C)/852+32.853;lat=np.degrees(np.arctan(np.sinh(np.radians(M0-(Z0+(np.arange(H)+.5)*C)/852))))
    D=np.full((H,W),-1,np.int16);import cv2;T=[(a,b) for a in range(35,43) for b in range(25,45)]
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
            v=cv2.copyMakeBorder(v.astype(np.float32),2,2,2,2,cv2.BORDER_REPLICATE);v=cv2.GaussianBlur(v,(0,0),1.1)
            mx,my=np.meshgrid(((lng[j]-t.c)/t.a-.5+2).astype(np.float32),((lat[i]-t.f)/t.e-.5+2).astype(np.float32));D[i[0]:i[-1]+1,j[0]:j[-1]+1]=np.round(np.maximum(0,cv2.remap(v,mx,my,cv2.INTER_LINEAR))).astype(np.int16)
    d=np.diff(D.astype(np.int32),axis=1,prepend=0).astype('<i2');b=d.tobytes();b=b[0::2]+b[1::2];s=gzip.compress(b,9)
    for k in range(0,len(s),90_000_000):open(O+f'yuk-tr-{k//90_000_000}.gz','wb').write(s[k:k+90_000_000])
    return dict(W=W,H=H,X0=X0,Z0=Z0,C=C,parca=say,en=int(D.max()),mb=len(s)/1e6)
def oku(u,res=None):
    with rasterio.open(u) as r:
        with WarpedVRT(r,crs='EPSG:4326') as v:
            w=from_bounds(*B,v.transform);return v.read(1,window=w,boundless=True,fill_value=0)
def s_yuk():
    n='Copernicus_DSM_COG_10_N41_00_E036_00_DEM';a=oku(f'/vsis3/copernicus-dem-30m/{n}/{n}.tif');np.save(O+'s-yuk.npy',a.astype(np.float32));return str(a.shape)
def s_cover():
    a=oku('/vsis3/esa-worldcover/v200/2021/map/ESA_WorldCover_10m_2021_v200_N39E036_Map.tif');np.save(O+'s-cover.npy',a);return str((a.shape,np.unique(a,return_counts=True)))
def s_agac():
    la,lo=(B[1]+B[3])/2,(B[0]+B[2])/2;K=set()
    for lo in(B[0],B[2]):
        for la in(B[1],B[3]):
            x=int((lo+180)/360*512);y=int((1-math.asinh(math.tan(math.radians(la)))/math.pi)/2*512);K.add(''.join(str((x>>i&1)|(y>>i&1)<<1) for i in range(8,-1,-1)))
    R=None;L=[]
    for k in K:
        for u in(f'/vsis3/dataforgood-fb-data/forests/v2/global/dinov3_global_chm_v2_ml3/chm/{k}.tif',f'/vsis3/dataforgood-fb-data/forests/v1/alsgedi_global_v6_float/chm/{k}.tif'):
            try:
                with rasterio.open(u) as r:
                    with WarpedVRT(r,crs='EPSG:4326') as v:
                        a=v.read(1,window=from_bounds(*B,v.transform),boundless=True,fill_value=0,out_shape=(6200,6680));a=np.nan_to_num(a.astype(np.float32));a[a>80]=0;R=a if R is None else np.maximum(R,a);L.append(u);break
            except Exception as e:L.append(u+' '+str(e)[:60])
    np.savez_compressed(O+'s-agac.npz',a=np.clip(R,0,60).astype(np.uint8));return str((L,R.shape,float(R.max()),float((R>3).mean())))
def osm():
    c=lambda s:subprocess.run(s,shell=True,check=True)
    c('curl -fsSL --retry 4 --retry-delay 20 --retry-all-errors -o /tmp/tr.pbf https://download.geofabrik.de/europe/turkey-latest.osm.pbf || curl -fsSL --retry 3 -o /tmp/tr.pbf https://download.openstreetmap.fr/extracts/europe/turkey-latest.osm.pbf')
    c(f'osmium extract -b {",".join(map(str,B))} -s smart /tmp/tr.pbf -o /tmp/s.pbf --overwrite && osmium export /tmp/s.pbf -f geojsonseq -x print_record_separator=false --add-unique-id=type_id -o /tmp/s.seq --overwrite')
    n=0
    with gzip.open(O+'s-osm.seq.gz','wt') as f:
        for l in open('/tmp/s.seq'):f.write(l);n+=1
    c('osmium tags-filter /tmp/tr.pbf nwr/amenity=place_of_worship nwr/building=mosque,church,stadium,castle,train_station,university,school,hospital,government,museum,tower nwr/man_made=tower,lighthouse,obelisk,mast,bridge nwr/tower:type nwr/historic nwr/tourism=artwork,museum nwr/leisure=stadium wr/building:part wr/roof:shape -o /tmp/o.pbf --overwrite && osmium export /tmp/o.pbf -f geojsonseq -x print_record_separator=false --add-unique-id=type_id -o /tmp/o.seq --overwrite')
    S=collections.Counter();TUT='name amenity religion building building:levels height min_height man_made tower:type historic memorial tourism artwork_type leisure roof:shape roof:height building:part building:colour roof:colour'.split();k=0
    with gzip.open(O+'ozel.seq.gz','wt') as f:
        for l in open('/tmp/o.seq'):
            j=json.loads(l);p=j['properties']
            if j['geometry']['type']=='LineString':continue
            q={a:p[a] for a in TUT if a in p}
            if not q:continue
            for a in('building','man_made','tower:type','historic','memorial','roof:shape','leisure'):
                if a in q:S[a+'='+q[a]]+=1
            if q.get('amenity')=='place_of_worship':S['ibadet='+q.get('religion','?')+'/'+j['geometry']['type']+('/bina' if 'building' in q else '')]+=1
            g=j['geometry'];r=lambda c:[round(c[0],6),round(c[1],6)] if isinstance(c[0],(int,float)) else [r(x) for x in c];g['coordinates']=r(g['coordinates']);f.write(json.dumps([j.get('id'),q,g],ensure_ascii=False,separators=(',',':'))+'\n');k+=1
    return dict(samsun=n,ozel=k,say=S.most_common(90))
def overture():
    import duckdb,urllib.request,re
    d=duckdb.connect();d.execute("install httpfs;load httpfs;install spatial;load spatial;set s3_region='us-west-2'")
    x=urllib.request.urlopen('https://overturemaps-us-west-2.s3.us-west-2.amazonaws.com/?list-type=2&prefix=release/&delimiter=/').read().decode();s=sorted(re.findall(r'release/(\d{4}[^/<]+)/',x))[-1]
    q=lambda t:d.execute(f"select id,names.primary,class,height,num_floors,roof_shape,sources[1].dataset,st_asgeojson(geometry) from read_parquet('s3://overturemaps-us-west-2/release/{s}/theme=buildings/type={t}/*',hive_partitioning=1) where bbox.xmin>{B[0]} and bbox.xmax<{B[2]} and bbox.ymin>{B[1]} and bbox.ymax<{B[3]}").fetchall()
    R=q('building');gzip.open(O+'s-ov.json.gz','wt').write(json.dumps(R,ensure_ascii=False,default=str));return dict(surum=s,n=len(R),kaynak=collections.Counter(r[6] for r in R),boy=sum(r[3] is not None for r in R))
for f in(s_yuk,s_cover,s_agac,yukselti,osm,overture):dene(f)
open(O+'ozet.json','w').write(json.dumps(NOT,ensure_ascii=False,indent=1,default=str))
open(O+'LISANS.txt','w').write('Yükselti: © DLR e.V. 2010-2014 ve © Airbus Defence and Space GmbH 2014-2018, COPERNICUS kapsamında Avrupa Birliği ve ESA tarafından sağlanmıştır.\nArazi örtüsü: © ESA WorldCover 2021, CC BY 4.0.\nAğaç boyu: Meta ve World Resources Institute, CC BY 4.0.\nYerler ve binalar: OpenStreetMap katkıcıları ve Overture Maps Foundation, ODbL 1.0.\n')
