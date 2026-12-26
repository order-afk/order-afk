import rooms,sys
from px import *
from rooms import KO,walls,ceiling,floor,pillar,candle
VI=[hx('4b2f8a'),hx('8a5fd0'),hx('b58be8'),hx('e6d4ff')]
def stained(c,x,y,w,h,rng):
    """Pointed window of coloured panes with lead between them."""
    fr=arch(c,x-3,y-3,w+6,h+3); g=arch(c,x,y,w,h)
    c.put(fr,'stone',3.2,1); c.put(edge(fr,1,1),'stone',5,1); c.put(edge(fr,-1,-1),'stone',1.2,1)
    R=['blood','gold','sky','steel','blood','flesh','gold','sky']; cx=x+(w-1)/2
    for yy in range(y,y+h):
        for xx in range(x,x+w):
            if not g[yy,xx]: continue
            dx=abs(xx-cx); a=yy-y; d=math.hypot(xx-cx,yy-(y+w*.62))
            if d<w*.30: r,l=('gold',5.4) if d<w*.14 else ('blood',4.2)
            else:
                k=int((a*.5+dx)//5)+int((a-dx*.6)//8); r=R[k%8]; l=3.7+((k*37)%5)*.25
            c.px(xx,yy,r,l,0)
            if (abs(d-w*.30)<.6) or (abs(d-w*.14)<.5) or (d>=w*.30 and (((a*.5+dx)%5)<.5 or ((a-dx*.6)%8)<.6)): c.px(xx,yy,'sky',0,0)
    c.put(edge(g,1,1),'stone',.4,0)
    return g
# ================================================================ chapel, Prosona
def chapel():
    W,H,N=280,96,24; rooms.H=H
    rng=np.random.default_rng(22); c=Canvas(W,H,'stone',1.0); FY=81
    bricks(c,np.ones((H,W),bool),'stone',1.25,rng,bh=6,bw=(9,14),var=.4)
    stained(c,24,13,30,62,rng); stained(c,226,13,30,62,rng)
    # organ case and pipes: the heights are a spoken sentence drawn as a waveform
    c.rect(70,70,140,11,'wood',2.8,1); c.rect(70,70,140,1,'wood',5.4,1); c.rect(70,72,140,1,'wood',1.2,1)
    for x in range(74,206,12): c.rect(x,74,8,5,'wood',1.6,1); c.rect(x,78,8,1,'wood',4,1); c.px(x+3,76,'gold',4,1); c.px(x+4,76,'gold',5,1)
    env=[14,20,28,24,18,27,38,46,37,29,41,50,43,33,45,36,24,17,26,32,25,16]
    PX=[]
    for i,e in enumerate(env):
        x=75+i*6; t=70-e; PX.append((x,t)); r='gold' if i%2==0 else 'steel'; pr=[1.2,3.8,5.4,3.2,1.4]
        for j in range(5): c.rect(x+j,t,1,e,r,pr[j],1)
        c.rect(x,t,5,1,r,6,1); c.rect(x+1,t,3,1,r,.4,1); c.rect(x,t+2,5,1,r,1.4,1); c.rect(x+1,63,3,3,r,.4,1); c.rect(x+1,66,3,1,r,6.4,1)
    for x in (67,209):   # carved posts either side
        c.rect(x,34,4,47,'wood',2.6,1); c.rect(x,34,1,47,'wood',5,1); c.rect(x+3,34,1,47,'wood',.8,1)
        for j,w in enumerate((1,1,3,5,3)): c.rect(x+2-w//2-1+(w>1)*0,29+j,w,1,'gold',5,1)
    walls(c,rng); ceiling(c,7); floor(c,FY)
    # vault ribs dropping from the ceiling
    for x0 in (66,214):
        for s in (-1,1):
            for i in range(26): 
                y=7+int((i/26)**2.2*15); 
                if x0==140 and False: pass
                c.rect(x0+s*(26-i) if False else x0+s*i,7,1,max(1,int(9*(1-i/26)**2)),'stone',2.6-(i%2)*.2,1)
        c.rect(x0-1,7,3,10,'stone',3.6,1); c.rect(x0-1,16,3,2,'gold',4,1)
    # confession box: a curtain on one side, a lattice and a voice on the other
    bx,by,bw=20,36,42
    c.rect(bx,by+6,bw,FY-by-6,'wood',2.4,1); c.rect(bx,by+6,1,FY-by-6,'wood',5,1); c.rect(bx+bw-1,by+6,1,FY-by-6,'wood',.8,1)
    for j in range(7): c.rect(bx+18-j*3,by-1+j,6+j*6,1,'wood',3.6 if j%2 else 2.8,1); c.px(bx+18-j*3,by-1+j,'wood',6,1)
    c.rect(bx-2,by+6,bw+4,2,'wood',5,1); c.rect(bx-2,by+8,bw+4,1,'wood',.8,1)
    for j,w in enumerate((1,1,3,1)): c.rect(bx+21-w//2,by-5+j,w,1,'gold',5.4,1)
    c.rect(bx+20,by+9,2,FY-by-9,'wood',4,1); c.rect(bx+22,by+9,1,FY-by-9,'wood',1,1)
    cu=arch(c,bx+3,by+10,16,FY-by-11); c.put(cu,'blood',2.4+((c.X-bx)%4)*.6,1); c.put(edge(cu,1,1),'wood',.4,1)
    la=arch(c,bx+24,by+10,15,22); c.put(la,'gold',4.2,0)
    c.put(la&(((c.X+c.Y)%4==0)|((c.X-c.Y)%4==0)),'wood',1.6,0); c.put(edge(la,1,1),'wood',.4,0)
    c.rect(bx+23,by+33,17,2,'wood',5,1); c.rect(bx+24,by+36,15,8,'wood',1.6,1); c.rect(bx+24,by+43,15,1,'wood',4,1)
    # lectern
    c.rect(136,75,8,8,'stone',3.6,1); c.rect(136,75,1,8,'stone',5,1); c.rect(131,83,18,3,'stone',3.8,1); c.rect(131,83,18,1,'stone',5.4,1)
    # red runner
    c.rect(96,FY+6,88,6,'blood',2.8,1); c.rect(96,FY+6,88,1,'gold',4.6,1); c.rect(96,FY+11,88,1,'gold',3.4,1)
    # rack of votive candles under the right window
    VC=[]
    c.rect(224,FY-12,36,2,'gold',4,1); c.rect(224,FY-12,36,1,'gold',6,1); c.rect(227,FY-10,2,10,'gold',3,1); c.rect(255,FY-10,2,10,'gold',3,1); c.rect(227,FY-6,30,1,'gold',3,1)
    for i,x in enumerate(range(226,259,5)): h=3+(i*7)%4; c.rect(x,FY-12-h,2,h,'moon',5,1); c.rect(x+1,FY-12-h,1,h,'moon',3.4,1); VC.append((x+1,FY-13-h))
    CL=[]
    for x,h in ((66,5),(212,6)): candle(c,x,FY-h-2,h); CL.append((x+1,FY-h-3))
    BOOK=["..kkkkkkkk....kkkkkkkk..",".kPPPPPPPPkkkkPPPPPPPPk.","kPPPPPPPPPPkkPPPPPPPPPPk","kPpppppPPPPkkPPPPpppppPk","kPPPPPPPPPPkkPPPPPPPPPPk","kPppppppPPPkkPPPppppppPk","kPPPPPPPPPPkkPPPPPPPPPPk","kbPPPPPPPPPkkPPPPPPPPPbk",".kbbbbbbbbbRRbbbbbbbbbk.","..kkkkkkkkkRRkkkkkkkkk..","...........RR...........","...........RR...........","...........R............"]
    BK=dict(k=KO,P=col('moon',7),p=col('moon',2),b=col('blood',3),R=col('blood',5))
    GL={'A':[".#.","#.#","###","#.#","#.#"],'g':["###","...",".##","#.#",".##","..#","##."],'Я':[".##","#.#",".##","#.#","#.#"],'ş':[".##","#..",".#.","..#","##.",".#."],'ñ':["###","...","##.","#.#","#.#"],'ß':["##.","#.#","##.","#.#","##.","#.."],'é':["..#",".#.","###","##.","###"],'ü':["#.#","...","#.#","#.#","###"],'ł':[".#.",".##","##.",".#.",".##"]}
    parts=[(g,int(122+(i*17)%37),i*N/len(GL),((i*5)%9)/9) for i,g in enumerate(GL)]
    ph=rng.random(len(PX))*6.28; k1=rng.integers(1,4,len(PX))
    def frame(f):
        k=c.copy(); w=2*math.pi*f/N
        lev=[.5+.5*math.sin(w*int(k1[i])-i*.75+ph[i]*.35) for i in range(len(PX))]
        # coloured light from the windows, crossing the nave
        for x0,s in ((39,1),(241,-1)):
            b=np.abs((k.X-x0)*s-(k.Y-30)*.9-14)<10+(k.Y-30)*.12; b&=(k.Y>34)&(k.Y<H); k.L[b]+=.7
        k.light(140,69,58,2.3+.4*math.sin(w*2),'warm',thr=1.1)
        for i,(x,y) in enumerate(CL): k.light(x,y,26,1.7+FLICK[(f+i*5)%12],'warm')
        k.light(242,66,34,2.0+FLICK[(f+3)%12]*.8,'warm',thr=.7)
        k.light(bx+31,by+20,26,1.8+.5*lev[4],'warm',thr=.7)
        for i in range(0,len(PX),3): k.light(PX[i][0]+2,PX[i][1]-4,20,.6+lev[i]*1.3,'sky',thr=.7)
        for i,(x,t) in enumerate(PX): k.rect(x+1,63,3,3,'gold',2+lev[i]*5,0)
        rgb=k.render()
        for i,(x,t) in enumerate(PX):
            for j in range(int(round(lev[i]*4))):
                y=t-3-j*3
                if y>8:
                    for q in range(3): dot(rgb,x+1+q,y,VI[max(0,3-j-(q==2))])
        # the voice behind the lattice
        for r in range(3):
            q=(f/N*3+r)%3; rad=4+q*4; a=1-q/3
            for t in range(-9,10):
                an=t/9*.75; x=bx+40+math.cos(an)*rad; y=by+20+math.sin(an)*rad*1.15
                dot(rgb,round(x),round(y),col('gold',6 if a>.66 else 5 if a>.33 else 3))
        stamp(rgb,128,64,BOOK,BK)
        for g,x,s,a in parts:
            t=((f+s)%N)/N; y=64-t*50; xx=x+math.sin(t*6.28+a*6)*3+(x-140)*t*2.4; cc=col('moon',7) if t<.5 else col('gold',6) if t<.72 else col('gold',4)
            if .04<t<.86:
                pts=[(round(xx)+i,round(y)+j-4) for j,r in enumerate(GL[g]) for i,ch in enumerate(r) if ch=='#']
                for q in pts:
                    for ox,oy in ((1,0),(0,1),(-1,0),(0,-1)): dot(rgb,q[0]+ox,q[1]+oy,KO)
                for q in pts: dot(rgb,*q,cc)
        for i,(x,y) in enumerate(CL+VC): flame(rgb,x,y,f+i*2) if i<2 else (dot(rgb,x,y,col('gold',7)),dot(rgb,x,y-1,col('gold',5 if (f+i)%3 else 6)),dot(rgb,x+((f+i)//2%3)-1 if (f+i)%4==0 else x,y-2,col('blood',5)))
        return rgb
    return frame,N
# ================================================================ colosseum, Etona
def colosseum():
    W,H,N=280,112,36; rooms.H=H
    rng=np.random.default_rng(80); c=Canvas(W,H,'stone',1.0)
    # night above the rim, then two tiers of arcade curving round the arena
    c.L=.6+np.clip(c.Y/40,0,1)*3.0; c.R[:]=RID['sky']; c.lit[:]=0
    rim=(9-((c.X-140)/140.)**2*-0-np.abs(c.X-140)*.0); 
    bend=lambda x:int(round(((x-140)/140)**2*-7+7))
    wall=c.Y>=(6+np.array([bend(x) for x in range(W)])[None,:]); bricks(c,wall,'stone',1.9,rng,bh=5,bw=(8,13),var=.4)
    for x in range(W):
        b=bend(x)
        for y,l in ((6,5.0),(7,3.4),(8,1.0),(35,4.6),(36,3.0),(37,.8),(62,4.6),(63,3.0),(64,.8)): c.px(x,y+b,'stone',l,1)
    for x in range(-2,W,9):                       # broken battlements
        if rng.random()<.8: b=bend(min(W-1,max(0,x+2))); c.rect(x,2+b,5,4,'stone',2.6,1); c.rect(x,2+b,5,1,'stone',4.8,1); c.rect(x,2+b,1,4,'stone',3.8,1)
    TORCH=[]
    for i,x in enumerate(range(3,W,25)):
        b=bend(min(W-1,x+8))
        for y0,h in ((13,22),(41,21)):
            a=arch(c,x,y0+b,17,h); o=arch(c,x-2,y0+b-2,21,h+2); c.put(o&~a,'stone',3.0,1); c.put(edge(o,1,1),'stone',4.6,1)
            if y0==13: c.put(a,'sky',2.2+(c.Y-10)/30*2.0,0)
            else: c.put(a,'warm',1.0+(c.Y-y0-b)/h*1.0,.6)
            c.put(edge(a,1,1),'stone',.3,0)
        if i%2==0 and not 96<x<176: TORCH.append((x+20,47+b))
    for x,y in TORCH: c.rect(x,y,2,6,'wood',4,1); c.rect(x-1,y-1,4,2,'gold',4,1)
    # sand
    sand=c.Y>=70+np.array([bend(x) for x in range(W)])[None,:]; nn=noise(H,W,7,rng,3); c.put(sand,'warm',2.0+nn*1.4,1)
    # the set: one enormous television on a plinth
    tx,ty,tw,th=95,13,90,57
    c.rect(tx+8,ty+th,tw-16,4,'stone',3.4,1); c.rect(tx+8,ty+th,tw-16,1,'stone',5.4,1); c.rect(tx+2,ty+th+4,tw-4,5,'stone',2.6,1); c.rect(tx+2,ty+th+4,tw-4,1,'stone',4.8,1); c.rect(tx+2,ty+th+8,tw-4,1,'stone',.6,1)
    c.rect(tx-1,ty-1,tw+2,th+2,'sky',0,0); c.rect(tx,ty,tw,th,'wood',3,1)
    for y in range(ty+2,ty+th-1,4): c.rect(tx+1,y,tw-2,1,'wood',2.4,1)
    c.rect(tx,ty,tw,2,'wood',5.4,1); c.rect(tx,ty,2,th,'wood',4.6,1); c.rect(tx+tw-2,ty,2,th,'wood',1,1); c.rect(tx,ty+th-2,tw,2,'wood',1,1)
    sx,sy,sw,sh=tx+6,ty+6,62,43
    c.rect(sx-2,sy-2,sw+4,sh+4,'gold',3,1); c.rect(sx-2,sy-2,sw+4,1,'gold',5,1); c.rect(sx-1,sy-1,sw+2,sh+2,'sky',0,0)
    kx=tx+tw-17
    for y in (ty+8,ty+20): c.put(np.hypot(c.X-kx-5,c.Y-y-3)<5,'moon',3.6,1); c.put(np.hypot(c.X-kx-5,c.Y-y-3)<3.4,'moon',5,1); c.rect(kx+5,y,1,4,'sky',0,1)
    for y in range(ty+31,ty+th-6,2): c.rect(kx,y,11,1,'sky',.6,1)
    c.line(138,ty-1,122,0,'steel',5,0); c.line(141,ty-1,160,0,'steel',5,0); c.rect(134,ty-3,12,3,'wood',2.6,0); c.rect(134,ty-3,12,1,'wood',5,0)
    # ---- the audience, from behind ------------------------------------------------
    D=dict(k=KO,B=col('moon',3),b=col('moon',1),h=col('sky',2),H=col('sky',3),m=col('steel',3),M=col('steel',4),r=col('blood',3),R=col('blood',4),w=col('wood',3),W=col('wood',4),g=col('gold',3),G=col('gold',5),c=col('moon',5))
    SK=["...kkkkk....","..kcccBBk...",".kcBBBBBBk..",".kBBBBkkBk..",".kBBBBkkBk..",".kbBBBBBBBk.","..kkBkBkBk..","...kbcbck...","....kBk.....","..kkkBkkkk..",".kBBkBkBBbk.","kBkkkBkkkkBk"]
    SKB=["....kkkkkk......","..kkccccBBkk....",".kcccBBBBBBBk...",".kcBBBBBBBBBk...","kcBBBBBBkkkBk...","kBBBBBBBkkkBk...","kBBBBBBBkkkBBk..","kbBBBBBBBBBkBk..",".kbBBBBBBBBBBk..","..kkbBBkBkBkk...","....kbBcBcBk....","....kkbbbbk.....","..kkkkBbkkkkk...",".kBBbkBbkBBBbk.."]
    SKT=SKB[:10]+["....kb.kkkkk....","....kkBcBcBk....","..kkkkbbbbkkk...",".kBBbkBbkBBBbk.."]
    HOB=["......kkcck.....",".....kHHHHck....","....kHHHHHHck...","...kHHHHHHHHck..","...kHHHHHHHHhk..","..kHHHHHHHHHhhk.","..kHHHHHHHHHhhk.","..kHHHHHHHHhhhk.","..kkHHHHHHhhhkk.",".kHHkHHHHhhhkhk.","kHHHHkkkkkkkHhhk","kHHHHHHHHHHHHhhk","kHHHHHHHHHHHHhhk","kHHHHHHHHHHHHhhk"]
    HNB=[".kk..........kk.",".kck........kck.",".kcBk......kBBk.","..kBBkkkkkkBBk..","...kkWWccWWkk...","...kWWWWWWWWk...","..kWWWWWWWWwwk..","..kggggggggggk..","..kWWWWWWWwwwk..","...kwWWWWwwwk...","....kkwwwwkk....","..kkWWkkkkwwkk..",".kWWWWWWWWWwwwk.","kWWWWWWWWWWWwwwk"]
    KNB=[".....kRRRRk.....","....kRRRRRrk....","....kRRRRrrk....",".....kkRRkk.....","....kccMMMmk....","...kcMMMMMMmk...","..kMMMMMMMMmmk..","..kMMMMMMMMmmk..","..kmmmmmmmmmmk..","..kMMMMMMMmmmk..","...kkmmmmmmkk...","..kkMMkkkkmmkk..",".kMMMMMMMMMmmmk.","kMMMMMMMMMMMmmmk"]
    HO=["....kcck....","...kHHHck...","..kHHHHHhk..","..kHHHHHhk..",".kHHHHHHhhk.",".kHHHHHHhhk.",".kHHHHHhhhk.","..kHHHHhhk..",".kHHHHHHhhk.","kHHHHHHHhhhk","kHHHHHHHHhhk","kHHHHHHHHhhk"]
    KN=["....kRRk....","...kRRRrk...","...kkRRkk...","..kcMMMMck..",".kcMMMMMMmk.",".kMMMMMMMmk.",".kMMMMMMmmk.",".kmMMMMmmmk.","..kkmmmmkk..",".kMMkkkkMmk.","kMMMMMMMMmmk","kMMMMMMMMmmk"]
    HN=[".kk......kk.",".kck....kck.",".kBkkkkkkBk.","..kBcWWcBk..","..kWWWWWwk..",".kWWWWWWwwk.",".kWWWWWWwwk.","..kwWWWwwk..","...kwwwwk...",".kkWWWWwwkk.","kWWWWWWWWwwk","kWWWWWWWWwwk"]
    CAT=["............","............","............","..k......k..","..kk....kk..","..khkkkkhk..","..khhhhhhk..","..khhhhhhk..","...khhhhk...","..khhhhhhk..",".khhhhhhhhk.",".khhhhhhhhk."]
    row1=[(18,HO,3,0),(40,SK,9,0),(66,KN,5,0),(190,HN,5,1),(214,SK,14,1),(240,HO,20,0),(260,KN,8,0)]
    row2=[(3,KNB,0,0),(28,SKB,7,0),(54,HNB,12,0),(81,HOB,16,0),(158,CAT,2,0),(178,SKB,10,1),(203,KNB,22,0),(229,SKB,4,1),(256,HNB,15,0)]
    st=np.random.default_rng(9).integers(0,5,(6,50,70))
    def prog(kind,f):
        X,Y=np.meshgrid(np.arange(sw),np.arange(sh)); im=np.zeros((sh,sw,3),np.uint8)
        if kind=='static': return np.array([col('stone',v) for v in (1,3,4,6,7)],np.uint8)[st[f%6][:sh,:sw]]
        if kind=='duel':
            L=np.clip((1.4+Y/sh*3+B4[Y%4,X%4]-.5),0,7).astype(int); im[:]=np.array([col('sky',v) for v in range(8)],np.uint8)[L]
            im[np.hypot(X-46,Y-11)<6]=col('moon',6)
            for hx0,hw,ht in ((2,7,16),(11,5,22),(18,9,13),(52,8,18)): im[(X>=hx0)&(X<hx0+hw)&(Y>=30-ht)&(Y<32)]=col('sky',1)
            im[Y>=32]=col('warm',4); im[Y==32]=col('warm',6); im[(Y>34)&((X*3+Y*5)%11==0)]=col('warm',3)
            s=[0,1,2,3,2,1][(f//2)%6]; cl=s==3
            def kn(x,flip,a,b,up):
                P=["..ppp..","..aaa..",".abbba.",".akkka.","..aaa..",".abbba.","aabbbaa","a.bbb.a","..bbb..","..a.a..","..a.a..",".aa.aa."]
                key={'a':col(a,5),'b':col(a,3),'k':KO,'p':col(b,5)}
                for j,r in enumerate(P):
                    r=r[::-1] if flip else r
                    for i,ch in enumerate(r):
                        if ch in key and 0<=x+i<sw: im[21+j,x+i]=key[ch]
                hx1=x+(-1 if flip else 7); d=-1 if flip else 1
                for q in range(9):
                    yy=28-(q if up else q//3); xx=hx1+d*(q//3 if up else q)
                    if 0<=xx<sw and 0<=yy<sh: im[yy,xx]=col('steel',7)
            kn(14+s*3,False,'steel','blood',s<2); kn(42-s*3,True,'gold','sky',s<3)
            if cl:
                for ox,oy in ((0,0),(2,0),(-2,0),(0,2),(0,-2),(3,-3),(-3,-3),(3,3),(-3,3)): im[25+oy,31+ox]=col('gold',7)
        else:                                       # a quiet garden programme for the back row
            L=np.clip((5.6-Y/sh*2.4+B4[Y%4,X%4]-.5),0,7).astype(int); im[:]=np.array([col('steel',v) for v in range(8)],np.uint8)[L]
            im[np.hypot(X-14,Y-10)<5]=col('gold',6)
            for a,b,q in ((26,4,3),(31,5,4)): im[Y>a+np.sin((X+a)*.13)*b]=col('teal',q)
            for i in range(9):
                x=4+i*7; y=34+(i*5)%5; sway=round(math.sin(2*math.pi*f/18+i)*1)
                im[y:sh,x]=col('teal',2); cc=col(['blood','flesh','gold'][i%3],5)
                for ox,oy in ((0,-1),(1,0),(-1,0),(0,1)): im[y+oy,min(sw-1,x+ox+sway)]=cc
                im[y,min(sw-1,x+sway)]=col('gold',7)
            bx=int(f*2.6)%(sw+10)-5
            for ox,oy in ((0,0),(-1,-1),(1,-1)) if f%4<2 else ((0,0),(-1,1),(1,1)):
                if 0<=bx+ox<sw: im[16+oy,bx+ox]=KO
        return im
    def frame(f):
        k=c.copy(); half=N//2; kind='static' if f%half in(0,1) else ('duel' if f<half else 'garden')
        glow=(1.0,1.5) if kind=='static' else (1.0,1.0)
        for i,(x,y) in enumerate(TORCH): k.light(x+1,y-3,32,1.9+FLICK[(f+i*5)%12],'warm',thr=.5)
        k.light(140,74,92,1.5*glow[1]+FLICK[(f+2)%12]*.5,None); k.light(sx+sw/2,72,60,1.5*glow[1],'sky',thr=1.0)
        rgb=k.render()
        im=prog(kind,f); im=im.copy()
        yy=(f*3)%(sh+8)
        for q in (0,sh-1): im[q,0]=im[q,-1]=KO
        if kind!='static':                          # on air
            on=(f//4)%2==0
            for a in range(3):
                for b in range(3): im[3+a,3+b]=col('blood',5) if on or (a!=1 and False) else col('blood',2)
        rgb[sy:sy+sh,sx:sx+sw]=im; dot(rgb,sx+1,sy+1,col('moon',7)); dot(rgb,sx+2,sy+1,col('moon',7)); dot(rgb,sx+1,sy+2,col('moon',7))
        dot(rgb,122,0,col('steel',7)); dot(rgb,160,0,col('steel',7)); dot(rgb,kx+5,ty+th-5,col('blood',6 if f%6<3 else 4))
        for i,(x,y) in enumerate(TORCH): flame(rgb,x+1,y-2,f+i*2)
        def bench(y,l):
            for yy in range(y,H):
                for x in range(W): rgb[yy,x]=col('stone',l+1 if yy==y else l if yy<y+3 else max(0,l-2) if yy<y+4 else l-1)
            for x in range(0,W,31): 
                for yy in range(y+4,H): rgb[yy,x]=col('stone',0)
        def crowd(rows,y,amp):
            for x,s,p,fl in rows:
                hop=amp if kind=='duel' and ((f+p)//3)%4==0 else 0
                if s is SKB and ((f+p)//2)%5 in(0,2): s=SKT      # jaw going
                if hop: stamp(rgb,x,y+len(s)-1,s[-1:],D,flip=bool(fl))
                stamp(rgb,x,y-hop+(2 if s is CAT else 0),s,D,flip=bool(fl))
        crowd(row1,79,1); bench(90,2); crowd(row2,98,2)
        # best seat in the house: an armchair, a blanket and the remote
        ax,ay=112,98
        A=["......kkkkkkkkkkkkkkkkkk......",".....kRRRRRRRRRRRRRRRRRRk.....","....kRRrRRRRrRRRRrRRRRrRRk....","....kRRRRRRRRRRRRRRRRRRRRk....","....kRRRRrRRRRrRRRRrRRRRRk....","....kRRRRRRRRRRRRRRRRRRRRk....","....kRRrRRRRrRRRRrRRRRrRRk....",".kkkkRRRRRRRRRRRRRRRRRRRRkkkk.","kRRRkRRRRrRRRRrRRRRrRRRRRkRRRk","kRRRkRRRRRRRRRRRRRRRRRRRRkRRRk","kRrrkRRrRRRRrRRRRrRRRRrRRkRrrk","kRrrkrRRRRRRRRRRRRRRRRRRrkRrrk","kRrrkrrRRRRRRRRRRRRRRRRrrkRrrk","kRrrkrrrrrrrrrrrrrrrrrrrrkRrrk"]
        # two grey-haired heads share it
        HEAD=["...kkkkk...","..kccccck..",".kcBBBBBck.",".kBBBBBBbk.",".kBBBBBBbk.",".kBBBBBbbk.","..kbbbbbk.."]
        BUN=["....kkk....","...kcBbk...","..kkBBbkk..",".kccccccck.","kcBBBBBBBck","kBBBBBBBBbk","kBBBBBBBbbk",".kBBBBBbbk."]
        nod=1 if kind=='garden' and (f//4)%3==0 else 0
        stamp(rgb,ax+5,ay-6+nod,HEAD,dict(D,B=col('stone',5),b=col('stone',4),c=col('stone',7))); stamp(rgb,ax+16,ay-7,BUN,dict(D,B=col('stone',6),b=col('stone',4),c=col('stone',7)))
        stamp(rgb,ax,ay,A,dict(k=KO,R=col('blood',3),r=col('gold',4)))
        up=2 if f%half>=half-3 or f%half<2 else 0      # an arm goes up just before the channel changes
        for j in range(7): 
            for q in range(4): dot(rgb,ax+29+q,ay+6-j-up,KO if q in(0,3) else col('sky',5 if q==1 else 4))
        for q in range(4): dot(rgb,ax+29+q,ay-1-up,KO if q in(0,3) else col('warm',6))
        for j in range(6):
            for q in range(4): dot(rgb,ax+30+q,ay-7+j-up,KO if q in(0,3) or j in(0,5) else col('stone',6))
        dot(rgb,ax+31,ay-6-up,col('blood',6 if up else 3))
        return rgb
    return frame,N
