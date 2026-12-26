# -*- coding: utf-8 -*-
"""Oursigel : ours polaire de la famille des glaces. Masse de fourrure blanche epaisse, bosse d'epaules couverte d'une
carapace de plaques de glace et de cristaux, long cou puissant, tete allongee au museau noir et aux yeux de givre, crocs de
glace, larges pattes aux griffes de givre lumineuses. Attaques : griffes (se dresse a demi et laboure deux fois, courte
portee), souffle de blizzard (se dresse de toute sa hauteur, inspire, puis rugit un cone de givre qui repousse et fige,
moyenne portee), rafale de glacons (gratte la glace et projette un eventail d'eclats tranchants, longue portee)."""
import math

import entity_kit as ek
from entity_kit import stamp
from style import (C, GLOW, FOURRURE, FOURRURE_DOS, FOURRURE_SOMBRE, PEAU, GLACE, GIVRE, ARGENT,
                   eyes, fur, fringe, frost_top, crystal, frost_tip, silver_band)

KEY = 'oursigel'
TITLE = 'Oursigel'
CLS = 'Oursigel'
ENTITY_CLASS = 'OursigelEntity'
VISIBLE_BOX = (1.5, 1.7, 0)
VIEW_SCALE = 4.5
SHEET_SCALE = 2.8
GIF_SCALE = 2.8
NOMS = ('Oursigel', 'Oursigel')
SONS = {
    'griffes': (2, "L'Oursigel laboure de ses griffes", 'Oursigel rakes with its claws'),
    'inspire': (1, "L'Oursigel inspire profondement", 'Oursigel draws a deep breath'),
    'souffle': (1, "L'Oursigel rugit un blizzard", 'Oursigel roars a blizzard'),
    'gratte': (1, "L'Oursigel gratte la glace", 'Oursigel scrapes the ice'),
    'rafale': (1, "L'Oursigel projette des glacons", 'Oursigel flings icicles'),
    'eclat': (2, 'Un glacon se brise', 'An icicle shatters'),
    'grognement': (1, "L'Oursigel gronde", 'Oursigel growls'),
    'pas': (4, 'De lourdes pattes ecrasent la neige', 'Heavy paws crush the snow'),
    'cri': (2, "L'Oursigel grogne de douleur", 'Oursigel grunts in pain'),
    'mort': (1, "L'Oursigel s'effondre", 'Oursigel collapses'),
    'ambiance': (2, "L'Oursigel renifle", 'Oursigel sniffs'),
}
FRAPPES = {'griffes': 0.4, 'souffle': 0.75, 'rafale': 0.8}

NARINES = stamp(['kKKk', 'K..K'], C, ay='t', dy=0)
CROCS = stamp(['I.I..I.I'], C, ay='t', dy=0)

LEGS = ['avd', 'avg', 'ard', 'arg']
CUISSES = [f'jambe_{k}' for k in LEGS]
TIBIAS = [f'tibia_{k}' for k in LEGS]
PATTES = [f'patte_{k}' for k in LEGS]
OREILLES = ['oreille_droite', 'oreille_gauche']
AV = ('jambe_avd', 'tibia_avd', 'patte_avd', 'jambe_avg', 'tibia_avg', 'patte_avg')
AR = ('jambe_ard', 'tibia_ard', 'patte_ard', 'jambe_arg', 'tibia_arg', 'patte_arg')


