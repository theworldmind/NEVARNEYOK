"""Türkiye'nin yolları, alanları, kıyıları: sıkı ikili dosyalar (OpenStreetMap katkıcıları, ODbL 1.0).
yol-*.gz : [u8 sınıf][u8 bayrak][varint ad][varint nokta sayısı][zigzag dlat, (zigzag dlng<<1)|kavşak]...  (1e-5 derece, önceki noktaya göre)
alan-*.gz: [u8 tür][varint halka sayısı]{[varint nokta sayısı][zigzag dlat][zigzag dlng]...}"""
import osmium,gzip,os,json,collections,re,sys
import numpy as np
from shapely.geometry import shape
from shapely.validation import make_valid
O='/tmp/cikti/';os.makedirs(O,exist_ok=True)
def vi(o,n):
    while n>127:o.append(n&127|128);n>>=7
    o.append(n)
z=lambda n:(n<<1)^(n>>63)
class Yaz:
    def __init__(s,ad):s.ad=ad;s.i=0;s.o=bytearray();s.la=s.lo=0;s.n=0
    def kes(s):
        if not s.o:return
        b=gzip.compress(bytes(s.o),9);open(f'{O}{s.ad}-{s.i}.gz','wb').write(b);print(s.ad,s.i,len(s.o),len(b),flush=True);s.i+=1;s.o=bytearray();s.la=s.lo=0
    def son(s):
        s.n+=1
        if len(s.o)>90_000_000:s.kes()
H={'motorway':1,'motorway_link':2,'trunk':3,'trunk_link':4,'primary':5,'primary_link':6,'secondary':7,'secondary_link':8,'tertiary':9,'tertiary_link':10,'unclassified':11,'residential':12,'living_street':13,'service':14,'pedestrian':15,'footway':16,'path':17,'steps':18,'cycleway':19,'track':20,'road':12,'bridleway':17,'busway':14}
R={'rail':30,'light_rail':31,'subway':32,'tram':33,'narrow_gauge':30,'funicular':31}
W={'river':40,'canal':41,'stream':42}
def sinif(t):
    if 'highway' in t:return H.get(t['highway'],0)
    if 'railway' in t:return R.get(t['railway'],0)
    if 'aeroway' in t:return 35 if t['aeroway']=='runway' else 36
    if 'waterway' in t:return W.get(t['waterway'],0)
    return 0
say=collections.Counter()
for w in osmium.FileProcessor('/tmp/yol.pbf',osmium.osm.WAY):
    if 0<sinif(w.tags)<30:
        for n in w.nodes:say[n.ref]+=1
        say[w.nodes[0].ref]+=1;say[w.nodes[-1].ref]+=1
kav={k for k,v in say.items() if v>1};del say;print('kavşak',len(kav),flush=True)
AD={'':0};Y=Yaz('yol');S=collections.Counter()
for w in osmium.FileProcessor('/tmp/yol.pbf',osmium.osm.WAY|osmium.osm.NODE).with_locations():
    if not w.is_way():continue
    t=w.tags;c=sinif(t)
    if not c or t.get('area')=='yes':continue
    f=0;ow=t.get('oneway','')
    if ow in('yes','1','true') or t.get('junction') in('roundabout','circular') or c in(1,2) and ow!='no':f|=1
    if ow=='-1':f|=2
    if t.get('bridge','no')!='no':f|=4
    if t.get('tunnel','no')!='no' or t.get('covered')=='yes':f|=8
    if t.get('access') in('no','private') or c==14 and t.get('service') in('parking_aisle','driveway','drive-through'):f|=16
    try:ln=min(6,int(re.match(r'\d+',t.get('lanes','0'))[0]))
    except Exception:ln=0
    if t.get('foot')=='no' or t.get('sidewalk')=='no':pass
    P=[]
    for n in w.nodes:
        if not n.location.valid():continue
        q=(round(n.location.lat*1e5),round(n.location.lon*1e5),1 if n.ref in kav else 0)
        if P and P[-1][:2]==q[:2]:
            if q[2]:P[-1]=q
            continue
        P.append(q)
    if len(P)<2:continue
    # kavşak olmayan ara noktaları 1,5 m toleransla sadeleştir
    k=[0];
    def dp(a,b):
        st=[(a,b)];K=set()
        while st:
            a,b=st.pop();ax,ay=P[a][1]*.77,P[a][0];bx,by=P[b][1]*.77,P[b][0];dx,dy=bx-ax,by-ay;l=(dx*dx+dy*dy)**.5 or 1e-9;m=0;mi=-1
            for i in range(a+1,b):
                d=abs((P[i][1]*.77-ax)*dy-(P[i][0]-ay)*dx)/l
                if d>m:m=d;mi=i
            if m>1.4:K.add(mi);st+=[(a,mi),(mi,b)]
        return K
    J=[0]+[i for i in range(1,len(P)-1) if P[i][2]]+[len(P)-1];K=set(J)
    for a,b in zip(J,J[1:]):
        if b-a>1:K|=dp(a,b)
    P=[P[i] for i in sorted(K)]
    ad=t.get('name','') or (t.get('ref','') if c<9 else '');i=AD.setdefault(ad,len(AD));o=Y.o;o.append(c);o.append(f|ln<<5);vi(o,i);vi(o,len(P))
    for la,lo,j in P:vi(o,z(la-Y.la));vi(o,z(lo-Y.lo)<<1|j);Y.la=la;Y.lo=lo
    Y.son();S[c]+=1
