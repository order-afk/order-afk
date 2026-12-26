from px import *
K=hx('07060f')
def P(**k): return {'k':K,**{a:col(*b) for a,b in k.items()}}
I={
'kirbac':([".....kkkkkk.....","...kkLLLLMMkk...","..kLLMkkkkMMMk..",".kLMkk....kkMMk.",".kLk..kkkk..kMk.","kLMk.kLLMMk.kMMk","kLk.kLMkkMMk.kMk","kMk.kLk..kMk.kMk","kMMk.kk..kMk.kMk",".kMMkk..kMMkkMMk","..kMMMkkMMkkMMk.","...kkMMMMkkGGk..",".....kkkk.kGgk..",".........kBbk...","........kBbk....","........kkk....."],
  P(L=('wood',6),M=('wood',4),G=('gold',6),g=('gold',4),B=('blood',4),b=('blood',2))),
'hancer':(["................","............kkk.","..........kkWSk.",".........kWWSsk.","........kWWSsk..",".......kWWSsk...","..kk..kWWSsk....",".kGGkkWWSsk.....",".kgGGkWSsk......","..kgGGksk.......","...kgGGk........","..kRkgGGk.......",".kRrk.kgGk......","kRrk...kk.......","kGgk............",".kk............."],
  P(W=('steel',7),S=('steel',6),s=('steel',4),G=('gold',6),g=('gold',4),R=('blood',5),r=('blood',3))),
'hac':(["......kkkk......","....kkGGGgkk....","....kGGWGggk....",".....kkGgkk.....","..k...kGgk...k..",".kGkkkkGgkkkkGk.","kGGGGGkCckGGGGgk","kGWGGGCWcCGGGWgk","kGggggkcckggggGk",".kgkkkkGgkkkkgk.","..k...kGgk...k..","......kGgk......","......kGgk......",".....kkGgkk.....","....kGGWGggk....","....kkkkkkkk...."],
  P(G=('gold',6),g=('gold',3),W=('gold',7),C=('blood',5),c=('blood',3))),
'pelerin':([".....kkkkkk.....","....kWLLCCck....","...kWLCCCCCck...","..kWLkkkkkkCck..","..kLCkddddkCck..","..kLCkddddkCck..","..kkYYkddkYyykk.",".kWkYYYYYYyykck.",".kWLkkYGGykkCck.","kWLCCkkggkkCCCck","kWLCckmnmnkcCCck","kLCckmmnmmnkcCck","kLCckmnmmnmkcCck","kLCckmnmmnmkcCck","kGGGkkkkkkkkGGgk",".kkk........kkk."],
  P(W=('sky',7),L=('sky',6),C=('sky',5),c=('sky',4),d=('sky',0),m=('sky',2),n=('sky',3),Y=('blood',5),y=('blood',4),G=('gold',5),g=('gold',4))),
'buyu-kitabi':(["..kkkkkkkkkkkk..",".kVVVVVVVVVVVvk.",".kGGVVVVVVVGGvk.",".kGVVVVFVVVVGvPk",".kVVVVFFVVVVVvPk",".kVVVVFWFVVVVvpk",".kVVVFWWFVVVkkkk",".kVVVFWWFVVVkGgk",".kVVVVFFVVVVkkkk",".kVVVVVVVVVVVvPk",".kGVVVVVVVVVGvpk",".kGGVVVVVVVGGvPk",".kvvvvvvvvvvvvk.",".kPpPpPpPpPpPpk.",".kvvvvvvvvvvvvk.","..kkkkkkkkkkkk.."],
  P(V=('sky',4),v=('sky',2),G=('gold',5),g=('gold',3),F=('gold',5),W=('gold',7),P=('moon',6),p=('moon',4))),
}
S=20
def slot():
    a=np.zeros((S,S,4),np.uint8); a[...,3]=255
    for y in range(S):
        for x in range(S):
            l=.6+(1-np.hypot(x-9.5,y-8)/14)*1.9; q=int(np.clip(np.floor(l+(B4[y%4,x%4]-.5)*.9+.5),0,3)); a[y,x,:3]=col('sky',q)
    g=lambda l:col('gold',l)
    for i in range(S):
        a[0,i,:3]=a[S-1,i,:3]=a[i,0,:3]=a[i,S-1,:3]=K
        if 0<i<S-1: a[1,i,:3]=g(4); a[i,1,:3]=g(4); a[S-2,i,:3]=g(2); a[i,S-2,:3]=g(2)
    for x,y in ((0,0),(S-1,0),(0,S-1),(S-1,S-1)): a[y,x,3]=0
    for x,y in ((1,1),(S-2,1),(1,S-2),(S-2,S-2)): a[y,x,:3]=g(6)
    return a
def build(out):
    for name in ('kirbac','hancer','hac','pelerin','buyu-kitabi'):
        rows,key=I[name]; a=slot()
        for j,r in enumerate(rows):
            for i,c in enumerate(r):
                if c!='.': a[2+j,2+i,:3]=key[c]
        Image.fromarray(np.kron(a,np.ones((6,6,1),np.uint8)),'RGBA').save(f'{out}/{name}.png')