def build():
    m = ek.Model(KEY, TITLE)
    m.bone('racine', (0, 0, 0))
    co = m.bone('corps', (0, 30, 2), 'racine')
    # tronc massif, bosse d'epaules, croupe, ventre en meches
    m.cube(co, 'tronc', (-11, 17, -18), (22, 20, 34), FOURRURE, deco={'sides': [fur(), fringe(3)], 'up': [frost_top]})
    m.cube(co, 'bosse', (-12, 28, -20), (24, 12, 16), FOURRURE_DOS, deco={'sides': [fur(), fringe(2)], 'up': [frost_top]})
    m.cube(co, 'croupe', (-10.5, 18, 14), (21, 17, 8), FOURRURE, deco={'sides': [fur(), fringe(2)], 'up': [frost_top]})
    m.cube(co, 'ventre', (-9, 15, -14), (18, 3, 26), FOURRURE_SOMBRE, deco={'sides': [fringe(2)]})
    m.cube(co, 'queue', (-2.5, 28, 22), (5, 5, 3), FOURRURE, deco={'sides': [fringe(1)]})
    # carapace de glace : plaques sur les epaules et le dos, cristaux qui en jaillissent
    cr = m.bone('cristaux', (0, 40, -10), co)
    for i, (x, z, w, h, d, rx, rz) in enumerate(((-12.5, -18, 9, 3, 12, 0, 14), (3.5, -18, 9, 3, 12, 0, -14), (-6, -6, 12, 3, 10, -6, 0))):
        m.cube(cr, f'plaque_{i}', (x, 40, z), (w, h, d), GLACE, deco={'*': [crystal]}, rot=(rx, 0, rz), origin=(x + w / 2, 40, z + d / 2))
    for i, (x, z, w, h, rx, rz) in enumerate(((-9, -15, 3, 8, -12, 24), (-4, -13, 3, 10, 8, 8), (1.5, -16, 3, 9, -10, -6),
                                              (6, -13, 3, 8, 12, -24), (-2, -4, 3, 7, 18, 0), (-7, 2, 2, 5, 22, 16), (5, 2, 2, 5, 22, -16))):
        m.cube(cr, f'cristal_{i}', (x, 42, z), (w, h - 1, w), GLACE, deco={'*': [crystal]}, rot=(rx, 0, rz), origin=(x + w / 2, 42, z + w / 2))
    # cou puissant, tete allongee
    cou = m.bone('cou', (0, 32, -18), co, rot=(-12, 0, 0))
    m.cube(cou, 'cou_cube', (-7, 22, -30), (14, 15, 13), FOURRURE, deco={'sides': [fur(), fringe(3)], 'up': [frost_top]})
    te = m.bone('tete', (0, 31, -29), cou, rot=(12, 0, 0))
    m.cube(te, 'crane', (-6, 24, -40), (12, 11, 11), FOURRURE, deco={'north': [eyes(2, 4, 3)], 'up': [frost_top], 'sides': [fur()]})
    m.cube(te, 'museau', (-4, 24, -47), (8, 6, 7), FOURRURE, deco={'up': [frost_top]})
    m.cube(te, 'truffe', (-2.5, 27, -48), (5, 3, 2), PEAU, deco={'north': [NARINES]})
    ma = m.bone('machoire', (0, 25, -40), te)
    m.cube(ma, 'machoire_cube', (-3.5, 21, -46.5), (7, 3, 7), FOURRURE_SOMBRE)
    m.cube(ma, 'crocs', (-3.5, 24, -46.6), (7, 1, 1), GLACE, deco={'north': [CROCS]})
    for side, sx in (('droite', 1), ('gauche', -1)):
        b = m.bone(f'oreille_{side}', (4.5 * sx, 35, -33), te)
        m.cube(b, f'oreille_{side}_cube', (4.5 * sx - 1.5, 35, -34), (3, 3, 2), FOURRURE, share='oreille', mirror=sx < 0)
    # pattes epaisses : cuisse, tibia, large patte aux griffes de givre ; bracelet d'argent aux pattes avant
    for k in LEGS:
        sx = 1 if k.endswith('d') else -1
        front = k.startswith('av')
        z = -12 if front else 15
        x = 7 * sx
        j = m.bone(f'jambe_{k}', (x, 27, z), co, rot=(0, 0, 0) if front else (-8, 0, 0))
        m.cube(j, f'jambe_{k}_cube', (x - 4.5, 13, z - 5), (9, 15, 10), FOURRURE, deco={'sides': [fur(), fringe(2)]},
               share='cuisse_av' if front else 'cuisse_ar', mirror=sx < 0)
        t = m.bone(f'tibia_{k}', (x, 14, z), j, rot=(0, 0, 0) if front else (12, 0, 0))
        m.cube(t, f'tibia_{k}_cube', (x - 3.5, 4, z - 3.5), (7, 10, 7), FOURRURE, deco={'sides': [fur(), fringe(2)]}, share='tibia', mirror=sx < 0)
        if front:
            m.cube(t, f'tibia_{k}_bracelet', (x - 4, 8, z - 4), (8, 2, 8), ARGENT, deco={'sides': [silver_band]}, share='bracelet')
        p = m.bone(f'patte_{k}', (x, 4, z), t, rot=(0, 0, 0) if front else (-4, 0, 0))
        m.cube(p, f'patte_{k}_cube', (x - 4.5, 0, z - 6), (9, 4, 11), FOURRURE_SOMBRE, share='patte')
        m.cube(p, f'patte_{k}_griffes', (x - 3.5, 0, z - 7), (7, 2, 1), GIVRE, deco={'*': [frost_tip]}, share='griffes')
    return m


