#!/usr/bin/env python3
"""Replace les PNJ de quetes du monde ouvert (world_npcs.json) sur la vraie carte Aeloria 1600x1600 (maps/openworld-1600) :
lit blocks.npy du dossier de generation, ne garde que des cases de sol naturel plat, hors batiments et eau, atteignables a pied depuis l'arrivee,
espacees d'au moins 12 blocs, regroupees par lieu (village, halte, monument) selon la region de la quete. Deterministe.
Usage : python tools/openworld_map/place_npcs.py --out DOSSIER_DE_GENERATION   (necessite numpy)"""
import random,math,collections,argparse
from collections import deque
import numpy as np,re
import pathlib,json,sys
ROOT=pathlib.Path(__file__).resolve().parents[2]
ap=argparse.ArgumentParser();ap.add_argument('--out',required=True,help='dossier de generation (blocks.npy, map.json)');args=ap.parse_args()
OUT=pathlib.Path(args.out)
A=np.load(OUT/'blocks.npy',mmap_mode='r')
mm=json.load(open(OUT/'map.json',encoding='utf-8'));PAL=[re.sub(r'\[.*','',n) for n in mm['palette']]
S=A.shape[1];OX=S//2
ignore=np.array([n.split(':')[1].endswith(('air','leaves','grass','fern','flower','bush','vine','mushroom','roots','rose','tulip','dandelion','poppy','cornflower','lily_of_the_valley','_stem','sapling','sweet_berry_bush','torch','sign','banner','sugar_cane','kelp','seagrass')) or n.split(':')[1] in('short_grass','tall_grass','large_fern','dead_bush','cave_air','void_air','light','moss_carpet','pink_petals','snow','lily_pad','azure_bluet','oxeye_daisy') for n in PAL])
H=np.full((S,S),-999,dtype=np.int16);TOP=np.zeros((S,S),np.uint16);done=np.zeros((S,S),bool)
for iy in range(A.shape[0]-1,-1,-1):
    layer=np.asarray(A[iy]);mk=(~done)&~ignore[layer]
    H[mk]=iy-64;TOP[mk]=layer[mk];done|=mk
names=np.array([n.split(':')[1] for n in PAL],dtype=object)
sb=names[TOP]
m=mm
def idx(x,z): return z+OX,x+OX
NAT={'grass_block','coarse_dirt','gravel','podzol','red_sand','snow_block','end_stone','purple_terracotta','mud','dirt','stone','red_sandstone','moss_block','sand','blackstone','packed_ice','andesite','cobbled_deepslate'}
PAVE={'stone_bricks','cobblestone','smooth_sandstone','mossy_stone_bricks','polished_blackstone_bricks','polished_deepslate','smooth_stone'}
good=np.isin(sb,list(NAT))|np.isin(sb,list(PAVE))
# footprints
bad=np.zeros((S,S),bool)
for p in m['pois']:
    if p['kind']=='bâtiment' or p['kind']=='étal':
        sx,_,sz=p.get('size',[5,0,5]); hx,hz=sx//2+3,sz//2+3
        x0,x1,z0,z1=max(p['x']-hx,-OX),min(p['x']+hx,OX-1),max(p['z']-hz,-OX),min(p['z']+hz,OX-1)
        bad[z0+OX:z1+OX+1,x0+OX:x1+OX+1]=True
for p in m['pois']:
    if p['kind'] in('monument','pont','grotte','site naturel'):
        r={'monument':14,'pont':6,'grotte':5,'site naturel':10}[p['kind']]
        # not used as bad: monuments are walkable ground outside; only exclude their core
        pass
# local flatness
from numpy.lib.stride_tricks import sliding_window_view as sw
Hp=np.pad(H,2,mode='edge').astype(int)
w=sw(Hp,(5,5)); rng=w.max((2,3))-w.min((2,3))
pave_flat=np.isin(sb,list(PAVE))&(rng<=1)
ok=(np.isin(sb,list(NAT))&(rng<=2))|pave_flat
ok&=~bad
ok[:12,:]=ok[-12:,:]=False; ok[:,:12]=ok[:,-12:]=False
path=(sb=='dirt_path')
print('ok cells',ok.sum(),'of',ok.size)
walk=~np.isin(sb,['water','lava','ice','blue_ice'])&(H>-900)
walk&=~np.array([str(n).endswith('_log') for n in names])[TOP]
def comp(start):
    seen=np.zeros_like(ok); q=deque([start]); seen[start]=True
    while q:
        a,b=q.popleft()
        for da,db in((1,0),(-1,0),(0,1),(0,-1)):
            c,d=a+da,b+db
            if 0<=c<S and 0<=d<S and not seen[c,d] and (walk[c,d]) and abs(int(H[c,d])-int(H[a,b]))<=1:
                seen[c,d]=True;q.append((c,d))
    return seen
def nearest_ok(x,z):
    for r in range(0,80):
        best=None
        for dz in range(-r,r+1):
            for dx in range(-r,r+1):
                if max(abs(dx),abs(dz))!=r:continue
                a,b=idx(x+dx,z+dz)
                if 0<=a<S and 0<=b<S and ok[a,b]: return a,b
    return None
