"""Ufuk için geniş çevre: NASA GIBS Blue Marble (kamu malı), 3B kürenin Türkiye dışı."""
import urllib.request,os
os.makedirs('/tmp/cikti',exist_ok=True)
for L in('BlueMarble_NextGeneration','BlueMarble_ShadedRelief_Bathymetry'):
    for ext in('jpeg',):
        u=f'https://gibs.earthdata.nasa.gov/wms/epsg4326/best/wms.cgi?SERVICE=WMS&REQUEST=GetMap&VERSION=1.1.1&LAYERS={L}&STYLES=&SRS=EPSG:4326&BBOX=-25,0,95,72&WIDTH=4000&HEIGHT=2400&FORMAT=image/jpeg'
        try:b=urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'NeVarNeYokBot'}),timeout=180).read();open(f'/tmp/cikti/{L}.jpg','wb').write(b);print(L,len(b),b[:4])
        except Exception as e:print(L,e)