Y.kes();print(S,len(AD),flush=True)
open(O+'adlar.json.gz','wb').write(gzip.compress(json.dumps(list(AD),ensure_ascii=False).encode(),9))
# alanlar: 1 su 2 orman 3 park 4 çim 5 mezarlık 6 çalı 7 tarla 8 bahçe/bağ 9 spor sahası 10 kum 11 otopark 12 okul/hastane 13 sanayi 14 meydan 15 havaalanı 16 bataklık 17 konut 18 ticari 19 askeri 20 kaya 30 deniz
def tur(p):
    n=p.get('natural');l=p.get('landuse');e=p.get('leisure');a=p.get('amenity')
    if n=='water' or p.get('waterway')=='riverbank' or l in('reservoir','basin') or e=='swimming_pool':return 1
    if n=='wood' or l=='forest':return 2
    if e in('park','garden','playground','nature_reserve','dog_park','common') :return 0 if e=='nature_reserve' else 3
    if n in('grassland','heath') or l in('grass','meadow','village_green','recreation_ground','greenfield','flowerbed') or e=='golf_course':return 4
    if l=='cemetery' or a=='grave_yard':return 5
    if n=='scrub':return 6
    if l in('farmland','greenhouse_horticulture'):return 7
    if l in('orchard','vineyard','plant_nursery'):return 8
    if e in('pitch','track','stadium','sports_centre'):return 9
    if n in('beach','sand'):return 10
    if a=='parking':return 11
    if a in('school','university','hospital'):return 12
    if l in('industrial','quarry','railway','landfill'):return 13
    if p.get('place')=='square':return 14
    if p.get('aeroway'):return 15
    if n=='wetland':return 16
    if l=='residential':return 17
    if l in('commercial','retail'):return 18
    if l=='military':return 19
    if n=='bare_rock':return 20
    return 0
A=Yaz('alan')
def alan(g,k):
    try:
        g=g.simplify(2.2e-5 if k!=30 else 3e-5,preserve_topology=True)
        if g.is_empty:return
        for q in getattr(g,'geoms',[g]):
            if q.geom_type!='Polygon' or q.area*.77*1.23e10<(60 if k in(1,9,14) else 150):continue
            H=[q.exterior]+[h for h in q.interiors if h.is_valid and h.length>4e-4];o=A.o;o.append(k);vi(o,len(H))
            for h in H:
                P=[(round(y*1e5),round(x*1e5)) for x,y in h.coords[:-1]];vi(o,len(P))
                for la,lo in P:vi(o,z(la-A.la));vi(o,z(lo-A.lo));A.la=la;A.lo=lo
            A.son()
    except Exception as e:print('alan',e)
os.system("osmium export /tmp/alan.pbf -f geojsonseq -x print_record_separator=false --geometry-types=polygon,point,linestring -o /tmp/alan.seq --overwrite")
AG=[];SA=collections.Counter()
for L in open('/tmp/alan.seq'):
    j=json.loads(L);p=j['properties'];t=j['geometry']['type']
    if t=='Point':
        if p.get('natural')=='tree':x,y=j['geometry']['coordinates'];AG.append((round(y*1e5),round(x*1e5)))
    elif t=='LineString':
        if p.get('natural')=='tree_row':
            C=j['geometry']['coordinates']
            for (a,b),(c,d) in zip(C,C[1:]):
                n=max(1,int(((c-a)**2*.6+(d-b)**2)**.5/8e-5))
                for i in range(n):AG.append((round((b+(d-b)*i/n)*1e5),round((a+(c-a)*i/n)*1e5)))
    else:
        k=tur(p)
        if k:alan(shape(j['geometry']),k);SA[k]+=1
A.kes();print(SA,flush=True)
A.ad='deniz';A.i=0
for L in open('/tmp/deniz.seq'):
    j=json.loads(L.strip('\x1e'));alan(shape(j['geometry']),30)
A.kes();AG=sorted(set(AG));o=bytearray();la=lo=0
for a,b in AG:vi(o,z(a-la));vi(o,z(b-lo));la=a;lo=b
open(O+'agac.gz','wb').write(gzip.compress(bytes(o),9));print('ağaç',len(AG))
open(O+'LISANS.txt','w').write('OpenStreetMap katkıcıları, ODbL 1.0. https://www.openstreetmap.org/copyright\n')
json.dump({'yol':dict(S),'alan':dict(SA),'agac':len(AG),'ad':len(AD)},open(O+'ozet.json','w'))
