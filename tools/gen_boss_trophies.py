#!/usr/bin/env python3
"""Génère les 10 trophées 3D de gardiens (hall de guilde) : modèles items + textures palette.
Sorties : assets/mmorpg/{items,models/item,textures/item}/trophee_boss_N.*"""
import json, os
from PIL import Image
R = os.path.join(os.path.dirname(__file__), '..', 'src/main/resources/assets/mmorpg')
COLORS = [0x77BD53,0x45DFA4,0x68CFFF,0x4DE3DB,0xFFB540,0xCE88FF,0xC7A380,0xA66BFF,0xFF697F,0xFFD66B]
def mix(c, f):
    r,g,b=(c>>16)&255,(c>>8)&255,c&255
    if f<1: return (int(r*f),int(g*f),int(b*f))
    f-=1; return (int(r+(255-r)*f),int(g+(255-g)*f),int(b+(255-b)*f))
def palette(c):
    return [(92,92,102),(52,52,62),(235,190,70),mix(c,1),mix(c,.6),mix(c,1.4),(245,245,240),(15,12,20),mix(c,1.7),(160,40,40),(120,85,50),(200,200,205)]
P,PD,GO,B,BD,BL,WH,BK,GL,RD,WOOD,BONE=range(12)
class M:
    def __init__(s): s.e=[]
    def b(s,x1,y1,z1,x2,y2,z2,sw):
        u=[(sw%4)*4,(sw//4)*4]; uv=[u[0],u[1],u[0]+4,u[1]+4]
        s.e.append({"from":[x1,y1,z1],"to":[x2,y2,z2],"faces":{f:{"uv":uv,"texture":"#0"} for f in("north","south","east","west","up","down")}})
    def sym(s,x1,y1,z1,x2,y2,z2,sw):  # miroir gauche/droite autour de x=8
        s.b(x1,y1,z1,x2,y2,z2,sw); s.b(16-x2,y1,z1,16-x1,y2,z2,sw)
def base(m):
    m.b(2,0,2,14,2,14,PD); m.b(3,2,3,13,3,13,P); m.b(5,3,2.5,11,3.8,3.2,GO)
def eyes(m,y,z,sw=GL,x=5.6):
    m.sym(x,y,z,x+1.6,y+1.6,z+.4,sw)
# Visage = face vers le NORD (z bas). Tous les crânes sont vus de face.
def t0(m):  # scarabée cuirassé
    m.b(4.5,3,5,11.5,10,12,B); m.b(5,10,5.5,11,11.5,11.5,BD); m.b(7.4,11.5,7,8.6,15.5,8.6,BL)
    m.sym(4,4,3,6,6.5,5,BD); m.sym(5,7,4.6,7,9,5,GL); m.b(4,5.5,6,5,9,11,BL); m.b(11,5.5,6,12,9,11,BL)
def t1(m):  # mante : triangle + faux
    m.b(5.5,3,6,10.5,5,10,BD); m.b(5,5,5,11,11,10,B); m.sym(5.3,7.5,4.6,7.3,9.5,5,GL)
    m.sym(3,6,5,5,14,6.5,BL); m.sym(1.5,11,4,3.5,15,6,BL); m.sym(6.4,3,4.2,7.4,6,5,BD); m.b(7.4,11,6,8.6,15,8,BD)
def t2(m):  # raie céleste
    m.b(4,5,5,12,8,11,B); m.b(1,6,5.5,4,7.5,10.5,BL); m.b(12,6,5.5,15,7.5,10.5,BL); m.b(6,8,6,10,10,10,BD)
    m.sym(5,6,4.6,6.5,7.5,5,GL); m.b(7,3,6,9,5,12,BD); m.b(7.5,10,7,8.5,14,8,GL); m.b(6.5,13.5,6.5,9.5,15,9.5,GL)
def t3(m):  # hydre à trois têtes
    for x,h in((3.5,9),(7,12),(10.5,9)):
        m.b(x,3,6,x+2,h,8,B); m.b(x-.8,h,5,x+2.8,h+3,9,BD); m.b(x-.3,h+1,4.6,x+.7,h+1.9,5,GL); m.b(x+1.3,h+1,4.6,x+2.3,h+1.9,5,GL); m.b(x,h-.5,4.4,x+2,h+.2,5,WH)
def t4(m):  # mille-pattes
    for i,(x,y) in enumerate(((6,3),(5,5.5),(4.5,8),(5.2,10.5),(6.3,12.5))):
        m.b(x,y,5,16-x,y+2.4,10,B if i%2==0 else BD)
    m.b(5.8,12.5,4,10.2,15.5,8,BD); m.sym(5.4,13.5,3.5,6.9,14.5,4,GL); m.sym(4.2,12,3,5.8,14,5,BL)
def t5(m):  # méduse
    m.b(4,8,4,12,13,12,B); m.b(5,13,5,11,14.5,11,BL); m.b(6,12,3.6,7.5,12.8,4,GL); m.b(8.5,12,3.6,10,12.8,4,GL)
    for x in(4.5,6.5,8.5,10.5):m.b(x,3,5,x+1,8,6,GL if x in(6.5,10.5) else BD); m.b(x+.5,3,9,x+1.5,8,10,BD)
def t6(m):  # crabe bastion
    m.b(4.5,3,5,11.5,8,11,B); m.b(5.5,8,6,10.5,9.5,10,BD); m.sym(5.5,9.5,5.5,6.5,12,6.5,WH); m.sym(5.7,10.3,5.2,6.3,11.2,5.5,BK)
    m.sym(1,5,2,4.5,9,5.5,BL); m.sym(1,9,2,3,11,5.5,BL); m.sym(2.2,3,4,3.2,5,5,BD)
def t7(m):  # papillon éclipse
    m.b(7,3,6.5,9,12,9.5,BD); m.b(7.2,12,5.5,8.8,14,8,B); m.sym(3,8,7,7,15,8,B); m.sym(1,3.5,7,7,8,8,BL)
    m.sym(4,10,6.8,5.5,11.5,7,GL); m.sym(7.4,13.5,5.2,7.8,15.5,5.6,BK)
def t8(m):  # serpent dressé
    m.b(5,3,5,11,6,11,BD); m.b(6,6,6,10,9,10,B); m.b(6.5,9,5.5,9.5,12,9.5,B); m.b(5.5,12,4,10.5,15,9,BL)
    m.sym(5.9,13.2,3.6,7.1,14.2,4,GL); m.b(7.6,11,3.4,8.4,12.4,4,RD); m.b(7.2,12.4,3.4,7.6,13.2,3.8,RD); m.b(8.4,12.4,3.4,8.8,13.2,3.8,RD)
    m.b(4,14.5,4.5,12,15.2,9,GO)
def t9(m):  # œil de l'arbre-monde
    m.b(3.5,3,5,12.5,4,11,WOOD); m.b(3,4,5,5,13,11,WOOD); m.b(11,4,5,13,13,11,WOOD); m.b(3.5,13,5,12.5,14.5,11,WOOD)
    m.b(5,5,6,11,12,10,GO); m.b(6,6,5.6,10,11,6,WH); m.b(7,7.2,5.2,9,9.8,5.6,GL); m.b(7.5,7.9,4.8,8.5,9,5.2,BK)
    m.b(7.3,14.5,6,8.7,16,8,GL)
FUNCS=[t0,t1,t2,t3,t4,t5,t6,t7,t8,t9]
for i,f in enumerate(FUNCS):
    m=M(); base(m); f(m)
    model={"textures":{"0":f"mmorpg:item/trophee_boss_{i}","particle":f"mmorpg:item/trophee_boss_{i}"},"elements":m.e,
           "display":{"gui":{"rotation":[25,-35,0],"scale":[.85,.85,.85],"translation":[0,-1,0]},
                      "fixed":{"rotation":[0,180,0],"scale":[1,1,1],"translation":[0,0,0]},
                      "ground":{"scale":[.5,.5,.5]},"firstperson_righthand":{"scale":[.5,.5,.5]}}}
    img=Image.new("RGBA",(16,16)); pal=palette(COLORS[i])
    for s,c in enumerate(pal):
        for x in range(4):
            for y in range(4): img.putpixel(((s%4)*4+x,(s//4)*4+y),c+(255,))
    for d in("items","models/item","textures/item"): os.makedirs(f"{R}/{d}",exist_ok=True)
    json.dump(model,open(f"{R}/models/item/trophee_boss_{i}.json","w"),indent=1)
    json.dump({"model":{"type":"minecraft:model","model":f"mmorpg:item/trophee_boss_{i}"}},open(f"{R}/items/trophee_boss_{i}.json","w"),indent=2)
    img.save(f"{R}/textures/item/trophee_boss_{i}.png")
print("ok")
