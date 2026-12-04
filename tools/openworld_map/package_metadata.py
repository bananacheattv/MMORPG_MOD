"""Prepare server settings and independent native-read checks from the generated artifacts."""
import sys,json
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from layout import NEW_SITES as SITES
import numpy as np
out=Path(sys.argv[1]);meta=json.loads((out/'map.json').read_text(encoding='utf-8'))
a=np.load(out/'blocks.npy',mmap_mode='r');terrain=np.load(out/'terrain.npz')
H=meta['dimensions'][0]//2
settings={'centerX':0,'centerZ':0,'mapRadius':H,'safeRadius':58,'safeAreas':meta['safe_areas']}
(out/'general-openworld-fragment.json').write_text(json.dumps({'openWorld':settings},ensure_ascii=False,indent=2),encoding='utf-8')
samples=[]
for p in meta['pois']:
    x,y,z=int(p['x']),int(p['y'])-1,int(p['z'])
    if p.get('site') or p['kind'] in ('site naturel','jardin'):continue   # centres en creux (bassin, cratère, rigole) : contrôlés par validate_map.py
    if -64<=y<=255:samples.append({'x':x,'y':y,'z':z,'state':meta['palette'][int(a[y+64,z+H,x+H])],'name':p['name']})
biomes=[]
for x,z in [(-600,160),(-490,480),(110,640),(-470,-600),(470,-410),(560,570),(0,0)]+[(s['x'],s['z']) for s in SITES]:
    ix=(x+H)//4*4;iz=(z+H)//4*4
    biomes.append({'x':x,'y':90,'z':z,'biome':meta['biome_palette'][int(terrain['biomes'][iz,ix])]})
check={'border':2*H,'samples':samples,'biomes':biomes,'signs':meta['signs'],'safeAreas':meta['safe_areas']}
(out/'native-checks.json').write_text(json.dumps(check,ensure_ascii=False,indent=2),encoding='utf-8')
print(f'{len(samples)} block samples, {len(biomes)} biome samples, {len(meta["signs"])} signs.')
