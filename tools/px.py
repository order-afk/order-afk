"""Small 16-bit style pixel engine: every pixel is (ramp, level); lights raise the level,
a Bayer matrix dithers between ramp steps, so the whole picture stays on one fixed palette."""
import numpy as np, math
from PIL import Image

RAMPS = dict(
 sky  ="0b0a1a 15112c 211a42 33255c 4b3374 6b4688 95619a c58ea6",
 stone="08080f 14131f 232233 36354b 505069 72738a 9c9fb0 cfd2d8",
 warm ="0f0a10 22141a 3f2322 65392a 93582f c4833c ebb85a ffe9a6",
 wood ="0d0708 1d0f10 331b17 4f2b1e 714127 97603a bd8a58 e0bf8c",
 teal ="050d10 0a191d 10292d 184040 236058 36876d 62b37f b4e39a",
 flesh="140713 2a0d24 4a1537 74214c a63761 d35f78 f09a94 ffd9c0",
 steel="070b12 101a28 1c2d42 2d4761 466a85 6c96aa a3c7cf e3f6f0",
 cyan ="06181f 0b3038 0f5158 1a7f80 38b3a4 78dfc2 c0f7dc ffffff",
 blood="0e0409 23070f 460d19 741526 a62433 d24a43 ee8462 ffcf9a",
 gold ="140a08 331708 5f2f0c 915012 c77d1e eeb03a ffdb70 fff7cc",
 moon ="3a2a4c 6b4f6c 967488 bd9a92 dcbf9f efdcb4 f9efcf fffbe8",
)
NAMES=list(RAMPS); RID={n:i for i,n in enumerate(NAMES)}
def hx(s): return tuple(int(s[i:i+2],16) for i in (0,2,4))
LUT=np.array([[hx(c) for c in RAMPS[n].split()] for n in NAMES],np.uint8)
B4=np.array([[0,8,2,10],[12,4,14,6],[3,11,1,9],[15,7,13,5]])/16.0
def col(r,l): return tuple(int(v) for v in LUT[RID[r],l])

