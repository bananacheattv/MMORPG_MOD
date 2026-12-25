#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Genere un mob de la famille des gobelins : projet Blockbench, textures, apercus, GIF et classes Java du mod.

Usage : python art/famille_gobelin/generer.py <cle> [--rapide]      (ex. gobelin_cogneur ; --rapide : sans GIF)
Sorties : art/famille_gobelin/<cle>/<cle>.bbmodel, <cle>.png, <cle>_emissive.png, apercu/*
          src/main/java/com/mmorpg/client/model/gobelin/<Cls>Model.java
          src/main/java/com/mmorpg/entity/gobelin/<Cls>Anims.java
          src/main/resources/assets/mmorpg/textures/entity/<cle>/<cle>(_emissive).png
Convention des animations (lue par le rendu commun) : 0 = repos, 1 = deplacement / vol / alerte, puis les attaques,
avant-derniere = degats, derniere = mort. Necessite Python 3.8+, Pillow et numpy."""
import importlib
import os
import shutil
import sys

ICI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ICI)
sys.path.insert(0, os.path.join(ICI, '..'))
import entity_kit as ek  # noqa: E402

RACINE = os.path.join(ICI, '..', '..')
SRC = os.path.join(RACINE, 'src', 'main', 'java', 'com', 'mmorpg')


def main(key, gifs=True):
    mod = importlib.import_module(key)
    m = mod.build()
    mod.animations(m)
    names = [a.name for a in m.animations]
    assert names[0] == 'repos' and names[-2] == 'degats' and names[-1] == 'mort', names
    tex, emi = ek.build_texture(m)
    ek.check(m, tex)
    out = os.path.join(ICI, key)
    ap = os.path.join(out, 'apercu')
    os.makedirs(ap, exist_ok=True)
    ek.write_json(os.path.join(out, f'{key}.bbmodel'), ek.bbmodel(m, tex, mod.ENTITY_CLASS, mod.COLORS, mod.VISIBLE_BOX))
    tex.save(os.path.join(out, f'{key}.png'))
    emi.save(os.path.join(out, f'{key}_emissive.png'))
    texdir = os.path.join(RACINE, 'src', 'main', 'resources', 'assets', 'mmorpg', 'textures', 'entity', key)
    os.makedirs(texdir, exist_ok=True)
    for f in (f'{key}.png', f'{key}_emissive.png'):
        shutil.copy(os.path.join(out, f), os.path.join(texdir, f))
    sub = f'{len(m.order)} os · {len(m.cubes())} cubes · texture {tex.width}x{tex.height} · {len(m.animations)} animations'
    ek.views_sheet(m, tex, emi, os.path.join(ap, f'{key}_vues.png'), mod.TITLE, sub, scale=mod.VIEW_SCALE)
    ek.anim_sheet(m, tex, emi, os.path.join(ap, f'{key}_animations.png'), f'{mod.TITLE} — animations', scale=mod.SHEET_SCALE)
    if gifs:
        for a in m.animations:
            ek.anim_gif(m, tex, emi, a, os.path.join(ap, f'{key}_{a.name}.gif'), scale=mod.GIF_SCALE)
    for w in ek.interp_warnings(m):
        print('  interpolation :', w)
    client, common = ek.java_export(m, tex, mod.CLS, key, mod.FRAPPES, f'art/famille_gobelin/generer.py {key}',
                                    client_pkg='com.mmorpg.client.model.gobelin', common_pkg='com.mmorpg.entity.gobelin',
                                    art_dir=f'art/famille_gobelin/{key}')
    for rel, code, nom in ((('client', 'model', 'gobelin'), client, f'{mod.CLS}Model.java'), (('entity', 'gobelin'), common, f'{mod.CLS}Anims.java')):
        d = os.path.join(SRC, *rel)
        os.makedirs(d, exist_ok=True)
        with open(os.path.join(d, nom), 'w', encoding='utf-8', newline='\n') as f:
            f.write(code)
    print(f'{key}: {sub}')


if __name__ == '__main__':
    main(sys.argv[1], gifs='--rapide' not in sys.argv)
