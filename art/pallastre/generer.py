#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Genere le Pallastre : projet Blockbench, textures, apercus, GIF et classes Java du mod.

Usage : python art/pallastre/generer.py [--rapide]      (--rapide : sans GIF)
Sorties : art/pallastre/pallastre.bbmodel, pallastre.png, pallastre_emissive.png, apercu/*
          src/main/java/com/mmorpg/client/model/pallastre/PallastreModel.java
          src/main/java/com/mmorpg/entity/pallastre/PallastreAnims.java
          src/main/resources/assets/mmorpg/textures/entity/pallastre/pallastre(_emissive).png
Necessite Python 3.8+, Pillow et numpy."""
import os
import shutil
import sys

ICI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ICI)
sys.path.insert(0, os.path.join(ICI, '..'))
import entity_kit as ek  # noqa: E402
import pallastre as mod  # noqa: E402

RACINE = os.path.join(ICI, '..', '..')
SRC = os.path.join(RACINE, 'src', 'main', 'java', 'com', 'mmorpg')
TEX = os.path.join(RACINE, 'src', 'main', 'resources', 'assets', 'mmorpg', 'textures', 'entity', 'pallastre')
FRAPPES = {'crachat': 0.42, 'crachat_charge': 1.1}


def main(gifs=True):
    m = mod.build()
    mod.animations(m)
    tex, emi = ek.build_texture(m)
    ek.check(m, tex)
    ap = os.path.join(ICI, 'apercu')
    os.makedirs(ap, exist_ok=True)
    ek.write_json(os.path.join(ICI, 'pallastre.bbmodel'), ek.bbmodel(m, tex, mod.ENTITY_CLASS, mod.COLORS, mod.VISIBLE_BOX))
    tex.save(os.path.join(ICI, 'pallastre.png'))
    emi.save(os.path.join(ICI, 'pallastre_emissive.png'))
    os.makedirs(TEX, exist_ok=True)
    shutil.copy(os.path.join(ICI, 'pallastre.png'), os.path.join(TEX, 'pallastre.png'))
    shutil.copy(os.path.join(ICI, 'pallastre_emissive.png'), os.path.join(TEX, 'pallastre_emissive.png'))
    sub = f'{len(m.order)} os · {len(m.cubes())} cubes · texture {tex.width}x{tex.height} · {len(m.animations)} animations'
    ek.views_sheet(m, tex, emi, os.path.join(ap, 'pallastre_vues.png'), mod.TITLE, sub, scale=mod.VIEW_SCALE)
    ek.anim_sheet(m, tex, emi, os.path.join(ap, 'pallastre_animations.png'), f'{mod.TITLE} — animations', scale=mod.SHEET_SCALE)
    if gifs:
        for a in m.animations:
            ek.anim_gif(m, tex, emi, a, os.path.join(ap, f'pallastre_{a.name}.gif'), scale=mod.GIF_SCALE)
    for w in ek.interp_warnings(m):
        print('  interpolation :', w)
    for a, y in ek.lowest_points(m).items() if isinstance(ek.lowest_points(m), dict) else []:
        print(f'  point le plus bas {a}: {y:.2f}')
    client, common = ek.java_export(m, tex, 'Pallastre', 'pallastre', FRAPPES, 'art/pallastre/generer.py',
                                    client_pkg='com.mmorpg.client.model.pallastre', common_pkg='com.mmorpg.entity.pallastre',
                                    art_dir='art/pallastre')
    for rel, code, nom in ((('client', 'model', 'pallastre'), client, 'PallastreModel.java'), (('entity', 'pallastre'), common, 'PallastreAnims.java')):
        d = os.path.join(SRC, *rel)
        os.makedirs(d, exist_ok=True)
        with open(os.path.join(d, nom), 'w', encoding='utf-8', newline='\n') as f:
            f.write(code)
    print(f'pallastre: {sub}')


if __name__ == '__main__':
    main(gifs='--rapide' not in sys.argv)
