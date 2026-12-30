# -*- coding: utf-8 -*-
"""Regenere les sons des monstres a partir des enregistrements reels (CC0) de tools/_sfx_cache.

usage : python tools/fetch_mob_sfx_sources.py        (une fois : telecharge la banque OpenGameArt)
        python tools/fetch_freesound_cc0.py           (une fois : prises de terrain Freesound CC0, lent)
        python tools/mob_sfx/build.py [mob ...]       (sans argument : tous)
        python tools/mob_sfx/ear.py <dossier>         (controle : ce que l'oreille automatique reconnait)
Sorties : OGG Vorbis mono 44,1 kHz dans assets/mmorpg/sounds/<mob>/ (memes noms que sounds.json)."""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import acide  # noqa: E402
import desert  # noqa: E402
import end  # noqa: E402
import feu  # noqa: E402
import gobelin  # noqa: E402
import glace  # noqa: E402
import gobelin_bis  # noqa: E402
import competences  # noqa: E402
import pro_acide  # noqa: E402  (3e passe niveau pro : remplace)
import pro_desert  # noqa: E402
import pro_gobelin  # noqa: E402
import pro_feu  # noqa: E402
import pro_glace  # noqa: E402
import pro_end  # noqa: E402
import donjons  # noqa: E402  (boss des donjons)
import mobs_donjons  # noqa: E402  (mobs exclusifs des donjons)

MOBS = {**acide.MOBS, **desert.MOBS, **gobelin.MOBS, **gobelin_bis.MOBS, **feu.MOBS, **glace.MOBS, **end.MOBS, **competences.MOBS, **pro_acide.MOBS, **pro_desert.MOBS, **pro_gobelin.MOBS, **pro_feu.MOBS, **pro_glace.MOBS, **pro_end.MOBS, **donjons.MOBS, **mobs_donjons.MOBS}


def main(names):
    for name in names or MOBS:
        if name not in MOBS:
            raise SystemExit(f'mob inconnu : {name} (connus : {", ".join(MOBS)})')
        MOBS[name](np.random.default_rng(sum(map(ord, name))))  # graine fixe : regeneration identique
        print('sons ecrits :', name)


if __name__ == '__main__':
    main(sys.argv[1:])
