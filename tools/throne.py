from px import *
from PIL import ImageDraw,ImageFont
import os,sys
W,H,N=280,150,24
KO=hx('07060f')
rng=np.random.default_rng(1797)
c=Canvas(W,H,'stone',1.0)
FY=121
# ---- back wall ---------------------------------------------------------
bricks(c,np.ones((H,W),bool),'stone',1.35,rng,bh=7,bw=(11,18),var=.4)
c.L-=np.clip(1-c.Y/46,0,1)*1.1
# great window behind the throne
WX,WY,WW,WH=172,6,76,104
fr=arch(c,WX-5,WY-5,WW+10,WH+5); win=arch(c,WX,WY,WW,WH)
c.put(fr,'stone',3.3,1); c.put(edge(fr,1,1),'stone',5.2,1); c.put(edge(fr,-1,-1),'stone',1.0,1); c.put(edge(win,-2,-2),'stone',4.6,1)
sky=1.2+np.clip((c.Y-WY)/WH,0,1)**1.3*3.6
MX,MY,MR=226,40,19
d=np.hypot(c.X-MX,c.Y-MY); sky+=np.clip(1-(d-MR)/44,0,1)**2*2.4
n=noise(H,W,26,rng,4); cl=np.clip((n-.5)*5,0,1)*np.clip(1-abs(c.Y-62)/34,0,1); sky+=cl*1.2
c.put(win,'sky',sky,0)
m=win&(d<=MR); mn=noise(H,W,10,rng,3)
lv=6.0-np.clip((c.X-MX+c.Y-MY)/MR,-1,1)*.9-np.clip(mn-.5,0,1)*6
for cx,cy,r in [(219,34,5),(232,45,5),(228,30,3),(221,48,3)]:
    dd=np.hypot(c.X-cx,c.Y-cy); lv-=np.where(dd<r,.9,0)
c.put(m,'moon',np.clip(lv,1.4,7),0)
c.put(edge(win,1,1),'stone',.5,0)
# tracery: mullions, two lancets and a round light above them
def bar(x,y,w,h): c.rect(x,y,w,h,'stone',1.2,.5); c.rect(x,y,1,h,'stone',3.4,.5)
bar(WX+37,WY+36,3,WH-36)
for lx in (WX+1,WX+40):
    a=arch(c,lx,WY+34,35,WH-34)&win; o=arch(c,lx-2,WY+32,39,WH-32)&win
    ring=o&~a; c.put(ring,'stone',1.4,.5); c.put(edge(ring,1,1),'stone',3.6,.5)
rr=np.hypot(c.X-(WX+38),c.Y-(WY+22)); ring=(rr<13)&(rr>=10.4)&win; c.put(ring,'stone',1.4,.5); c.put(edge(ring,1,1),'stone',3.8,.5)
for y in (WY+58,WY+80): c.rect(WX,y,WW,1,'stone',.9,0)
winlit=win.copy()
# ---- ceiling ribs ------------------------------------------------------
c.rect(0,0,W,5,'stone',1.6,1); c.rect(0,4,W,1,'stone',3.0,1); c.rect(0,5,W,1,'stone',.3,1)
# ---- columns -----------------------------------------------------------
PR=[.0,1.0,2.2,2.6,2.0,1.4,.8,.2,-.4,-.9]
def column(x,w=12):
    for i in range(w): c.rect(x+i,5,1,FY-5,'stone',1.7+PR[int(i*len(PR)/w)],1)
    for i in (3,6,9): c.rect(x+i,20,1,FY-38,'stone',1.0+PR[int(i*len(PR)/w)]*.6,1)
    for y,h,e in [(5,3,5),(8,3,3),(11,3,1),(FY-12,3,1),(FY-9,4,3),(FY-5,5,5)]:
        c.rect(x-e,y,w+2*e,h,'stone',2.7,1); c.rect(x-e,y,w+2*e,1,'stone',4.4,1); c.rect(x-e,y+h-1,w+2*e,1,'stone',1.0,1); c.rect(x+w+e-3,y,3,h,'stone',1.2,1)
