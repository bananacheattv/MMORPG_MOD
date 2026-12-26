# -*- coding: utf-8 -*-
"""Yetigel : yeti de la famille des glaces. Enorme primate voute a la fourrure blanche hirsute, epaules massives couvertes
de cristaux de glace, longs bras qui touchent presque le sol, poings enormes, visage d'ardoise bleutee aux yeux de givre
et crocs de glace, pieds larges. Attaques : martelement (les deux poings s'abattent devant lui, courte portee), lancer d'un
bloc de glace arrache au sol (longue portee, se brise en verglas), bond ecrasant (saute sur la cible et frappe le sol :
onde de givre circulaire qu'on evite en sautant)."""
import math

import entity_kit as ek
from entity_kit import stamp
from style import (C, GLOW, FOURRURE, FOURRURE_DOS, FOURRURE_SOMBRE, PEAU, GLACE, GIVRE, ARGENT, NEIGE,
                   fur, fringe, frost_top, crystal, frost_tip, silver_band)

KEY = 'yetigel'
TITLE = 'Yetigel'
CLS = 'Yetigel'
ENTITY_CLASS = 'YetigelEntity'
VISIBLE_BOX = (1.5, 2.7, 0)
VIEW_SCALE = 4.5
SHEET_SCALE = 2.6
GIF_SCALE = 2.6
NOMS = ('Yetigel', 'Yetigel')
SONS = {
    'poings': (2, 'Le Yetigel martele le sol', 'Yetigel pounds the ground'),
    'arrache': (1, 'Le Yetigel arrache un bloc de glace', 'Yetigel rips out an ice block'),
    'lancer': (1, 'Le Yetigel lance un bloc de glace', 'Yetigel hurls an ice block'),
    'fracas': (2, 'Un bloc de glace se fracasse', 'An ice block shatters'),
    'bond': (1, 'Le Yetigel bondit', 'Yetigel leaps'),
    'onde': (1, 'Le sol gele tremble', 'Frozen ground quakes'),
    'rugissement': (1, 'Le Yetigel rugit', 'Yetigel roars'),
    'pas': (4, 'Des pas lourds ecrasent la neige', 'Heavy steps crush the snow'),
    'cri': (2, 'Le Yetigel grogne de douleur', 'Yetigel grunts in pain'),
    'mort': (1, 'Le Yetigel s\'effondre', 'Yetigel collapses'),
    'ambiance': (2, 'Le Yetigel grommelle', 'Yetigel grumbles'),
}
FRAPPES = {'martelement': 0.5, 'lancer': 1.05, 'bond': 1.15}

VISAGE = stamp(['PPPPPPP', 'PGgPgGP', 'PPPPPPP', '.PpppP.'], C, glow=GLOW, ay='t', dy=1)
CROCS = stamp(['IkIkIkI', 'I.....I'], C, ay='t', dy=0)

BRAS = ['bras_droit', 'bras_gauche']
AVBRAS = ['avant_bras_droit', 'avant_bras_gauche']
MAINS = ['main_droite', 'main_gauche']
JAMBES = ('jambe_droite', 'tibia_droit', 'pied_droit', 'jambe_gauche', 'tibia_gauche', 'pied_gauche')


