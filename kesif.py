# açık lisanslı net görüntülerin Türkiye'yi ne kadar kapsadığını sorar; görüntü indirmez
import json,urllib.request as U,collections,re,concurrent.futures as cf
def al(u,d=None,t=60):
    try:return U.urlopen(U.Request(u,d,{'User-Agent':'NeVarNeYokBot (+https://nevarneyok.net.tr)','Content-Type':'application/json'}),timeout=t).read()
    except Exception as e:print('HATA',u[:110],repr(e)[:120],flush=True)
S={}
# OpenAerialMap
R=[];p=1
while p<30:
    b=al(f'https://api.openaerialmap.org/meta?bbox=25.5,35.7,45,42.2&limit=100&page={p}')
    if not b:break
    j=json.loads(b);R+=j['results']
    if len(j['results'])<100:break
    p+=1
S['oam']=[dict(t=r.get('title'),d=(r.get('acquisition_end') or '')[:10],g=r.get('gsd'),b=r.get('bbox'),l=(r.get('properties') or {}).get('license'),u=r.get('uuid'),p=r.get('platform'),s=r.get('provider')) for r in R];print('OAM',len(R),flush=True)
# Satellogic: STAC ağacı
B='https://satellogic-earthview.s3.us-west-2.amazonaws.com/';K=json.loads(al(B+'stac/catalog.json') or b'{}');print('SATL',str(K)[:600])
b=al(B+'?list-type=2&delimiter=/');print((b or b'')[:900])
def dolas(u,der=0):
    b=al(u)
    if not b:return []
    j=json.loads(b);o=[];ust=u.rsplit('/',1)[0]+'/';ek=(j.get('extent') or {}).get('spatial',{}).get('bbox')
    L=[l for l in j.get('links',[]) if l['rel'] in('child','item')];Z=[U.urljoin(ust,l['href']) if hasattr(U,'urljoin') else __import__('urllib.parse').parse.urljoin(ust,l['href']) for l in L];return Z
if K:
    Z=dolas(B+'stac/catalog.json');print('alt',len(Z),Z[:5]);S['satl_alt']=Z[:2000]
for u in('https://api.panoramax.xyz/api','https://gezgin.gov.tr/robots.txt','https://www.gezgin.gov.tr/robots.txt','https://gezgin.gov.tr','https://raw.githubusercontent.com/hotosm/','https://umbra-open-data-catalog.s3.us-west-2.amazonaws.com/?list-type=2&delimiter=/','http://umbra-open-data-catalog.s3-website.us-west-2.amazonaws.com/stac/catalog.json','https://www.planet.com/data/stac/catalog.json','https://maxar-opendata.s3.dualstack.us-west-2.amazonaws.com/events/catalog.json','https://capella-open-data.s3.us-west-2.amazonaws.com/stac/catalog.json'):
    b=al(u,t=25);print('==',u,len(b or b''),(b or b'')[:1500].decode('utf8','replace').replace('\n',' '),flush=True)
# Umbra: konum adlarında Türkiye
T='';n=0;U1='https://umbra-open-data-catalog.s3.us-west-2.amazonaws.com/?list-type=2&prefix=sar-data/tasks/&delimiter=/'
b=al(U1);N=re.findall(r'<Prefix>([^<]+)</Prefix>',(b or b'').decode('utf8','replace'));print('umbra',len(N),[x for x in N if re.search('urk|stanbul|zmir|nkara|atay|aras|antep|ersin|dana|sphor|Darda',x)])
json.dump(S,open('kesif.json','w'))
