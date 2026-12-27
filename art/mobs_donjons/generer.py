#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Genere un mob exclusif de donjon : projet Blockbench, textures, apercus, GIF et classes Java du mod.

Usage : python art/mobs_donjons/generer.py <donjon> <cle> [--rapide]   (ex. mine_amethyste picassier ; --rapide : sans GIF)
Sources : art/mobs_donjons/<donjon>/<cle>.py (modele, animations, NOMS, SONS) et style.py du donjon (palettes, matieres).
Sorties : art/mobs_donjons/<donjon>/<cle>/<cle>.bbmodel, <cle>.png, <cle>_emissive.png, apercu/*
          src/main/java/com/mmorpg/client/model/donjonmob/<pkg>/<Cls>Model.java
          src/main/java/com/mmorpg/entity/donjonmob/<pkg>/<Cls>Anims.java
          src/main/resources/assets/mmorpg/textures/entity/<cle>/<cle>(_emissive).png
          sounds.json, lang/fr_fr.json, lang/en_us.json (nom, oeuf, sous-titres : NOMS et SONS du module du mob)
Convention des animations (lue par le rendu commun) : 0 = repos, 1 = deplacement / vol / alerte, puis les attaques,
avant-derniere = degats, derniere = mort. Necessite Python 3.8+, Pillow et numpy."""
import importlib
import os
import shutil
import sys

ICI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ICI)
sys.path.insert(0, os.path.join(ICI, '..'))
# paquet Java de chaque donjon (client : client.model.donjonmob.<pkg>, commun : entity.donjonmob.<pkg>)
PAQUETS = {'mine_amethyste': 'mine', 'crypte_gobeline': 'crypte', 'galion_brumes': 'galion', 'grotte_mycelienne': 'grotte',
           'jardins_suspendus': 'jardins', 'tombeau_sables': 'tombeau', 'catacombes': 'catacombes', 'forge_naine': 'forge',
           'manoir_hante': 'manoir', 'temple_jade': 'jade', 'laboratoire_acide': 'labo', 'forteresse_infernale': 'forteresse',
           'temple_englouti': 'englouti', 'bibliotheque_arcanique': 'biblio', 'colisee_marbre': 'colisee', 'sanctuaire_glace': 'sanctuaire',
           'tour_horloge': 'horloge', 'temple_tempetes': 'tempetes', 'cite_silence': 'silence', 'citadelle_neant': 'citadelle'}
import entity_kit as ek  # noqa: E402

RACINE = os.path.join(ICI, '..', '..')
SRC = os.path.join(RACINE, 'src', 'main', 'java', 'com', 'mmorpg')


ASSETS = os.path.join(RACINE, 'src', 'main', 'resources', 'assets', 'mmorpg')


def _json(path, update):
    import json
    with open(path, encoding='utf-8') as f:
        d = json.load(f)
    update(d)
    with open(path, 'w', encoding='utf-8', newline='\n') as f:
        f.write(json.dumps(d, indent=2, ensure_ascii=False) + '\n')


def ressources(key, mod):
    """sounds.json et traductions (fr / en) du mob : nom, oeuf, sous-titres (mod.NOMS, mod.SONS)."""
    fr_name, en_name = mod.NOMS
    def snd(d):
        for name, (count, _fr, _en) in mod.SONS.items():
            files = [f'mmorpg:{key}/{name}'] if count == 1 else [f'mmorpg:{key}/{name}{i + 1}' for i in range(count)]
            d[f'{key}.{name}'] = {'subtitle': f'subtitles.mmorpg.{key}.{name}', 'sounds': [{'name': n} for n in files]}
    _json(os.path.join(ASSETS, 'sounds.json'), snd)
    for lang, idx, name, egg in (('fr_fr', 1, fr_name, "Œuf d'apparition de " + fr_name), ('en_us', 2, en_name, en_name + ' Spawn Egg')):
        def tr(d, idx=idx, name=name, egg=egg):
            d[f'entity.mmorpg.{key}'] = name
            d[f'item.mmorpg.{key}_spawn_egg'] = egg
            for sname, v in mod.SONS.items():
                d[f'subtitles.mmorpg.{key}.{sname}'] = v[idx]
        _json(os.path.join(ASSETS, 'lang', f'{lang}.json'), tr)
    for sub, js in (('items', {'model': {'type': 'minecraft:model', 'model': f'mmorpg:item/{key}_spawn_egg'}}),
                    (os.path.join('models', 'item'), {'parent': 'minecraft:item/generated', 'textures': {'layer0': f'mmorpg:item/{key}_spawn_egg'}})):
        import json
        with open(os.path.join(ASSETS, sub, f'{key}_spawn_egg.json'), 'w', encoding='utf-8', newline='\n') as f:
            f.write(json.dumps(js, indent=2) + '\n')


def main(donjon, key, gifs=True):
    sys.path.insert(0, os.path.join(ICI, donjon))
    pkg = PAQUETS[donjon]
    mod = importlib.import_module(key)
    m = mod.build()
    mod.animations(m)
    names = [a.name for a in m.animations]
    assert names[0] == 'repos' and names[-2] == 'degats' and names[-1] == 'mort', names
    tex, emi = ek.build_texture(m)
    ek.check(m, tex)
    out = os.path.join(ICI, donjon, key)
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
    client, common = ek.java_export(m, tex, mod.CLS, key, mod.FRAPPES, f'art/mobs_donjons/generer.py {donjon} {key}',
                                    client_pkg=f'com.mmorpg.client.model.donjonmob.{pkg}', common_pkg=f'com.mmorpg.entity.donjonmob.{pkg}',
                                    art_dir=f'art/mobs_donjons/{donjon}/{key}')
    for rel, code, nom in ((('client', 'model', 'donjonmob', pkg), client, f'{mod.CLS}Model.java'), (('entity', 'donjonmob', pkg), common, f'{mod.CLS}Anims.java')):
        d = os.path.join(SRC, *rel)
        os.makedirs(d, exist_ok=True)
        with open(os.path.join(d, nom), 'w', encoding='utf-8', newline='\n') as f:
            f.write(code)
    ressources(key, mod)
    print(f'{key}: {sub}')


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2], gifs='--rapide' not in sys.argv)
