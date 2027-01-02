import json,urllib.request as U,re,io,concurrent.futures as cf
from PIL import Image
B='https://satellogic-earthview.s3.us-west-2.amazonaws.com/'
def f(q):
    z,x,y=q
    try:
        b=U.urlopen(B+f'?list-type=2&prefix=data/png/zone={z}N/region={x}_{y}/',timeout=40).read().decode();k=re.findall('<Key>([^<]+)<',b)
        return (Image.open(io.BytesIO(U.urlopen(B+k[0],timeout=60).read())).convert('RGB'),k[0]) if k else None
    except Exception as e:print(e);return None
for il,m in json.load(open('istek.json')).items():
    s=Image.new('RGB',(1536,1536))
    with cf.ThreadPoolExecutor(16) as ex:
        for i,r in enumerate(ex.map(f,m)):
            if r:
                s.paste(r[0].resize((384,384)),(i//4*384,i%4*384))
                if i==0:print(il,r[1],r[0].size)
    s.save(f'o/satl_{il}.jpg',quality=92)
