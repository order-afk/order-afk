import rooms,sys
from px import *
from rooms import KO,walls,ceiling,floor,candle
VI=[hx('4b2f8a'),hx('8a5fd0'),hx('b58be8'),hx('e6d4ff')]
TAU=2*math.pi
def gear(c,cx,cy,r,T,spokes,ang,ramp,base,lit=1,hub=3,rim=4,depth=2.6):
    """Toothed wheel shaded from the upper left; ang in radians."""
    dx,dy=c.X-cx,c.Y-cy; d=np.hypot(dx,dy); a=np.arctan2(dy,dx)-ang
    tooth=np.cos(a*T)>-.05; R=np.where(tooth,r+depth,r)
    body=(d<=R)&(d>r-rim); sp=(np.abs(np.sin(a*spokes/2))*d<1.25)&(d<=r-rim+.6)&(d>hub); hb=d<=hub+1.4
    m=body|sp|hb; sh=-(dx+dy)/(r*1.5)
    c.put(m,ramp,base+sh*1.1,lit)
    c.put((d<=R)&(d>r-.9)&(sh>.15),ramp,base+2.0,lit); c.put((np.abs(d-(r-rim))<.6)&body,ramp,base-1.3,lit)
    c.put(sp&~hb,ramp,base-.3+sh*.6,lit); c.put(hb,ramp,base+1.4+sh,lit); c.put(d<=hub-1.4,ramp,.4,lit)
    return m
