import sys,math,numpy as np,gzip
from PIL import Image
from scipy.ndimage import uniform_filter
mz=lambda l:math.degrees(math.asinh(math.tan(math.radians(l))));M0=mz(39.918)
def kes(D,la,lo,R=110,K=5):
    x=(lo-32.853)*4260;z=-(mz(la)-M0)*4260;a,b=int(x//4260),int(z//4260);j=int(x-a*4260);i=int(z-b*4260);i0=min(max(0,i-R),4260-2*R);j0=min(max(0,j-R),4260-2*R);s=(slice(i0,i0+2*R),slice(j0,j0+2*R))
    o=lambda n:np.array(Image.open(f'{D}/{n}_{a}_{b}'+('.jpg' if n[0]=='r' else '.png')))[s]
    r2,r6,p2,p6=o('r22'),o('r26'),o('p22').astype(int),o('p26').astype(int);L=np.frombuffer(gzip.open(f'par/b_{a}_{b}.gz').read(),np.uint8).reshape(4260,4260)[s]
    w=r6.copy()//2+40;w[L>=4]=(w[L>=4]*.4+np.array([230,230,230])*.6);y=(p2<25)&(p6>=80);g=(p2>=75)&(p6<25)&(L>=4);w[y]=(255,60,40);w[g]=(60,140,255)
    return Image.fromarray(np.concatenate([r2,r6,w],1)).resize((6*R*K//2,2*R*K//2),0)
if __name__=='__main__':
    I=[kes(sys.argv[1],*map(float,q.split(','))) for q in sys.argv[3:]];o=Image.new('RGB',(I[0].width,sum(i.height+6 for i in I)));y=0
    for i in I:o.paste(i,(0,y));y+=i.height+6
    o.save(sys.argv[2])
