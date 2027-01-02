import json,urllib.request as U,re,concurrent.futures as cf,time,collections
B='https://satellogic-earthview.s3.us-west-2.amazonaws.com/'
def ls(p,d='/'):
    o=[];t=''
    while 1:
        for i in range(4):
            try:b=U.urlopen(B+'?list-type=2&prefix='+U.quote(p)+('&delimiter=/' if d else '')+t,timeout=60).read().decode();break
            except Exception as e:time.sleep(2);b=''
        o+=re.findall(r'<Prefix>([^<]+)</Prefix>',b)[1:] if d else re.findall(r'<Key>([^<]+)</Key>',b)
        m=re.search(r'<NextContinuationToken>([^<]+)<',b)
        if not m:return o
        t='&continuation-token='+U.quote(m[1],safe='')
for p in('data/','stac/','data/json/','data/tif/'):
    r=ls(p);print(p,len(r),r[:12],flush=True)
S={}
Z=[z for z in ls('data/json/') if re.search(r'zone=3[5-8][ST]/',z)]
print('dilimler',Z,flush=True)
for z in Z:
    R=ls(z);print(z,len(R),R[:4],flush=True)
    S[z]=R
json.dump(S,open('kesif.json','w'))
# birer örnek
n=0
for z in S:
    if S[z]:
        k=ls(S[z][0],None);print('örnek',len(k),k[:3],flush=True)
        for x in k:
            if x.endswith('.json'):print(U.urlopen(B+x).read().decode()[:1800]);n+=1;break
    if n>1:break
