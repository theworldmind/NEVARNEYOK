import json,collections,re
s=open('/home/claude/say/tr.py').read()
j=json.load(open('k1.json'))['oam']
import math
c=collections.Counter();top=0;L=[]
for r in j:
    b=r['b'];x=(b[0]+b[2])/2;y=(b[1]+b[3])/2
    al=(b[2]-b[0])*111.32*math.cos(math.radians(y))*(b[3]-b[1])*110.6
    L.append((round(y,3),round(x,3),round(al,2),r['g'] and round(r['g'],2),r['d'],r['l'],r['p'],(r['s'] or '')[:22],(r['t'] or '')[:42]))
L.sort(key=lambda a:-a[2])
print(collections.Counter(a[5] for a in L),collections.Counter(a[6] for a in L))
for a in L[:90]:print(*a,sep=' | ')
