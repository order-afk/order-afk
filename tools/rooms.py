from px import *
import sys
W,H,N=280,84,24
KO=hx('07060f')
def walls(c,rng,ramp='stone',base=2.4,moss=0):
    """Shaft walls on both sides, so the rooms read as one continuous descent."""
    m=(c.X<15)|(c.X>=W-15); bricks(c,m,ramp,base,rng,bh=7,bw=(8,13))
    for x in (13,W-15): c.rect(x,0,2,H,ramp,base+1.5 if x==13 else base+1.2,1)
    c.rect(15,0,1,H,ramp,.3,1); c.rect(W-16,0,1,H,ramp,.3,1)
    if moss:
        n=noise(H,W,8,rng,3); k=m&(n+c.Y/H*.35+(c.bay-.5)*.12>1-moss); c.R[k]=RID['teal']; c.L[k]+=.9+n[k]*.8
def ceiling(c,h,ramp='stone',base=2.6):
    c.rect(0,0,W,h,ramp,base,1); c.rect(0,0,W,1,ramp,base+1.6,1); c.rect(0,h-1,W,1,ramp,base-1.6,1); c.rect(0,h-3,W,1,ramp,base+.9,1)
def floor(c,y,ramp='stone',base=2.8,tile=16):
    c.rect(0,y,W,H-y,ramp,base-.8,1); c.rect(0,y,W,1,ramp,base+2.2,1); c.rect(0,y+1,W,2,ramp,base+.3,1); c.rect(0,y+3,W,1,ramp,base-2,1)
    for i,x in enumerate(range(-6,W,tile)): c.rect(x,y+4,1,H,ramp,base-2,1); c.rect(x+1,y+4,1,H,ramp,base+.4,1)
def pillar(c,x,w,y0,y1,ramp='stone',base=2.2):
    pr=[.2,1.4,2.3,1.7,1.0,.3,-.4,-1.0]
    for i in range(w): c.rect(x+i,y0,1,y1-y0,ramp,base+pr[int(i*len(pr)/w)],1)
    for y,h,e in [(y0,2,2),(y0+2,2,1),(y1-3,3,2),(y1-5,2,1)]:
        c.rect(x-e,y,w+2*e,h,ramp,base+1.1,1); c.rect(x-e,y,w+2*e,1,ramp,base+2.4,1); c.rect(x-e,y+h-1,w+2*e,1,ramp,base-.9,1)
def books(c,x,y,w,h,rng,dens=.93):
    """One shelf of books: spines with a highlight, a shaded edge and gilt bands."""
    c.rect(x,y,w,h,'wood',.6,1); i=x
    while i<x+w-1:
        bw=int(rng.choice([2,2,3,3,4])); bw=min(bw,x+w-i)
        if rng.random()>dens: i+=bw; continue
        bh=int(rng.integers(max(3,h-4),h)); r=str(rng.choice(['blood','blood','gold','teal','sky','steel','wood','flesh'])); l=2.2+rng.random()*1.5
        c.rect(i,y+h-bh,bw,bh,r,l,1); c.rect(i,y+h-bh,1,bh,r,l+1.1,1); c.rect(i+bw-1,y+h-bh,1,bh,r,l-1.1,1); c.rect(i,y+h-bh,bw,1,r,l+1.2,1)
        if bw>2 and rng.random()<.6:
            for yy in (y+h-bh+2,y+h-2): c.rect(i,yy,bw-1,1,'gold',4.4,1)
        i+=bw
def shelfcase(c,x,y,w,h,rows,rng):
    c.rect(x-2,y-2,w+4,h+2,'wood',2.6,1); c.rect(x-2,y-2,1,h+2,'wood',4.4,1); c.rect(x+w+1,y-2,1,h+2,'wood',1,1)
    c.rect(x-4,y-4,w+8,3,'wood',3.4,1); c.rect(x-4,y-4,w+8,1,'wood',5.2,1); c.rect(x-4,y-1,w+8,1,'wood',.8,1)
    rh=h//rows
    for r in range(rows):
        books(c,x,y+r*rh,w,rh-2,rng); c.rect(x,y+r*rh+rh-2,w,1,'wood',4.4,1); c.rect(x,y+r*rh+rh-1,w,1,'wood',1.4,1)
