# onaylı yeni yerleşimler: 3 ayrı günün ortalaması, bindirmeli 2,5 m keskinleştirme
import json,urllib.request as U,numpy as np,rasterio,torch,mlstac,traceback,sys
from rasterio.windows import Window
from rasterio.warp import transform
from PIL import Image
mlstac.download(file='https://huggingface.co/tacofoundation/sen2sr/resolve/main/SEN2SRLite/NonReference_RGBN_x4/mlm.json',output_dir='model/l');M=mlstac.load('model/l').compiled_model(device='cpu')
H=144;OL={}
w=np.hanning(514)[1:-1];w=np.outer(w,w).astype('f4')+1e-3
def sahne(la,lo):
    q=dict(collections=['sentinel-2-l2a'],intersects=dict(type='Point',coordinates=[lo,la]),datetime='2026-06-01T00:00:00Z/2026-10-10T00:00:00Z',query={'eo:cloud_cover':{'lt':4}},limit=60)
    return sorted(json.loads(U.urlopen(U.Request('https://earth-search.aws.element84.com/v1/search',json.dumps(q).encode(),{'Content-Type':'application/json'}),timeout=60).read())['features'],key=lambda f:f['properties']['eo:cloud_cover'])
for no,la,lo in json.load(open('yerler.json')):
    try:
        T=[];g=None;meta=None
        for f in sahne(la,lo):
            if len(T)>=3:break
            if g and f['id'][4:9]!=g:continue
            B=[];ok=1
            for b in('red','green','blue','nir'):
                with rasterio.open('/vsicurl/'+f['assets'][b]['href']) as d:
                    x,y=transform('EPSG:4326',d.crs,[lo],[la]);r,c=d.index(x[0],y[0])
                    if min(r,c)<H or max(r,c)>d.height-H:ok=0;break
                    B.append(d.read(1,window=Window(c-H,r-H,2*H,2*H)));t=d.window_transform(Window(c-H,r-H,2*H,2*H));e=d.crs.to_epsg()
            if not ok or min(b.min() for b in B)<=0:continue
            g=f['id'][4:9];meta=dict(id=no,epsg=e,x0=t.c,y0=t.f,adim=2.5);X=np.stack(B).astype('f4')/1e4;Z=np.zeros((4,8*H,8*H),'f4');W=np.zeros((8*H,8*H),'f4')
            with torch.no_grad():
                for i in(0,80,160):
                    for j in(0,80,160):o=M(torch.from_numpy(X[:,i:i+128,j:j+128][None])).squeeze(0).numpy();s=(slice(i*4,i*4+512),slice(j*4,j*4+512));Z[(slice(None),)+s]+=o*w;W[s]+=w
            T.append(Z/W)
        Z=np.median(np.stack(T),0);h=np.percentile(Z[:3],99.7);l=np.percentile(Z[:3],.3);meta.update(l=float(l),h=float(h),gun=len(T))
        Image.fromarray((np.clip((Z[:3].transpose(1,2,0)-l)/(h-l),0,1)*255).astype('u1')).save(f'o/y{no}.png');Image.fromarray((np.clip(Z[3]/.6,0,1)*255).astype('u1')).save(f'o/n{no}.png');OL[no]=meta;print(no,meta,flush=True)
    except Exception:traceback.print_exc()
json.dump(OL,open('o/meta.json','w'))
