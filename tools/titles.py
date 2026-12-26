"""Headings and the language switch, set in Goudy Text and saved as SVG outlines.

GitHub does not load fonts in a README, so each line is a picture. Every line comes
in two inks: one for the light theme, one (-koyu) for the dark theme."""
import os
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from px import LUT,RID

FONT=os.path.join(os.path.dirname(os.path.abspath(__file__)),'fonts','goudy-text.otf')
hexa=lambda r,l:'#%02x%02x%02x'%tuple(LUT[RID[r],l])
INK={'':(hexa('stone',1),hexa('blood',4)),'-koyu':(hexa('moon',5),hexa('blood',6))}   # room, project

ROOMS=[('kutuphane','Kütüphane','Library','Farabi'),('sapel','Şapel','Chapel','Prosona'),
       ('kolezyum','Kolezyum','Colosseum','Etona'),('saat-kulesi','Saat Kulesi','Clock Tower','Wrenvox'),
       ('yeralti','Yeraltı Mağaraları','Underground Caverns','bt-gps-deck'),('envanter','Envanter','Inventory',None)]
LINES={}
for name,tr,en,project in ROOMS:
    for lang,room in (('tr',tr),('en',en)):
        LINES[f'{name}-{lang}']=(46,[(room+(': ' if project else ''),0)]+([(project,1)] if project else []))
for name,word in (('dil-turkce','Türkçe'),('dil-english','English')):
    LINES[name]=(30,[(word,0)]); LINES[name+'-link']=(30,[(word,1)])
LINES['dil-cizgi']=(30,[('|',0)])

def draw(size,parts,ink,font,glyphs,cmap):
    k=size/1000; x=2.0; base=round(size*.86); out=''
    for text,which in parts:
        pen=SVGPathPen(glyphs,ntos=lambda v:f'{v:.2f}'.rstrip('0').rstrip('.'))
        for ch in text:
            g=cmap[ord(ch)]; glyphs[g].draw(TransformPen(pen,(k,0,0,-k,x,base))); x+=font['hmtx'][g][0]*k
        out+=f'<path fill="{ink[which]}" d="{pen.getCommands()}"/>'
    w,h=round(x+2),round(size*1.16)
    return w,h,f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">{out}</svg>\n'

def build(out):
    font=TTFont(FONT); glyphs=font.getGlyphSet(); cmap=font.getBestCmap(); sizes={}
    os.makedirs(f'{out}/yazi',exist_ok=True)
    for name,(size,parts) in LINES.items():
        for theme,ink in INK.items():
            w,h,svg=draw(size,parts,ink,font,glyphs,cmap); sizes[name]=(w,h)
            with open(f'{out}/yazi/{name}{theme}.svg','w') as f: f.write(svg)
    return sizes
