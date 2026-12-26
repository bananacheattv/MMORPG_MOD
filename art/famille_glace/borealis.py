# -*- coding: utf-8 -*-
"""Borealis, le Mammouth des Glaces : boss de la famille des glaces (Cervigel, Yetigel, Oursigel, Hermigel, Harfangel).
Mammouth colossal a l'epaisse toison blanche aux meches bleutees qui pend en jupe jusqu'aux genoux, bosse d'epaules
couronnee de grands cristaux de glace lumineux, tete en dome aux petits yeux de givre, trompe velue, deux immenses
defenses de glace translucide cerclees d'argent runique qui s'enroulent vers le haut, pattes-colonnes aux ongles de givre.
Attaques : defenses (fauche devant lui), pietinement (se cabre et retombe : onde de givre a sauter), barrissement (trompe
au ciel : souffle glace en cone qui gele), charge (tete baissee, ruee qui laisse une ligne de pics), grele (les cristaux du
dos crachent des blocs de glace sur des cercles annonces), appel (barrit vers le ciel : la famille des glaces accourt),
hiver eternel (se dresse, les cristaux s'embrasent, retombe : lignes de pics en etoile et onde de givre)."""
import math

import entity_kit as ek
from entity_kit import stamp
from style import (C, GLOW, P_FOURRURE, FOURRURE, FOURRURE_DOS, FOURRURE_SOMBRE, PEAU, GLACE, GIVRE, ARGENT,
                   eyes, fur, fringe, frost_top, crystal, frost_tip, silver_band)

KEY = 'borealis'
TITLE = 'Boréalis, le Mammouth des Glaces'
CLS = 'Borealis'
ENTITY_CLASS = 'BorealisEntity'
VISIBLE_BOX = (3.0, 3.2, 0)
VIEW_SCALE = 2.0
SHEET_SCALE = 1.2
GIF_SCALE = 1.3
NOMS = ('Boréalis, le Mammouth des Glaces', 'Borealis, the Ice Mammoth')
SONS = {
    'eveil': (1, 'Boréalis se réveille', 'Borealis awakens'),
    'barrissement': (2, 'Boréalis barrit', 'Borealis trumpets'),
    'defenses': (1, 'Les défenses de Boréalis fauchent', "Borealis's tusks sweep"),
    'fracas': (2, 'Le sol gelé se fend', 'The frozen ground cracks'),
    'souffle': (1, 'Un souffle glacé déferle', 'An icy blast surges'),
    'charge': (1, 'Boréalis charge', 'Borealis charges'),
    'grele': (1, 'Les cristaux de Boréalis crépitent', "Borealis's crystals crackle"),
    'bloc': (3, 'Un bloc de glace s’écrase', 'An ice block crashes'),
    'hiver': (1, 'L’hiver éternel s’abat', 'Eternal winter falls'),
    'pas': (4, 'Des pas colossaux font trembler la glace', 'Colossal steps shake the ice'),
    'cri': (2, 'Boréalis gronde de douleur', 'Borealis rumbles in pain'),
    'mort': (1, 'Boréalis s’effondre', 'Borealis collapses'),
    'ambiance': (2, 'Boréalis souffle bruyamment', 'Borealis snorts'),
}
FRAPPES = {'eveil': 2.0, 'defenses': 0.65, 'pietinement': 1.1, 'barrissement': 0.8, 'charge': 0.6, 'grele': 1.0, 'appel': 1.2, 'hiver': 1.7}

ONGLES = stamp(['G.G.G'], C, glow=GLOW, ay='b', dy=0)

AV = ['cuisse_avd', 'cuisse_avg', 'pied_avd', 'pied_avg']
AR = ['cuisse_ard', 'cuisse_arg', 'pied_ard', 'pied_arg']
TROMPE = ['trompe_1', 'trompe_2', 'trompe_3']
DEF = ['defense_d', 'defense_d2', 'defense_d3', 'defense_g', 'defense_g2', 'defense_g3']


