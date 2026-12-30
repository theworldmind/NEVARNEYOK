# canlı harita: sur ve kaleler, antik tiyatrolar, rüzgâr türbinleri, vapur hatları, fenerler, teleferikler, güneş tarlaları (OpenStreetMap, ODbL)
import osmium,json,gzip,sys,collections,math
O=collections.defaultdict(list)
def r(c):return [v for p in c for v in(round(p[0],6),round(p[1],6))]
def alan(P):
    k=math.cos(math.radians(P[0][1]))*111320;x0,y0=P[0];q=[((x-x0)*k,(y-y0)*111320) for x,y in P];return abs(sum(a[0]*b[1]-b[0]*a[1] for a,b in zip(q,q[1:])))/2
def sayi(s):
    try:return round(float(s.replace(',','.').split()[0].rstrip('m')),1)
    except Exception:return 0
class H(osmium.SimpleHandler):
    def node(s,n):
        t=n.tags;la,lo=n.location.lat,n.location.lon
        if t.get('generator:source')=='wind':O['R'].append([round(lo,6),round(la,6),sayi(t.get('height:hub',t.get('height',''))),sayi(t.get('rotor:diameter',''))])
        if t.get('man_made')=='lighthouse':O['D'].append([round(lo,6),round(la,6),sayi(t.get('height','')),t.get('name','')])
        if t.get('aerialway')=='pylon':O['P'].append([round(lo,6),round(la,6)])
        if t.get('power')=='tower':O['E'].append([round(lo,5),round(la,5)])
    def way(s,w):
        t=w.tags;g=lambda:[(p.lon,p.lat) for p in w.nodes if p.location.valid()]
        if t.get('man_made') in('pier','breakwater') or t.get('floating')=='yes':O['I'].append([1 if t['man_made']=='pier' else 2,r(g())]) if 'man_made' in t else None
        if t.get('route')=='ferry':O['F'].append([t.get('name',''),r(g())])
        if t.get('barrier')=='city_wall' or t.get('historic') in('citywalls','city_wall') or t.get('historic')=='wall':O['S'].append([sayi(t.get('height','')),r(g()),t.get('name','')])
        if t.get('aerialway') in('cable_car','gondola','chair_lift','mixed_lift'):O['C'].append([t['aerialway'],t.get('name',''),r(g())])
    def area(s,a):
        t=a.tags;h=t.get('historic');b=t.get('building')
        k='K' if (h in('castle','fort','fortress') or b=='castle') and t.get('castle_type') not in('palace','stately','manor','kremlin') else 'T' if h in('theatre','amphitheatre','odeon','stadium') or t.get('theatre:type')=='amphi' or (t.get('building')=='ruins' and 'iyatro' in t.get('name','')) or t.get('archaeological_site')=='theatre' or 'Antik Tiyatro' in t.get('name','') or (h and any(q in t.get('name','')+t.get('name:en','') for q in('iyatro','Theatre','Theater','Odeon'))) or (b and h and 'theat' in t.get('name:en','').lower()) or (t.get('tourism')=='attraction' and any(q in t.get('name','') for q in('iyatro','Theatre','Theater','Odeon'))) else 'G' if t.get('generator:source')=='solar' or t.get('plant:source')=='solar' or t.get('man_made')=='solar_plant' else 0
        if t.get('leisure')=='marina' or t.get('harbour')=='yes' or t.get('landuse') in('harbour','port') or t.get('industrial')=='port':
            try:O['M'].append([t.get('name',''),r([(p.lon,p.lat) for p in max(a.outer_rings(),key=len)]),t.get('leisure','')])
            except Exception:pass
        if k:
            try:L=[[(p.lon,p.lat) for p in q] for q in a.outer_rings()]
            except Exception:return
            for P in L:
                m=alan(P)
                if m>(300 if k=='K' else 150):O[k].append([round(m),t.get('name',''),r(P),sayi(t.get('height','')),h or '',b or ''])
H().apply_file(sys.argv[1],locations=True,idx='sparse_mem_array')
print({k:len(v) for k,v in O.items()});json.dump(O,gzip.open('/tmp/cikti/canli.json.gz','wt'),ensure_ascii=False,separators=(',',':'))
