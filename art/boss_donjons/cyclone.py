# -*- coding: utf-8 -*-
"""L'Oeil du Cyclone : boss du Temple des Tempetes. « Des iles de marbre tenues ensemble par la foudre. » La statue du dieu des
tempetes du temple a ouvert son oeil : un colosse de marbre d'orage fendu, la foudre court dans ses felures. Pas de jambes :
sous sa ceinture de bronze, il n'est plus qu'un cyclone de nuages qui tourne et s'effile jusqu'au sol ; des eclats d'iles de
marbre orbitent autour de lui. Au milieu du front un seul grand oeil, iris en spirale de cyclone ; barbe et chevelure de nuage,
couronne d'eclats de marbre qui flottent et tournent au-dessus de sa tete ; epaulieres de bronze a tetes de dieux des vents,
manteau de nuee noire dans son dos. La main droite tient un javelot de foudre, la gauche une sphere de vent.

Attaques : foudre (au contact : il plante le javelot de foudre devant lui, la foudre fourche au sol), rafale (il pousse les
deux mains : un cone de vent qui projette), eclairs (il leve le javelot au ciel : la foudre tombe sur les joueurs), tornades
(phase 2 : il tourne sur lui-meme et lache trois tornades qui filent), grele (phase 2 : il leve la sphere : la grele tombe et
gele le sol sous les joueurs), tonnerre (phase 3 : il monte et retombe : coup de tonnerre, onde a sauter), oeil (au changement
de phase : il monte au-dessus du temple, invulnerable, au milieu d'un mur de cyclone ; seuls des courants ascendants qui
tournent autour de l'arene permettent de monter jusqu'a son oeil pour le frapper ; tous les deux coups l'oeil souffle et
rejette les assaillants ; quatre coups : il s'effondre, expose)."""
import math

import entity_kit as ek
from entity_kit import stamp
from style import (C_CYC, GLOW_CYC, MARBRE_ORAGE, MARBRE_ORAGE_CLAIR, NUAGE, NUAGE_SOMBRE, FOUDRE, OEIL, BRONZE_VENTS, BRONZE_POLI, OR)

KEY = 'cyclone'
TITLE = "L'Œil du Cyclone"
CLS = 'Cyclone'
ENTITY_CLASS = 'CycloneEntity'
VISIBLE_BOX = (3.2, 6.6, 0)
VIEW_SCALE = 1.9
SHEET_SCALE = 1.2
GIF_SCALE = 1.3
NOMS = ("L'Œil du Cyclone", 'The Eye of the Cyclone')
SONS = {
    'eveil': (1, "L'Œil du Cyclone s'ouvre", 'The Eye of the Cyclone opens'),
    'cri': (2, 'La tempête gronde', 'The storm rumbles'),
    'rugissement': (2, "L'Œil du Cyclone tonne", 'The Eye of the Cyclone thunders'),
    'foudre': (1, 'Le javelot de foudre frappe', 'The lightning spear strikes'),
    'rafale': (1, 'Une rafale de vent', 'A gust of wind'),
    'eclairs': (1, 'La foudre est appelée', 'Lightning is called down'),
    'eclair': (3, 'La foudre tombe', 'Lightning strikes'),
    'tornades': (1, 'Des tornades se lèvent', 'Tornadoes rise'),
    'tornade': (2, 'Une tornade file', 'A tornado rushes'),
    'grele': (1, 'La grêle tombe', 'Hail falls'),
    'tonnerre': (1, 'Coup de tonnerre', 'Thunderclap'),
    'oeil': (1, 'Le cyclone se referme', 'The cyclone closes in'),
    'courant': (1, 'Un courant ascendant', 'An updraft'),
    'souffle': (1, "L'Œil souffle", 'The Eye blows'),
    'coup_oeil': (2, "L'Œil est frappé", 'The Eye is struck'),
    'chute': (1, "L'Œil du Cyclone s'effondre", 'The Eye of the Cyclone collapses'),
    'orage': (1, "L'orage éclate", 'The storm breaks'),
    'touche': (3, "L'Œil du Cyclone est touché", 'The Eye of the Cyclone is hit'),
    'pas': (4, 'Le vent siffle', 'The wind whistles'),
    'mort': (1, "Le cyclone se dissipe", 'The cyclone fades'),
    'ambiance': (2, 'Vent de tempête', 'Storm wind'),
}
FRAPPES = {'eveil': 3.4, 'foudre': 0.6, 'rafale': 0.7, 'eclairs': 0.9, 'tornades': 0.8, 'grele': 0.8, 'tonnerre': 1.0}