def candle(c,x,y,h=5):
    c.rect(x,y,2,h,'moon',5,1); c.rect(x+1,y,1,h,'moon',3.4,1); c.rect(x-2,y+h,6,1,'gold',5,1); c.rect(x-1,y+h+1,4,1,'gold',3,1)

# ======================================================================= Farabi
def farabi():
    rng=np.random.default_rng(870); c=Canvas(W,H,'stone',1.0)
    bricks(c,np.ones((H,W),bool),'stone',1.3,rng,bh=6,bw=(9,14),var=.4)
    FY=70
    # window wall: night outside, moon rays falling in
    for x in (110,133,156):
        fr=arch(c,x-3,9,20,50); w=arch(c,x,12,14,45)
        c.put(fr,'stone',3.2,1); c.put(edge(fr,1,1),'stone',5,1); c.put(edge(fr,-1,-1),'stone',1.2,1)
        c.put(w,'sky',2.6+(c.Y-12)/45*2.6,0); c.put(edge(w,1,1),'stone',.6,0)
        c.rect(x+6,12,2,45,'stone',1.6,1); c.rect(x+6,12,1,45,'stone',3.4,1)
        for y in (30,43): c.rect(x,y,14,1,'stone',1.6,1)
    # moon in the middle window
    d=np.hypot(c.X-139,c.Y-26); mm=(d<6)&arch(c,133,12,14,45)&(c.X!=139)&(c.X!=140); c.put(mm,'moon',6,0)
    shelfcase(c,22,14,78,56,5,rng); shelfcase(c,180,14,78,56,5,rng)
    walls(c,rng); ceiling(c,7)
    for x in (102,172): pillar(c,x,6,7,FY)
    floor(c,FY)
    # carpet
    c.rect(96,FY+4,88,7,'blood',3.0,1); c.rect(96,FY+4,88,1,'gold',4.6,1); c.rect(96,FY+10,88,1,'gold',3.4,1)
    for x in range(100,182,8): c.rect(x,FY+7,3,1,'gold',4,1); c.rect(x+1,FY+6,1,3,'gold',4,1)
    # ladder on the left case
    for y in range(12,FY): 
        x=78+int((y-12)*.22); c.rect(x,y,2,1,'wood',5,1); c.rect(x+1,y,1,1,'wood',2.4,1); c.rect(x+11,y,2,1,'wood',4.4,1); c.rect(x+12,y,1,1,'wood',2,1)
        if (y-12)%7==3: c.rect(x+2,y,9,1,'wood',5.4,1); c.rect(x+2,y+1,9,1,'wood',1.4,1)
    # circulation desk
    c.rect(116,56,50,14,'wood',2.8,1); c.rect(113,53,56,3,'wood',4.4,1); c.rect(113,53,56,1,'wood',6,1); c.rect(113,56,56,1,'wood',.8,1)
    for x in (119,135,151): c.rect(x,59,12,9,'wood',1.8,1); c.rect(x,59,12,1,'wood',.8,1); c.rect(x,67,12,1,'wood',4.2,1); c.rect(x+11,59,1,9,'wood',4,1)
    for i,(w,r) in enumerate([(13,'blood'),(11,'teal'),(12,'gold')]): 
        c.rect(119,50-i*3,w,3,r,3.4,1); c.rect(119,50-i*3,w,1,r,4.8,1); c.rect(119+w-2,50-i*3+1,2,1,'moon',5,1)
    candle(c,163,46,5)
    for x in (103,173):   # wall sconces
        c.rect(x-2,38,7,1,'sky',0,1); c.rect(x-1,39,5,2,'gold',4,1); c.rect(x,41,3,2,'gold',2.4,1); c.rect(x,34,3,5,'moon',5,1); c.rect(x+2,34,1,5,'moon',3,1); c.rect(x-1,33,1,6,'sky',0,1); c.rect(x+3,33,1,6,'sky',0,1)
    CL=[(163,45),(103,33),(173,33)]
    # brass librarian: a one-eyed automaton scanning returns
    GOLEM=["...kkkkkkk...","..kGGGGGGgk..",".kGGkkkkkggk.",".kGkcEEEckgk.",".kGkcEWEckgk.",".kGGkkkkkggk.","..kgggggggk..","...kkrrrkk...",
           "..kGGGGGGgk..",".kGGbbbbGggk.","kGGGbWWbGgggk","kGkGbWWbGgkgk","kGkGGbbGGgkgk","kGkkGGGGggkgk"]
    K=dict(k=KO,G=col('gold',5),g=col('gold',3),c=col('cyan',1),E=col('cyan',5),W=col('cyan',7),r=col('steel',4),b=col('steel',2))
    K2=dict(K,E=col('cyan',2),W=col('cyan',3))
    BOOK=["kkkkkkkkkk","kTTTTTTTtk","kTWkWkkWtk","kTWkWkkWtk","kttttttttk","kkkkkkkkkk"]
    BK=dict(k=KO,T=col('blood',4),t=col('blood',2),W=col('moon',7))
    motes=[(int(rng.integers(100,180)),int(rng.integers(16,60)),int(rng.integers(0,N))) for _ in range(16)]
    def frame(f):
        k=c.copy(); fl=FLICK[f%12]
        # moonbeams
        for x in (113,136,159):
            s=(k.X-(x)-(k.Y-30)*-.55); b=(np.abs(s-5)<6)&(k.Y>30)&(k.Y<FY+12); k.L[b]+=.9
        k.light(140,30,70,1.2)
        for i,(x,y) in enumerate(CL): k.light(x+1,y,46 if i else 34,1.5+FLICK[(f+i*5)%12]*.7,'warm',thr=.45)
        k.light(150,40,18,1.2,'cyan',thr=1.4)
        rgb=k.render()
        gy=39+(1 if f%12 in(4,5,6,7) else 0); stamp(rgb,136,gy,GOLEM,K2 if f in(20,21) else K)
        # hide the automaton's lower rows behind the desk
        d=k.render(); rgb[53:,112:170]=d[53:,112:170]
        # returned book slides over the desk and is read by the beam
        bx=154; by=47; stamp(rgb,bx-2,by,BOOK,BK)
        if 4<=f<=15:
            sx=bx-1+abs((f-4)%12-6)+0
            for y in range(by-3,by+6): dot(rgb,sx,y,col('blood',6 if (y%2) else 5))
        if f in(15,16,17): 
            for i,p in enumerate([(0,0),(1,1),(2,0),(3,-1),(4,-2)]): dot(rgb,bx+p[0],by-7+p[1],col('teal',7))
        for i,(x,y) in enumerate(CL): flame(rgb,x+1,y,f+i*2)
        # one book has left its shelf
        oy=round(math.sin(2*math.pi*f/N)*2); 
        FB=[["kk....kk","kPPkkPPk","kPPPPPPk","kbPPPPbk",".kbbbbk.","..kkkk.."],["........","kkkkkkkk","PPPPPPPP","kbPPPPbk",".kbbbbk.","..kkkk.."]][(f//3)%2]
        stamp(rgb,61,24+oy,FB,dict(k=KO,P=col('moon',7),b=col('sky',5)))
        for x,y,s in motes:
            t=(f+s)%N
            if t<14: dot(rgb,x-t//4,y+t//3,col('moon',5 if 3<t<10 else 3))
        return rgb
    return frame
