"""Draws every picture on the profile page.

    pip install pillow numpy fonttools
    python3 tools/build.py            # all of them, into assets/
    python3 tools/build.py saat-kulesi  # just one
"""
import os,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import rooms,castle,depths,throne,items,titles
from px import save

OUT=os.environ.get('OUT') or os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','assets')

def library():
    rooms.H=84
    return rooms.farabi(),24,0
def room(fn,start=0):
    return lambda: (*fn(),start)          # start: which frame the loop opens on

SCENES={
    'taht-odasi': lambda: (throne.frame,throne.N,0),
    'kutuphane': library,
    'sapel': room(castle.chapel),
    'kolezyum': room(castle.colosseum,6),  # open on the duel, not on static
    'saat-kulesi': room(depths.tower),
    'yeralti': room(depths.caverns),
}
want=sys.argv[1:] or [*SCENES,'items','yazi']
for name in want:
    if name=='items': items.build(OUT)
    elif name=='yazi': titles.build(OUT)
    else:
        frame,n,start=SCENES[name]()
        save([frame((f+start)%n) for f in range(n)],f'{OUT}/{name}.gif')
    print(name)
