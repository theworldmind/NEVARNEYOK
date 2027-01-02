import json,urllib.request as U,urllib.parse as P,re,concurrent.futures as cf,time
def al(u,t=60,n=3):
    for i in range(n):
        try:return U.urlopen(U.Request(u,None,{'User-Agent':'NeVarNeYokBot (+https://nevarneyok.net.tr)'}),timeout=t).read()
        except Exception as e:
            h=repr(e)[:90];time.sleep(1+i)
    print('HATA',u[-90:],h,flush=True)
BB=(25.5,35.7,45,42.2)
def ic(b):
    if not b:return False
    if len(b)==6:b=[b[0],b[1],b[3],b[4]]
    return b[0]<BB[2] and b[2]>BB[0] and b[1]<BB[3] and b[3]>BB[1]
def tara(kok,sinir=200000,der=9):
    out=[];U0=[kok];g=set(U0);n=0;orn=0
    with cf.ThreadPoolExecutor(48) as ex:
        for d in range(der):
            yeni=[]
            for u,b in zip(U0,ex.map(al,U0)):
                n+=1
                if not b:continue
                try:j=json.loads(b)
                except:continue
                if j.get('type')=='Feature':
                    if ic(j.get('bbox')):out.append(dict(b=j['bbox'],d=(j['properties'].get('datetime') or j['properties'].get('start_datetime') or '')[:10],u=u,a={k:P.urljoin(u,v['href']) for k,v in j['assets'].items()},l=j['properties'].get('license')))
                    continue
                e=(j.get('extent') or {}).get('spatial',{}).get('bbox')
                if e and not any(ic(x) for x in e):continue
                if orn<4:orn+=1;print('örnek',u[-80:],str([l for l in j.get('links',[]) if l['rel'] in('child','item')][:2])[:400],flush=True)
                for l in j.get('links',[]):
                    if l['rel'] in('child','item'):
                        v=P.urljoin(u,l['href'])
                        if v not in g:g.add(v);yeni.append(v)
            print(kok[:50],'derinlik',d,'sonraki',len(yeni),'bulunan',len(out),flush=True)
            U0=yeni[:sinir]
            if not U0:break
    return out
S={}
for ad,k in dict(satl='https://satellogic-earthview.s3.us-west-2.amazonaws.com/stac/catalog.json',umbra='http://umbra-open-data-catalog.s3-website.us-west-2.amazonaws.com/stac/catalog.json',skysat='https://www.planet.com/data/stac/open-skysat-data/collection.json',capella='https://capella-open-data.s3.us-west-2.amazonaws.com/stac/capella-open-data-by-datetime/catalog.json').items():
    try:S[ad]=tara(k);print('##',ad,len(S[ad]),flush=True)
    except Exception as e:print('!!',ad,repr(e),flush=True)
    json.dump(S,open('kesif.json','w'))
