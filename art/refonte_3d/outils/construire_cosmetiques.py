#!/usr/bin/env python3
"""Cosmetiques portes du lot 3 et PNJ marchand : ecrit directement dans le depot
(bbmodels/<kind>/<id>.json + textures/imported/<kind>/<id>.png).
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

REPO = HERE.parents[2]
ASSETS = REPO / 'src/main/resources/assets/mmorpg'


def tous():
    def marchand():
        import pnj_marchand
        return pnj_marchand.build()
    return {**COSMETIQUES, 'marchand': marchand}


def projet(key):
    p = tous()[key]()
    p = getattr(p, 'p', p)                 # kit_mob.M -> Project
    p.cull()
    p.pack(min_size=64)
    p.paint(PEINTRES, RAMPS)
    post_process(p)
    return p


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
    print(f'{p.kind}/{key}: {len(p.cubes)} cubes, texture {p.res}, {len(p.anims)} animations, coplanaires {p.coplanar_overlaps()[:3]}')
    return p


if __name__ == '__main__':
    for k in sys.argv[1:] or list(tous()):
        construire(k, '/tmp/lot3_bb')
