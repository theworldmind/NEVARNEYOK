# yalnız ölçüm: ESA WorldCover 2021 (CC BY 4.0) yapılaşmış alan oranı, 81 il merkezinde ~55 m ızgara
import json,math,numpy as np,rasterio
from rasterio.windows import from_bounds
from rasterio.merge import merge
from concurrent.futures import ThreadPoolExecutor
IL=json.load(open('scraper/harita/il.json'));R=.05;N=200;M=260
def il(i):
    _,la,lo=IL[i];b=(lo-R*1.3,la-R,lo+R*1.3,la+R);P=np.zeros((N*6,M*6),np.uint8)
    for y in {int(math.floor(v/3)*3) for v in(b[1],b[3])}:
        for x in {int(math.floor(v/3)*3) for v in(b[0],b[2])}:
            u=f'https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/map/ESA_WorldCover_10m_2021_v200_N{y:02d}E{x:03d}_Map.tif'
            with rasterio.open(u) as d:P=np.maximum(P,(d.read(1,window=from_bounds(*b,d.transform),out_shape=P.shape,boundless=True,fill_value=0)==50).astype(np.uint8))
    return i,P.reshape(N,6,M,6).mean((1,3))[::-1] # satır 0 = güney
G=np.zeros((81,N,M),np.float32)
with ThreadPoolExecutor(6) as p:
    for i,g in p.map(il,range(81)):G[i]=g;print(IL[i][0],round(float(g.mean()),3),flush=True)
np.savez_compressed('/tmp/cikti/yapi81.npz',g=(G*100).astype(np.uint8))
