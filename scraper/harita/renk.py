import numpy as np,cv2
def pal(*a):return np.array(a,np.float32)
def su_bul(b):
    r=b[...,2].astype(np.int16);g=b[...,1].astype(np.int16);bl=b[...,0].astype(np.int16)
    return ((np.maximum(np.maximum(r,g),bl)<9)|((bl>=r+6)&(r<72)&(g<112))|((r<58)&(bl>=g-6)&(g<75)&(bl>r))|((g>r+22)&(bl>r+16)&(r<80))).astype(np.uint8)
def renkle(b,o,wt=None,derin=None):
    """b: uydu BGR u8; o: çim, ağaç, tarla, çalı oranı u8 (Türkiye dışında None). Çıktı RGB u8. Toprak tonu uydudan, yeşilin tonu ilkbahar."""
    f=b[...,::-1].astype(np.float32)/255;L=f@pal(.3,.55,.15);Lg=L[...,None]
    s=np.clip((f-Lg)*1.35+Lg,0,1);s=np.clip(s**1.02*1.06,0,1)
    if o is not None:
        q=o.astype(np.float32)/255;cim,ag,tar,cal=[q[...,i:i+1] for i in range(4)]
        d=np.clip(Lg/.52,.45,1.55)
        s=s*(1-.60*cim)+.60*cim*pal(.50,.63,.33)*d**.75
        s=s*(1-.52*tar)+.52*tar*pal(.66,.70,.38)*d**.8
        s=s*(1-.60*cal)+.60*cal*pal(.40,.52,.28)*d**.75
        s=s*(1-.80*ag)+.80*ag*pal(.215,.405,.20)*np.clip(Lg/.40,.55,1.5)**.8
    else:
        v=np.clip((f[...,1:2]-f[...,0:1]+.09)/.10,0,1)*np.clip((.62-Lg)/.2,0,1)
        s=s*(1-.55*v)+.55*v*pal(.36,.53,.28)*np.clip(Lg/.42,.5,1.5)**.8
        st=np.clip((f[...,1:2]-f[...,0:1]+.20)/.16,0,1)*np.clip((.70-Lg)/.25,0,1)*(1-v);s=s*(1-.35*st)+.35*st*pal(.56,.62,.36)*np.clip(Lg/.5,.5,1.4)
    if wt is not None:
        w=wt[...,None];dd=derin[...,None];s=s*(1-w)+w*(pal(.15,.47,.55)*(1-dd)+pal(.030,.125,.235)*dd)
    return (np.clip(s,0,1)*255).astype(np.uint8)