def build():
    m = ek.Model(KEY, TITLE)
    m.bone('racine', (0, 0, 0))
    co = m.bone('corps', (0, 26, 2), 'racine')
    m.cube(co, 'bassin', (-11, 22, -5), (22, 12, 14), FOURRURE, deco={'sides': [fur(), fringe(3)]})
    to = m.bone('torse', (0, 33, 2), co, rot=(-24, 0, 0))
    m.cube(to, 'poitrail', (-15, 33, -9), (30, 28, 20), FOURRURE, deco={'sides': [fur()], 'up': [frost_top]})
    m.cube(to, 'ventre', (-7, 40, -10), (14, 11, 2), PEAU)
    m.cube(to, 'bosse', (-12, 55, -4), (24, 10, 14), FOURRURE_DOS, deco={'sides': [fur(), fringe(2)], 'up': [frost_top]})
    cr = m.bone('cristaux', (0, 62, 3), to)
    for i, (x, z, w, h, rx, rz) in enumerate(((-13, -6, 4, 10, -10, 28), (-7, 0, 3, 8, 14, 10), (-2, -4, 4, 12, -6, 0), (4, 1, 3, 8, 16, -12),
                                              (9, -6, 4, 10, -12, -26), (-1, 6, 3, 7, 30, 4))):
        m.cube(cr, f'cristal_{i}', (x, 62, z), (w, h, w), GLACE, deco={'*': [crystal]}, rot=(rx, 0, rz), origin=(x + w / 2, 62, z + w / 2))
    te = m.bone('tete', (0, 66, -10), to, rot=(20, 0, 0))
    m.cube(te, 'crane', (-7, 64, -20), (14, 13, 12), FOURRURE, deco={'sides': [fur(), fringe(2)], 'up': [frost_top]})
    m.cube(te, 'face', (-5.5, 65, -21), (11, 8, 1), PEAU, deco={'north': [VISAGE]})
    m.cube(te, 'arcade', (-6, 72, -21.5), (12, 2, 2), FOURRURE_SOMBRE)
    ma = m.bone('machoire', (0, 66, -14), te)
    m.cube(ma, 'machoire_cube', (-5, 61, -21), (10, 5, 8), PEAU, deco={'north': [CROCS]})
    m.cube(ma, 'barbe', (-6, 58, -20), (12, 4, 7), FOURRURE, deco={'sides': [fringe(2)]})
    for side, sx in (('droit', 1), ('gauche', -1)):
        x0 = 15 * sx
        b = m.bone(f'bras_{side}', (x0 + 2 * sx, 56, 0), to, rot=(14, 0, 6 * sx))
        m.cube(b, f'bras_{side}_cube', (x0 + 2 * sx - 4.5, 34, -4.5), (9, 24, 9), FOURRURE, deco={'sides': [fur(), fringe(3)]},
               share='bras', mirror=sx < 0)
        m.cube(b, f'bras_{side}_epaule', (x0 + 2 * sx - 5.5, 50, -5.5), (11, 9, 11), FOURRURE_DOS, deco={'sides': [fur()], 'up': [frost_top]},
               share='epaule', mirror=sx < 0)
        ab = m.bone(f'avant_bras_{side}', (x0 + 2 * sx, 35, 0), b, rot=(-28, 0, 0))
        m.cube(ab, f'avant_bras_{side}_cube', (x0 + 2 * sx - 5, 15, -5), (10, 21, 10), FOURRURE, deco={'sides': [fur(), fringe(3)]},
               share='avant_bras', mirror=sx < 0)
        m.cube(ab, f'avant_bras_{side}_anneau', (x0 + 2 * sx - 5.5, 19, -5.5), (11, 3, 11), ARGENT, deco={'sides': [silver_band]}, share='anneau')
        mn = m.bone('main_droite' if sx > 0 else 'main_gauche', (x0 + 2 * sx, 16, 0), ab, rot=(10, 0, 0))
        m.cube(mn, f'main_{side}e_poing' if sx > 0 else 'main_gauche_poing', (x0 + 2 * sx - 6, 6, -6), (12, 10, 12), PEAU, share='poing', mirror=sx < 0)
        m.cube(mn, f'main_{side}e_griffes' if sx > 0 else 'main_gauche_griffes', (x0 + 2 * sx - 5, 4, -7), (10, 2, 3), GLACE, deco={'*': [frost_tip]}, share='griffes_main')
    # bloc de glace tenu au-dessus de la tete pendant le lancer (visible seulement dans cette attaque)
    bl = m.bone('bloc', (0, 88, -6), to)
    m.cube(bl, 'bloc_cube', (-9, 80, -14), (18, 16, 16), GLACE, deco={'*': [crystal]})
    m.cube(bl, 'bloc_neige', (-9.5, 94, -14.5), (19, 3, 17), NEIGE, deco={'up': [frost_top]})
    for side, sx in (('droite', 1), ('gauche', -1)):
        x = 6.5 * sx
        nm = 'droit' if sx > 0 else 'gauche'
        j = m.bone(f'jambe_{side}', (x, 24, 2), co, rot=(-10, 0, 0))
        m.cube(j, f'jambe_{side}_cube', (x - 5, 11, -3), (10, 14, 10), FOURRURE, deco={'sides': [fur(), fringe(2)]}, share='cuisse', mirror=sx < 0)
        t = m.bone(f'tibia_{nm}', (x, 12, 2), j, rot=(16, 0, 0))
        m.cube(t, f'tibia_{nm}_cube', (x - 4, 2, -2), (8, 10, 8), FOURRURE_SOMBRE, deco={'sides': [fringe(2)]}, share='tibia', mirror=sx < 0)
        p = m.bone(f'pied_{nm}', (x, 3, 2), t, rot=(-6, 0, 0))
        m.cube(p, f'pied_{nm}_cube', (x - 5, 0, -6), (10, 4, 13), PEAU, share='pied', mirror=sx < 0)
        m.cube(p, f'pied_{nm}_griffes', (x - 4, 0, -7), (8, 2, 1), GIVRE, deco={'*': [frost_tip]}, share='griffes_pied')
    return m


