# bir parseli (85x85 km) Sentinel-2 ile okur: 2024-2026 baharlarında yeşerme (tarla yeşerir, bina yeşermez)
import sys,json,math,gzip,time,os,urllib.request,numpy as np,rasterio,concurrent.futures as cf
from rasterio.vrt import WarpedVRT
from rasterio.transform import from_origin
from rasterio.enums import Resampling
from scipy.ndimage import uniform_filter,zoom
from PIL import Image
os.environ.update(AWS_NO_SIGN_REQUEST='YES',GDAL_DISABLE_READDIR_ON_OPEN='EMPTY_DIR',GDAL_HTTP_MAX_RETRY='6',GDAL_HTTP_RETRY_DELAY='3',VSI_CACHE='TRUE',GDAL_HTTP_MULTIPLEX='YES')
A,B=int(sys.argv[1]),int(sys.argv[2]);O='cikti';os.makedirs(O,exist_ok=True);N=4260;D=111319.49079327358/852
mz=lambda l:math.degrees(math.asinh(math.tan(math.radians(l))));M0=mz(39.918);en=lambda z:math.degrees(math.atan(math.sinh(math.radians(M0-z/852))))
X0=(A*852+32.853*852)*D;Y0=(M0*852-B*852)*D;L=[32.853+A,en(B*852+852),32.853+A+1,en(B*852)]
T10=from_origin(X0,Y0,D*.1,D*.1);N10=N*2
def ara(y,t0_,t1_):
    R=[];q=json.dumps(dict(collections=['sentinel-2-l2a'],bbox=L,datetime=f'{y}-{t0_}T00:00:00Z/{y}-{t1_}T00:00:00Z',query={'eo:cloud_cover':{'lt':45}},limit=200)).encode()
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

t0=time.time();C=np.zeros((N,N,3),np.uint8);S=np.zeros((N,N),np.uint8);kul={}
def don(w):
    y,a,b=w;F=ara(y,a,b);M=np.zeros((N,N),np.uint8);dolu=np.zeros((N,N),bool);say={};k=[]
    for f in F:
        g=f['properties'].get('grid:code',f['id'][4:9])
        if say.get(g,0)>=3 or dolu.mean()>.985:continue
        v=f['assets'];c=al(v['scl']['href'],N,Resampling.nearest,np.uint8);ok=np.isin(c,(4,5,6,7))&~dolu
        if ok.sum()<8000:continue
        say[g]=say.get(g,0)+1;of=0 if f['properties'].get('earthsearch:boa_offset_applied') else 1000
        r=np.maximum(al(v['red']['href'],N,Resampling.average,np.float32)-of,1);n=np.maximum(al(v['nir']['href'],N,Resampling.average,np.float32)-of,1)
        nd=np.clip((n-r)/(n+r),0,1)*200;M[ok]=nd[ok];dolu|=ok;k.append(f['id'])
    return M,dolu,k
W=[(y,a,b) for y in(2024,2025,2026) for a,b in(('03-20','04-28'),('04-29','06-12'))]
with cf.ThreadPoolExecutor(2) as ex:
    for w,(M,d,k) in zip(W,ex.map(don,W)):
        j=w[0]-2024;C[...,j]=np.maximum(C[...,j],M);S+=d;kul[str(w)]=[round(float(d.mean()),3),len(k)];print(w,kul[str(w)],round(time.time()-t0),flush=True)
C=(C//4)*4;Image.fromarray(C).save(f'{O}/n_{A}_{B}.png',optimize=True);Image.fromarray(S).save(f'{O}/s_{A}_{B}.png',optimize=True)
json.dump(kul,open(f'{O}/o_{A}_{B}.json','w'))
