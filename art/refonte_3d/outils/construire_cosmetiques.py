#!/usr/bin/env python3
"""Cosmetiques portes des lots 3 et 4, PNJ marchand et parasols (decors a poser) : ecrit directement dans le depot
(bbmodels/<kind>/<id>.json + textures/imported/<kind>/<id>.png ; decors : aussi icone, objet, butin et collisions).
    python construire_cosmetiques.py [id ...]      (sans argument : tous)"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE / 'modeles'))
from aeloria3d import check_runtime, export_runtime
from materiaux import PEINTRES, RAMPS, post_process
from cosmetiques_lot3 import TOUS as COSMETIQUES
from cosmetiques_lot4 import TOUS as COSMETIQUES4
from decors_lot3 import TOUS as DECORS

REPO = HERE.parents[2]
ASSETS = REPO / 'src/main/resources/assets/mmorpg'


def tous():
    def marchand():
        import pnj_marchand
        return pnj_marchand.build()
    return {**COSMETIQUES, **COSMETIQUES4, 'marchand': marchand, **DECORS}


def projet(key):
    p = tous()[key]()
    p = getattr(p, 'p', p)                 # kit_mob.M -> Project
    if p.kind == 'props':
        p.resoudre_coplanaires()
    else:
        p.cull()
    p.pack(min_size=64)
    p.paint(PEINTRES, RAMPS)
    post_process(p)
    return p


COLLISION = ('socle', 'manche')            # parasols : seul le mat arrete le joueur (on passe sous la toile)


def extras_decor(key, bb, model):
    """Icone d'inventaire, objet, butin du bloc et collisions (data/mmorpg/decor_shapes.json, meme regle que tools/gen_decor_shapes.py)."""
    import tempfile
    from render import Model, render
    with tempfile.NamedTemporaryFile('w', suffix='.bbmodel', delete=False) as t:
        t.write(json.dumps(bb))
    m = Model(t.name)
    (ASSETS / 'textures/item').mkdir(parents=True, exist_ok=True)
    render(m.quads(), m.tex, m.res, yaw=-35, pitch=18, size=(64, 64), margin=.03, bg=(0, 0, 0, 0)).save(ASSETS / f'textures/item/{key}.png')
    (ASSETS / f'models/item/{key}.json').write_text(json.dumps({'parent': 'minecraft:item/generated', 'textures': {'layer0': f'mmorpg:item/{key}'}}, indent=2), encoding='utf-8')
    (ASSETS / f'items/{key}.json').write_text(json.dumps({'model': {'type': 'minecraft:model', 'model': f'mmorpg:item/{key}'}}, indent=2), encoding='utf-8')
    loot = REPO / f'src/main/resources/data/mmorpg/loot_table/blocks/{key}.json'
    loot.write_text(json.dumps({'type': 'minecraft:block', 'pools': [{'rolls': 1, 'entries': [{'type': 'minecraft:item', 'name': f'mmorpg:{key}'}],
                                'conditions': [{'condition': 'minecraft:survives_explosion'}]}], 'random_sequence': f'mmorpg:blocks/{key}'}, separators=(',', ':')), encoding='utf-8')
    sys.path.insert(0, str(REPO / 'tools'))
    import gen_decor_shapes as G

    def garde(n):
        if 'children' in n:
            return {**n, 'children': [c for c in (garde(c) for c in n['children']) if c is not None]}
        return n if n['uuid'].startswith(COLLISION) else None
    cells = G.model_cells({'parts': [garde(n) for n in model['parts']]}, 1.0)
    txt = ';'.join(f'{cx},{cy},{cz}:' + '|'.join(' '.join(G.fnum(v * G.STEP) for v in b) for b in bs) for (cx, cy, cz), bs in cells.items())
    f = REPO / 'src/main/resources/data/mmorpg/decor_shapes.json'
    cur = json.loads(f.read_text(encoding='utf-8'))
    cur[key] = txt
    f.write_text(json.dumps(dict(sorted(cur.items())), ensure_ascii=False, indent=2) + '\n', encoding='utf-8', newline='\n')
    print(f'  collisions {key} : {txt}')


def construire(key, bb_dir=None):
    p = projet(key)
    bb = p.to_bbmodel()
    if bb_dir:
        Path(bb_dir).mkdir(parents=True, exist_ok=True)
        (Path(bb_dir) / f'{key}.bbmodel').write_text(json.dumps(bb), encoding='utf-8')
    model, png = export_runtime(bb, description=p.description)
    errs = check_runtime(model)
    if errs:
        raise SystemExit(f'{key} : {errs}')
    (ASSETS / f'bbmodels/{p.kind}').mkdir(parents=True, exist_ok=True)
    (ASSETS / f'textures/imported/{p.kind}').mkdir(parents=True, exist_ok=True)
    (ASSETS / f'bbmodels/{p.kind}/{key}.json').write_text(json.dumps(model, separators=(',', ':')), encoding='utf-8')
    (ASSETS / f'textures/imported/{p.kind}/{key}.png').write_bytes(png)
    if p.kind == 'props':
        extras_decor(key, bb, model)
    print(f'{p.kind}/{key}: {len(p.cubes)} cubes, texture {p.res}, {len(p.anims)} animations, coplanaires {p.coplanar_overlaps()[:3]}')
    return p


if __name__ == '__main__':
    for k in sys.argv[1:] or list(tous()):
        construire(k, '/tmp/lot3_bb')
