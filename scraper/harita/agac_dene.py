"""Ağaç boyu (Meta/WRI CHM v2, 1 m, CC BY 4.0) ve WorldCover NDVI yüzdelikleri: yapı ve Bolu/Kızılcahamam denemesi."""
import os,re,json,urllib.request,traceback,time
import numpy as np,rasterio,cv2
from rasterio.windows import from_bounds
from rasterio.warp import transform_bounds
O='/tmp/cikti/';os.makedirs(O,exist_ok=True)
os.environ.update(AWS_NO_SIGN_REQUEST='YES',GDAL_DISABLE_READDIR_ON_OPEN='EMPTY_DIR',GDAL_HTTP_MAX_RETRY='5',GDAL_HTTP_RETRY_DELAY='3')
al=lambda u:urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'NeVarNeYokBot'}),timeout=120).read()
N={}
def yaz():open(O+'not.json','w').write(json.dumps(N,ensure_ascii=False,indent=1,default=str))
def liste(b,p,n=30,d='&delimiter=/'):
    x=al(f'https://{b}/?list-type=2&prefix={p}{d}&max-keys={n}').decode();return re.findall(r'<Prefix>([^<]+)',x)[1:]+re.findall(r'<Key>([^<]+)</Key>.*?<Size>(\d+)',x)
F='dataforgood-fb-data.s3.us-east-1.amazonaws.com'
for ad,b,p in(('v2',F,'forests/v2/global/dinov3_global_chm_v2_ml3/'),('v2ust',F,'forests/v2/global/'),('v1',F,'forests/v1/alsgedi_global_v6_float/'),('ndvi','esa-worldcover-s2.s3.eu-central-1.amazonaws.com',''),('ndvi2','esa-worldcover-s2.s3.eu-central-1.amazonaws.com','ndvi/2021/N39/'),('swir','esa-worldcover-s2.s3.eu-central-1.amazonaws.com','swir/2021/N39/')):
    try:N[ad]=liste(b,p)
    except Exception as e:N[ad]=repr(e)[:200]
yaz();print(json.dumps(N,indent=1,default=str)[:6000],flush=True)
# Türkiye'yi kaplayan quadkey'ler
def qk(lat,lng,z):
    import math
    x=int((lng+180)/360*2**z);s=math.sin(math.radians(lat));y=int((.5-math.log((1+s)/(1-s))/(4*math.pi))*2**z);return ''.join(str(((x>>i)&1)+2*((y>>i)&1)) for i in range(z-1,-1,-1))
Y={'bolu':(40.60,31.28),'kizilcahamam':(40.47,32.65),'rize':(40.95,40.75),'antalya':(36.95,30.35),'ankara':(39.925,32.80)}
os.environ['AWS_REGION']='us-east-1'
for v,p in(('v2','forests/v2/global/dinov3_global_chm_v2_ml3/'),('v1','forests/v1/alsgedi_global_v6_float/chm/')):
    for ad,(la,ln) in Y.items():
        for z in(9,10,8,11):
            k=qk(la,ln,z)
            try:
                L=[x for x in liste(F,p+k,5,'') if isinstance(x,tuple)] or [x for x in liste(F,p+'chm/'+k,5,'') if isinstance(x,tuple)]
                if not L:continue
                t=time.time()
                with rasterio.open('/vsis3/dataforgood-fb-data/'+L[0][0]) as r:
                    b=transform_bounds('EPSG:4326',r.crs,ln-.012,la-.009,ln+.012,la+.009);w=from_bounds(*b,r.transform);d=r.read(1,window=w)
                    N[f'{v}-{ad}']=dict(ad=L,prof=str(r.profile)[:500],ust=r.overviews(1),boy=d.shape,enaz=float(np.nanmin(d)),ort=float(np.nanmean(d)),yz=[float(q) for q in np.nanpercentile(d,[10,50,90,99])],sn=time.time()-t)
                d=np.nan_to_num(d.astype(np.float32));cv2.imwrite(O+f'{v}-{ad}.png',np.clip(d*(1 if d.max()>60 and r.dtypes[0]!='float32' else 5),0,255).astype(np.uint8));np.save(O+f'{v}-{ad}.npy',d[:1500,:1500].astype(np.float16));break
            except Exception as e:N[f'{v}-{ad}-{z}']=repr(e)[:200]
        yaz()
os.environ['AWS_REGION']='eu-central-1'
for ad,(la,ln) in Y.items():
    a,o=int(la),int(ln);q=f'N{a:02d}E{o:03d}'
    for tur in('ndvi','rgbnir'):
        try:
            K=[k[0] for k in liste('esa-worldcover-s2.s3.eu-central-1.amazonaws.com',f'{tur}/2021/N{a:02d}/',100,'') if isinstance(k,tuple) and q in k[0]]
            with rasterio.open('/vsis3/esa-worldcover-s2/'+K[0]) as r:
                d=r.read(window=from_bounds(ln-.03,la-.022,ln+.03,la+.022,r.transform));N[f'{tur}-{ad}']=dict(k=K[0],prof=str(r.profile)[:300],acik=r.descriptions,ust=r.overviews(1),yz=[[float(x) for x in np.percentile(c,[5,50,95])] for c in d]);np.save(O+f'{tur}-{ad}.npy',d)
        except Exception as e:N[f'{tur}-{ad}']=repr(e)[:200]
yaz();print(json.dumps(N,indent=1,default=str)[6000:16000])
