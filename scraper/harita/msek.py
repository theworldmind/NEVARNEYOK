"""Microsoft (2026-08) binalarından haritada olmayanlar, bütün Türkiye (açık veri, ODbL)."""
import urllib.request,math,json,gzip,io,csv,subprocess,collections,os,time,numpy as np,shapely
from multiprocessing import Pool
O='/tmp/cikti/';mz=lambda l:np.degrees(np.arcsinh(np.tan(np.radians(l))));M0=mz(39.918);UA={'User-Agent':'NeVarNeYokBot/1.0'}
def al(u):
    for t in range(4):
        try:return urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=300).read()
        except Exception as e:h=e;time.sleep(3)
    print('HATA',u,h,flush=True)
def is_(a):
    i,u=a;b=al(u)
    if not b:return b'',0,0,0,1
    P=[]
    for L in gzip.open(io.BytesIO(b),'rt'):P.append(np.array(json.loads(L)['geometry']['coordinates'][0],float)[:-1])
    if not P:return b'',0,0,0,0
    n=np.array([len(p) for p in P]);v=np.concatenate(P);X=(v[:,0]-32.853)*852;Z=-(mz(v[:,1])-M0)*852;b0=np.r_[0,np.cumsum(n)[:-1]]
    g=np.repeat(np.arange(len(P)),n);cx=np.add.reduceat(X,b0)/n;cz=np.add.reduceat(Z,b0)/n
    # örnek noktalar: ağırlık merkezi ve merkezle köşeler arası
    N=np.concatenate([np.stack([cx,cz],1),np.stack([X*.6+cx[g]*.4,Z*.6+cz[g]*.4],1)]).astype('<f4');w=f'/tmp/w{i}';os.makedirs(w,exist_ok=True);N.tofile(w+'/n.bin')
    subprocess.run(['/tmp/b/den','/tmp/b/hucre.bin','n.bin'],cwd=w,check=True,stdout=subprocess.DEVNULL);U=np.fromfile(w+'/uzak.bin','<f4');subprocess.run(['rm','-r',w])
    m=np.minimum.reduceat(U[len(P):],b0);e=(U[:len(P)]>.045)&(m>.022);out=[];s=0
    for q in np.where(e)[0]:
        x=X[b0[q]:b0[q]+n[q]];z=Z[b0[q]:b0[q]+n[q]];A=abs(np.dot(x-x[0],np.roll(z-z[0],-1))-np.dot(z-z[0],np.roll(x-x[0],-1)))/2
        if A<.0045 or n[q]>250:continue
        s+=1;out.append(np.array([n[q]],'<u2').tobytes()+bytes([0,0,0])+np.stack([x,z],1).astype('<f4').tobytes())
    return b''.join(out),len(P),int(e.sum()),s,0
if __name__=='__main__':
    c=lambda s:subprocess.run(s,shell=True,check=True)
    c('mkdir -p /tmp/b && cd /tmp/b && git clone -q --depth 1 -b beraber-bina https://github.com/$GITHUB_REPOSITORY bin && sudo mkdir -p /home/claude/binatum && sudo ln -sfn $(dirname $(find /tmp/b/bin -type d -name 1170 | head -1)) /home/claude/binatum/11')
    s=open('scraper/harita/p.cpp').read().replace('recursive_directory_iterator("/home/claude/binatum/11")','recursive_directory_iterator("/home/claude/binatum/11/")').replace('t<2;t++','t<4;t++');open('/tmp/b/p.cpp','w').write(s)
    c('cp scraper/harita/den.cpp /tmp/b/ && cd /tmp/b && g++ -O3 -march=native -std=c++20 p.cpp -o p -lz -pthread && g++ -O3 -march=native -std=c++20 den.cpp -o den && ./p && ls -la hucre.bin && df -h / | tail -1')
    T=[r['Url'] for r in csv.DictReader(io.StringIO(al('https://bfppub.blob.core.windows.net/%24web/2026-08-13/dataset-links.csv').decode())) if r['Location']=='Turkey'];print(len(T),flush=True);S=np.zeros(4,int);t0=time.time()
    E=gzip.open(O+'bina-ms.gz','wb',6)
    with Pool(3) as p:
        for k,(b,*r) in enumerate(p.imap_unordered(is_,enumerate(T))):
            E.write(b);S+=np.array(r)
            if k%20==0:print(k,S,int(time.time()-t0),flush=True)
    E.close();print('SON toplam/eksik/yazilan/hata',S,flush=True)
    for f in[O+'bina-ms.gz']:
        if os.path.getsize(f)>90e6:c(f'split -b 90M -d {f} {f}. && rm {f}')