ECLAIR = stamp(['....BB', '...Bb.', '..Bb..', '.BbbB.', '..bB..', '..Bb..', '.Bb...', 'Bb....'], C_CYC, glow=GLOW_CYC, ay='c')

RINGS = ['tourbillon_1', 'tourbillon_2', 'tourbillon_3', 'tourbillon_4', 'tourbillon_5']
SPIN = RINGS + ['iles', 'couronne']
BODY = ['corps', 'tete', 'cape', 'bras_d', 'avant_bras_d', 'main_d', 'foudre', 'bras_g', 'avant_bras_g', 'main_g', 'orbe']


def build():
    m = ek.Model(KEY, TITLE)
    cube = m.cube
    m.cube = lambda b, n, frm, size, mat, **kw: cube(b, n, frm, tuple(max(1, int(v + 0.5)) for v in size), mat, **kw)   # box UV : tailles entieres
    m.bone('racine', (0, 0, 0))
    co = m.bone('corps', (0, 42, 0), 'racine')
    # le cyclone : anneaux de nuages qui tournent et s'effilent jusqu'au sol
    for k, (y, h, r, n, w) in enumerate(((33, 7, 15, 8, 12), (25, 7, 11, 7, 10), (17, 7, 8, 6, 8), (9, 7, 5, 5, 6), (2, 7, 3, 4, 4))):
        t = m.bone(RINGS[k], (0, y, 0), co)
        for j in range(n):
            a = 360.0 * j / n + k * 17
            mat = NUAGE if j % 2 == 0 else NUAGE_SOMBRE
            m.cube(t, f'{RINGS[k]}_{j}', (-w / 2, y + (j % 2) * 2, -r - 2), (w, h, 4), mat, rot=(0, a, 24), origin=(0, y, 0), share=f'nuee_{k}')
        m.cube(t, f'{RINGS[k]}_coeur', (-r * 0.55, y, -r * 0.55), (r * 1.1, h, r * 1.1), NUAGE_SOMBRE, rot=(0, 45, 0), origin=(0, y, 0))
    # eclats d'iles de marbre qui orbitent autour de la taille
    il = m.bone('iles', (0, 38, 0), co)
    for j, (a, s, dy) in enumerate(((20, 8, 0), (110, 6, 4), (200, 7, -2), (290, 6, 3))):
        x, z = 18 * math.sin(math.radians(a)), -19 * math.cos(math.radians(a))
        m.cube(il, f'ile_{j}', (x - s / 2, 38 + dy, z - s / 2), (s, s - 1, s), MARBRE_ORAGE, rot=(0, a, 0), origin=(x, 38 + dy, z), share=f'ile_{s}')
        m.cube(il, f'ile_{j}_nuee', (x - s / 2 - 1, 36 + dy, z - s / 2 - 1), (s + 2, 2, s + 2), NUAGE, rot=(0, a, 0), origin=(x, 38 + dy, z), share=f'ile_nuee_{s}')
    # buste de marbre d'orage, ceinture et pectoral de bronze
    m.cube(co, 'ceinture', (-10, 40, -6), (20, 4, 12), BRONZE_POLI)
    m.cube(co, 'ventre', (-9, 43, -5), (18, 6, 10), MARBRE_ORAGE)
    m.cube(co, 'torse', (-12, 48, -6.5), (24, 16, 13), MARBRE_ORAGE)
    m.cube(co, 'pectoral', (-8, 51, -7.5), (16, 11, 1), BRONZE_VENTS, deco={'north': [ECLAIR]})
    m.cube(co, 'pectoral_bord', (-9, 61, -8), (18, 2, 2), OR)
    m.cube(co, 'cou', (-4, 64, -3.5), (8, 3, 7), MARBRE_ORAGE_CLAIR)
    # manteau de nuee noire dans le dos
    ca = m.bone('cape', (0, 63, 6), co)
    m.cube(ca, 'cape_haut', (-13, 46, 6), (26, 18, 3), NUAGE_SOMBRE)
    m.cube(ca, 'cape_bas', (-11, 36, 7), (22, 10, 3), NUAGE_SOMBRE)
    m.cube(ca, 'cape_bout', (-8, 30, 8), (16, 6, 3), NUAGE)
    # tete : oeil unique, arcade, barbe et chevelure de nuage, couronne d'eclats de marbre flottants
    te = m.bone('tete', (0, 67, 0), co)
    m.cube(te, 'crane', (-6.5, 66, -6), (13, 13, 12), MARBRE_ORAGE_CLAIR)
    m.cube(te, 'oeil', (-4.5, 69, -7), (9, 9, 1), OEIL)
    m.cube(te, 'arcade', (-7, 77.5, -7.5), (14, 2, 3), MARBRE_ORAGE)
    m.cube(te, 'pommettes', (-7, 67, -7), (14, 2, 2), MARBRE_ORAGE)
    m.cube(te, 'barbe', (-6, 61, -7), (12, 6, 5), NUAGE)
    m.cube(te, 'barbe_bas', (-4, 57, -6.5), (8, 4, 4), NUAGE)
    m.cube(te, 'barbe_pointe', (-2, 54, -6), (4, 3, 3), NUAGE_SOMBRE)
    m.cube(te, 'chevelure', (-8, 70, 1), (16, 12, 7), NUAGE)
    m.cube(te, 'chevelure_bas', (-6, 64, 4), (12, 7, 4), NUAGE_SOMBRE)
    cr = m.bone('couronne', (0, 82, 0), te)
    for j in range(6):
        a = 60 * j
        x, z = 9 * math.sin(math.radians(a)), -9 * math.cos(math.radians(a))
        m.cube(cr, f'eclat_{j}', (x - 1.5, 81 + (j % 2) * 2, z - 1.5), (3, 9 - (j % 2) * 3, 3), MARBRE_ORAGE_CLAIR,
               rot=(-14 * math.cos(math.radians(a)), 0, -14 * math.sin(math.radians(a))), origin=(x, 80, z), share=f'eclat_{j % 2}')
        m.cube(cr, f'eclat_{j}_foudre', (x - 1, 79, z - 1), (2, 2, 2), FOUDRE, share='eclat_foudre')
    # bras : epaulieres de bronze a tetes de vents, marbre, brassards ; javelot de foudre a droite, sphere de vent a gauche
    for s, sx in (('d', 1), ('g', -1)):
        x = sx * 16
        ba = m.bone(f'bras_{s}', (x, 62, 0), co, rot=(0, 0, 6 * sx))
        m.cube(ba, f'epauliere_{s}', (x - 4.5, 59, -5.5), (9, 7, 11), BRONZE_VENTS, share='epauliere')
        m.cube(ba, f'epauliere_{s}_bord', (x - 5, 58, -6), (10, 2, 12), OR, share='epauliere_bord')
        m.cube(ba, f'bras_{s}_haut', (x - 3, 47, -3), (6, 12, 6), MARBRE_ORAGE, share='bras_haut')
        ab = m.bone(f'avant_bras_{s}', (x, 48, 0), ba)
        m.cube(ab, f'avant_bras_{s}_m', (x - 2.5, 37, -2.5), (5, 11, 5), MARBRE_ORAGE, share='avant_bras')
        m.cube(ab, f'brassard_{s}', (x - 3, 38, -3), (6, 6, 6), BRONZE_POLI, share='brassard')
        mn = m.bone(f'main_{s}', (x, 37, 0), ab)
        m.cube(mn, f'main_{s}_m', (x - 2.5, 32, -2.5), (5, 5, 5), MARBRE_ORAGE_CLAIR, share='main')
    fo = m.bone('foudre', (16, 34, 0), 'main_d')                     # javelot de foudre en zigzag, hampe de bronze
    m.cube(fo, 'foudre_hampe', (15, 26, -1), (2, 16, 2), BRONZE_POLI)
    y, xx = 42, 16.0
    for k, (ln, ang) in enumerate(((10, 18), (9, -22), (10, 20), (8, -16))):
        m.cube(fo, f'foudre_{k}', (xx - 1.5, y, -1.5), (3, ln, 3), FOUDRE, rot=(0, 0, ang), origin=(xx, y, 0), share=f'foudre_{k}')
        xx -= ln * math.sin(math.radians(ang))
        y += ln * math.cos(math.radians(ang))
    m.cube(fo, 'foudre_pointe', (xx - 1.5, y - 1, -1.5), (3, 5, 3), OR, rot=(0, 45, 0), origin=(xx, y, 0))
    m.cube(fo, 'foudre_talon', (15.5, 21, -0.5), (1, 5, 1), FOUDRE)
    ob = m.bone('orbe', (-16, 28, 0), 'main_g')                       # sphere de vent : coeur de foudre, nuees croisees
    m.cube(ob, 'orbe_coeur', (-18, 26, -2), (4, 4, 4), FOUDRE)
    for k, rot in enumerate(((45, 0, 0), (0, 45, 0), (0, 0, 45))):
        m.cube(ob, f'orbe_nuee_{k}', (-19.5, 24.5, -3.5), (7, 7, 7), NUAGE, rot=rot, origin=(-16, 28, 0), share='orbe_nuee')
    return m


