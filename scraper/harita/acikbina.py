# yalnız ölçüm: 25 noktada ham Microsoft binaları ve GBA'nın ODbL bölümü
import urllib.request,re,math,json,gzip,io,csv,subprocess,time,ijson,duckdb
from shapely.geometry import shape,box,Polygon
from shapely import wkb
src=open('scraper/harita/bosluk.py').read();exec(re.search(r'^Y=dict.*$',src,re.M)[0]);D=.0045;t0=time.time()
KS={a:(lo-D*1.3,la-D,lo+D*1.3,la+D) for a,(la,lo) in Y.items()}
def hit(x,y):
    for a,k in KS.items():
        if k[0]-.001<x<k[2]+.001 and k[1]-.001<y<k[3]+.001:return a
def qk(lo,la,z=9):
    n=2**z;x=int((lo+180)/360*n);y=int((1-math.asinh(math.tan(math.radians(la)))/math.pi)/2*n)
    return ''.join(str((x>>i&1)|(y>>i&1)<<1) for i in range(z-1,-1,-1))
Q={qk(x,y) for k in KS.values() for x in (k[0],k[2]) for y in (k[1],k[3])}
UA={'User-Agent':'NeVarNeYokBot/1.0'};al=lambda u:urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=300)
S=None
for u in ('https://bfppub.blob.core.windows.net/%24web/2026-08-13/dataset-links.csv','https://minedbuildings.z5.web.core.windows.net/global-buildings/dataset-links.csv'):
    try:S=list(csv.DictReader(io.StringIO(al(u).read().decode())));print('liste',u,len(S),S[0]);break
    except Exception as e:print('olmadı',u,e)
O=[];tr=[r for r in S if 'urk' in r['Location']];print('Türkiye dosyası',len(tr),{r['Location'] for r in tr})
for r in S:
    if r['QuadKey'].zfill(9) not in Q:continue
    n=m=0
    try:
        for L in gzip.open(io.BytesIO(al(r['Url']).read()),'rt'):
            n+=1;f=json.loads(L);c=f['geometry']['coordinates'][0]
            if hit(*c[0][:2]):O.append(('ms',wkb.dumps(shape(f['geometry'])),float((f.get('properties') or {}).get('height') or -1)));m+=1
        print(r['Location'],r['QuadKey'],r.get('UploadDate'),n,m,int(time.time()-t0),flush=True)
    except Exception as e:print('HATA',r['Url'],e,flush=True)
def ll(x,y):return x/20037508.342789*180,math.degrees(2*math.atan(math.exp(y/20037508.342789*math.pi))-math.pi/2)
KR=set()
for x0,y0,x1,y1 in KS.values():
    for x in (x0,x1):
        for y in (y0,y1):
            a=int(x//5*5);b=int(y//5*5);KR.add(f"{'europe' if b>=40 else 'africa'}/e{a:03d}_n{b+5}_e{a+5:03d}_n{b}")
for T in sorted(KR):
    if subprocess.run(['curl','-fsSL','--retry','5','-A','NeVarNeYokBot/1.0','-o','/tmp/odb',f'https://huggingface.co/datasets/zhu-xlab/GBA.ODbLPolygon/resolve/main/{T}.geojson']).returncode:print('YOK',T);continue
    n=m=0
    with open('/tmp/odb','rb') as f:
        for ft in ijson.items(f,'features.item',use_float=True):
            n+=1;g=ft['geometry'];R=g['coordinates'] if g['type']=='Polygon' else g['coordinates'][0];p=R[0][0]
            M=abs(p[0])>180 or abs(p[1])>90
            if hit(*(ll(*p[:2]) if M else p[:2])):
                q=Polygon([ll(*c[:2]) if M else c[:2] for c in R[0]]);O.append(('odb:'+str(ft['properties'].get('source','')),wkb.dumps(q),-1.));m+=1
    print(T,n,m,int(time.time()-t0),flush=True)
c=duckdb.connect();c.execute('CREATE TABLE t(k VARCHAR,g BLOB,h DOUBLE)');c.executemany('INSERT INTO t VALUES (?,?,?)',O);c.execute("COPY t TO '/tmp/cikti/acik.parquet' (FORMAT parquet)");print(len(O))
