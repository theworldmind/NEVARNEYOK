"""Metro, tramvay, banliyö/tren, vapur, metrobüs, füniküler, teleferik hatlarının gerçek çizgisi ve durakları. OpenStreetMap (ODbL)."""
import osmium,json,math,sys,re,collections
F=sys.argv[1];MO={'subway':'m','light_rail':'h','monorail':'h','tram':'t','train':'d','ferry':'v','funicular':'f','aerialway':'k','bus':'b','trolleybus':'b'}
class R(osmium.SimpleHandler):
    def __init__(s):super().__init__();s.r=[];s.w=set();s.n=set();s.fw=[]
    def relation(s,r):
        t=r.tags
        if t.get('type')!='route' or t.get('route') not in MO:return
        m=MO[t['route']];ad=t.get('name') or ''
        if m=='b':
            if not re.search('metrob',ad+(t.get('network') or '')+(t.get('operator') or ''),re.I) and not re.match(r'34(AS|A|BZ|C|G|Z|T|U)?$',t.get('ref') or ''):return
            m='b'
        W=[];S=[]
        for x in r.members:
            if x.type=='w' and not re.search('platform',x.role or ''):W.append(x.ref);s.w.add(x.ref)
            elif x.type=='n' and not re.search('platform',x.role or ''):S.append(x.ref);s.n.add(x.ref)
        s.r.append([m,t.get('ref') or '',ad,t.get('colour') or '',t.get('from') or '',t.get('to') or '',W,S,t.get('state') or ''])
a=R();a.apply_file(F);print('ilişki',len(a.r),collections.Counter(r[0] for r in a.r))
class G(osmium.SimpleHandler):
    def __init__(s):super().__init__();s.w={};s.n={};s.f=[]
    def node(s,n):
        if n.id in a.n:s.n[n.id]=(n.location.lon,n.location.lat,n.tags.get('name') or '')
    def way(s,w):
        f=w.tags.get('route')=='ferry'
        if w.id in a.w or f:
            try:P=[(p.lon,p.lat) for p in w.nodes]
            except Exception:return
            if len(P)<2:return
            if w.id in a.w:s.w[w.id]=P
            elif f:s.f.append((w.tags.get('ref') or '',w.tags.get('name') or '',P))
g=G();g.apply_file(F,locations=True)
K=math.cos(math.radians(39.5));md=lambda p,q:math.hypot((p[0]-q[0])*K,p[1]-q[1])*111320
def zincir(W):
    Z=[]
    for i in W:
        P=g.w.get(i)
        if not P:continue
        P=list(P)
        if Z:
            c=Z[-1];d=[md(c[-1],P[0]),md(c[-1],P[-1])]
            if len(c)and min(d)>25:
                d2=[md(c[0],P[0]),md(c[0],P[-1])]
                if min(d2)<25 and not getattr(zincir,'k',0):c.reverse();d=[md(c[-1],P[0]),md(c[-1],P[-1])]
            if min(d)<400:
                if d[1]<d[0]:P.reverse()
                c.extend(P if min(d)>1 else P[1:]);continue
        Z.append(P)
    # kopuk parçaları uçlarından birleştir
    ok=True
    while ok and len(Z)>1:
        ok=False;b=None
        for i in range(len(Z)):
            for j in range(i+1,len(Z)):
                for x in(0,-1):
                    for y in(0,-1):
                        d=md(Z[i][x],Z[j][y])
                        if d<600 and(b is None or d<b[0]):b=(d,i,j,x,y)
        if b:
            _,i,j,x,y=b;A,B=Z[i],Z.pop(j)
            if x==0:A.reverse()
            if y==-1:B.reverse()
            A.extend(B);ok=True
    return max(Z,key=boy) if Z else []
def boy(P):return sum(md(P[i],P[i+1]) for i in range(len(P)-1))
def sade(P,e):
    if len(P)<3:return P
    T=[(0,len(P)-1)];k={0,len(P)-1}
    while T:
        i,j=T.pop();ax,ay=P[i][0]*K,P[i][1];bx,by=P[j][0]*K,P[j][1];dx,dy=bx-ax,by-ay;L=dx*dx+dy*dy or 1e-18;m=0;o=-1
        for q in range(i+1,j):
            x,y=P[q][0]*K,P[q][1];t=max(0,min(1,((x-ax)*dx+(y-ay)*dy)/L));d=math.hypot(x-ax-t*dx,y-ay-t*dy)*111320
            if d>m:m=d;o=q
        if m>e:k.add(o);T+=[(i,o),(o,j)]
    return[P[i] for i in sorted(k)]
O={};say=collections.Counter()
def ekle(m,ref,ad,renk,f,t,P,S):
    L=boy(P)
    if L<300 or not all(25.4<p[0]<45 and 35.7<p[1]<42.3 for p in(P[0],P[-1])):return
    P=sade(P,4 if L<60000 else 25);cum=[0]
    for i in range(len(P)-1):cum.append(cum[-1]+md(P[i],P[i+1]))
    D=[]
    for x,y,n in S:
        b=(1e9,0)
        for i in range(len(P)-1):
            ax,ay=P[i];dx,dy=(P[i+1][0]-ax)*K,P[i+1][1]-ay;l=dx*dx+dy*dy or 1e-18;q=max(0,min(1,(((x-ax)*K)*dx+(y-ay)*dy)/l));d=md((ax+dx/K*q,ay+dy*q),(x,y))
            if d<b[0]:b=(d,cum[i]+q*(cum[i+1]-cum[i]))
        if b[0]<250:D.append([round(b[1]),n])
    D.sort();uc=tuple(sorted([(round(P[0][0],2),round(P[0][1],2)),(round(P[-1][0],2),round(P[-1][1],2))]));k=(m,ref or ad[:12],uc)
    q=[];px=py=0
    for x,y in P:
        X,Y=round(x*1e5),round(y*1e5);q+=[X-px,Y-py];px,py=X,Y
    v=[m,ref,ad,renk,f,t,round(L),q,D]
    if k not in O or len(D)>len(O[k][8]) or len(D)==len(O[k][8]) and L>O[k][6]:O[k]=v
for m,ref,ad,renk,f,t,W,S,st in a.r:
    if st in('proposed','construction'):continue
    P=zincir(W)
    if len(P)>1:ekle(m,ref,ad,renk,f,t,P,[g.n[i] for i in S if i in g.n])
for ref,ad,P in g.f:ekle('v',ref,ad,'','','',P,[])
V=sorted(O.values(),key=lambda v:(v[0],v[1]));print(len(V),collections.Counter(v[0] for v in V))
for v in V:
    if v[0]!='v':print(v[0],v[1],v[2][:50],v[6],len(v[7])//2,len(v[8]),v[3])
import os;os.makedirs('/tmp/cikti',exist_ok=True);json.dump(V,open('/tmp/cikti/rayli.json','w'),ensure_ascii=False,separators=(',',':'));print(os.path.getsize('/tmp/cikti/rayli.json'))