COLORS = {'racine': 0, 'corps': 1, 'torse': 1, 'cristaux': 5, 'tete': 2, 'machoire': 2, 'bloc': 5}


def animations(m):
    P, M, SC = ek.key_poses, ek.M, ek.SC
    L = 'linear'
    HAUT = ['torse', 'tete', 'machoire'] + BRAS + AVBRAS + MAINS
    TOUT = ['corps'] + HAUT + list(JAMBES)
    # bras(...) : valeurs ecrites « +X = vers l'arriere » pour les bras (inversees ici vers la convention du kit, ou +X leve
    # un bras pendant vers l'avant)
    fl = lambda v: (-v[0], v[1], v[2])
    bras = lambda r, l: {'bras_droit': fl(r[0]), 'avant_bras_droit': fl(r[1]), 'main_droite': fl(r[2]),
                         'bras_gauche': fl(l[0]), 'avant_bras_gauche': fl(l[1]), 'main_gauche': fl(l[2])}

    # --- repos (4 s) : respiration lourde (le torse se souleve), regarde autour, se gratte l'epaule, les poings au sol
    a = m.anim('repos', 4.0, 'loop')
    P(a, [(0, {}), (1.0, {'torse': (3, 0, 0), 'tete': (-4, 18, 0)}), (2.0, {'torse': (-1, 0, 0), 'tete': (4, 0, 0)}),
          (3.0, {'torse': (3, 0, 0), 'tete': (-4, -18, 0)}), (4.0, {})], bones=['torse', 'tete'])
    P(a, [(0, {}), (1.4, {}), (1.7, bras(((-60, 0, 30), (-70, 0, 0), (0, 0, 0)), ((0, 0, 0),) * 3)),
          (1.85, bras(((-64, 0, 32), (-80, 0, 0), (0, 0, 0)), ((0, 0, 0),) * 3)), (2.0, bras(((-60, 0, 30), (-70, 0, 0), (0, 0, 0)), ((0, 0, 0),) * 3)),
          (2.15, bras(((-64, 0, 32), (-80, 0, 0), (0, 0, 0)), ((0, 0, 0),) * 3)), (2.5, {}), (4.0, {})], bones=BRAS + AVBRAS + MAINS)
    P(a, [(0, {}), (2.0, {'corps': (0, 0.6, 0)}), (4.0, {})], 'position', bones=['corps'])
    P(a, [(0, {}), (2.0, {'machoire': (6, 0, 0)}), (2.3, {}), (4.0, {})], bones=['machoire'])

    # --- marche (1,0 s, boucle) : demarche chaloupee, appui sur les poings, epaules qui roulent
    a = m.anim('marche', 1.0, 'loop')
    frames = []
    for i in range(9):
        ph = i / 8
        s, c = math.sin(2 * math.pi * ph), math.cos(2 * math.pi * ph)
        fr = M(ek.legs((22 * s, -20 * max(0.0, -c) - 4, -10 * s), (-22 * s, -20 * max(0.0, c) - 4, 10 * s), names=JAMBES),
               bras(((26 * s, 0, 0), (-8 * s, 0, 0), (0, 0, 0)), ((-26 * s, 0, 0), (8 * s, 0, 0), (0, 0, 0))),
               {'torse': (2 * math.sin(4 * math.pi * ph), 8 * s, 4 * s), 'corps': (0, -5 * s, 0), 'tete': (0, -6 * s, -3 * s)})
        frames.append((ph, fr, 'catmullrom'))
    P(a, frames, bones=TOUT)
    P(a, [(i / 8, {'corps': (0, 1.2 * abs(math.sin(2 * math.pi * i / 8)), 0)}, 'catmullrom') for i in range(9)], 'position', bones=['corps'])

    # --- martelement (1,0 s, frappe 0,5) : se dresse, leve les deux poings joints au-dessus de la tete, les abat au sol
    a = m.anim('martelement', 1.0, 'once')
    leve = M({'torse': (30, 0, 0), 'tete': (-14, 0, 0), 'machoire': (20, 0, 0)},
             bras(((-170, 0, -14), (-20, 0, 0), (0, 0, 0)), ((-170, 0, 14), (-20, 0, 0), (0, 0, 0))), ek.legs((10, -10, 0), (10, -10, 0), names=JAMBES))
    abat = M({'torse': (-30, 0, 0), 'tete': (14, 0, 0), 'machoire': (10, 0, 0)},
             bras(((-50, 0, -14), (-30, 0, 0), (10, 0, 0)), ((-50, 0, 14), (-30, 0, 0), (10, 0, 0))), ek.legs((40, -50, 10), (40, -50, 10), names=JAMBES))
    P(a, [(0, {}), (0.35, leve), (0.42, M(leve, {'torse': (6, 0, 0)})), (0.5, abat, L), (0.6, M(abat, {'torse': (4, 0, 0)})), (1.0, {})], bones=TOUT)
    P(a, [(0, {}), (0.35, {'corps': (0, 4, 2)}), (0.5, {'corps': (0, -5, -3)}, L), (0.6, {'corps': (0, -4, -3)}), (1.0, {})], 'position', bones=['corps'])

    # --- lancer (1,7 s, frappe 1,05) : plonge les mains dans la neige, arrache le bloc, le hisse au-dessus de la tete, le
    #     projette en avant de tout son corps
    a = m.anim('lancer', 1.7, 'once')
    plonge = M({'torse': (-36, 0, 0), 'tete': (16, 0, 0)}, bras(((-40, 0, -24), (-40, 0, 0), (0, 0, 0)), ((-40, 0, 24), (-40, 0, 0), (0, 0, 0))),
               ek.legs((50, -60, 10), (50, -60, 10), names=JAMBES))
    hisse = M({'torse': (26, 0, 0), 'tete': (-20, 0, 0), 'machoire': (24, 0, 0)},
              bras(((-180, 0, -20), (-10, 0, 0), (0, 0, 0)), ((-180, 0, 20), (-10, 0, 0), (0, 0, 0))), ek.legs((6, -8, 0), (6, -8, 0), names=JAMBES))
    arme = M(hisse, {'torse': (14, 0, 0)}, bras(((-200, 0, -20), (-30, 0, 0), (0, 0, 0)), ((-200, 0, 20), (-30, 0, 0), (0, 0, 0))))
    jette = M({'torse': (-28, 0, 0), 'tete': (6, 0, 0), 'machoire': (30, 0, 0)},
              bras(((-70, 0, -16), (-6, 0, 0), (0, 0, 0)), ((-70, 0, 16), (-6, 0, 0), (0, 0, 0))), ek.legs((30, -10, 0), (-20, -20, 0), names=JAMBES))
    P(a, [(0, {}), (0.3, plonge), (0.45, M(plonge, {'torse': (6, 0, 0)})), (0.75, hisse), (0.95, arme), (1.05, jette, L), (1.2, jette), (1.7, {})],
      bones=TOUT)
    P(a, [(0, {}), (0.3, {'corps': (0, -6, -1)}), (0.75, {'corps': (0, 2, 2)}), (0.95, {'corps': (0, 2, 3)}), (1.05, {'corps': (0, -1, -4)}, L),
          (1.7, {})], 'position', bones=['corps'])
    P(a, [(0, {}), (0.3, {'bloc': (0, -70, -20)}), (0.45, {'bloc': (0, -60, -18)}), (0.75, {'bloc': (0, 0, 0)}), (0.95, {'bloc': (0, 4, 8)}),
          (1.05, {'bloc': (0, 6, -10)}, L), (1.7, {'bloc': (0, 6, -10)})], 'position', bones=['bloc'])
    P(a, [(0, {}), (0.45, {'bloc': (0, 10, 0)}), (0.95, {'bloc': (-20, 20, 0)}), (1.05, {'bloc': (20, 30, 0)}, L), (1.7, {'bloc': (20, 30, 0)})], bones=['bloc'])

    # --- bond (2,0 s, frappe 1,15 = atterrissage) : s'accroupit, bondit bras leves, retombe poings en avant, se redresse
    a = m.anim('bond', 2.0, 'once')
    accroupi = M({'torse': (-30, 0, 0), 'tete': (20, 0, 0)}, bras(((-20, 0, -30), (-20, 0, 0), (0, 0, 0)), ((-20, 0, 30), (-20, 0, 0), (0, 0, 0))),
                 ek.legs((70, -90, 20), (70, -90, 20), names=JAMBES))
    vol = M({'torse': (20, 0, 0), 'tete': (-10, 0, 0), 'machoire': (30, 0, 0)},
            bras(((-160, 0, -40), (-20, 0, 0), (0, 0, 0)), ((-160, 0, 40), (-20, 0, 0), (0, 0, 0))), ek.legs((-10, 20, 0), (30, -40, 0), names=JAMBES))
    impact = M({'torse': (-40, 0, 0), 'tete': (24, 0, 0), 'machoire': (20, 0, 0)},
               bras(((-40, 0, -20), (-10, 0, 0), (0, 0, 0)), ((-40, 0, 20), (-10, 0, 0), (0, 0, 0))), ek.legs((80, -100, 20), (80, -100, 20), names=JAMBES))
    vib = [(0.32 + 0.06 * k, M(accroupi, {'torse': (0, 0, 2 if k % 2 else -2)}), L) for k in range(4)]
    P(a, [(0, {}), (0.3, accroupi)] + vib + [(0.6, accroupi), (0.7, vol, L), (1.05, M(vol, {'torse': (-20, 0, 0)})), (1.15, impact, L),
          (1.3, M(impact, {'torse': (6, 0, 0)})), (2.0, {})], bones=TOUT)
    P(a, [(0, {}), (0.3, {'corps': (0, -9, 0)}), (0.6, {'corps': (0, -9, 0)}), (0.7, {'corps': (0, 4, -2)}, L), (1.05, {'corps': (0, 2, -2)}),
          (1.15, {'corps': (0, -11, -3)}, L), (1.3, {'corps': (0, -10, -3)}), (2.0, {})], 'position', bones=['corps'])
    P(a, [(0, {'cristaux': SC(1)}), (0.6, {'cristaux': SC(1.2)}), (1.15, {'cristaux': SC(0.9)}, L), (1.5, {'cristaux': SC(1.05)}),
          (2.0, {'cristaux': SC(1)})], 'scale', bones=['cristaux'])

    # --- degats (0,5 s) : recule d'un coup, se tient l'epaule
    a = m.anim('degats', 0.5, 'once')
    choc = M({'torse': (18, 0, -8), 'tete': (-16, 14, 6), 'machoire': (20, 0, 0)},
             bras(((-30, 0, 30), (-40, 0, 0), (0, 0, 0)), ((10, 0, -20), (0, 0, 0), (0, 0, 0))))
    P(a, [(0, {}), (0.08, choc, L), (0.22, M(choc, {'torse': (-10, 0, 10), 'tete': (10, -20, -8)})), (0.5, {})], bones=HAUT)

    # --- mort (2,2 s, figee) : chancelle, tombe a genoux, s'ecroule face contre la neige
    a = m.anim('mort', 2.2, 'hold')
    chancelle = M({'torse': (16, 0, 12), 'tete': (-20, 0, 10), 'machoire': (24, 0, 0)},
                  bras(((-20, 0, 40), (-10, 0, 0), (0, 0, 0)), ((-30, 0, -50), (-10, 0, 0), (0, 0, 0))))
    genoux = M({'torse': (-10, 0, 0), 'tete': (20, 0, 0), 'machoire': (20, 0, 0)}, ek.legs((10, -95, 5), (10, -95, 5), names=JAMBES),
               bras(((-10, 0, -10), (-10, 0, 0), (0, 0, 0)), ((-10, 0, 10), (-10, 0, 0), (0, 0, 0))))
    face = M({'torse': (-70, 0, 0), 'tete': (30, 0, 10), 'machoire': (10, 0, 0)}, ek.legs((-55, -15, 0), (-45, -25, 0), names=JAMBES),
             bras(((-40, 0, -35), (-10, 0, 0), (0, 0, 0)), ((-30, 0, 40), (-20, 0, 0), (0, 0, 0))))
    P(a, [(0, {}), (0.4, chancelle), (0.9, genoux), (1.4, face, L), (1.55, M(face, {'torse': (6, 0, 0)})), (1.7, face), (2.2, face)], bones=TOUT)
    P(a, [(0, {}), (0.4, {'corps': (2, 0, 0)}), (0.9, {'corps': (0, -11, 0)}), (1.4, {'corps': (0, -19, -8)}, L), (2.2, {'corps': (0, -19, -8)})],
      'position', bones=['corps'])
