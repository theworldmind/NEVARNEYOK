# bütün OSM binaları: 250 m2 üstü ya da ayrıntısı yazılı olanlar + bina parçaları
import sys,json,math,gzip
from collections import Counter
O=gzip.open('o/bina.jsonl.gz','wt',6);n=Counter();TG=('building','building:part','height','min_height','building:levels','building:min_level','roof:shape','roof:height','roof:levels','roof:orientation','roof:direction','building:colour','roof:colour','building:material','roof:material','name','amenity','tourism','office','shop','leisure','religion','layer','location','healthcare','military','aeroway','railway','historic','man_made','construction')
for l in sys.stdin:
    l=l.strip('\x1e\n ')
    if not l:continue
    f=json.loads(l);p=f['properties'];g=f['geometry'];n['hepsi']+=1
    t={k:p[k] for k in TG if k in p};d=bool(p.get('building:part')) or any(k in p for k in('height','building:levels','roof:shape','building:colour','roof:colour'))
    for P in ([g['coordinates']] if g['type']=='Polygon' else g['coordinates']):
        a=P[0];la=a[0][1];k=math.cos(math.radians(la));A=abs(sum(a[i-1][0]*a[i][1]-a[i][0]*a[i-1][1] for i in range(len(a))))/2*111320*110600*k
        if A<8 or A<250 and not(d or t.get('building','yes') not in('yes','house','residential','apartments')):continue
        n['alinan']+=1;n['parca' if 'building:part' in p else 'bina']+=1;O.write(json.dumps([t,[[[round(x,6),round(y,6)] for x,y in h] for h in P],round(A),p.get('@id')],ensure_ascii=False,separators=(',',':'))+'\n')
O.close();print(n)
