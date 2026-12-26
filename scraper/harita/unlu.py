# bilinen yerler (ad, tür, konum, ne kadar arandığı), bina türü/çatı/kat/renk kayıtları ve seçili yapıların ayrıntılı planı
import osmium,json,gzip,sys,csv,io,collections,math
from osmium import geom
W=geom.WKTFactory();G=geom.GeoJSONFactory()
Q={};
try:
    for r in csv.reader(io.TextIOWrapper(gzip.open('/tmp/qrank.csv.gz'),'utf8')):
        if r and r[0][:1]=='Q' and r[0][1:].isdigit():Q[r[0]]=int(r[1])
except Exception as e:print('qrank',e)
print('qrank',len(Q))
YR=json.load(open('scraper/harita/unlu-yer.json')) # [ad, enlem, boylam, yarıçap m]
KB=[(a,la,lo,r/111320,r/111320/math.cos(math.radians(la))) for a,la,lo,r in YR]
ic=lambda la,lo:[k[0] for k in KB if abs(la-k[1])<k[3] and abs(lo-k[2])<k[4]]
AT=['name','alt_name','old_name','official_name','short_name','name:tr','name:en','wikidata','wikipedia']
TU=['tourism','historic','amenity','building','man_made','natural','leisure','place','railway','aeroway','shop','office','religion','waterway','bridge','landuse','sport','station','healthcare','public_transport','boundary','admin_level','highway','height','building:levels','tomb','castle_type']
U=[];D=collections.defaultdict(list);B=gzip.open('/tmp/cikti/bina-tur.tsv.gz','wt',compresslevel=9);S=collections.Counter()
def yer(t,la,lo,i,al):
    if 'name' in t and('wikidata' in t or 'wikipedia' in t):
        d={k:t[k] for k in AT+TU if k in t};U.append([i,round(la,6),round(lo,6),round(al),Q.get(t.get('wikidata',''),0),d])
BT=['building:levels','height','roof:shape','roof:colour','roof:material','building:colour','building:material','roof:levels','roof:height','min_height']
class H(osmium.SimpleHandler):
    def node(s,n):
        t=n.tags
        if 'name' in t and('wikidata' in t or 'wikipedia' in t):yer(dict(t),n.location.lat,n.location.lon,'n%d'%n.id,0)
    def area(s,a):
        t=a.tags;b=t.get('building');bp='building:part' in t;nm='name' in t and('wikidata' in t or 'wikipedia' in t)
        if not(b or bp or nm or 'natural' in t or 'man_made' in t or 'historic' in t or 'leisure' in t or 'amenity' in t):return
        try:R=[(p.lon,p.lat) for p in max(a.outer_rings(),key=len)]
        except Exception:return
        if len(R)<4:return
        k=math.cos(math.radians(R[0][1]));x0,y0=R[0];P=[((x-x0)*111320*k,(y-y0)*111320) for x,y in R];A=X=Y=0
        for (x,y),(u,v) in zip(P,P[1:]):w=x*v-u*y;A+=w;X+=(x+u)*w;Y+=(y+v)*w
        cx,cy=(X/3/A,Y/3/A) if abs(A)>1e-6 else (0,0);lo=x0+cx/111320/k;la=y0+cy/111320;al=abs(A)/2
        i=('w%d' if a.from_way() else 'r%d')%a.orig_id()
        if nm:yer(dict(t),la,lo,i,al)
        if b and b!='no':
            S[b]+=1;v=[t.get(q,'') for q in BT]
            if b!='yes' or any(v):
                am=t.get('amenity') or t.get('shop') and 'shop' or t.get('tourism') or t.get('office') and 'office' or t.get('historic') and 'historic' or ''
                B.write('\t'.join([f'{la:.5f}',f'{lo:.5f}',str(round(al)),b,am,*[x.replace('\t',' ') for x in v]])+'\n');S['_yaz']+=1
        L=ic(la,lo)
        if L:
            try:g=json.loads(G.create_multipolygon(a))
            except Exception:return
            for q in L:D[q].append([i,dict(t),g['coordinates']])
    def way(s,w):
        t=w.tags
        if not('bridge' in t or 'man_made' in t or 'barrier' in t or 'highway' in t and t['highway'] in('footway','steps','pedestrian')) or w.is_closed():return
        try:n=w.nodes[len(w.nodes)//2];L=ic(n.lat,n.lon)
        except Exception:return
        if L:
            c=[(p.lon,p.lat) for p in w.nodes if p.location.valid()]
            for q in L:D[q].append(['w%d'%w.id,dict(t),c])
H().apply_file(sys.argv[1],locations=True,idx='sparse_mem_array')
B.close();json.dump(U,gzip.open('/tmp/cikti/unlu.json.gz','wt'),ensure_ascii=False,separators=(',',':'))
json.dump(D,gzip.open('/tmp/cikti/plan.json.gz','wt'),ensure_ascii=False,separators=(',',':'))
print(len(U),S.most_common(60));U.sort(key=lambda u:-u[4])
for u in U[:60]:print(u[4],u[5]['name'],u[1],u[2])