# ================================================================ clock tower, Wrenvox
def tower():
    W,H,N=280,112,24; rooms.H=H
    rng=np.random.default_rng(1212); c=Canvas(W,H,'stone',1.0); FY=97
    bricks(c,np.ones((H,W),bool),'stone',1.2,rng,bh=6,bw=(9,14),var=.4)
    # the great dial, seen from inside with the night behind it
    CX,CY,CR=82,49,37
    d=np.hypot(c.X-CX,c.Y-CY)
    c.put(d<CR+5,'stone',3.0,1); c.put((d<CR+5)&(d>CR+3.8)&(c.X+c.Y<CX+CY),'stone',5.2,1); c.put((d<CR+1.2)&(d>CR-.4),'stone',.4,1)
    n=noise(H,W,16,rng,3); sky=2.3+(c.Y-10)/80*2.3+np.clip((n-.5)*4,0,1)
    dial=d<CR; md=np.hypot(c.X-66,c.Y-32); sky+=np.clip(1-(md-11)/26,0,1)**2*2.2
    c.put(dial,'sky',sky,0); mo=dial&(md<11); c.put(mo,'moon',6.0-np.clip((c.X-66+c.Y-32)/11,-1,1)*.8-np.clip(noise(H,W,7,rng,2)-.5,0,1)*5,0)
    ring=(np.abs(d-CR+9)<.6)|(np.abs(d-CR+1.4)<.7); c.put(ring&dial,'stone',.6,0)
    for h in range(12):
        a=h*TAU/12-TAU/4; q=h%3==0
        for r in np.arange(CR-8,CR-2,.5):
            for o in ((-1,0,1) if q else (0,)):
                c.px(round(CX+math.cos(a)*r-math.sin(a)*o*1.2),round(CY+math.sin(a)*r+math.cos(a)*o*1.2),'stone',.3,0)
    for x in (CX-1,CX): c.rect(x,CY-CR,1,2*CR,'stone',.5,0)
    c.rect(CX-CR,CY-1,2*CR,2,'stone',.5,0)
    c.put(dial&(d<4),'gold',2.6,.6)
    # timber: two posts, a tie beam, braces
    def beam(x,y,w,h):
        c.rect(x,y,w,h,'wood',2.8,1)
        if w>h:
            c.rect(x,y,w,1,'wood',5.2,1); c.rect(x,y+h-1,w,1,'wood',1,1)
            for q in range(x+5,x+w,17): c.rect(q,y+2,6,1,'wood',2,1)
        else:
            c.rect(x,y,1,h,'wood',5,1); c.rect(x+w-1,y,1,h,'wood',1,1)
            for q in range(y+4,y+h,13): c.rect(x+2,q,1,5,'wood',2,1)
    walls(c,rng); ceiling(c,7); floor(c,FY)
    beam(128,21,86,5); beam(134,26,5,FY-26); beam(204,26,5,FY-26)
    for s,x0 in ((1,139),(-1,203)):
        for i in range(11): c.rect(x0+s*i,36-i,1,3,'wood',3.4 if i%4 else 2.4,1)
    # scaffold on the right: this tower is still being built
    for x in (222,256): beam(x,14,3,FY-14)
    for y in (45,72): c.rect(216,y,47,3,'wood',3.6,1); c.rect(216,y,47,1,'wood',5.8,1); c.rect(216,y+2,47,1,'wood',1.2,1)
    c.line(225,72,255,48,'wood',3,1); c.line(225,73,255,49,'wood',1.6,1)
    for y in range(48,FY):                                    # ladder
        c.px(228,y,'wood',5,1); c.px(236,y,'wood',3.6,1)
        if y%5==0: c.rect(229,y,7,1,'wood',5.4,1)
    # on the planks: toolbox, a stack of dressed stone, a small spare wheel
    c.rect(243,66,12,6,'blood',3,1); c.rect(243,66,12,1,'blood',5,1); c.rect(246,64,6,1,'steel',5,1); c.px(246,65,'steel',4,1); c.px(251,65,'steel',4,1); c.rect(248,68,2,2,'gold',5,1)
    for i,(x,y) in enumerate(((243,91),(250,91),(246,86))): c.rect(x,y,7,5,'stone',3.4,1); c.rect(x,y,7,1,'stone',5.4,1); c.rect(x,y+4,7,1,'stone',1.2,1); c.rect(x+6,y,1,5,'stone',2,1)
    # bell frame pivot
    BX,BY=171,27
    LAMP=["..kk..",".kGGk.","kGGGGk","kyWWyk","kyWWyk","kyWWyk","kGGGGk",".kkkk."]; LK=dict(k=KO,G=hx('915012'),y=hx('ffdb70'),W=hx('fffbe8'))
    # a wren: round, brown, tail straight up, far too loud for its size
    WREN=["...............kk.","....kkkk......kTk.","...kTTTTk....kTtk.","..kTWWWTTkk.kTtk..","kkkTKWTTTTTkTtk...","YyykTTTTtTTTTtk...",".kkkCCCTTtTTttk...","...kCCCCTttttk....","...kCcCCCctttk....","....kCCCccttk.....",".....kkccckk......","......kskk........","......s.s.........",".....ss.ss........"]
    SING=["...............kk.","....kkkk......kTk.","YykkTTTTk....kTtk.",".kYTWWWTTkk.kTtk..","..kTKWTTTTTkTtk...",".kyTTTTTtTTTTtk...","YyykCCCTTtTTttk...",".kkkCCCCTttttk....","...kCcCCCctttk....","....kCCCccttk.....",".....kkccckk......","......kskk........","......s.s.........",".....ss.ss........"]
    WK=dict(k=KO,T=col('wood',5),t=col('wood',3),W=col('moon',6),K=KO,C=col('moon',4),c=col('wood',6),Y=col('gold',6),y=col('gold',4),s=col('gold',4))
    SPR=dict(tiny=(12,9))
    def bell(k,ang):
        ca,sa=math.cos(-ang),math.sin(-ang); dx,dy=k.X-BX,k.Y-BY
        u=dx*ca-dy*sa; v=dx*sa+dy*ca
        prof=np.where(v<9,4+np.clip(v-5,0,4)*2.0,np.where(v<34,12+(np.clip(v-9,0,None)/25)**2.4*8.5,21.5))
        yoke=(v>=-1)&(v<5)&(np.abs(u)<8); k.put(yoke,'wood',3.4-(v)*.4,1); k.put(yoke&(v<.6),'wood',5.4,1)
        body=(v>=5)&(v<38)&(np.abs(u)<=prof); s=u/np.maximum(prof,1)
        L=4.6-np.abs(s+.38)*3.4+np.exp(-((s+.45)/.13)**2)*1.9-np.clip((v-30)/20,0,1)
        k.put(body,'gold',np.clip(L,.8,7),1)
        for a,b,e in ((11.4,12.5,1.2),(14,14.9,-1.0),(28.4,29.5,1.2),(31,31.9,-1.1)):
            m=body&(v>=a)&(v<b); k.L[m]=np.clip(k.L[m]+e,.6,7)
        lip=body&(v>=35); k.L[lip]=np.clip(k.L[lip]+.9,.6,7)
        ga=np.hypot(u,(v-21)*1.0); g=body&(ga<3.4); k.L[g]=np.clip(k.L[g]-1.6,.5,7); g=body&(np.abs(u)<1)&(np.abs(v-21)<3); k.L[g]=6
        mouth=(v>=38)&(v<39.6)&(np.abs(u)<20); k.put(mouth,'gold',.6,1)
        # the clapper lags behind
        a2=-ang*1.5; tx,ty=BX+math.sin(-ang)*36,BY+math.cos(ang)*36
        cxx,cyy=tx+math.sin(a2)*7,ty+math.cos(a2)*7; q=np.hypot(k.X-cxx,k.Y-cyy)<2.8; k.put(q,'steel',3.4-(k.X-cxx+k.Y-cyy)*.35,1)
    def frame(f):
        k=c.copy(); w=TAU*f/N; ang=math.sin(w)*.23
        # moonlight through the dial crosses the floor
        b=(np.abs((k.X-112)-(k.Y-70)*1.1)<20+(k.Y-60)*.2)&(k.Y>66); k.L[b]+=.7
        # wheels: every step is a whole number of teeth, so the loop closes
        r=TAU/6*f/N
        gear(k,34,82,16,18,6,r,'gold',2.9); gear(k,60,92,9,10,5,-r*18/10+.18,'steel',3.0,hub=2,rim=3,depth=2.2)
        gear(k,32,49,11,12,6,-r*18/12+.1,'steel',2.7,hub=2,rim=3,depth=2.2); gear(k,113,91,12,12,6,r,'gold',2.6,hub=2,rim=3,depth=2.2)
        for x in range(W):                                    # floor hides the lower teeth
            pass
        fl=c.Y>=FY; k.R[fl]=c.R[fl]; k.L[fl]=np.where(b[fl],c.L[fl]+.7,c.L[fl])
        # a wheel on a rope, waiting for its place
        oy=round(math.sin(w)*1.5); k.rect(246,14,1,14+oy,'moon',3,1); gear(k,246,33+oy,6,10,5,math.sin(w)*.12,'gold',3.4,hub=1.6,rim=2.4,depth=1.8)
        bell(k,ang)
        k.rect(128,21,86,5,'wood',2.8,1); k.rect(128,21,86,1,'wood',5.2,1); k.rect(128,25,86,1,'wood',1,1)
        fk=FLICK[f%12]
        k.light(219,58,34,2.0+fk*.7,'warm',thr=.6); k.light(BX,58,44,1.0+abs(math.cos(w))*.5,'warm',thr=1.2)
        k.light(100,FY-4,26,1.5+FLICK[(f+5)%12]*.7,'warm',thr=.6)
        # minute hand and hour hand, a few minutes short of twelve
        rgb=k.render()
        for a,l,t in ((-1.02,19,1),(-.36+.05*(f//12),29,0)):
            for r_ in np.arange(-5,l,.5):
                for o in ((-1,0,1) if (t and r_<l-5) or (not t and r_<6) else (0,1) if r_<l-3 else (0,)):
                    dot(rgb,round(CX+math.sin(a)*r_+math.cos(a)*o*.9),round(CY-math.cos(a)*r_+math.sin(a)*o*.9),KO)
        for x in range(-2,3):
            for y in range(-2,3):
                if x*x+y*y<6: dot(rgb,CX+x,CY+y,col('gold',5 if x+y<0 else 3))
        # sound: rings leave the bell's mouth on both strokes
        for s,off in ((-1,0),(1,N//2)):
            t=((f+N-N//4+off)%N)/N
            for ring_ in (0,.22,.44):
                q=t-ring_
                if 0<q<.62:
                    rad=12+q*70
                    for a in np.linspace(-.8,.8,int(rad*1.9)):
                        x=BX+s*(10+math.cos(a)*rad); y=60+math.sin(a)*rad*.8
                        if abs(x-BX)>24 and 8<y<FY and 17<x<262 : dot(rgb,round(x),round(y),col('gold',7 if q<.2 else 5 if q<.42 else 3))
        up=f%12 in(2,3,4,5,6,7); wx,wy=143,8
        stamp(rgb,wx,wy-(1 if up else 0),SING if up else WREN,WK)
        if up:
            for i,(ox,oy2) in enumerate(((-6,1),(-11,-1),(-16,2))):
                if (f%12)-2>=i:
                    x,y=wx+ox,wy+3+oy2-((f%12)-2)//2
                    if y>7:
                        for a_,b_ in ((0,0),(1,0),(0,1),(1,1),(2,-3),(2,-2),(2,-1),(2,0),(3,-3)): dot(rgb,x+a_,y+b_,VI[2] if i%2 else col('gold',6))
        stamp(rgb,217,51,LAMP,LK); dot(rgb,219+(f%4<2),54,LK['y']); 
        for y in range(48,51): dot(rgb,219,y,LK['G']); dot(rgb,220,y,LK['G'])
        return rgb
    return frame,N
# ================================================================ underground caverns, bt-gps-deck
_c={}
def dim(p,n):
    k=(tuple(int(v) for v in p),n)
    if k not in _c:
        q=((LUT.astype(int)-np.array(k[0]))**2).sum(2); r,l=np.unravel_index(q.argmin(),q.shape)
        _c[k]=tuple(int(v) for v in LUT[r if NAMES[r] not in('moon','stone') else RID['steel'],max(0,l-n)])
    return _c[k]
def caverns():
    W,H,N=280,112,24; rooms.H=H
    rng=np.random.default_rng(909); c=Canvas(W,H,'stone',1.0); WY=77
    n=noise(H,W,18,rng,4); nx=n-np.roll(n,1,1); nx[:,0]=0; ny=n-np.roll(n,1,0); ny[0]=0
    c.L=.5+n*1.5+nx*7+ny*8; c.lit[:]=.8
    # drowned arcade far back: the castle's oldest foundations
    for i,x in enumerate((92,126,160,194)):
        o=arch(c,x,30,28,60); a=arch(c,x+4,35,20,60); c.put(o&~a,'stone',2.0,.8); c.put(edge(o,1,1)&~a,'stone',3.2,.8); c.put(a,'sky',.9+(c.Y-35)/60,.6)
    # the shaft: a broken vault, the moon, real sky
    top=8+noise(1,W,16,rng,3)[0]*10
    for x0,w,l in [(100,9,20),(118,6,12),(143,10,26),(165,6,14),(186,9,19),(214,7,15),(232,10,28),(250,6,14),(84,6,9)]:
        for i in range(-w//2,w//2+1): top[x0+i]=max(top[x0+i],9+l*(1-abs(i)/(w/2+.6)))
    roof=c.Y<top[None,:]; hole=(np.hypot((c.X-48)/27.,(c.Y+1)/(22+noise(1,W,7,rng,2)[0][None,:]*8))<1)
    sx=18+noise(H,1,10,rng,3)[:,0]*10+np.clip((np.arange(H)-60)/30,0,1)*14; ex=W-8-noise(H,1,10,np.random.default_rng(4),3)[:,0]*12
    side=(c.X<sx[:,None])|(c.X>ex[:,None]); rock=(roof|side)&~hole
    c.put(rock,'stone',2.4+nx*11+ny*13+n*.9,1)
    c.put(edge(rock,0,-1)&~hole,'stone',.7,1); c.put(edge(rock,0,1),'stone',4.4,1); c.put(edge(rock,-1,0)|edge(rock,1,0),'stone',3.8,1)
    sky=1.4+(c.Y)/26*2.0; md=np.hypot(c.X-55,c.Y-9); sky+=np.clip(1-(md-8)/18,0,1)**2*2.4
    c.put(hole,'sky',sky,0); c.put(hole&(md<8),'moon',6.2-np.clip((c.X-55+c.Y-9)/8,-1,1)*.8,0)
    for q in ((33,5),(38,13),(68,4),(43,4),(30,11)): c.px(*q,'moon',6,0)
    c.put(edge(~hole,0,-1)&~hole&(c.Y<34)&(c.X>16)&(c.X<80),'stone',5,1)
    # landing on the left with steps and a mooring post
    dock=((c.X<58)&(c.Y>=70))|((c.X<66)&(c.Y>=74))|((c.X<74)&(c.Y>=78)); bricks(c,dock,'stone',2.2,rng,bh=6,bw=(10,16),var=.5)
    for x1,y in ((58,70),(66,74),(74,78)): c.rect(0,y,x1,1,'stone',5.2,1); c.rect(0,y+1,x1,1,'stone',3.6,1); c.rect(0,y+2,x1,1,'stone',1.0,1)
    for x in range(0,74):
        for y in range(81,81+int(rng.integers(0,5))+int(x>66)*3): c.px(x,y,'teal',2.2+rng.random()*1.6,1)
    c.rect(52,60,3,10,'wood',3.4,1); c.rect(52,60,1,10,'wood',5.2,1); c.rect(51,60,5,1,'wood',6,1)
    c.put(rock&(c.Y<70),'stone',c.L)
    # stalagmites on the right
    for x0,w,l in ((246,12,24),(258,9,15),(236,7,10)):
        for i in range(-w//2,w//2+1):
            hgt=int(l*(1-abs(i)/(w/2+.6))**.9); c.rect(x0+i,WY+4-hgt,1,hgt+2,'stone',3.4 if i<0 else 2.0,1); c.px(x0+i,WY+4-hgt,'stone',4.8,1)
    water=(c.Y>=WY)&~((c.X<58)&(c.Y>=70))&~((c.X<66)&(c.Y>=74))&~((c.X<74)&(c.Y>=78)&(c.Y<0))
    land=(c.X<74); water=(c.Y>=WY)&~land
    BAT=[["kk...................kk","kPkk...............kkPk","kPPPkk....k.k....kkPPPk",".kPLPPkk.kPkPk.kkPPLPk.",".kPPLPPPkkPPPkkPPPLPPk.","..kPPLPPPkePekPPPLPPk..","...kPPLPPPPPPPPPLPPk...","....kkPkPPPPPPPkPkk....","......k.kPPPPPk.k......",".........kPkPk.........","..........k.k.........."],
         [".........k.k...........",".........kPkPk.........",".........kPPPk.........","....kkkkkkePekkkkkk....","..kkPPPPPPPPPPPPPPPkk..",".kPPLLPPPPPPPPPPPLLPPk.","kPPLPPkkPPPPPPPkkPPLPPk","kPLPkk..kPPPPPk..kkPLPk","kPPk.....kPkPk.....kPPk","kPk.......k.k.......kPk","kk...................kk"]]
    BK=dict(k=KO,P=col('sky',4),L=col('sky',6),e=col('cyan',7))
    HERO=["....kkkk....","...kbbBBk...","..kbBBBBBk..","..kbkkkBBk..","..kbkSSkBk..","..kkSSkkBk..","...kksskBk..","..kbBkkBBBk.",".kbBBBBBBBk.",".kbBBBBBBBBk","kbBBkBBBBBBk","kbBkBBBBBBBk","kSSkBBBBBBBk",".kkbBBBBBBBk","..kbBBBBBBBk","..kbBBBBBBBk","..kbBBBBBBBk","..kkkkkkkkkk"]
    HK=dict(k=KO,B=col('wood',3),b=col('wood',5),S=hx('f0b586'),s=hx('b06f55'))
    LAMP=["..kk..",".kGGk.","kGGGGk","kyWWyk","kyWWyk","kGGGGk",".kkkk."]; LK=dict(k=KO,G=hx('915012'),y=hx('ffdb70'),W=hx('fffbe8'))
    DR=((100,30,3),(214,24,13),(143,36,19))
    def frame(f):
        k=c.copy(); w=TAU*f/N; bob=round(math.sin(w)*1.0); X0,Y0=138,WY-9+bob
        beam=(np.abs((k.X-52)-(k.Y-10)*.16)<13+(k.Y-10)*.12)&(k.Y>10)&(k.Y<WY+6)&~hole; k.L[beam]+=.9
        k.light(52,64,42,1.1,None)
        fk=FLICK[f%12]; lx,ly=X0+68,Y0-10
        k.light(lx+3,ly+4,58,2.7+fk*.7,'warm',thr=.8)
        k.light(X0+45,Y0-8,30,1.3,'cyan',thr=1.0)
        t=(f/N*2)%1                                        # two pulses per loop
        bx,by=60+round(math.sin(w)*4),30+round(math.sin(2*w)*2)-(1 if (f//3)%2 else 0)
        rgb=k.render()
        # boat
        def P(x,y,v): dot(rgb,X0+x,Y0+y,v)
        for x in range(0,74):
            u=(x-37)/37; sheer=-int(round(abs(u)**3*9)); depth=int(round(9*(1-abs(u)**2.6)))+1
            for y in range(sheer,depth):
                l=5 if y==sheer else 4 if y<sheer+2 else 3 if (y-sheer)%4 else 1
                P(x,y,KO if y==depth-1 else col('wood',l if u>-.3 else max(1,l-1)))
            P(x,sheer-1,KO)
        for y in range(-22,-9): P(1,y,KO); P(2,y,col('wood',5)); P(3,y,KO)                 # carved stern
        for q,v in (((0,-23),KO),((1,-23),col('gold',5)),((2,-24),col('gold',6)),((3,-23),col('gold',4)),((4,-23),KO),((2,-25),KO)): P(*q,v)
        # ferryman and pole
        px_=X0+13; lean=round(math.sin(w)*1.5)
        for i in range(52):
            a=i/51; x=px_-7+lean+a*5; y=Y0-34+i; 
            if y<WY+13: dot(rgb,round(x),y,col('wood',5)); dot(rgb,round(x)+1,y,col('wood',2))
        stamp(rgb,px_-2,Y0-17,HERO,HK,flip=True)
        # the screen: a map, a route, and where we are
        qx,qy,qw,qh=X0+31,Y0-19,27,17
        for y in range(-2,qh+2):
            for x in range(-2,qw+2): dot(rgb,qx+x,qy+y,KO if x in(-2,qw+1) or y in(-2,qh+1) else col('stone',5 if y==-1 or x==-1 else 2))
        for x in range(10,17):
            for y in range(qh+2,qh+5): dot(rgb,qx+x,qy+y,col('wood',4 if y==qh+2 else 2))
        for y in range(qh):
            for x in range(qw):
                v=col('steel',2)
                if (x*7+y*3)//13%4==0: v=col('steel',1)
                if y>11+math.sin(x*.4)*1.6: v=col('cyan',2)
                if x in(6,20) or y==4: v=col('steel',3)
                dot(rgb,qx+x,qy+y,v)
        path=[(x,round(13-(x-2)*.18 if x<11 else 11.4-(x-11)*.62)) for x in range(2,25)]
        pos=int(f/N*16)+3
        for i,(x,y) in enumerate(path): dot(rgb,qx+x,qy+y,col('gold',6) if i>pos else col('gold',3)); dot(rgb,qx+x,qy+y+1,col('gold',4) if i>pos else col('gold',2))
        x,y=path[pos]
        for ox,oy in ((0,0),(1,0),(-1,0),(0,1),(0,-1),(1,1),(-1,1),(0,-2)): dot(rgb,qx+x+ox,qy+y+oy,col('moon',7) if (ox,oy)!=(0,0) else col('blood',5))
        if t>.86 or t<.1:
            for a in np.linspace(0,TAU,26): 
                xx,yy=round(x+math.cos(a)*4),round(y+math.sin(a)*4)
                if 0<=xx<qw and 0<=yy<qh: dot(rgb,qx+xx,qy+yy,col('cyan',6))
        # lantern on the prow
        for y in range(-14,-8): P(70,y,col('wood',4)); P(71,y,KO)
        stamp(rgb,lx,ly,LAMP,LK); dot(rgb,lx+2+(f%4<2),ly+3,LK['y'])
        # water: everything above comes back darker and broken into strokes
        src=rgb.copy(); amp=lambda y:math.sin(y*.9+w*2)*(.6+(y-WY)*.09)
        for y in range(WY,H):
            m=2*WY-y-1; dx=amp(y)
            for x in range(74,W):
                if rock[y,x] and x>ex[y]: continue
                xs=min(W-1,max(74,round(x+dx))); p=src[max(0,m-(y-WY)//5),xs]
                keep=((x+y*3)%5!=0) or y<WY+6
                boat=(X0<=x<X0+74) and y<Y0+10 and tuple(src[y,x])!=tuple(k.rgb[y,x]) if False else False
                rgb[y,x]=(dim(p,1) if sum(int(v) for v in p)>250 else dim(p,1) if (x+y)%2 else col('steel',1)) if keep else col('steel',2 if y%3 else 1)
        # hull below the line stays in front of the water
        for x in range(0,74):
            u=(x-37)/37; depth=int(round(9*(1-abs(u)**2.6)))+1; sheer=-int(round(abs(u)**3*9))
            for y in range(max(sheer,WY-Y0),min(depth,WY-Y0+5)):
                P(x,y,KO if y==min(depth,WY-Y0+5)-1 else col('wood',2 if y%4 else 1))
        for x in range(-6,82):                             # foam line
            h=(x*5+(x//7)*3+f//4)%11
            if h<5: dot(rgb,X0+x,WY+4+(1 if x<4 or x>70 else 0)+(h==0),col('steel',4 if h%2 else 5))
        r3=np.random.default_rng(12)
        for i in range(26):
            y=int(r3.integers(WY+2,H)); x=int(r3.integers(80,258)); l=int(r3.integers(4,13)); p=int(r3.integers(0,N))
            s=.5+.5*math.sin(w+p)
            for q in range(int(l*s)): 
                if x+q<W and not(X0-2<x+q<X0+76 and y<WY+6): dot(rgb,x+q,y,col('steel',4 if q%3 else 5))
        for i in range(7):                                 # moon on the water by the landing
            y=WY+4+i*4; l=6+i*2+round(math.sin(w*2+i)*2)
            for q in range(l): dot(rgb,80+q-(i%2)*2,y,col('moon',4 if i<4 else 3)) if (q+f//2)%4 else None
        # the bat and the signal it sends down to the boat
        tx,tyy=qx+4,qy-3
        for q0 in (0,.34,.68):
            u=(t+q0)%1
            x0,y0=bx+22+(tx-bx-17)*u,by+5+(tyy-by-5)*u; an=math.atan2(tyy-by-5,tx-bx-17); rad=4+u*7
            for a in np.linspace(-.75,.75,int(rad*3)):
                x,y=round(x0+math.cos(an+a)*rad-rad*math.cos(an)*.6),round(y0+math.sin(an+a)*rad-rad*math.sin(an)*.6)
                dot(rgb,x,y,col('cyan',7 if u<.4 else 6 if u<.8 else 5)); dot(rgb,x-1,y,col('cyan',4))
        stamp(rgb,bx,by,BAT[(f//3)%2],BK)
        for x,y,p in DR:
            q=(f+p)%N; yy=y+q*q*.2
            if yy<WY+3: dot(rgb,x,yy,col('steel',6)); dot(rgb,x,yy-1,col('steel',4))
            elif q<N-1:
                e=int((yy-WY-3)/6)
                if e<4: dot(rgb,x-2-e,WY+6,col('steel',5)); dot(rgb,x+2+e,WY+6,col('steel',5))
        return rgb
    return frame,N