COLORS = {'racine': 0, 'corps': 0, 'tete': 2, 'couronne': 5, 'cape': 1, 'iles': 3, 'bras_d': 4, 'bras_g': 4, 'foudre': 1, 'orbe': 5,
          'tourbillon_1': 3, 'tourbillon_3': 3, 'tourbillon_5': 3}


def animations(m):
    SC = ek.SC
    L = 'linear'
    P = ek.key_poses

    def M(*ds):
        out = {}
        for d in ds:
            out.update(d)
        return out
    pose = {k: (0, 0, 0) for k in BODY}
    pose.update({'bras_d': (20, 0, 10), 'avant_bras_d': (40, 0, 0), 'foudre': (-40, 0, 0), 'bras_g': (16, 0, -14), 'avant_bras_g': (36, 0, 0),
                 'main_g': (-10, 0, 0)})

    def float_(a, dur, amp=1.4, n=1):
        ks = []
        for j in range(4 * n + 1):
            t = dur * j / (4 * n)
            ks.append((t, {'corps': (0, amp * (1 if j % 4 == 1 else -1 if j % 4 == 3 else 0), 0)}, 'catmullrom'))
        P(a, ks, 'position', bones=['corps'])

    def vortex(a, dur, speed=1):
        """Le cyclone tourne (anneaux alternes, plus vite vers le bas), les iles et la couronne orbitent : tours entiers."""
        steps = {'tourbillon_1': 45 * 2, 'tourbillon_2': -360 / 7 * 2, 'tourbillon_3': 60 * 3, 'tourbillon_4': -72 * 4, 'tourbillon_5': 90 * 5,
                 'iles': 90, 'couronne': -60}
        P(a, [(0, {b: (0, 0, 0) for b in SPIN}, L), (dur, {b: (0, v * speed, 0) for b, v in steps.items()}, L)], bones=SPIN)

    def cape(a, dur, amp=6, n=1):
        ks = []
        for j in range(2 * n + 1):
            ks.append((dur * j / (2 * n), {'cape': (amp * (1 if j % 2 == 0 else 0.3), 0, amp * 0.3 * (1 if j % 2 else -1))}, 'catmullrom'))
        P(a, ks, bones=['cape'])

    # --- repos (2 s) : il flotte, le cyclone tourne sous lui, le manteau de nuee ondule
    a = m.anim('repos', 2.0, 'loop')
    P(a, [(0, pose), (1.0, M(pose, {'bras_d': (24, 0, 12), 'bras_g': (20, 0, -16), 'tete': (-3, 4, 0)})), (2.0, pose)], bones=BODY)
    float_(a, 2.0)
    vortex(a, 2.0, 1)
    cape(a, 2.0, 6, 1)

    # --- marche (2 s) : il file penche en avant, le cyclone s'emballe
    a = m.anim('marche', 2.0, 'loop')
    av = M(pose, {'corps': (14, 0, 0), 'bras_d': (-10, 0, 16), 'bras_g': (-10, 0, -20), 'tete': (-10, 0, 0), 'cape': (24, 0, 0)})
    P(a, [(0, av), (1.0, M(av, {'corps': (11, 0, 0), 'cape': (30, 0, 0)})), (2.0, av)], bones=BODY)
    float_(a, 2.0, 1.0, 2)
    vortex(a, 2.0, 2)

    # --- eveil (4,6 s, frappe 3,4) : la statue est ramassee dans son cyclone, l'oeil ferme ; le vent se leve, il se deploie
    # bras au ciel, l'oeil s'ouvre et la foudre tombe sur le javelot
    a = m.anim('eveil', 4.6, 'once')
    ramasse = M(pose, {'corps': (26, 0, 0), 'tete': (30, 0, 0), 'bras_d': (-20, 0, 4), 'bras_g': (-20, 0, -4), 'avant_bras_d': (80, 0, 0),
                       'avant_bras_g': (80, 0, 0), 'cape': (40, 0, 0)})
    deploie = M(pose, {'corps': (-12, 0, 0), 'tete': (-18, 0, 0), 'bras_d': (170, 0, 24), 'avant_bras_d': (0, 0, 0), 'foudre': (0, 0, 0),
                       'bras_g': (80, 0, -70), 'avant_bras_g': (10, 0, 0), 'cape': (-10, 0, 0)})
    P(a, [(0, ramasse), (1.6, ramasse), (2.8, M(deploie, {'bras_d': (110, 0, 20)})), (3.4, deploie, L), (4.0, deploie), (4.6, pose)], bones=BODY)
    P(a, [(0, {'corps': (0, -18, 0)}), (1.6, {'corps': (0, -16, 0)}), (3.0, {'corps': (0, 4, 0)}), (3.6, {'corps': (0, 0, 0)})], 'position', bones=['corps'])
    P(a, [(0, {b: (0, 0, 0) for b in SPIN}), (4.6, {'tourbillon_1': (0, 360, 0), 'tourbillon_2': (0, -360, 0), 'tourbillon_3': (0, 540, 0),
                                                    'tourbillon_4': (0, -720, 0), 'tourbillon_5': (0, 900, 0), 'iles': (0, 180, 0), 'couronne': (0, -240, 0)}, 'catmullrom')],
      bones=SPIN)
    P(a, [(0, {'couronne': SC(0.3), 'iles': SC(0.4)}), (1.6, {'couronne': SC(0.3), 'iles': SC(0.4)}), (3.4, {'couronne': SC(1.15), 'iles': SC(1.1)}),
          (4.6, {'couronne': SC(1), 'iles': SC(1)})], 'scale', bones=['couronne', 'iles'])

    # --- foudre (1,2 s, frappe 0,6) : il leve le javelot et le plante devant lui
    a = m.anim('foudre', 1.2, 'once')
    leve = M(pose, {'bras_d': (150, 20, 20), 'avant_bras_d': (20, 0, 0), 'foudre': (160, 0, 0), 'corps': (-8, 18, 0), 'tete': (-6, 0, 0)})
    plante = M(pose, {'bras_d': (60, -10, 6), 'avant_bras_d': (10, 0, 0), 'foudre': (150, 0, 0), 'corps': (18, -14, 0), 'tete': (8, 0, 0)})
    P(a, [(0, pose), (0.45, leve), (0.6, plante, L), (0.9, plante), (1.2, pose)], bones=BODY)
    float_(a, 1.2, 0.8)
    vortex(a, 1.2, 1)

    # --- rafale (1,4 s, frappe 0,7) : il ramene les deux mains a l'epaule et les pousse devant lui, le manteau claque
    a = m.anim('rafale', 1.4, 'once')
    arme = M(pose, {'bras_d': (60, 0, 50), 'bras_g': (60, 0, -50), 'avant_bras_d': (100, 0, 0), 'avant_bras_g': (100, 0, 0), 'corps': (-14, 0, 0),
                    'cape': (-14, 0, 0)})
    pousse = M(pose, {'bras_d': (95, 0, 8), 'bras_g': (95, 0, -8), 'avant_bras_d': (0, 0, 0), 'avant_bras_g': (0, 0, 0), 'main_d': (-50, 0, 0),
                      'main_g': (-50, 0, 0), 'corps': (16, 0, 0), 'cape': (40, 0, 0), 'foudre': (-70, 0, 0)})
    P(a, [(0, pose), (0.5, arme), (0.7, pousse, L), (1.0, pousse), (1.4, pose)], bones=BODY)
    vortex(a, 1.4, 2)

    # --- eclairs (1,8 s, frappe 0,9) : il leve le javelot au ciel, la tete renversee, la couronne s'ecarte
    a = m.anim('eclairs', 1.8, 'once')
    ciel = M(pose, {'bras_d': (175, 0, 12), 'avant_bras_d': (0, 0, 0), 'foudre': (0, 0, 0), 'bras_g': (40, 0, -60), 'tete': (-24, 0, 0),
                    'corps': (-10, 0, 0)})
    P(a, [(0, pose), (0.6, ciel), (0.9, M(ciel, {'bras_d': (180, 0, 8)}), L), (1.4, ciel), (1.8, pose)], bones=BODY)
    P(a, [(0, {'couronne': SC(1)}), (0.7, {'couronne': SC(1.35)}), (1.4, {'couronne': SC(1.35)}), (1.8, {'couronne': SC(1)})], 'scale', bones=['couronne'])
    vortex(a, 1.8, 1)
    float_(a, 1.8, 1.4)

    # --- tornades (1,6 s, frappe 0,8) : il tourne sur lui-meme bras tendus et lache les tornades
    a = m.anim('tornades', 1.6, 'once')
    tend = M(pose, {'bras_d': (80, 0, 80), 'bras_g': (80, 0, -80), 'avant_bras_d': (0, 0, 0), 'avant_bras_g': (0, 0, 0), 'cape': (30, 0, 0)})
    P(a, [(0, pose), (0.3, tend), (0.8, M(tend, {'corps': (0, 360, 0)}), L), (1.2, M(tend, {'corps': (0, 360, 0)})), (1.6, M(pose, {'corps': (0, 360, 0)}))],
      bones=BODY)
    vortex(a, 1.6, 3)

    # --- grele (1,6 s, frappe 0,8) : il leve la sphere de vent au-dessus de sa tete et l'ecrase dans sa paume
    a = m.anim('grele', 1.6, 'once')
    sphere = M(pose, {'bras_g': (165, 0, -10), 'avant_bras_g': (10, 0, 0), 'main_g': (0, 0, 0), 'tete': (-16, 0, 0)})
    ecrase = M(sphere, {'avant_bras_g': (50, 0, 0), 'bras_g': (150, 0, -14)})
    P(a, [(0, pose), (0.5, sphere), (0.8, ecrase, L), (1.3, ecrase), (1.6, pose)], bones=BODY)
    P(a, [(0, {'orbe': SC(1)}), (0.5, {'orbe': SC(1.4)}), (0.8, {'orbe': SC(0.6)}, L), (1.3, {'orbe': SC(0.8)}), (1.6, {'orbe': SC(1)})], 'scale', bones=['orbe'])
    vortex(a, 1.6, 1)

    # --- tonnerre (2 s, frappe 1,0) : il monte, se ramasse, puis retombe et frappe le sol des deux poings
    a = m.anim('tonnerre', 2.0, 'once')
    haut = M(pose, {'bras_d': (170, 0, 30), 'bras_g': (170, 0, -30), 'avant_bras_d': (30, 0, 0), 'avant_bras_g': (30, 0, 0), 'corps': (-14, 0, 0),
                    'tete': (-10, 0, 0)})
    frappe = M(pose, {'bras_d': (80, 0, 20), 'bras_g': (80, 0, -20), 'avant_bras_d': (0, 0, 0), 'avant_bras_g': (0, 0, 0), 'corps': (34, 0, 0),
                      'tete': (14, 0, 0), 'cape': (-30, 0, 0)})
    P(a, [(0, pose), (0.7, haut), (1.0, frappe, L), (1.5, frappe), (2.0, pose)], bones=BODY)
    P(a, [(0, {'corps': (0, 0, 0)}), (0.7, {'corps': (0, 22, 0)}), (1.0, {'corps': (0, -6, 0)}, L), (1.4, {'corps': (0, -4, 0)}), (2.0, {'corps': (0, 0, 0)})],
      'position', bones=['corps'])
    vortex(a, 2.0, 1)

    # --- oeil (2 s, boucle) : il plane haut, bras ouverts, la tete penchee vers l'arene, le cyclone s'elargit
    a = m.anim('oeil', 2.0, 'loop')
    plane = M(pose, {'bras_d': (50, 0, 70), 'bras_g': (50, 0, -70), 'avant_bras_d': (20, 0, 0), 'avant_bras_g': (20, 0, 0), 'tete': (14, 0, 0),
                     'corps': (6, 0, 0), 'foudre': (-60, 0, 0)})
    P(a, [(0, plane), (1.0, M(plane, {'bras_d': (56, 0, 76), 'bras_g': (56, 0, -76)})), (2.0, plane)], bones=BODY)
    P(a, [(0, {b: SC(1.25) for b in RINGS}), (2.0, {b: SC(1.25) for b in RINGS})], 'scale', bones=RINGS)
    vortex(a, 2.0, 3)
    float_(a, 2.0, 1.6)

    # --- degats (0,5 s) : il recule, la tete rejetee
    a = m.anim('degats', 0.5, 'once')
    choc = M(pose, {'corps': (-14, 8, 0), 'tete': (-14, -8, 6)})
    P(a, [(0, pose), (0.08, choc, L), (0.25, M(choc, {'tete': (-6, -4, 0)})), (0.5, pose)], bones=BODY)

    # --- mort (3,8 s, figee) : l'oeil s'eteint, le cyclone ralentit et se defait, la statue tombe en avant
    a = m.anim('mort', 3.8, 'hold')
    cri = M(pose, {'tete': (-26, 0, 0), 'bras_d': (140, 0, 50), 'bras_g': (140, 0, -50), 'corps': (-12, 0, 0)})
    tombe = M(pose, {'corps': (78, 0, 8), 'tete': (20, 0, 10), 'bras_d': (-20, 0, 50), 'bras_g': (-30, 0, -60), 'avant_bras_d': (0, 0, 0),
                     'avant_bras_g': (0, 0, 0), 'cape': (-40, 0, 0)})
    P(a, [(0, pose), (0.4, cri, L), (1.4, cri), (2.6, tombe), (3.8, tombe)], bones=BODY)
    P(a, [(0, {}), (1.4, {}), (2.6, {'corps': (0, -22, 0)}, L), (2.9, {'corps': (0, -20, 0)}), (3.8, {'corps': (0, -21, 0)})], 'position', bones=['corps'])
    P(a, [(0, {b: (0, 0, 0) for b in SPIN}), (2.6, {'tourbillon_1': (0, 200, 0), 'tourbillon_2': (0, -240, 0), 'tourbillon_3': (0, 280, 0),
                                                    'tourbillon_4': (0, -300, 0), 'tourbillon_5': (0, 320, 0), 'iles': (0, 60, 0), 'couronne': (0, -80, 0)}),
          (3.8, {'tourbillon_1': (0, 210, 0), 'tourbillon_2': (0, -250, 0), 'tourbillon_3': (0, 290, 0), 'tourbillon_4': (0, -310, 0), 'tourbillon_5': (0, 330, 0),
                 'iles': (0, 62, 0), 'couronne': (0, -82, 0)})], bones=SPIN)
    P(a, [(0, {b: SC(1) for b in RINGS + ['couronne', 'iles']}), (1.6, {b: SC(1) for b in RINGS + ['couronne', 'iles']}),
          (3.0, {b: SC(0.05) for b in RINGS + ['couronne', 'iles']}), (3.8, {b: SC(0.05) for b in RINGS + ['couronne', 'iles']})], 'scale',
      bones=RINGS + ['couronne', 'iles'])
    return m