class Canvas:
    def __init__(s,w,h,ramp='sky',lvl=0):
        s.w,s.h=w,h; s.R=np.full((h,w),RID[ramp]); s.L=np.full((h,w),float(lvl))
        s.Y,s.X=np.mgrid[0:h,0:w]; s.bay=np.tile(B4,(h//4+1,w//4+1))[:h,:w]
        s.lit=np.ones((h,w)); s.rgb=None
    def copy(s):
        c=object.__new__(Canvas); c.__dict__.update(s.__dict__)
        c.R=s.R.copy(); c.L=s.L.copy(); c.lit=s.lit.copy(); return c
    def put(s,m,ramp,lvl,lit=None):
        s.R[m]=RID[ramp]; s.L[m]=lvl[m] if isinstance(lvl,np.ndarray) else lvl
        if lit is not None: s.lit[m]=lit
    def rect(s,x,y,w,h,ramp,lvl,lit=None):
        x0,y0=max(0,x),max(0,y); x1,y1=min(s.w,x+w),min(s.h,y+h)
        if x1<=x0 or y1<=y0: return
        s.R[y0:y1,x0:x1]=RID[ramp]; s.L[y0:y1,x0:x1]=lvl
        if lit is not None: s.lit[y0:y1,x0:x1]=lit
    def px(s,x,y,ramp,lvl,lit=None):
        if 0<=x<s.w and 0<=y<s.h:
            s.R[y,x]=RID[ramp]; s.L[y,x]=lvl
            if lit is not None: s.lit[y,x]=lit
    def add(s,x,y,w,h,d):
        s.L[max(0,y):max(0,y+h),max(0,x):max(0,x+w)]+=d
    def line(s,x0,y0,x1,y1,ramp,lvl,lit=None):
        n=int(max(abs(x1-x0),abs(y1-y0)))or 1
        for i in range(n+1):
            s.px(round(x0+(x1-x0)*i/n),round(y0+(y1-y0)*i/n),ramp,lvl,lit)
    def dith(s,amount): return amount>s.bay          # probability mask
    def light(s,x,y,r,power,to=None,sq=1.0,thr=.35,floor=0,rock=0):
        d=np.hypot((s.X-x),(s.Y-y)*sq)/r
        a=np.clip(1-d,0,1)**1.35*s.lit
        s.L+=a*power
        if to:
            m=(a*power>thr+s.bay*.8)&np.isin(s.R,[RID['stone'],RID['wood'],RID['steel']]+([RID['teal']] if to!='warm' or rock else [])+([RID['sky']] if floor else []))
            s.R[m]=RID[to]
    def render(s,dither=1.0):
        q=np.clip(np.floor(s.L+(s.bay-.5)*dither+.5),0,7).astype(int)
        s.rgb=LUT[s.R,q].copy(); return s.rgb

def stamp(rgb,x,y,rows,key,flip=False):
    h,w,_=rgb.shape
    for j,r in enumerate(rows):
        if flip: r=r[::-1]
        for i,c in enumerate(r):
            if c in key and 0<=x+i<w and 0<=y+j<h: rgb[y+j,x+i]=key[c]
def dot(rgb,x,y,c):
    x,y=int(x),int(y)
    if 0<=y<rgb.shape[0] and 0<=x<rgb.shape[1]: rgb[y,x]=c

def bricks(c,mask,ramp,base,rng,bh=6,bw=(9,15),var=.55,ox=0,oy=0):
    """Stone courses with a lit upper-left edge, dark joints and the odd chip."""
    y=-oy
    while y<c.h:
        x=-int(rng.integers(0,bw[1]))+ox
        while x<c.w:
            w=int(rng.integers(*bw)); v=base+rng.normal(0,var*.5)
            ys,xs=slice(max(0,y),min(c.h,max(0,y+bh))),slice(max(0,x),min(c.w,max(0,x+w)))
            m=mask[ys,xs]
            if m.any():
                yy,xx=c.Y[ys,xs]-y,c.X[ys,xs]-x
                L=np.full(yy.shape,v)-yy*.08
                L[yy==0]+=.7; L[xx==0]+=.35
                L[(yy==bh-1)]=base-1.5; L[(xx==w-1)]=base-1.3
                n=rng.random(yy.shape); L[n<.05]-=.8; L[n>.97]+=.6
                R=c.R[ys,xs]; LL=c.L[ys,xs]; R[m]=RID[ramp]; LL[m]=L[m]; c.lit[ys,xs][m]=1
            x+=w
        y+=bh

def arch(c,x,y,w,h):
    """Mask of a pointed gothic arch: x,y top-left, straight legs, two-centred head."""
    cx=x+(w-1)/2; r=w*.95; spring=y+int(w*.8)
    a=np.hypot(c.X-(x+r-0),(c.Y-spring))<=r; b=np.hypot(c.X-(x+w-1-r),(c.Y-spring))<=r
    head=a&b&(c.Y<=spring); body=(c.X>=x)&(c.X<x+w)&(c.Y>spring)&(c.Y<y+h)
    return (head|body)&(c.Y>=y)&(c.Y<y+h)

def edge(m,dx,dy):
    s=np.ones_like(m); h,w=m.shape
    ys=slice(max(0,dy),h+min(0,dy)); yt=slice(max(0,-dy),h+min(0,-dy))
    xs=slice(max(0,dx),w+min(0,dx)); xt=slice(max(0,-dx),w+min(0,-dx))
    s[ys,xs]=m[yt,xt]; return m&~s

def noise(h,w,cell,rng,oct=3):
    out=np.zeros((h,w)); amp=1;tot=0
    for o in range(oct):
        c=max(1,cell>>o); gh,gw=h//c+2,w//c+2; g=rng.random((gh,gw))
        yy,xx=np.mgrid[0:h,0:w]/c; y0,x0=yy.astype(int),xx.astype(int); fy,fx=yy-y0,xx-x0
        fy=fy*fy*(3-2*fy); fx=fx*fx*(3-2*fx)
        out+=amp*((g[y0,x0]*(1-fx)+g[y0,x0+1]*fx)*(1-fy)+(g[y0+1,x0]*(1-fx)+g[y0+1,x0+1]*fx)*fy); tot+=amp; amp*=.5
    return out/tot

FLAME=[["..o..","..o..",".oyo.",".yWy.","..W.."],
       [".o...",".oo..",".oyo.",".yWy.","..W.."],
       ["...o.","..oo.",".oyo.",".yWy.","..W.."],
       ["..o..",".oo..",".oyo.","oyWy.","..W.."]]
FK={'o':col('blood',5),'y':col('gold',5),'W':col('gold',7)}
def flame(rgb,x,y,f): stamp(rgb,x-2,y-4,FLAME[[0,1,0,2,3,2][f%6]],FK)
FLICK=[0,.25,-.1,.3,.05,-.2,.15,.35,-.15,.1,.28,-.05]

def save(frames,path,ms=110,scale=6):
    """One shared palette, no dithering added, only changed pixels stored per frame."""
    allc=np.unique(np.concatenate([f.reshape(-1,3) for f in frames]),axis=0)
    assert len(allc)<=255,len(allc)
    code=lambda a:(a[...,0].astype(int)<<16)|(a[...,1].astype(int)<<8)|a[...,2]
    keys=code(allc); order=np.argsort(keys); keys=keys[order]; pal=allc[order]
    ims=[];prev=None;T=len(pal)
    P=list(map(int,pal.flatten()))+[0,0,0]*(256-T)
    for f in frames:
        q=np.searchsorted(keys,code(f)).astype(np.uint8); o=q.copy()
        if prev is not None: o[q==prev]=T
        prev=q; im=Image.fromarray(np.kron(o,np.ones((scale,scale),np.uint8)),'P'); im.putpalette(P); ims.append(im)
    if len(ims)==1: ims[0].convert('RGB').save(path); return T
    ims[0].save(path,save_all=True,append_images=ims[1:],duration=ms,loop=0,transparency=T,disposal=1,optimize=False)
    return T
def preview(rgb,path,s=5): Image.fromarray(np.kron(rgb,np.ones((s,s,1),np.uint8))).save(path)