def build():
    m = ek.Model(KEY, TITLE)
    m.bone('racine', (0, 0, 0))
    ma = m.bone('masse', (-20, 0, 0), 'racine')
    co = m.bone('corps', (0, 46, 14), ma)
    # tronc massif, bosse d'epaules, croupe qui descend, jupe de longues meches
    m.cube(co, 'tronc', (-19, 34, -24), (38, 32, 50), FOURRURE, deco={'sides': [fur(2, 2, 6)], 'up': [frost_top]})
    m.cube(co, 'bosse', (-17, 62, -26), (34, 14, 26), FOURRURE_DOS, deco={'*': [fur(2, 2, 5)], 'up': [frost_top]})
    m.cube(co, 'croupe', (-16, 62, 0), (32, 7, 24), FOURRURE_DOS, deco={'sides': [fur()], 'up': [frost_top]})
    m.cube(co, 'jupe', (-20.5, 24, -25), (41, 14, 52), FOURRURE, deco={'sides': [fur(2, 2, 6), fringe(6, P_FOURRURE[3])]})
    m.cube(co, 'poitrail', (-15, 26, -28), (30, 30, 6), FOURRURE, deco={'sides': [fur(), fringe(5, P_FOURRURE[3])]})
    cr = m.bone('cristaux', (0, 74, -14), co)
    for i, (x, z, h, rx, rz) in enumerate(((-9, -20, 14, -16, 22), (0, -18, 20, -10, 0), (9, -20, 14, -16, -22), (-6, -8, 11, 12, 18),
                                          (6, -8, 11, 12, -18), (0, -6, 15, 18, 0), (-12, -14, 9, 0, 40), (12, -14, 9, 0, -40))):
        w = 6 if h >= 14 else 4
        m.cube(cr, f'cristal_{i}', (x - w / 2, 74, z - w / 2), (w, h, w), GLACE, deco={'*': [crystal]}, rot=(rx, 0, rz), origin=(x, 74, z))
    q = m.bone('queue', (0, 60, 26), co, rot=(12, 0, 0))
    m.cube(q, 'queue_cube', (-2, 46, 25), (4, 14, 4), FOURRURE_SOMBRE, deco={'sides': [fur()]})
    m.cube(q, 'queue_touffe', (-3, 40, 24.5), (6, 7, 5), FOURRURE, deco={'sides': [fringe(2)]})
    # tete en dome, petits yeux de givre, oreilles, trompe, defenses de glace
    te = m.bone('tete', (0, 60, -24), co)
    m.cube(te, 'crane', (-13, 42, -44), (26, 28, 21), FOURRURE, deco={'north': [eyes(2, 14, 9)], 'sides': [fur()], 'up': [frost_top]})
    m.cube(te, 'dome', (-10, 70, -40), (20, 7, 15), FOURRURE_DOS, deco={'*': [fur()], 'up': [frost_top]})
    m.cube(te, 'front', (-9, 42, -47), (18, 16, 3), FOURRURE_SOMBRE, deco={'north': [fur()]})
    for side, sx in (('d', 1), ('g', -1)):
        b = m.bone(f'oreille_{side}', (13 * sx, 58, -32), te)
        m.cube(b, f'oreille_{side}_cube', ((13 if sx > 0 else -17), 50, -36), (4, 12, 9), FOURRURE_SOMBRE, deco={'sides': [fringe(2)]},
               share='oreille_b', mirror=sx < 0)
    t1 = m.bone('trompe_1', (0, 46, -46), te)
    m.cube(t1, 'trompe_1_cube', (-5, 30, -51), (10, 17, 9), FOURRURE_DOS, deco={'sides': [fur(3, 1, 4)]})
    t2 = m.bone('trompe_2', (0, 31, -47), t1)
    m.cube(t2, 'trompe_2_cube', (-4, 17, -50.5), (8, 15, 7), FOURRURE_DOS, deco={'sides': [fur(3, 1, 4)]})
    t3 = m.bone('trompe_3', (0, 18, -47), t2)
    m.cube(t3, 'trompe_3_cube', (-3, 7, -49.5), (6, 12, 5), PEAU)
    m.cube(t3, 'trompe_bout', (-3.5, 4, -50), (7, 3, 6), PEAU, deco={'down': [stamp(['K.K'], C)]})
    for side, sx in (('d', 1), ('g', -1)):
        x = 8 * sx
        a = m.bone(f'defense_{side}', (x, 44, -43), te, rot=(38, 0, -12 * sx))
        m.cube(a, f'defense_{side}_base', (x - 3.5, 40, -46.5), (7, 5, 7), ARGENT, deco={'*': [silver_band]}, share='anneau_def')
        m.cube(a, f'defense_{side}_1', (x - 3, 28, -46), (6, 14, 6), GLACE, deco={'*': [crystal]}, share='defense_1')
        b = m.bone(f'defense_{side}2', (x, 29, -43), a, rot=(55, 0, -10 * sx))
        m.cube(b, f'defense_{side}_2', (x - 2.5, 16, -45.5), (5, 14, 5), GLACE, deco={'*': [crystal]}, share='defense_2')
        m.cube(b, f'defense_{side}_bague', (x - 3, 22, -46), (6, 2, 6), ARGENT, deco={'*': [silver_band]}, share='bague_def')
        c = m.bone(f'defense_{side}3', (x, 17, -43), b, rot=(50, 0, -8 * sx))
        m.cube(c, f'defense_{side}_3', (x - 2, 6, -45), (4, 12, 4), GLACE, deco={'*': [crystal]}, share='defense_3')
        m.cube(c, f'defense_{side}_pointe', (x - 1, 1, -44), (2, 5, 2), GIVRE, deco={'*': [frost_tip]}, share='pointe_def')
    # pattes-colonnes : avant (portees par le corps), arriere (sur la masse : elles restent au sol quand il se cabre)
    for k in ('avd', 'avg', 'ard', 'arg'):
        sx = 1 if k.endswith('d') else -1
        front = k.startswith('av')
        x, z = 12 * sx, (-14 if front else 16)
        parent = co if front else ma
        cu = m.bone(f'cuisse_{k}', (x, 36, z), parent)
        m.cube(cu, f'cuisse_{k}_cube', (x - 6.5, 16, z - 6.5), (13, 22, 13), FOURRURE, deco={'sides': [fur(), fringe(3, P_FOURRURE[3])]},
               share='cuisse_b', mirror=sx < 0)
        pi = m.bone(f'pied_{k}', (x, 16, z), cu)
        m.cube(pi, f'pied_{k}_cube', (x - 6, 0, z - 6), (12, 17, 12), FOURRURE_DOS, deco={'sides': [fur(), fringe(2)]}, share='pied_b')
        m.cube(pi, f'pied_{k}_sole', (x - 6.5, 0, z - 6.5), (13, 3, 13), PEAU, deco={'north': [ONGLES]}, share='sole_b')
    return m


