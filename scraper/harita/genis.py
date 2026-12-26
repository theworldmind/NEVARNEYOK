"""Bulutlar: NASA GIBS, VIIRS günlük gerçek renk (kamu malı)."""
import urllib.request,os,subprocess
os.makedirs('/tmp/cikti',exist_ok=True);H={'User-Agent':'NeVarNeYokBot'}
subprocess.run('git clone -q --depth 1 -b harita-genis https://x-access-token:$T@github.com/theworldmind/nevarneyok /tmp/e && cp /tmp/e/*.* /tmp/cikti/',shell=True)
for T in('2026-05-14','2026-09-20'):
    u=f'https://gibs.earthdata.nasa.gov/wms/epsg4326/best/wms.cgi?SERVICE=WMS&REQUEST=GetMap&VERSION=1.1.1&LAYERS=VIIRS_SNPP_CorrectedReflectance_TrueColor&STYLES=&SRS=EPSG:4326&BBOX=-25,0,95,72&WIDTH=3000&HEIGHT=1800&FORMAT=image/jpeg&TIME={T}'
    try:v=urllib.request.urlopen(urllib.request.Request(u,headers=H),timeout=240).read();open(f'/tmp/cikti/bulut_{T}.jpg','wb').write(v);print(T,len(v))
    except Exception as e:print(T,e)