SITES={ # region -> [(site name, cx,cz, count)]
"Valdhéris et les Contreforts":[("Aéloria",0,0,3)],
"Bois de Murmurelle":[("Clairbois",-460,90,3),("Cercle des druides",-260,260,3),("Pont des pèlerins",-230,40,3)],
"Marais de Fangeterre":[("Brumevert",-490,440,3),("Tour des Roseaux",-680,310,3)],
"Mines de Creuse-Braise":[("Entrée des mines boréales",-630,-300,3)],
"Marches du Rempart":[("Refuge des cols",-160,-320,3)],
"Plaines de Cendrelune":[("Porte des Dunes",280,-190,3)],
"Ruines de Haute-Cadette":[("Camp des Veilleurs",220,310,3),("Ruines de la Veille astrale",320,400,3)],
"Désert de Verre":[("Sahr-Éclat",420,-350,3)],
"Vallée de Refuge-Bas":[("Astréon",520,290,3)],
"Terres du Fort de la Brisure":[("Tour du Vent de cuivre",690,-380,3)],
"Pics d'Hivernoir":[("Boréalis",-400,-370,3)],
"Forêt Pétrifiée":[("Arbre-sanctuaire de Sylveronce",-630,-10,3)],
"Abysses de Sombrelac":[("Phare du Glacier",-210,-640,3)],
"Faille des Murmures":[("Éclat du Zénith",660,130,3)],
"Marches Renégates":[("Moulin des Brumes",-330,650,3)],
"Lisières du Cratère":[("Caldeira du Brasier ancien",530,-620,3)],
"Forge de Malvorn":[("Fonderie des Cendres",280,-630,3)],
"Nécropole d'Aelis":[("Abbaye des Veilleurs",110,610,3)],
"Entre-Monde":[("Observatoire des Constellations",560,646,3)],
"Cœur de la Brisure":[("Temple du Soleil brisé",600,-38,3)],
}
random.seed(161126)
MAIN=comp(nearest_ok(0,0))&ok
print('main',MAIN.sum())
placed=[]  # (x,z,region,site)
res={}
for reg,sites in SITES.items():
    res[reg]=[]
    for name,cx,cz,n in sites:
        cc=MAIN
        for D in (26,22,18,16):
            pts=[]
            for R in (30,45,60,80,100,130,170):
                za,xa=max(0,cz+OX-R),max(0,cx+OX-R);win=cc[za:cz+OX+R+1,xa:cx+OX+R+1]
                cand=[(a+za,b+xa) for a,b in zip(*np.nonzero(win)) if 5<=math.hypot(b+xa-OX-cx,a+za-OX-cz)<=R]
                random.shuffle(cand)
                # prefer cells near a path
                cand.sort(key=lambda c:(0 if path[max(c[0]-3,0):c[0]+4,max(c[1]-3,0):c[1]+4].any() else 1)+random.random()*0.9)
                pts=[]
                for a,b in cand:
                    x,z=b-OX,a-OX
                    if all(math.hypot(x-px,z-pz)>=D for px,pz,_,_ in placed) and all(math.hypot(x-p[0],z-p[1])>=D for p in pts):
                        pts.append((x,z))
                        if len(pts)==n:break
                if len(pts)==n:break
            if len(pts)==n:break
        assert len(pts)==n,(name,len(pts),n,len(cand))
        print(reg,name,n,'D',D,'R',R, 'surf',collections.Counter(sb[z+OX,x+OX] for x,z in pts).most_common(3))
        for x,z in pts:
            placed.append((x,z,reg,name)); res[reg].append((x,z,int(H[z+OX,x+OX])))

# --- ecriture dans world_npcs.json : 3 PNJ par lieu, chacun porte plusieurs quetes (ordre de niveau conserve)
f=ROOT/"src/main/resources/data/mmorpg/lore/world_npcs.json"
d=json.load(open(f,encoding="utf-8"))
lore={q["id"]:q for q in json.load(open(ROOT/"src/main/resources/data/mmorpg/lore/lore_quests.json",encoding="utf-8"))}
# reserve complete : un PNJ par quete (reprend les PNJ regroupes d'une execution precedente)
pool=[]
for n in d["npcs"]:
    if n["dim"]!="openworld": continue
    n=dict(n); n.pop("quests",None); pool.append(n)
for n in d.get("retired",[]): pool.append(dict(n))
by_region=collections.defaultdict(list)
for n in pool: by_region[n["region"]].append(n)
anchors={reg:[sites[0][1],sites[0][2]] for reg,sites in SITES.items()}
out=[n for n in d["npcs"] if n["dim"]!="openworld"]; retired=[]
for reg,lst in by_region.items():
    lst.sort(key=lambda n:(lore[n["quest"]]["level"],n["quest"]))
    pts=res[reg]; m=len(pts); k,r=divmod(len(lst),m); i=0
    for g,(x,z,_) in enumerate(pts):
        size=k+(1 if g<r else 0); grp=lst[i:i+size]; i+=size
        rep=dict(grp[0]); rep["quests"]=[n["quest"] for n in grp]
        rep["dx"]=int(x-anchors[reg][0]); rep["dz"]=int(z-anchors[reg][1])
        out.append(rep)
        for n in grp[1:]:
            c=dict(n); c.pop("dx",None); c.pop("dz",None); retired.append(c)
json.dump({"regions":anchors,"npcs":out,"retired":retired},open(f,"w",encoding="utf-8"),ensure_ascii=False,indent=1)
print("ecrit",f,len([n for n in out if n["dim"]=="openworld"]),"PNJ,",len(retired),"regroupes")
