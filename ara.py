# açık lisanslı Commons fotoğrafları, yalnız bakıp modellemek için
import json,urllib.request as U,urllib.parse as P,time,os,re
H={'User-Agent':'NeVarNeYokBot/1.0 (+https://nevarneyok.net.tr; contact.openmind.vision@gmail.com)'};os.makedirs('o',exist_ok=True);K={}
def al(u):
    for i in range(4):
        try:return U.urlopen(U.Request(u,None,H),timeout=60).read()
        except Exception as e:print(e,u[:90]);time.sleep(5*i+4)
def api(**k):return json.loads(al('https://commons.wikimedia.org/w/api.php?'+P.urlencode(dict(action='query',format='json',prop='imageinfo',iiprop='url|extmetadata|size',iiurlwidth=900,**k))) or b'{}')
for ad,L in json.load(open('istek.json')).items():
    n=0
    for q in L:
        j=api(generator='geosearch',ggscoord=q[4:],ggsradius=450,ggslimit=40,ggsnamespace=6) if q.startswith('geo:') else api(generator='search',gsrsearch=q,gsrnamespace=6,gsrlimit=14)
        for p in (j.get('query') or {}).get('pages',{}).values():
            i=(p.get('imageinfo') or [{}])[0];t=p['title']
            if not re.search(r'\.(jpe?g|png)$',t,re.I) or t in K or n>=26:continue
            b=al(i.get('thumburl') or i['url']);time.sleep(.4)
            if not b:continue
            f=f'{ad}_{n}.jpg';open('o/'+f,'wb').write(b);m=i.get('extmetadata',{});K[t]=[f,m.get('LicenseShortName',{}).get('value'),re.sub('<[^>]+>','',m.get('Artist',{}).get('value',''))[:60],m.get('DateTimeOriginal',{}).get('value','')[:20]];n+=1
json.dump(K,open('o/kaynak.json','w'),ensure_ascii=False,indent=0);print(len(K))
