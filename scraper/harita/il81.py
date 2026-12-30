# yalnız ölçüm: 81 il merkezinde Microsoft (2026-08) binalarının ~55 m ızgarada kapladığı alan
import urllib.request,math,json,gzip,io,csv,numpy as np,time
from multiprocessing import Pool
IL=json.load(open('scraper/harita/il.json'));R=.05;S=.0005;N=200;M=260;UA={'User-Agent':'NeVarNeYokBot/1.0'}
al=lambda u:urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=300).read()
def qk(lo,la,z=9):
    n=2**z;x=int((lo+180)/360*n);y=int((1-math.asinh(math.tan(math.radians(la)))/math.pi)/2*n);return ''.join(str((x>>i&1)|(y>>i&1)<<1) for i in range(z-1,-1,-1))
def is_(u):
    G=np.zeros((81,N,M),np.float32);C=np.zeros(81,int);n=0
    for t in range(3):
        try:b=al(u);break
        except Exception as e:print('HATA',u[-40:],e,flush=True);b=None
    if not b:return G,C,0
    for L in gzip.open(io.BytesIO(b),'rt'):
        n+=1;c=json.loads(L)['geometry']['coordinates'][0];x,y=c[0][0],c[0][1]
        for i,(_,la,lo) in enumerate(IL):
            if abs(y-la)<R and abs(x-lo)<R*1.3:
                k=math.cos(math.radians(la))*111195;a=abs(sum((p[0]-x)*(q[1]-y)-(q[0]-x)*(p[1]-y) for p,q in zip(c,c[1:])))*.5*k*111195
                G[i,min(N-1,int((y-la+R)/S)),min(M-1,int((x-lo+R*1.3)/S))]+=a;C[i]+=1
    return G,C,n
if __name__=='__main__':
    T=list(csv.DictReader(io.StringIO(al('https://bfppub.blob.core.windows.net/%24web/2026-08-13/dataset-links.csv').decode())))
    Q={qk(lo+a*R*1.3,la+b*R) for _,la,lo in IL for a in(-1,0,1) for b in(-1,0,1)};U=[r['Url'] for r in T if r['QuadKey'].zfill(9) in Q and r['Location']=='Turkey'];print(len(Q),len(U),flush=True)
    G=np.zeros((81,N,M),np.float32);C=np.zeros(81,int);t=0
    with Pool(4) as p:
        for g,c,n in p.imap_unordered(is_,U):G+=g;C+=c;t+=n
    print('toplam',t,'81 il',C.sum());np.savez_compressed('/tmp/cikti/il81.npz',g=np.minimum(G,65000).astype(np.uint16),c=C)
