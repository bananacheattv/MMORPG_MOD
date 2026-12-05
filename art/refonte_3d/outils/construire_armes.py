#!/usr/bin/env python3
"""Armes detaillees : ecrit models/item/sculpted_<id>.json (+ _pulling_0..2 pour les arcs) et textures/item/weapons/<id>.png.
Les reglages d'affichage (tenue en main, inventaire) de l'ancien modele sont conserves. Sources : modeles/kit_armes.py et armes_<classe>.py.
Remplace tools/build_bb_weapons.py (a ne plus lancer : il ecraserait ces modeles).
    python3 construire_armes.py <id|guerrier|mage|archer|tank|pvp> ... [--mod] [--apercu]
Sans --mod : seulement l'apercu (art/refonte_3d/apercus/armes/<classe>.png) et le .bbmodel de livraison."""
import importlib
import json
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE / 'modeles'))
from materiaux import PEINTRES, RAMPS, post_process

ROOT = HERE.parent
LIV = ROOT / 'livraison'
MOD = ROOT.parents[1]
ASSETS = MOD / 'src/main/resources/assets/mmorpg'
CLASSES = {'guerrier': 'armes_guerrier', 'mage': 'armes_mage', 'archer': 'armes_archer', 'tank': 'armes_tank', 'pvp': 'armes_pvp'}


def registre():
    tous = {}
    for cls, mod in CLASSES.items():
        try:
            m = importlib.import_module(mod)
        except ModuleNotFoundError:
            continue
        for k, f in m.TOUS.items():
            tous[k] = (cls, f)
    return tous


def rotation(c):
    axes = [(a, v) for a, v in zip('xyz', c.rot) if abs(v) > 1e-6]
    if not axes:
        return None
    px, py, pz = c.pivot
    o = [px + 8, py, pz + 8]
    if len(axes) == 1:
        return {'origin': o, 'axis': axes[0][0], 'angle': axes[0][1]}
    return {'origin': o, 'x': c.rot[0], 'y': c.rot[1], 'z': c.rot[2]}


def vers_json(p, tex_ref, base):
    els = []
    for c in p.cubes:
        if not c.faces:
            continue
        fr = [c.frm[0] + 8, c.frm[1], c.frm[2] + 8]
        to = [c.to[0] + 8, c.to[1], c.to[2] + 8]
        if min(fr + to) < -16 or max(fr + to) > 32:
            raise ValueError(f'{p.name}/{c.name} : hors des limites -16..32 : {fr} {to}')
        e = {'name': c.name, 'from': fr, 'to': to}
        r = rotation(c)
        if r:
            e['rotation'] = r
        if 'lueur' in c.name:
            e['light_emission'] = 15
        e['faces'] = {f: {'uv': [round(v / p.res * 16, 4) for v in uv], 'texture': '#0'} for f, uv in c.faces.items()}
        els.append(e)
    d = {'credit': 'Aeloria : arme detaillee (art/refonte_3d/outils/construire_armes.py)', 'gui_light': base.get('gui_light', 'front') if base else 'front',
         'textures': {'0': tex_ref, 'particle': tex_ref}, 'elements': els}
    if base and 'display' in base:
        d['display'] = base['display']
    return d


def fabrique(p):
    p.resoudre_coplanaires()
    p.pack(min_size=32)
    p.paint(PEINTRES, RAMPS)
    post_process(p)
    return p


def build(key, fn, mod):
    t0 = time.time()
    variantes = [(None, '')]
    arc = getattr(fn, 'arc', False)
    if arc:
        variantes += [(i, f'_pulling_{i}') for i in range(3)]
    projets = []
    for tirage, suf in variantes:
        p = fabrique(fn(tirage) if arc else fn())
        projets.append(p)
        (LIV / 'bbmodels/armes').mkdir(parents=True, exist_ok=True)
        (LIV / 'bbmodels/armes' / f'{key}{suf}.bbmodel').write_text(json.dumps(p.to_bbmodel(), separators=(',', ':')), encoding='utf-8')
        if mod:
            mf = ASSETS / f'models/item/sculpted_{key}{suf}.json'
            base = json.loads(mf.read_text(encoding='utf-8')) if mf.exists() else None
            if base is None:
                ref = ASSETS / f'models/item/sculpted_{key}.json'
                base = json.loads(ref.read_text(encoding='utf-8')) if ref.exists() else None
            tex = ASSETS / f'textures/item/weapons/{key}{suf}.png'
            tex.parent.mkdir(parents=True, exist_ok=True)
            tex.write_bytes(p.png_bytes())
            j = vers_json(p, f'mmorpg:item/weapons/{key}{suf}', base)
            mf.write_text(json.dumps(j, ensure_ascii=False, separators=(',', ':')), encoding='utf-8')
    p = projets[0]
    cop = p.coplanar_overlaps()
    print(f'{key}: {len(p.cubes)} cubes, texture {p.res}, {time.time() - t0:.1f}s' + (f'  COPLANAIRES {cop[:4]}' if cop else ''))
    return projets


def apercu(nom, liste):
    """Planche : chaque arme vue de face et de trois quarts (et tendue pour les arcs)."""
    from PIL import Image
    import numpy as np
    from render import Model, render
    cases = []
    for key, projets in liste:
        for k, p in enumerate(projets[:1] + projets[-1:] if len(projets) > 1 else projets):
            suf = '' if k == 0 else '_pulling_2'
            m = Model(LIV / 'bbmodels/armes' / f'{key}{suf}.bbmodel')
            q = m.quads()
            for yaw in ((180, 215) if k == 0 else (180,)):
                cases.append(render(q, m.tex, m.res, yaw=yaw, pitch=6, size=(220, 360), scale=10.5, center=np.array([0, 15.5, 0]) if len(projets) == 1 else np.array([0, 8, 0]),
                                    ssaa=2, bg=(40, 44, 52, 255)))
    cols = 9
    rows = (len(cases) + cols - 1) // cols
    W = Image.new('RGBA', (220 * cols, 360 * rows), (40, 44, 52, 255))
    for i, im in enumerate(cases):
        im = im.resize((220, 360)) if im.size != (220, 360) else im
        W.alpha_composite(im, ((i % cols) * 220, (i // cols) * 360))
    out = ROOT / 'apercus/armes'
    out.mkdir(parents=True, exist_ok=True)
    W.save(out / f'{nom}.png')
    print('apercu', out / f'{nom}.png')


if __name__ == '__main__':
    reg = registre()
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    for a in args:
        cles = [k for k, (c, _) in reg.items() if c == a] if a in CLASSES else [a]
        res = [(k, build(k, reg[k][1], '--mod' in sys.argv)) for k in cles]
        if '--apercu' in sys.argv:
            apercu(a, res)
