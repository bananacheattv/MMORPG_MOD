#!/usr/bin/env python3
"""Génère les icônes pixel art 16x16 des onglets du menu : src/main/resources/assets/mmorpg/textures/gui/tabs/<onglet>.png
Usage : python3 tools/gen_tab_icons.py [--preview planche.png]"""
import sys, os
from PIL import Image
O=(27,22,38,255); G=(227,182,91,255); L=(245,223,160,255); D=(150,110,45,255)
B=(96,150,230,255); R=(210,80,70,255); N=(90,190,120,255); W=(235,232,225,255); P=(170,110,220,255); K=(70,60,85,255)
def new(): return Image.new("RGBA",(16,16),(0,0,0,0))
def px(im,pts,c):
    for x,y in pts:
        if 0<=x<16 and 0<=y<16: im.putpixel((x,y),c)
def rect(im,x0,y0,x1,y1,c): px(im,[(x,y) for x in range(x0,x1+1) for y in range(y0,y1+1)],c)
def disc(im,cx,cy,r,c): px(im,[(x,y) for x in range(16) for y in range(16) if (x-cx)**2+(y-cy)**2<=r*r],c)
def line(im,x0,y0,x1,y1,c):
    n=max(abs(x1-x0),abs(y1-y0),1)
    px(im,[(round(x0+(x1-x0)*i/n),round(y0+(y1-y0)*i/n)) for i in range(n+1)],c)
def outline(im):
    src=im.copy()
    for x in range(16):
        for y in range(16):
            if src.getpixel((x,y))[3]==0:
                for dx,dy in((1,0),(-1,0),(0,1),(0,-1)):
                    nx,ny=x+dx,y+dy
                    if 0<=nx<16 and 0<=ny<16 and src.getpixel((nx,ny))[3]>0: im.putpixel((x,y),O);break
    return im
def person():
    im=new(); disc(im,8,5,3,G); rect(im,6,4,10,5,L); disc(im,8,5,2,L); px(im,[(7,5),(9,5)],O)
    px(im,[(x,y) for y in range(10,14) for x in range(3,13) if (x-7.5)**2/30+(y-14)**2/16<=1],G); return im
def creatif():
    im=new(); rect(im,3,5,12,13,G); rect(im,3,5,12,6,L); rect(im,10,7,12,13,D); line(im,3,5,8,2,L);line(im,8,2,13,5,L);rect(im,5,3,10,4,L);return im
def competences():
    im=new(); line(im,8,1,8,14,G);line(im,1,8,14,8,G); rect(im,6,6,9,9,L); line(im,4,4,11,11,D); line(im,11,4,4,11,D); rect(im,7,7,8,8,W); return im
def quetes():
    im=new(); rect(im,4,2,11,13,L); rect(im,4,2,11,3,G); rect(im,4,12,11,13,G); rect(im,7,5,8,8,R); rect(im,7,10,8,10,R); return im
def groupe():
    im=new(); disc(im,5,5,2,B); disc(im,11,5,2,N); rect(im,2,9,8,13,B); rect(im,8,9,14,13,N); disc(im,8,7,2,G); rect(im,5,10,11,13,G); return im
def guilde():
    im=new(); rect(im,3,2,12,10,R); px(im,[(x,y) for y in range(11,14) for x in range(3,13) if abs(x-7.5)<= (14-y)*1.6],R)
    rect(im,3,2,12,3,G); rect(im,7,5,8,11,L); rect(im,5,7,10,8,L); return im
def arene():
    im=new(); line(im,3,13,12,3,W); line(im,4,13,13,3,L); line(im,12,13,3,3,W); line(im,11,13,2,3,L); rect(im,2,12,5,13,D); rect(im,10,12,13,13,D); return im
def familiers():
    im=new(); disc(im,4,6,1,G); disc(im,7,4,1,G); disc(im,10,4,1,G); disc(im,13,6,1,G)
    disc(im,8,10,3,G); rect(im,5,10,11,12,G); rect(im,7,9,9,10,L); return im
