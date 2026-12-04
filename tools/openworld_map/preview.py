"""Cartographic previews sampled from the produced voxels, never concept illustrations."""
import argparse,json,zipfile,io,math
from pathlib import Path
import numpy as np
from PIL import Image,ImageDraw,ImageFont

def colors(palette,jar):
    z=zipfile.ZipFile(jar);files=set(z.namelist());out=[]
    overrides={'water':(40,101,143),'lava':(244,102,22),'grass_block':(102,143,60),'dirt_path':(153,127,76),
        'oak_leaves':(70,113,43),'birch_leaves':(100,139,57),'spruce_leaves':(48,86,71),'mangrove_leaves':(86,115,43),
        'dark_oak_leaves':(65,96,41),'flowering_azalea_leaves':(122,131,89),'red_sand':(178,99,53),'snow':(227,237,242)}
    aliases={'chain':'iron_chain','lantern':'lantern','end_rod':'end_rod','ice':'ice','short_grass':'short_grass','snow_block':'snow',
             'smooth_sandstone':'sandstone_top','smooth_quartz':'quartz_block_side','waxed_copper_block':'copper_block','waxed_cut_copper':'cut_copper'}
    for name in palette:
        name=name.split(':')[-1].split('[')[0]
        if name in overrides:out.append(overrides[name]);continue
        simple=aliases.get(name,name)
        for suffix in ['_stairs','_slab','_wall','_fence','_door','_pressure_plate']:
            if simple.endswith(suffix):simple=simple[:-len(suffix)];break
        if simple in ['oak','spruce','dark_oak','birch']:simple+='_planks'
        if simple=='deepslate_tile':simple='deepslate_tiles'
        texture=next((f'assets/minecraft/textures/block/{n}.png' for n in [simple,simple+'_top',simple+'_side',name,name+'_top'] if f'assets/minecraft/textures/block/{n}.png' in files),None)
        if texture:
            im=Image.open(io.BytesIO(z.read(texture))).convert('RGBA');im=im.crop((0,0,im.width,min(im.width,im.height)))
            a=np.asarray(im);valid=a[:,:,3]>20;c=a[:,:,:3][valid].mean(axis=0) if valid.any() else [100,100,100]
            out.append(tuple(int(v) for v in c))
        else:out.append((119,109,104))
    return np.array(out,np.uint8)

def font_path(bold):
    for f in (['C:/Windows/Fonts/segoeuib.ttf','/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf','/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'] if bold else
              ['C:/Windows/Fonts/segoeui.ttf','/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf']):
        if Path(f).exists():return f
    return None