COLORS = {'racine': 0, 'corps': 1, 'cristaux': 5, 'cou': 3, 'tete': 2, 'machoire': 2}


def animations(m):
    P, M, SC = ek.key_poses, ek.M, ek.SC
    L = 'linear'
    TOUT = CUISSES + TIBIAS + PATTES + ['corps', 'cou', 'tete', 'machoire'] + OREILLES

    # --- repos (4 s) : respiration lente, tete basse qui renifle la neige a gauche puis a droite, s'ebroue
    a = m.anim('repos', 4.0, 'loop')
    P(a, [(0, {}), (0.8, {'cou': (-10, 10, 0), 'tete': (-8, 8, 0)}), (1.2, {'cou': (-12, 12, 0), 'tete': (-4, 10, 0)}),
          (1.6, {'cou': (-10, 10, 0), 'tete': (-8, 8, 0)}), (2.4, {'cou': (2, -14, 0), 'tete': (6, -10, 0)}),
          (3.0, {'cou': (0, -6, 4), 'tete': (0, 0, 14)}), (3.15, {'cou': (0, -6, -4), 'tete': (0, 0, -14)}), (3.3, {'cou': (0, -6, 4), 'tete': (0, 0, 10)}),
          (3.6, {}), (4.0, {})], bones=['cou', 'tete'])
    P(a, [(0, {}), (2.0, {'corps': (0, 0.8, 0)}), (4.0, {})], 'position', bones=['corps'])
    P(a, [(0, {}), (2.0, {'corps': (-1.5, 0, 0)}), (4.0, {})], bones=['corps'])
    P(a, [(0, {}), (1.2, {'machoire': (8, 0, 0)}), (1.35, {}), (4.0, {})], bones=['machoire'])

    # --- marche (1,1 s, boucle) : pas d'amble lourd (pattes d'un meme cote ensemble), roulis des epaules, tete qui oscille
    a = m.anim('marche', 1.1, 'loop')

    def gait(ph, amp=1.0):
        out = {}
        for k, off in (('avd', 0.0), ('ard', 0.12), ('avg', 0.5), ('arg', 0.62)):
            s = math.sin(2 * math.pi * (ph + off))
            c = math.cos(2 * math.pi * (ph + off))
            front = k.startswith('av')
            out[f'jambe_{k}'] = (amp * (24 * s if front else 22 * s), 0, 0)
            out[f'tibia_{k}'] = (amp * (-30 * max(0.0, c) if front else 26 * max(0.0, c)), 0, 0)
            out[f'patte_{k}'] = (amp * (-10 * s if front else -8 * s), 0, 0)
        return out
    frames = []
    for i in range(9):
        ph = i / 8
        s = math.sin(2 * math.pi * ph)
        fr = M(gait(ph), {'corps': (0, 3 * s, 3 * s), 'cou': (-4 + 2 * math.sin(4 * math.pi * ph), -6 * s, 0), 'tete': (2, -4 * s, -3 * s)})
        frames.append((1.1 * ph, fr, 'catmullrom'))
    P(a, frames, bones=CUISSES + TIBIAS + PATTES + ['corps', 'cou', 'tete'])
    P(a, [(1.1 * i / 8, {'corps': (0, 0.8 * abs(math.sin(2 * math.pi * i / 8)), 0)}, 'catmullrom') for i in range(9)], 'position', bones=['corps'])

    # --- griffes (1,1 s, frappes 0,4 et 0,7) : se dresse a demi, patte droite qui laboure en travers, puis la gauche
    a = m.anim('griffes', 1.1, 'once')
    dresse = M({'corps': (24, 0, 0), 'cou': (-18, 0, 0), 'tete': (-8, 0, 0), 'machoire': (24, 0, 0), 'oreille_droite': (30, 0, 0), 'oreille_gauche': (30, 0, 0)},
               ek.legs((10, -20, 0), (10, -20, 0), names=AV), ek.legs((-24, 20, 4), (-24, 20, 4), names=AR))
    arme_d = M(dresse, {'jambe_avd': (110, 0, 30), 'tibia_avd': (-40, 0, 0), 'patte_avd': (-20, 0, 0), 'corps': (0, 12, 6)})
    frappe_d = M(dresse, {'jambe_avd': (30, -10, -40), 'tibia_avd': (-10, 0, 0), 'corps': (-6, -14, -6), 'tete': (0, -10, 0)})
    arme_g = M(dresse, {'jambe_avg': (110, 0, -30), 'tibia_avg': (-40, 0, 0), 'patte_avg': (-20, 0, 0), 'jambe_avd': (20, 0, 20), 'corps': (0, -12, -6)})
    frappe_g = M(dresse, {'jambe_avg': (30, 10, 40), 'tibia_avg': (-10, 0, 0), 'jambe_avd': (10, 0, 0), 'corps': (-6, 14, 6), 'tete': (0, 10, 0)})
    P(a, [(0, {}), (0.28, arme_d), (0.4, frappe_d, L), (0.55, arme_g), (0.7, frappe_g, L), (0.8, M(frappe_g, {'corps': (-4, 0, 0)})), (1.1, {})],
      bones=TOUT)
    P(a, [(0, {}), (0.28, {'corps': (0, 3, 2)}), (0.4, {'corps': (0, 1, -2)}, L), (0.55, {'corps': (0, 3, 0)}), (0.7, {'corps': (0, 1, -3)}, L),
          (1.1, {})], 'position', bones=['corps'])

    # --- souffle (2,0 s, frappe 0,75 ; souffle de 0,75 a 1,5) : se dresse de toute sa hauteur, tete rejetee en arriere, poitrail
    #     gonfle (inspire), puis retombe a demi, cou tendu, gueule grande ouverte : il rugit un cone de blizzard
    a = m.anim('souffle', 2.0, 'once')
    debout = M({'corps': (62, 0, 0), 'cou': (-30, 0, 0), 'tete': (-10, 0, 0), 'machoire': (10, 0, 0), 'oreille_droite': (30, 0, 0),
                'oreille_gauche': (30, 0, 0)},
               ek.legs((60, -50, 0), (60, -50, 0), names=AV), ek.legs((-58, 30, 26), (-58, 30, 26), names=AR))
    inspire = M(debout, {'cou': (24, 0, 0), 'tete': (20, 0, 0), 'machoire': (6, 0, 0)}, ek.legs((80, -70, 0), (80, -70, 0), names=AV))
    rugit = M({'corps': (30, 0, 0), 'cou': (-30, 0, 0), 'tete': (-6, 0, 0), 'machoire': (38, 0, 0), 'oreille_droite': (50, 0, 0),
               'oreille_gauche': (50, 0, 0)},
              ek.legs((40, -40, 0), (40, -40, 0), names=AV), ek.legs((-30, 24, 6), (-30, 24, 6), names=AR))
    vib = [(0.8 + 0.1 * k, M(rugit, {'tete': (0, 6 if k % 2 else -6, 0), 'machoire': (2 if k % 2 else -2, 0, 0)}), L) for k in range(7)]
    P(a, [(0, {}), (0.35, debout), (0.62, inspire), (0.75, rugit, L)] + vib + [(1.55, rugit), (2.0, {})], bones=TOUT)
    P(a, [(0, {}), (0.35, {'corps': (0, 6, 6)}), (0.62, {'corps': (0, 8, 7)}), (0.75, {'corps': (0, 3, 3)}, L), (1.55, {'corps': (0, 3, 3)}),
          (2.0, {})], 'position', bones=['corps'])
    P(a, [(0, {'cristaux': SC(1)}), (0.62, {'cristaux': SC(1.2)}), (0.75, {'cristaux': SC(1.05)}, L), (1.55, {'cristaux': SC(1.1)}),
          (2.0, {'cristaux': SC(1)})], 'scale', bones=['cristaux'])

    # --- rafale (1,6 s, frappe 0,8) : gratte deux fois la glace devant lui, puis se cabre et balaie des deux pattes avant
    #     vers l'avant : un eventail de glacons part
    a = m.anim('rafale', 1.6, 'once')
    garde = {'corps': (-8, 0, 0), 'cou': (-10, 0, 0), 'tete': (-14, 0, 0), 'machoire': (16, 0, 0)}
    gr1 = M(garde, {'jambe_avd': (40, 0, 0), 'tibia_avd': (-50, 0, 0), 'jambe_avg': (-6, 0, 0)})
    gr2 = M(garde, {'jambe_avd': (-24, 0, 0), 'tibia_avd': (10, 0, 0), 'jambe_avg': (40, 0, 0), 'tibia_avg': (-50, 0, 0)})
    gr3 = M(garde, {'jambe_avg': (-24, 0, 0), 'tibia_avg': (10, 0, 0)})
    cabre = M({'corps': (30, 0, 0), 'cou': (-24, 0, 0), 'tete': (-4, 0, 0), 'machoire': (20, 0, 0)},
              ek.legs((-30, -20, -10), (-30, -20, -10), names=AV), ek.legs((-30, 24, 6), (-30, 24, 6), names=AR))
    balaie = M({'corps': (-6, 0, 0), 'cou': (-16, 0, 0), 'tete': (-10, 0, 0), 'machoire': (30, 0, 0)},
               ek.legs((70, -30, -20), (70, -30, -20), names=AV), ek.legs((10, -10, 0), (10, -10, 0), names=AR))
    P(a, [(0, {}), (0.15, gr1), (0.28, gr2, L), (0.42, gr3, L), (0.62, cabre), (0.8, balaie, L), (0.95, M(balaie, {'corps': (4, 0, 0)})),
          (1.6, {})], bones=TOUT)
    P(a, [(0, {}), (0.15, {'corps': (0, -2, 0)}), (0.62, {'corps': (0, 4, 3)}), (0.8, {'corps': (0, -1, -3)}, L), (1.6, {})], 'position',
      bones=['corps'])

    # --- degats (0,45 s) : encaisse, recule la tete, grogne
    a = m.anim('degats', 0.45, 'once')
    choc = {'corps': (6, 0, -6), 'cou': (14, 10, 0), 'tete': (8, 16, 6), 'machoire': (18, 0, 0), 'oreille_droite': (40, 0, 0), 'oreille_gauche': (40, 0, 0)}
    P(a, [(0, {}), (0.07, choc, L), (0.2, M(choc, {'tete': (-12, -24, -10), 'corps': (0, 0, 10)})), (0.45, {})],
      bones=['corps', 'cou', 'tete', 'machoire'] + OREILLES)

    # --- mort (2,2 s, figee) : les pattes avant cedent, il s'affale sur le poitrail, puis roule sur le flanc
    a = m.anim('mort', 2.2, 'hold')
    affale = M(ek.legs((-50, 60, 0), (-50, 60, 0), names=AV), {'corps': (-12, 0, 0), 'cou': (-6, 0, 0), 'tete': (-14, 0, 0), 'machoire': (14, 0, 0)})
    flanc = M({'jambe_avd': (-30, 0, -10), 'jambe_ard': (40, 0, -10), 'jambe_avg': (-10, 0, 10), 'jambe_arg': (24, 0, 10),
               'tibia_avd': (30, 0, 0), 'tibia_ard': (-24, 0, 0), 'tibia_avg': (16, 0, 0), 'tibia_arg': (-16, 0, 0)},
              {'corps': (0, 0, 84), 'cou': (10, 0, -16), 'tete': (-10, 0, -18), 'machoire': (18, 0, 0),
               'oreille_droite': (40, 0, 0), 'oreille_gauche': (40, 0, 0)})
    P(a, [(0, {}), (0.6, affale), (1.2, flanc, L), (1.35, M(flanc, {'corps': (0, 0, -6)})), (1.5, flanc), (2.2, flanc)], bones=TOUT)
    P(a, [(0, {}), (0.6, {'corps': (0, -9, 0)}), (1.2, {'corps': (-6, -16, 0)}, L), (2.2, {'corps': (-6, -16, 0)})], 'position', bones=['corps'])
    P(a, [(0, {'cristaux': SC(1)}), (0.8, {'cristaux': SC(1.15)}), (2.2, {'cristaux': SC(1.2)})], 'scale', bones=['cristaux'])