COLORS = {'racine': 0, 'masse': 0, 'corps': 1, 'cristaux': 5, 'tete': 2, 'trompe_1': 3, 'defense_d': 5, 'defense_g': 5, 'queue': 4}


def animations(m):
    P, M, SC = ek.key_poses, ek.M, ek.SC
    L = 'linear'
    TOUT = AV + AR + ['corps', 'tete', 'queue', 'oreille_d', 'oreille_g'] + TROMPE
    legs = lambda avd=0, avg=0, ard=0, arg=0, pav=0, par=0: {
        'cuisse_avd': (avd, 0, 0), 'cuisse_avg': (avg, 0, 0), 'cuisse_ard': (ard, 0, 0), 'cuisse_arg': (arg, 0, 0),
        'pied_avd': (pav, 0, 0), 'pied_avg': (pav, 0, 0), 'pied_ard': (par, 0, 0), 'pied_arg': (par, 0, 0)}
    trompe = lambda a, b=None, c=None: {'trompe_1': (a, 0, 0), 'trompe_2': (b if b is not None else a * 0.8, 0, 0),
                                        'trompe_3': (c if c is not None else a * 0.6, 0, 0)}

    # --- repos (3 s) : respire lourdement, la trompe se balance et s'enroule, oreilles et queue battent
    a = m.anim('repos', 3.0, 'loop')
    fr = []
    for i in range(13):
        ph = i / 12
        s, c = math.sin(2 * math.pi * ph), math.cos(2 * math.pi * ph)
        fr.append((3.0 * ph, M(trompe(6 + 6 * s, 10 + 10 * s, 14 + 14 * max(0.0, s)), {'trompe_1': (0, 0, 5 * c)}, {
            'tete': (2 * s, 3 * math.sin(4 * math.pi * ph), 0), 'oreille_d': (0, 14 * max(0.0, math.sin(6 * math.pi * ph)), 0),
            'oreille_g': (0, -14 * max(0.0, math.sin(6 * math.pi * ph + 1)), 0), 'queue': (0, 0, 18 * math.sin(4 * math.pi * ph))}), 'catmullrom'))
    P(a, fr, bones=TOUT)
    P(a, [(3.0 * i / 12, {'corps': SC(1 + 0.012 * math.sin(2 * math.pi * i / 12))}, 'catmullrom') for i in range(13)], 'scale', bones=['corps'])

    # --- marche (1,6 s, boucle) : pas lourds en diagonale, le corps tangue, la tete dodeline
    a = m.anim('marche', 1.6, 'loop')
    fr = []
    for i in range(9):
        ph = i / 8
        s, c = math.sin(2 * math.pi * ph), math.cos(2 * math.pi * ph)
        fr.append((1.6 * ph, M(legs(22 * s, -22 * s, -22 * s, 22 * s), {'pied_avd': (-14 * max(0.0, -s), 0, 0), 'pied_avg': (-14 * max(0.0, s), 0, 0),
                                                                  'pied_ard': (16 * max(0.0, s), 0, 0), 'pied_arg': (16 * max(0.0, -s), 0, 0)},
                               {'corps': (0, 0, 2.5 * s), 'tete': (3 * c, 3 * s, 0), 'queue': (0, 0, 12 * s)}, trompe(8 + 8 * c, 8, 6)), 'catmullrom'))
    P(a, fr, bones=TOUT)
    P(a, [(1.6 * i / 8, {'corps': (0, -1.2 * abs(math.cos(2 * math.pi * i / 8)), 0)}, 'catmullrom') for i in range(9)], 'position', bones=['corps'])

    # --- eveil (3 s, frappe 2,0) : couche sous le givre, il se releve pattes avant puis arriere, se cabre et barrit
    a = m.anim('eveil', 3.0, 'once')
    couche = M(legs(-80, -80, 80, 80, 150, -150), {'tete': (24, 0, 0), 'queue': (-30, 0, 0)}, trompe(-10, 30, 40))
    avant = M(legs(0, 0, 80, 80, 0, -150), {'corps': (8, 0, 0), 'tete': (10, 0, 0)}, trompe(10))
    cabre = M(legs(-50, -30, -10, -10, 50, 20), {'corps': (26, 0, 0), 'tete': (-30, 0, 0), 'queue': (20, 0, 0)}, trompe(150, 30, 20))
    P(a, [(0, couche), (0.8, couche), (1.3, avant), (1.7, M(cabre, {'corps': (-6, 0, 0)})), (2.0, cabre, L), (2.4, M(cabre, {'tete': (0, 10, 0)})),
          (2.7, M(cabre, {'corps': (-26, 0, 0)}, legs(10, 10, 0, 0, -10)), L), (3.0, {})], bones=TOUT)
    P(a, [(0, {'masse': (0, -18, 0)}), (0.8, {'masse': (0, -18, 0)}), (1.3, {'masse': (0, -9, 0)}), (1.8, {'masse': (0, 0, 0)}), (3.0, {})],
      'position', bones=['masse'])
    P(a, [(0, {'cristaux': SC(0.6)}), (1.2, {'cristaux': SC(0.8)}), (2.0, {'cristaux': SC(1.25)}, L), (3.0, {'cristaux': SC(1)})], 'scale', bones=['cristaux'])

    # --- defenses (1,2 s, frappe 0,65) : baisse la tete a gauche, puis fauche vers la droite et vers le haut avec les defenses
    a = m.anim('defenses', 1.2, 'once')
    arme = M({'tete': (30, 30, -10), 'corps': (0, 10, 0)}, trompe(-20, 10, 10), legs(10, -10))
    fauche = M({'tete': (-25, -35, 14), 'corps': (-2, -12, 0)}, trompe(30, 20, 10), legs(-14, 16))
    P(a, [(0, {}), (0.45, arme), (0.65, fauche, L), (0.8, M(fauche, {'tete': (-6, -6, 0)})), (1.2, {})], bones=TOUT)

    # --- pietinement (1,8 s, frappe 1,1) : se cabre (pattes avant battant l'air), puis retombe de tout son poids
    a = m.anim('pietinement', 1.8, 'once')
    haut = M(legs(-60, -40, -8, -8, 70, 10), {'corps': (34, 0, 0), 'tete': (-28, 0, 0), 'queue': (30, 0, 0)}, trompe(120, 20, 10))
    P(a, [(0, {}), (0.5, haut), (0.7, M(haut, legs(30, -30))), (0.9, M(haut, legs(-20, 20), {'corps': (4, 0, 0)})), (1.1, M(legs(20, 20, 0, 0, -20),
          {'corps': (-6, 0, 0), 'tete': (14, 0, 0)}, trompe(-20, 20, 10)), L), (1.25, M(legs(10, 10), {'corps': (-3, 0, 0), 'tete': (8, 0, 0)})), (1.8, {})],
      bones=TOUT)
    P(a, [(0, {}), (1.1, {'corps': (0, -2, 0)}, L), (1.25, {'corps': (0, -1, 0)}), (1.8, {})], 'position', bones=['corps'])

    # --- barrissement (1,6 s, frappe 0,8) : leve la tete et la trompe au ciel, gonfle, puis barrit vers l'avant
    a = m.anim('barrissement', 1.6, 'once')
    gonfle = M({'tete': (-34, 0, 0), 'corps': (6, 0, 0), 'oreille_d': (0, 40, 0), 'oreille_g': (0, -40, 0)}, trompe(150, 40, 30), legs(-6, -6, 4, 4))
    souffle = M({'tete': (-14, 0, 0), 'corps': (-4, 0, 0), 'oreille_d': (0, 50, 0), 'oreille_g': (0, -50, 0)}, trompe(80, -20, -30), legs(8, 8))
    vib = [(0.82 + 0.08 * k, M(souffle, {'tete': (0, 4 if k % 2 else -4, 0)}), L) for k in range(6)]
    P(a, [(0, {}), (0.6, gonfle), (0.8, souffle, L)] + vib + [(1.6, {})], bones=TOUT)
    P(a, [(0, {'corps': SC(1)}), (0.6, {'corps': SC(1.04)}), (0.8, {'corps': SC(1)}, L)], 'scale', bones=['corps'])

    # --- charge (1,5 s, frappe 0,6) : gratte le sol, baisse la tete, defenses en avant ; puis galop (0,6 -> 1,3)
    a = m.anim('charge', 1.5, 'once')
    baisse = M({'tete': (32, 0, 0), 'corps': (-6, 0, 0)}, trompe(-30, 20, 30), legs(0, 0, 10, 10))
    fr = [(0, {}), (0.2, M(baisse, legs(-30, 0))), (0.35, M(baisse, legs(10, 0))), (0.5, M(baisse, legs(-30, 0)))]
    for i in range(5):
        s = 1 if i % 2 == 0 else -1
        fr.append((0.6 + 0.15 * i, M(baisse, legs(40 * s, 40 * s, -40 * s, -40 * s, -20, 20), {'corps': (-4 * s - 4, 0, 0)}), L))
    fr += [(1.3, M(baisse, legs(-30, -30, 10, 10, 20), {'corps': (10, 0, 0)})), (1.5, {})]
    P(a, fr, bones=TOUT)

    # --- grele (2 s, frappe 1,0) : trepigne deux fois, la bosse de cristaux grandit et palpite, crache la glace vers le ciel
    a = m.anim('grele', 2.0, 'once')
    trep = lambda k: M(legs(-30 if k else 0, 0 if k else -30), {'corps': (6, 0, 0), 'tete': (-10, 0, 0)}, trompe(30))
    P(a, [(0, {}), (0.3, trep(1)), (0.45, M(legs(10, 0), {'corps': (2, 0, 0)}), L), (0.65, trep(0)), (0.8, M(legs(0, 10), {'corps': (2, 0, 0)}), L),
          (0.95, M({'corps': (-6, 0, 0), 'tete': (12, 0, 0)}, trompe(-10))), (1.0, M({'corps': (-8, 0, 0), 'tete': (16, 0, 0)}, trompe(-20)), L),
          (1.3, M({'corps': (-4, 0, 0), 'tete': (6, 0, 0)})), (2.0, {})], bones=TOUT)
    P(a, [(0, {'cristaux': SC(1)}), (0.8, {'cristaux': SC(1.3)}), (0.95, {'cristaux': SC(1.45)}), (1.0, {'cristaux': SC(0.9)}, L), (1.4, {'cristaux': SC(1.1)}),
          (2.0, {'cristaux': SC(1)})], 'scale', bones=['cristaux'])

    # --- appel (2 s, frappe 1,2) : se cabre a demi, barrit vers le ciel en balancant la tete
    a = m.anim('appel', 2.0, 'once')
    ciel = M({'corps': (16, 0, 0), 'tete': (-40, 0, 0), 'oreille_d': (0, 40, 0), 'oreille_g': (0, -40, 0)}, trompe(170, 30, 20), legs(-30, -20, -4, -4, 30))
    P(a, [(0, {}), (0.8, M(ciel, {'corps': (-6, 0, 0)})), (1.2, ciel, L), (1.45, M(ciel, {'tete': (0, 16, 0)})), (1.7, M(ciel, {'tete': (0, -16, 0)})),
          (2.0, {})], bones=TOUT)

    # --- hiver eternel (2,6 s, frappe 1,7) : se dresse presque a la verticale, les cristaux s'embrasent, retombe en ecrasant le sol
    a = m.anim('hiver', 2.6, 'once')
    dresse = M(legs(-70, -70, -14, -14, 80, 10), {'corps': (48, 0, 0), 'tete': (-40, 0, 0), 'queue': (40, 0, 0)}, trompe(160, 30, 20))
    P(a, [(0, {}), (0.7, M(dresse, {'corps': (-10, 0, 0)})), (1.3, dresse), (1.5, M(dresse, {'corps': (4, 0, 0)})),
          (1.7, M(legs(30, 30, 0, 0, -30), {'corps': (-10, 0, 0), 'tete': (20, 0, 0)}, trompe(-30, 20, 10)), L),
          (1.9, M(legs(14, 14), {'corps': (-5, 0, 0), 'tete': (12, 0, 0)})), (2.6, {})], bones=TOUT)
    P(a, [(0, {}), (1.7, {'corps': (0, -3, 0)}, L), (1.9, {'corps': (0, -1.5, 0)}), (2.6, {})], 'position', bones=['corps'])
    P(a, [(0, {'cristaux': SC(1)}), (1.0, {'cristaux': SC(1.4)}), (1.6, {'cristaux': SC(1.7)}), (1.7, {'cristaux': SC(1.1)}, L), (2.6, {'cristaux': SC(1)})],
      'scale', bones=['cristaux'])

    # --- degats (0,6 s) : encaisse, la tete part de cote, il recule d'un pas
    a = m.anim('degats', 0.6, 'once')
    choc = M({'tete': (-14, 18, 8), 'corps': (6, -6, 3)}, trompe(40, -20, -20), legs(-14, 10))
    P(a, [(0, {}), (0.1, choc, L), (0.3, M(choc, {'tete': (8, -10, 0)})), (0.6, {})], bones=TOUT)

    # --- mort (3 s, figee) : chancelle, plie les genoux avant, puis bascule sur le flanc ; les cristaux se ternissent
    a = m.anim('mort', 3.0, 'hold')
    genoux = M(legs(-70, -70, 0, 0, 130), {'corps': (-14, 0, 0), 'tete': (20, 0, 0)}, trompe(-10, 30, 40))
    flanc = M(legs(30, 50, 20, 40, 10, 10), {'masse': (0, 0, 80), 'tete': (14, 20, 10), 'queue': (0, 0, 40)}, trompe(40, 30, 20))
    P(a, [(0, {}), (0.4, M({'tete': (-20, 14, 0)}, trompe(120, 20, 10))), (1.0, genoux), (1.6, M(genoux, {'masse': (0, 0, 20)})), (2.2, flanc, L),
          (2.4, M(flanc, {'masse': (0, 0, -5)})), (2.6, flanc), (3.0, flanc)], bones=TOUT + ['masse'])
    P(a, [(0, {}), (1.0, {'corps': (0, -10, 0)}), (2.2, {'corps': (0, 0, 0)}), (3.0, {})], 'position', bones=['corps'])
    P(a, [(0, {'cristaux': SC(1)}), (1.0, {'cristaux': SC(1.2)}), (2.4, {'cristaux': SC(0.7)}), (3.0, {'cristaux': SC(0.6)})], 'scale', bones=['cristaux'])