def main():
    p=argparse.ArgumentParser();p.add_argument('--out',type=Path,required=True);p.add_argument('--jar',required=True);args=p.parse_args()
    meta=json.loads((args.out/'map.json').read_text(encoding='utf-8'));a=np.load(args.out/'blocks.npy',mmap_mode='r')
    S=a.shape[1];HALF=S//2
    col=colors(meta['palette'],args.jar);(args.out/'colors.json').write_text(json.dumps(col.tolist()),encoding='utf-8')
    h=np.full((S,S),-64,np.int16);ids=np.zeros((S,S),np.uint16);wdepth=np.zeros((S,S),np.int16)
    names=[n.split(':')[-1] for n in meta['palette']]
    ignored=np.array([n=='minecraft:air' or any(s in n for s in ['_sign','_carpet','_bud','end_rod','fern','grass[','short_grass','flower_pot','lantern','wheat','carrots','beetroot','dandelion','poppy','azure_bluet','oxeye_daisy','dead_bush','_mushroom[','candle','campfire','cobweb']) for n in meta['palette']])
    water=np.array([n.startswith('water') for n in names])
    done=np.zeros((S,S),bool);seen_water=np.zeros((S,S),bool);wtop=np.zeros((S,S),np.int16)
    for iy in range(a.shape[0]-1,-1,-1):
        layer=np.asarray(a[iy]);wl=water[layer]&~done
        wtop[wl&~seen_water]=iy;seen_water|=wl
        m=(~done)&(layer>0)&~ignored[layer]&~water[layer]
        h[m]=iy-64;ids[m]=layer[m];done|=m
    wdepth=np.where(seen_water,wtop-(h+64),0)
    # Ombrage de relief (soleil au nord-ouest), occlusion légère dans les creux, eau teintée selon la profondeur
    hf=h.astype(float);dz,dx=np.gradient(hf)
    shade=np.clip(1+(-dx*.55-dz*.75)/6,.55,1.35)
    blur=hf.copy()
    for _ in range(3):blur=(np.roll(blur,1,0)+np.roll(blur,-1,0)+np.roll(blur,1,1)+np.roll(blur,-1,1)+blur*4)/8
    ao=np.clip(1+(hf-blur)/14,.78,1.12)
    rgb=col[ids].astype(float)*(shade*ao)[:,:,None]
    wc=np.array([38,92,150],float);k=np.clip(.55+wdepth/14,.55,.92)[:,:,None]
    rgb=np.where(seen_water[:,:,None],rgb*(1-k)+wc*k,rgb)
    rgb=np.clip(rgb,0,255).astype(np.uint8)
    raw=Image.fromarray(rgb);raw.save(args.out/'carte-sans-legende.png',optimize=True)
    M=48;TOP=150;W=S+2*M+560;Hh=S+TOP+M+40
    page=Image.new('RGB',(W,Hh),'#10121b');page.paste(raw,(M,TOP));d=ImageDraw.Draw(page)
    fb,fr=font_path(True),font_path(False)
    font=lambda n:ImageFont.truetype(fr,n) if fr else ImageFont.load_default()
    bold=lambda n:ImageFont.truetype(fb,n) if fb else ImageFont.load_default()
    d.text((M,30),'AÉLORIA  /  LES CINQ HORIZONS',font=bold(52),fill='#eed6a0')
    d.text((M+2,98),f'OPENWORLD · {S} × {S} BLOCS · CARTE CALCULÉE DEPUIS LES BLOCS PRODUITS (1 PIXEL = 1 BLOC)',font=font(22),fill='#bdacca')
    d.rectangle((M-2,TOP-2,M+S+1,TOP+S+1),outline='#655c77',width=3)
    for poi in meta['pois']:
        if poi['kind'] not in ['monument','village','grotte','site naturel']:continue
        px=M+(poi['x']+HALF);py=TOP+(poi['z']+HALF)
        big=poi['kind'] in ('monument','site naturel');r=8 if big else 6
        d.ellipse((px-r,py-r,px+r,py+r),fill='#f5cc78' if big else '#fff2d4',outline='#17121e',width=2)
        if poi['kind'] in ('village','monument','site naturel'):
            name=poi['name'].split(' et ')[0].split(' — ')[0]
            tw=d.textlength(name,font=bold(17));tx=px+12 if px+12+tw<M+S-6 else px-12-tw   # l'étiquette ne déborde jamais de la carte
            bb=d.textbbox((tx,py-11),name,font=bold(17))
            d.rounded_rectangle((bb[0]-5,bb[1]-3,bb[2]+5,bb[3]+3),4,fill='#181521')
            d.text((tx,py-11),name,font=bold(17),fill='#ffe9b5')
    xx=M+S+48;yy=TOP+10
    counts=meta['counts']
    for title,lines in [
        ('LES RÉGIONS',['Sylveronce et Brumevert','Val des Cryptes','Hauts de Boréalis','Dunes d’Ignis','Éclats d’Astréon','Lisières en dégradé (~200 blocs)']),
        ('MONUMENTS D’ORIGINE',['Arbre-sanctuaire','Abbaye des Veilleurs','Citadelle boréale','Temple du Soleil brisé','Observatoire astral']),
        ('NOUVEAUX LIEUX',['Léviathan des sables','Tombeau du Pharaon doré','Oasis du Mirage · Obélisques','Château de glace d’Aelwyn','Givrebord · Mammouth gelé','Haut-Perchoir · Sorcière','Cromlech des Anciens','Cimetière · Manoir de Valmort','Anneau stellaire · Comète','Jardin des Éclats']),
        ('À EXPLORER',[f"{counts.get('village',0)} lieux habités",f"{counts.get('bâtiment',0)} bâtiments meublés",f"{counts.get('halte d’exploration',0)} haltes et ruines",'4 galeries souterraines']),
        ('REPÈRES',['Arrivée : 0 / 84 / 0','Nord en haut',f'X et Z : −{HALF} à {HALF-1}'])]:
        d.text((xx,yy),title,font=bold(24),fill='#e4c685');yy+=42
        for s_ in lines:d.text((xx,yy),s_,font=font(20),fill='#ded7e8');yy+=31
        yy+=26
    d.line((xx,TOP+S-60,xx+200,TOP+S-60),fill='#e4c685',width=4);d.text((xx,TOP+S-48),'200 blocs',font=font(20),fill='#ded7e8')
    d.text((M+2,TOP+S+12),'Vue cartographique calculée depuis les fichiers de blocs (couleurs des textures Minecraft 26.3). Ce n’est pas une capture du client.',font=font(20),fill='#9990a5')
    page.save(args.out/'carte-openworld.png',optimize=True)
    np.savez_compressed(args.out/'overview.npz',heights=h,ids=ids,colors=col)
    print(args.out/'carte-openworld.png')

if __name__=='__main__':main()