for x in (6,72,150,262): column(x)
# ---- banners: an open book under a flame, the reader's own arms ------
def banner(x,y,w,h):
    c.rect(x-2,y-2,w+4,2,'gold',3.6,1); c.px(x-3,y-2,'gold',6,1); c.px(x+w+2,y-2,'gold',6,1)
    for i in range(w):
        t=h-(4-abs(i-(w-1)/2)*8/w if False else 0); cut=int(6*(1-abs(i-(w-1)/2)/((w-1)/2)))
        c.rect(x+i,y,1,h-cut,'blood',[2.0,3.0,3.4,2.8,2.2][int(i*5/w)],1)
        c.px(x+i,y+h-cut-1,'gold',4.6,1); c.px(x+i,y+h-cut-2,'gold',3.4,1)
    c.rect(x+1,y,1,h-3,'gold',4,1); c.rect(x+w-2,y,1,h-3,'gold',3.2,1)
    A=["......f.....",".....ff.....",".....fgf....","....fggf....",".....gg.....","............",".gggg..gggg.","gffffggffffg","gffffggffffg","gffffggffffg","gffffggffffg",".gggg..gggg.",".....gg....."]
    ox=x+(w-12)//2; oy=y+14
    for j,r in enumerate(A):
        for i,ch in enumerate(r):
            if ch=='g': c.px(ox+i,oy+j,'gold',5,1)
            if ch=='f': c.px(ox+i,oy+j,'moon',5,1)
banner(30,50,24,52); banner(100,50,24,52)
# ---- dais ---------------------------------------------------------------
TX=210                                    # throne centre
for i,(hw,y) in enumerate([(34,103),(42,109),(50,115)]):
    c.rect(TX-hw,y,2*hw,6,'stone',2.6-i*.1,1); c.rect(TX-hw,y,2*hw,1,'stone',5.2,1); c.rect(TX-hw,y+1,2*hw,1,'stone',3.6,1); c.rect(TX-hw,y+5,2*hw,1,'stone',.7,1); c.rect(TX-hw,y,1,6,'stone',4,1)
# ---- marble floor ---------------------------------------------------------
for y in range(FY,H):
    z=(y-FY+3)/3.2; row=int(math.log(z)*3.4)
    for x in range(W):
        u=(x-150)/(7+(y-FY)*.5); k=(math.floor(u)+row)%2
        c.px(x,y,'sky' if k else 'stone',(1.0 if k else 2.0)+(y-FY)/40,1)
c.rect(0,FY,W,1,'stone',4.4,1); c.rect(0,FY+1,W,1,'stone',.8,1)
# ---- carpet, down the steps and towards us ----------------------------------
def carpet(y,hw,l):
    c.rect(TX-hw,y,2*hw,1,'blood',l,1); c.px(TX-hw+1,y,'gold',4.4,1); c.px(TX+hw-2,y,'gold',3.6,1)
for i,y0 in enumerate((103,109,115)):
    for j in range(6): carpet(y0+j,14+i,4.2 if j==0 else 3.0 if j<5 else 1.6)
