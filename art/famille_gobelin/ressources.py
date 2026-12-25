#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Ajoute les textes (fr_fr, en_us) et les sons (sounds.json) d'un gobelin, decrits dans son module (NOMS, SONS).
Les entrees des gobelins sont regroupees en haut des fichiers (apres la premiere cle), pour ne pas toucher la fin des
fichiers ou d'autres ajouts arrivent. Usage : python art/famille_gobelin/ressources.py <cle>"""
import importlib
import json
import os
import sys

ICI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ICI)
sys.path.insert(0, os.path.join(ICI, '..'))
ASSETS = os.path.join(ICI, '..', '..', 'src', 'main', 'resources', 'assets', 'mmorpg')


def insert(path, entries, marker):
    with open(path, encoding='utf-8') as f:
        d = json.load(f)
    items = [(k, v) for k, v in d.items() if k not in entries]
    pos = 1
    for i, (k, _) in enumerate(items):
        if marker in k:
            pos = i + 1
    items[pos:pos] = list(entries.items())
    with open(path, 'w', encoding='utf-8', newline='\n') as f:
        f.write(json.dumps(dict(items), indent=2, ensure_ascii=False) + '\n')


def main(key):
    mod = importlib.import_module(key)
    fr, en = {}, {}
    fr[f'entity.mmorpg.{key}'], en[f'entity.mmorpg.{key}'] = mod.NOMS
    fr[f'item.mmorpg.{key}_spawn_egg'] = f"Œuf d'apparition de {mod.NOMS[0].lower()}"
    en[f'item.mmorpg.{key}_spawn_egg'] = f'{mod.NOMS[1]} Spawn Egg'
    sounds = {}
    for name, (variants, sfr, sen) in mod.SONS.items():
        ev = f'{key}.{name}'
        fr[f'subtitles.mmorpg.{ev}'], en[f'subtitles.mmorpg.{ev}'] = sfr, sen
        files = [f'mmorpg:{key}/{name}'] if variants == 1 else [f'mmorpg:{key}/{name}{i + 1}' for i in range(variants)]
        sounds[ev] = {'subtitle': f'subtitles.mmorpg.{ev}', 'sounds': [{'name': n} for n in files]}
    insert(os.path.join(ASSETS, 'lang', 'fr_fr.json'), fr, '.gobelin_')
    insert(os.path.join(ASSETS, 'lang', 'en_us.json'), en, '.gobelin_')
    insert(os.path.join(ASSETS, 'sounds.json'), sounds, 'gobelin_')
    print(key, len(fr), 'textes,', len(sounds), 'sons')


if __name__ == '__main__':
    main(sys.argv[1])
