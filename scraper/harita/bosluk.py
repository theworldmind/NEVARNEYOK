# bina kaynaklarını aynı noktalarda karşılaştırır: Overture (kaynağına göre), GBA zaten elde; yalnız ölçüm
import duckdb,json,urllib.request,re,math,collections
from shapely import wkb
from shapely.geometry import box
from shapely.ops import unary_union
Y=dict(samsun_ciftlik=(41.2835,36.3415),samsun_meydan=(41.2900,36.3340),ankara_kizilay=(39.9205,32.8540),ankara_ulus=(39.9415,32.8545),ankara_cayyolu=(39.8995,32.6920),istanbul_kadikoy=(40.9890,29.0270),istanbul_fatih=(41.0165,28.9700),istanbul_esenyurt=(41.0340,28.6800),izmir_konak=(38.4185,27.1290),izmir_bornova=(38.4650,27.2180),bursa=(40.1840,29.0650),adana=(37.0000,35.3250),gaziantep=(37.0620,37.3790),konya=(37.8715,32.4930),kayseri=(38.7215,35.4870),trabzon=(41.0050,39.7200),diyarbakir=(37.9140,40.2370),erzurum=(39.9080,41.2760),antalya=(36.8850,30.7050),eskisehir=(39.7760,30.5200),sanliurfa=(37.1560,38.7930),van=(38.5010,43.3800),hatay=(36.2020,36.1600),kutahya=(39.4190,29.9850),hakkari=(37.5744,43.7408))
s=urllib.request.urlopen('https://overturemaps-us-west-2.s3.amazonaws.com/?list-type=2&prefix=release/&delimiter=/').read().decode()
R=sorted(re.findall(r'release/(\d{4}-\d\d-\d\d\.\d+)/',s))[-1];print('surum',R)
c=duckdb.connect();c.execute("INSTALL httpfs;LOAD httpfs;INSTALL spatial;LOAD spatial;SET s3_region='us-west-2';")
D=.0045;O={}
W=' OR '.join(f'(bbox.xmin<{lo+D*1.3} AND bbox.xmax>{lo-D*1.3} AND bbox.ymin<{la+D} AND bbox.ymax>{la-D})' for la,lo in Y.values())
c.execute(f"CREATE TABLE b AS SELECT id,ST_AsWKB(geometry) g,height,num_floors,roof_shape,facade_color,class,sources[1].dataset ds,bbox.xmin x0,bbox.xmax x1,bbox.ymin y0,bbox.ymax y1 FROM read_parquet('s3://overturemaps-us-west-2/release/{R}/theme=buildings/type=building/*',hive_partitioning=1) WHERE bbox.xmin>25 AND bbox.xmax<45.5 AND bbox.ymin>35.5 AND bbox.ymax<42.5 AND ({W})")
for ad,(la,lo) in Y.items():
    K=box(lo-D*1.3,la-D,lo+D*1.3,la+D);F=c.execute('SELECT g,height,num_floors,ds FROM b WHERE x0<? AND x1>? AND y0<? AND y1>?',[lo+D*1.3,lo-D*1.3,la+D,la-D]).fetchall();G=[]
    for g,h,n,d in F:
        q=wkb.loads(bytes(g)).buffer(0);G.append((q,h,n,d))
    o={'adet':len(G),'kapsama':round(unary_union([q[0] for q in G]).intersection(K).area/K.area*100,1) if G else 0,'kat':sum(1 for q in G if q[2]),'yuk':sum(1 for q in G if q[1]),'kaynak':dict(collections.Counter(q[3] for q in G))}
    O[ad]=o;print(ad,o,flush=True)
json.dump({'surum':R,'yer':O},open('/tmp/cikti/bosluk.json','w'),ensure_ascii=False)
c.execute("COPY (SELECT id,g,height,num_floors,ds FROM b) TO '/tmp/cikti/overture-ornek.parquet' (FORMAT parquet)")