for y in range(FY,H): carpet(y,int(17+(y-FY)*.55),3.0-(y-FY)*.012)
# ---- throne ------------------------------------------------------------------
SEAT=92
def thr(x,y,w,h,r,l): c.rect(x,y,w,h,r,l,.8)
B=arch(c,TX-15,38,30,66); Bi=arch(c,TX-11,44,22,50)
c.put(B,'wood',1.8,.8); c.put(edge(B,1,1),'gold',4.6,.8); c.put(edge(B,-1,-1),'gold',2.2,.8); c.put(edge(B,2,2)&~edge(B,1,1),'gold',2.4,.8)
c.put(Bi,'blood',2.4,.8); c.put(edge(Bi,1,1),'blood',.8,.8); c.put(edge(Bi,-1,-1),'blood',3.8,.8)
for yy in range(56,90,7):
    for xx in range(TX-8+((yy//7)%2)*4,TX+9,8): c.px(xx,yy,'gold',5,.8); c.px(xx+1,yy+1,'blood',.8,.8)
for x in (TX-17,TX+13):                      # posts with finials
    thr(x,48,4,56,'gold',3.0); thr(x,48,1,56,'gold',5.2); thr(x+3,48,1,56,'gold',1.4)
    for j,w in enumerate((1,1,2,3,4,4,2)): thr(x+2-w//2-(w==4)*0,41+j,max(1,w),1,'gold',5.4 if j<4 else 3.4)
for j,w in enumerate((1,1,1,3,1,3,5,3)): thr(TX-w//2,29+j,w,1,'gold',5.8 if j<4 else 4)   # crown of the back
thr(TX-16,SEAT,32,4,'blood',4.0); thr(TX-16,SEAT,32,1,'blood',5.4); thr(TX-16,SEAT+4,32,7,'wood',2.4); thr(TX-16,SEAT+4,32,1,'gold',4.4); thr(TX-16,SEAT+10,32,1,'wood',.6)
for x in range(TX-13,TX+13,6): thr(x,SEAT+6,3,3,'gold',3)
for x in (TX-20,TX+16):                      # arms
    thr(x,SEAT-9,5,3,'gold',4.6); thr(x,SEAT-9,5,1,'gold',6.2); thr(x+1,SEAT-6,3,17,'wood',2.6); thr(x+1,SEAT-6,1,17,'gold',3.4); thr(x,SEAT+9,5,2,'gold',3.4)
# ---- standing candelabra ---------------------------------------------------------
CAND=[]
def candelabrum(x,y0):
    c.rect(x,y0,1,FY-y0,'gold',4.4,1); c.rect(x+1,y0,1,FY-y0,'gold',2.4,1); c.rect(x-4,FY-1,10,1,'gold',3,1); c.rect(x-2,FY-3,6,2,'gold',4,1)
    for y in (y0+14,y0+30): c.rect(x-1,y,4,2,'gold',5,1)
    for o,h in ((-7,2),(0,-3),(7,2)):
        c.line(x+o,y0+h+5,x,y0+9,'gold',4,1); c.rect(x+o-1,y0+h+4,4,1,'gold',5.4,1); c.rect(x+o,y0+h,2,4,'moon',5,1); c.rect(x+o+1,y0+h,1,4,'moon',3.4,1); CAND.append((x+o+1,y0+h-1))
candelabrum(64,74); candelabrum(256,78)
# ---- the keyboard he is away from ----------------------------------------------------
KX=116
c.rect(KX,110,38,3,'wood',4.4,1); c.rect(KX,110,38,1,'wood',6,1); c.rect(KX,113,38,1,'wood',1,1)
for x in (KX+3,KX+32): c.rect(x,114,3,8,'wood',3,1); c.rect(x,114,1,8,'wood',4.6,1)
c.rect(KX+6,115,26,2,'wood',1.8,1)
c.rect(KX+5,90,28,19,'moon',2.6,1); c.rect(KX+5,90,28,1,'moon',4.6,1); c.rect(KX+5,90,1,19,'moon',4,1); c.rect(KX+32,90,1,19,'moon',1,1); c.rect(KX+5,107,28,2,'moon',1.4,1); c.rect(KX+12,109,14,1,'moon',1,1)
# ---- name ----------------------------------------------------------------------------
ft=ImageFont.truetype(os.path.join(os.path.dirname(os.path.abspath(__file__)),'fonts','jacquard-24.ttf'),43)
im=Image.new('L',(W,H),0); dr=ImageDraw.Draw(im); dr.fontmode='1'; dr.text((12,6),'order-afk',255,font=ft)
T=np.array(im)>0; ys,xs=np.where(T); TB=(xs.min(),ys.min(),xs.max(),ys.max())
def dil(m):
    o=m.copy()
    for dx,dy in [(1,0),(-1,0),(0,1),(0,-1)]: o|=np.roll(m,(dy,dx),(0,1))
    return o
SIT=[
"..........................kkkkkk......",
"........................kkCCCCCCkk....",
".......................kCCCCCCCLLrk...",
"......................kCCccCCCCCLLrk..",
"......................kCckkkcCCCCLrk..",
"............kkk......kCckHHkkcCCCLrk..",
"...........kPPbkkk...kckHSSHkkcCCLrk..",
"...........kPpPPbkk..kckSkSSskcCCLrk..",
"............kPPpPbk...kkSSSsskcCCLk...",
"............kPpPPbkk..kSSSsskkcCCLk...",
".............kPPpbSSk..kkssYYykCLLrk..",
".............kkPPbSSCkkkYYYyyykCCLLrk.",
"......kkkk....kkbkkCCCCCkyyyzkCCCCLrk.",
".....kGGGGkk....kkkcCCCCCkkkCCCCCCLrk.",
"....kGGGGGGGkk....kccCCCCCCCCCCCCCCrk.",
"....kGGggGGGGGkkk.kcccCCCCCCCCCCCCcrk.",
"...kGGgkkgGGGGGGGkkcccCCCCCCCCCCCCck..",
"...kGGgk.kkggGGGGGGkcccCCCCCCCCCCcck..",
"...kGGgk...kkkggGGGGkccccCCCCCCCcck...",
"...kGggk......kkkggggkkcccccccccckk...",
"...kGggk.........kkkkkkkkkkkkkkkkk....",
"...kGggk..............................",
"..kkkkkk..............................",
"..kTTtkk..............................",
"..kTTtk...............................",
"..kTttk...............................",
".kkTttk...............................",
"kTTTttk...............................",
"kTTttk................................",
"kkkkkk................................"]
RK=dict(k=KO,c=hx('1b1535'),C=hx('2f2553'),L=hx('4b3a7a'),r=hx('dcbf9f'),H=hx('3f2322'),S=hx('f0b586'),s=hx('b06f55'),Y=hx('d24a43'),y=hx('a62433'),z=hx('741526'),P=hx('fffbe8'),p=hx('ebb85a'),b=hx('93582f'),G=hx('2d4761'),g=hx('1c2d42'),T=hx('714127'),t=hx('4f2b1e'))
LAMP=["..kk..",".kGGk.","kGGGGk","kyWWyk","kyWWyk","kyWWyk","kGGGGk",".kkkk."]; LK=dict(k=KO,G=hx('915012'),y=hx('ffdb70'),W=hx('fffbe8'))
FONT3={'a':["...",".##","#.#","###"],'f':[".##",".#.","###",".#."],'k':["#..","#.#","##.","#.#"],'$':[".##","##.",".##","##."]}
RX,RY=TX-22,SEAT-20
motes=[(int(rng.integers(186,246)),int(rng.integers(40,118)),int(rng.integers(0,N))) for _ in range(20)]
stars=[(int(x),int(y),int(rng.integers(0,N))) for x,y in zip(rng.integers(WX,WX+WW,60),rng.integers(WY,WY+50,60)) if win[y,x] and np.hypot(x-MX,y-MY)>MR+4 and c.R[y,x]==RID['sky']][:16]
def bat(rgb,x,y,f): stamp(rgb,int(x),int(y),[["k...k",".k.k.","..k.."],["kk.kk","..k..","....."],["..k..",".kkk.","k...k"]][f%3],{'k':hx('15112c')})
def frame(f):
    k=c.copy(); w=2*math.pi*f/N; fl=FLICK[f%12]
    # moonlight spills over the dais and the floor
    beam=(np.abs((k.X-TX)+(k.Y-FY)*.9)<30+(k.Y-100)*.35)&(k.Y>FY); k.L[beam]+=.8
    for x,y,s in stars:
        t=(f+s)%N; k.px(x,y,'moon' if t<6 else 'sky',[3,5,7,7,5,3][t] if t<6 else 4)
    for i,(x,y) in enumerate(CAND): k.light(x,y,40,1.25+FLICK[(f+i*5)%12]*.6,'warm',thr=.5)
    k.light(TX+30,99,30,1.8+fl*.6,'warm',thr=.5)
    k.light(KX+17,99,30,1.6+(.35 if f%12<7 else 0),'teal' if False else None)
    # reflections on the marble
    for x in range(W):
        if k.R[FY+4,x]!=RID['blood']:
            for j in range(3,20):
                y=FY+j
                if (x+j)%2==0 and k.R[y,x]!=RID['blood']: k.L[y,x]+=max(0,(k.L[FY-j,x]-2.4))*.28
    rgb=k.render(.95)
    # terminal: a prompt, one word, a cursor nobody answers
    sx,sy,sw,sh=KX+8,92,18,13
    for y in range(-1,sh+1):
        for x in range(-1,sw+1): dot(rgb,sx+x,sy+y,KO if y in(-1,sh) or x in(-1,sw) else col('teal',1 if (y%2) else 0))
    for i,ch in enumerate('$'): 
        for j,r in enumerate(FONT3[ch]):
            for q,z in enumerate(r):
                if z=='#': dot(rgb,sx+1+q,sy+2+j,col('teal',5))
    for i,ch in enumerate('afk'):
        for j,r in enumerate(FONT3[ch]):
            for q,z in enumerate(r):
                if z=='#': dot(rgb,sx+6+i*4,sy+2+j,col('teal',7)) if False else dot(rgb,sx+6+i*4+q,sy+2+j,col('teal',7))
    if f%12<7:
        for j in range(4):
            for q in range(2): dot(rgb,sx+1+q,sy+8+j,col('teal',7))
    dot(rgb,KX+29,94,col('blood',5)); 
    for y in (97,99,101): dot(rgb,KX+28,y,KO); dot(rgb,KX+29,y,KO); dot(rgb,KX+30,y,KO)
    for x in range(26):                       # keyboard, pushed to the edge of the table
        for y in range(5):
            e=x in(0,25) or y in(0,4); dot(rgb,KX+6+x,109+y,KO if e else col('moon',5) if y==1 else col('moon',4 if (x+y)%2 else 1))
    # name
    o=dil(T); sh2=np.roll(dil(o),(1,1),(0,1)); rgb[sh2]=col('sky',0); rgb[dil(o)]=col('sky',0); rgb[o]=col('blood',2)
    y0,y1=TB[1],TB[3]; g=(c.Y-y0)/(y1-y0)
    R=np.where(g<.52,RID['gold'],RID['blood']); lev=np.where(g<.52,7.1-g*4.6+(c.bay-.5)*.9,5.9-(g-.52)*6.2+(c.bay-.5)*.9)
    q=np.clip(np.round(lev),0,7).astype(int); rgb[T]=LUT[R,q][T]
    hi=edge(T,1,1)&(g<.9); rgb[hi]=np.where((g<.52)[hi][:,None],col('gold',7),col('blood',7))
    lo=edge(T,-1,-1); rgb[lo]=np.where((g<.52)[lo][:,None],col('gold',3),col('blood',3))
    gx=TB[0]-20+(f-3)*14; gl=T&(np.abs(c.X-gx+(c.Y-y0)*.6)<2.5)
    if f>=3: rgb[gl]=col('moon',7)
    # bats outside the window
    for p,rx,ry,cy in [(0,20,7,34),(9,15,6,44)]:
        a=2*math.pi*(f+p)/N; x,y=216+math.cos(a)*rx,cy+math.sin(2*a)*ry
        bat(rgb,x,y,f+p)
    # scarf over the arm of the throne, down to the first step
    for i in range(27):
        a=i/27; x=RX+32+round(math.sin(a*2.2)*7+math.sin(w-a*4)*a*1.8); y=RY+12+i
        for j in range(-1,4): dot(rgb,x+j,y,KO if j in(-1,3) else col('blood',[5,4,3][j]))
        if i==26:
            for j in range(0,3): dot(rgb,x+j,y+1,KO)
    stamp(rgb,RX,RY,SIT,RK)
    sw_=[0,0,1,1,1,0][f%24//4]                # one foot swings
    if sw_:
        for j in range(22,30):
            row=rgb[RY+j,RX-2:RX+9].copy()
        pass
    if 12<=f<=16:
        h=[(16,5),(15,4),(14,3),(13,3),(12,4)][f-12]
        for j in range(4): dot(rgb,RX+h[0]-j//2,RY+h[1]+j-1,col('moon',7 if j%2 else 5))
    if f in(20,21): dot(rgb,RX+25,RY+7,RK['s'])
    lx,ly=TX+27,95; stamp(rgb,lx,ly,LAMP,LK); dot(rgb,lx+2,ly-1,LK['G']); dot(rgb,lx+3,ly-1,LK['G']); dot(rgb,lx+(2 if f%4<2 else 3),ly+3,LK['y'])
    for i,(x,y) in enumerate(CAND): flame(rgb,x,y,f+i*2)
    for x,y,s in motes:
        t=(f+s)%N
        if t<16: dot(rgb,x-t//4,y+t//4,col('moon',5 if 3<t<12 else 3))
    return rgb
