#!/usr/bin/env python3
"""Construit les panoplies d'armure detaillees : python construire_panoplies.py <set|classe>... [--mod] [--apercu]
  <set>     : identifiant ItemDefs (garde, paladin...) ; <classe> : tank, guerrier, mage, archer (toutes ses panoplies).
  --mod     : copie aussi les fichiers dans le mod (src/main/resources et bbmodels/armor_sets).
  --apercu  : planche face / dos dans apercus/panoplies/<set>.png.
Sorties : livraison/bbmodels/panoplie_<set>.bbmodel (source Blockbench, toutes les pieces),
livraison/src/.../bbmodels/armor_sets/<set>_<head|chest|legs|feet>.json (un modele par piece) et textures/imported/armor_sets/<set>.png."""
import copy
import importlib
import json
import shutil
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE / 'modeles'))
from aeloria3d import check_runtime, export_runtime
from materiaux import PEINTRES, RAMPS, post_process

ROOT = HERE.parent
LIV = ROOT / 'livraison'
RES = LIV / 'src/main/resources/assets/mmorpg'
MOD = ROOT.parents[1]
CLASSES = {'tank': 'panoplies_tank', 'guerrier': 'panoplies_guerrier', 'mage': 'panoplies_mage', 'archer': 'panoplies_archer', 'pvp': 'panoplies_pvp'}


def registre():
    tous = {}
    for cls, mod in CLASSES.items():
        try:
            m = importlib.import_module(mod)
        except ModuleNotFoundError:
            continue
        importlib.reload(m)
        for k, f in m.TOUS.items():
            tous[k] = (cls, f)
    return tous


def filtre(model, garder):
    """Copie du modele runtime sans les cubes d'autres pieces (les os restent tous : le HumanoidModel les exige)."""
    m = copy.deepcopy(model)

    def walk(nodes):
        out = []
        for n in nodes:
            if 'children' in n:
                n['children'] = walk(n['children'])
                out.append(n)
            elif garder(n['uuid']):
                out.append(n)
        return out
    m['parts'] = walk(m['parts'])
    return m


def build(key, fn, mod=False):
    t0 = time.time()
    p = fn()
    p.cull()
    p.pack(min_size=128)
    p.paint(PEINTRES, RAMPS)
    post_process(p)
    bb = p.to_bbmodel()
    (LIV / 'bbmodels').mkdir(parents=True, exist_ok=True)
    (LIV / 'bbmodels' / f'{p.name}.bbmodel').write_text(json.dumps(bb, separators=(',', ':')), encoding='utf-8')
    model, png = export_runtime(bb, description=p.description)
    errs = check_runtime(model)
    (RES / 'bbmodels/armor_sets').mkdir(parents=True, exist_ok=True)
    (RES / 'textures/imported/armor_sets').mkdir(parents=True, exist_ok=True)
    (RES / f'textures/imported/armor_sets/{key}.png').write_bytes(png)
    pieces = p.meta['pieces']
    compte = {}
    for slot in ('head', 'chest', 'legs', 'feet'):
        m = filtre(model, lambda n, s=slot: pieces.get(n) == s)
        m['texture'] = f'mmorpg:textures/imported/armor_sets/{key}.png'
        (RES / f'bbmodels/armor_sets/{key}_{slot}.json').write_text(json.dumps(m, separators=(',', ':')), encoding='utf-8')
        compte[slot] = sum(1 for v in pieces.values() if v == slot)
    inconnus = [n for n in pieces if n not in json.dumps(model)]
    cop = p.coplanar_overlaps()
    print(f'{key}: {len(p.cubes)} cubes ({", ".join(f"{k} {v}" for k, v in compte.items())}), {p.culled} faces cachees, '
          f'texture {p.res}x{p.res} remplie a {p.filled:.0%}, {time.time() - t0:.1f}s')
    if cop:
        print('  SURFACES COPLANAIRES :', cop)
    if errs or inconnus:
        print('  ERREURS :', errs, inconnus)
    if mod:
        dst = MOD / 'src/main/resources/assets/mmorpg'
        (dst / 'bbmodels/armor_sets').mkdir(parents=True, exist_ok=True)
        (dst / 'textures/imported/armor_sets').mkdir(parents=True, exist_ok=True)
        for slot in ('head', 'chest', 'legs', 'feet'):
            shutil.copy(RES / f'bbmodels/armor_sets/{key}_{slot}.json', dst / f'bbmodels/armor_sets/{key}_{slot}.json')
        shutil.copy(RES / f'textures/imported/armor_sets/{key}.png', dst / f'textures/imported/armor_sets/{key}.png')
        (MOD / 'bbmodels/armor_sets').mkdir(parents=True, exist_ok=True)
        shutil.copy(LIV / 'bbmodels' / f'{p.name}.bbmodel', MOD / f'bbmodels/armor_sets/{p.name}.bbmodel')
    return p


def joueur():
    """Joueur debout (peau, chemise, pantalon, yeux) sous l'armure : montre ce qui reste visible (visage, jointures)."""
    import numpy as np
    from render import FACE_CORNERS
    out = []

    def box(a, b, col):
        for fn in FACE_CORNERS.values():
            out.append((np.array(fn(*a, *b), float), col))
    box((-4, 24, -4), (4, 32, 4), (214, 170, 132))
    box((-3, 27, -4.05), (-1, 28, -4), (40, 50, 120))
    box((1, 27, -4.05), (3, 28, -4), (40, 50, 120))
    box((-2, 25, -4.05), (2, 25.5, -4), (120, 70, 60))
    box((-4.5, 31, -4.5), (4.5, 32.5, 4.5), (70, 46, 30))
    box((-4, 12, -2), (4, 24, 2), (60, 150, 160))
    for s in (1, -1):
        box(sorted((s * 4, s * 8)) and (min(s * 4, s * 8), 12, -2), (max(s * 4, s * 8), 24, 2), (214, 170, 132))
        box((min(s * -.1, s * 3.9), 0, -2), (max(s * -.1, s * 3.9), 12, 2), (50, 60, 140))
    return out


def apercu(key, p):
    from PIL import Image
    import numpy as np
    from render import Model, render
    m = Model(LIV / 'bbmodels' / f'{p.name}.bbmodel')
    q = m.quads()
    pts = np.concatenate([c[0] for c in q], 0)
    ctr = (pts.min(0) + pts.max(0)) / 2
    span = np.linalg.norm(pts.max(0) - pts.min(0))
    size = (460, 600)
    sc = min(size) * 1.3 / span
    vues = [render(q, m.tex, m.res, yaw=y, pitch=8, size=size, scale=sc, center=ctr, ssaa=2, extra=joueur(), bg=(40, 44, 52, 255)) for y in (180, 215, 20)]
    W = Image.new('RGBA', (size[0] * 3, size[1]), (40, 44, 52, 255))
    for i, im in enumerate(vues):
        W.alpha_composite(im.resize(size) if im.size != size else im, (i * size[0], 0))
    out = ROOT / 'apercus/panoplies'
    out.mkdir(parents=True, exist_ok=True)
    W.save(out / f'{key}.png')


if __name__ == '__main__':
    reg = registre()
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    cles = []
    for a in args:
        cles += [k for k, (c, _) in reg.items() if c == a] if a in CLASSES else [a]
    for k in cles:
        p = build(k, reg[k][1], '--mod' in sys.argv)
        if '--apercu' in sys.argv:
            apercu(k, p)
