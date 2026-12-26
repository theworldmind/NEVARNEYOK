"""Açılış filmi için dünya: NASA Blue Marble, Black Marble ve bulut görüntüsü (kamu malı)."""
import urllib.request,os
os.makedirs('/tmp/cikti',exist_ok=True);H={'User-Agent':'NeVarNeYokBot'}
for L in('BlueMarble_NextGeneration','VIIRS_Black_Marble'):
    for i in range(4):
        for j in range(2):
            a=-25+i*30;b=72-j*36
            u=f'https://gibs.earthdata.nasa.gov/wms/epsg4326/best/wms.cgi?SERVICE=WMS&REQUEST=GetMap&VERSION=1.1.1&LAYERS={L}&STYLES=&SRS=EPSG:4326&BBOX={a},{b-36},{a+30},{b}&WIDTH=2000&HEIGHT=2400&FORMAT='+('image/jpeg' if L[0]=='B' else 'image/png')+('&TIME=2016-01-01' if L[0]=='V' else '')
            for d in range(3):
                try:
                    v=urllib.request.urlopen(urllib.request.Request(u,headers=H),timeout=180).read();open(f'/tmp/cikti/{L[:4]}_{i}_{j}.{"jpg" if L[0]=="B" else "png"}','wb').write(v);print(L,i,j,len(v),v[:4],flush=True);break
                except Exception as e:print(L,i,j,e,flush=True)
for n,u in(('bulut.jpg','https://eoimages.gsfc.nasa.gov/images/imagerecords/57000/57747/cloud_combined_2048.jpg'),('bulut8.tif','https://eoimages.gsfc.nasa.gov/images/imagerecords/57000/57747/cloud_combined_8192.tif')):
    try:v=urllib.request.urlopen(urllib.request.Request(u,headers=H),timeout=180).read();open('/tmp/cikti/'+n,'wb').write(v);print(n,len(v))
    except Exception as e:print(n,e)