def montures():
    im=new()
    for y in range(2,14):
        for x in range(2,14):
            d=((x-7.5)**2+(y-8.5)**2)**.5
            if 3.2<=d<=6.2 and not (y<6 and 6<=x<=9): im.putpixel((x,y),G)
    rect(im,2,2,4,5,L); rect(im,11,2,13,5,L); px(im,[(3,8),(12,8),(4,11),(11,11)],O);return im
def cosmetiques():
    im=new(); px(im,[(x,y) for y in range(2,14) for x in range(16) if abs(x-7.5)+abs(y-8)*0.9<=6],P)
    px(im,[(x,y) for y in range(2,6) for x in range(16) if abs(x-7.5)+abs(y-8)*0.9<=6],L); line(im,5,6,7,4,W); return im
def bestiaire():
    im=new(); disc(im,8,7,5,W); rect(im,5,10,10,13,W); rect(im,5,6,6,8,O); rect(im,9,6,10,8,O); px(im,[(7,10),(8,10),(7,13),(9,13)],O); rect(im,7,9,8,9,K); return im
def talents():
    im=new(); line(im,8,13,8,7,D); line(im,8,7,3,3,D); line(im,8,7,13,3,D)
    for cx,cy,c in((8,12,G),(3,3,N),(13,3,N),(8,6,L)): disc(im,cx,cy,2,c)
    return im
def metiers():
    im=new(); rect(im,3,2,12,6,K); rect(im,3,2,12,3,W); rect(im,7,6,8,12,D); rect(im,4,12,11,13,G); line(im,10,7,13,13,D); return im
def succes():
    im=new(); rect(im,4,2,11,7,G); px(im,[(x,y) for y in range(7,9) for x in range(5,11)],G); rect(im,4,2,5,6,L)
    line(im,3,3,3,5,D);line(im,12,3,12,5,D); rect(im,7,9,8,11,D); rect(im,5,12,10,13,G); return im
def journal():
    im=new(); rect(im,2,3,13,12,R); rect(im,3,4,12,11,L); rect(im,7,3,8,12,D); px(im,[(4,6),(5,6),(4,8),(5,8),(10,6),(11,6),(10,8),(11,8)],K); return im
def boutique():
    im=new(); disc(im,8,9,5,D); rect(im,5,8,10,13,D); rect(im,6,3,9,5,G); rect(im,7,4,8,5,O); disc(im,8,10,3,G); rect(im,7,8,8,12,L); return im
def wiki():
    im=new(); disc(im,8,8,6,B); disc(im,8,8,4,(60,100,180,255)); rect(im,6,5,9,6,W); rect(im,9,6,10,8,W); rect(im,7,8,8,9,W); rect(im,7,11,8,11,W); return im
def amis():
    im=new()
    for y in range(16):
        for x in range(16):
            u=(x-7.5)/5.2; v=-(y-7)/5.2
            if (u*u+v*v-1)**3-u*u*v**3<=0: im.putpixel((x,y),R)
    rect(im,4,4,5,5,(240,140,130,255)); return im
ICONS=dict(personnage=person,creatif=creatif,competences=competences,quetes=quetes,groupe=groupe,guilde=guilde,arene=arene,familiers=familiers,
    montures=montures,cosmetiques=cosmetiques,bestiaire=bestiaire,talents=talents,metiers=metiers,succes=succes,journal=journal,boutique=boutique,wiki=wiki,amis=amis)
if __name__=="__main__":
    root=os.path.join(os.path.dirname(os.path.abspath(__file__)),"..","src/main/resources/assets/mmorpg/textures/gui/tabs")
    os.makedirs(root,exist_ok=True); sheet=Image.new("RGBA",(len(ICONS)*18*4,18*4),(40,34,55,255))
    for i,(n,f) in enumerate(ICONS.items()):
        im=outline(f()); im.save(os.path.join(root,n+".png"))
        sheet.paste(im.resize((64,64),Image.NEAREST),(i*72+4,4),im.resize((64,64),Image.NEAREST))
    if "--preview" in sys.argv: sheet.save(sys.argv[sys.argv.index("--preview")+1])
