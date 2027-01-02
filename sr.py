# SEN2SRLite: 10 m -> 2,5 m; yerler uydu adaylarından. Ham ve keskin görüntü yan yana kaydedilir
import json,urllib.request as U,numpy as np,rasterio,torch,mlstac,traceback
from rasterio.windows import Window
from rasterio.warp import transform
from PIL import Image
Y={'hatay':(36.281,36.170),'kizilay':(39.9208,32.8541),'malatya':(38.315,38.183),'sera':(36.3041,29.3296),'eskisehirosb':(39.695,30.734)}
mlstac.download(file='https://huggingface.co/tacofoundation/sen2sr/resolve/main/SEN2SRLite/NonReference_RGBN_x4/mlm.json',output_dir='model/l')
print(open('model/l/mlm.json').read()[:1500])
M=mlstac.load('model/l').compiled_model(device='cpu')
N=128
def al(la,lo):
    q=dict(collections=['sentinel-2-l2a'],intersects=dict(type='Point',coordinates=[lo,la]),datetime='2026-05-15T00:00:00Z/2026-10-15T00:00:00Z',query={'eo:cloud_cover':{'lt':3}},limit=40)
    r=json.loads(U.urlopen(U.Request('https://earth-search.aws.element84.com/v1/search',json.dumps(q).encode(),{'Content-Type':'application/json'}),timeout=60).read())['features']
    r.sort(key=lambda f:f['properties']['eo:cloud_cover'])
    return r
for ad,(la,lo) in Y.items():
    try:
        for f in al(la,lo):
            B=[];ok=1
            for b in('red','green','blue','nir'):
                with rasterio.open('/vsicurl/'+f['assets'][b]['href']) as d:
                    x,y=transform('EPSG:4326',d.crs,[lo],[la]);r,c=d.index(x[0],y[0])
                    if r<N or c<N or r>d.height-N or c>d.width-N:ok=0;break
                    B.append(d.read(1,window=Window(c-N,r-N,2*N,2*N)))
            if ok and min(x.min() for x in B)>=0 and np.median(B[0])>0:break
        X=np.stack(B).astype('f4')/1e4
        Z=np.zeros((4,8*N,8*N),'f4')
        with torch.no_grad():
            for i in(0,1):
                for j in(0,1):Z[:,i*4*N:(i+1)*4*N,j*4*N:(j+1)*4*N]=M(torch.from_numpy(X[:,i*N:(i+1)*N,j*N:(j+1)*N][None])).squeeze(0).numpy()
        h=np.percentile(X[:3],99.5);l=np.percentile(X[:3],.5)
        g=lambda a:Image.fromarray((np.clip((a[:3].transpose(1,2,0)-l)/(h-l),0,1)**.8*255).astype('u1'))
        g(X).resize((1024,1024),Image.BICUBIC).save(f'o/{ad}_ham.jpg',quality=93);g(Z).save(f'o/{ad}_keskin.jpg',quality=93)
        print(ad,f['id'],X.shape,Z.shape,flush=True)
    except Exception:traceback.print_exc()
