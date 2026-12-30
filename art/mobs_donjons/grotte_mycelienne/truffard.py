# -*- coding: utf-8 -*-
"""Truffard : sanglier truffier de la Grotte Mycelienne. Un vieux sanglier qui fouille la grotte depuis si longtemps que le
mycelium a pris dans ses soies : pelage brun-noir pique de plaques blanches qui luisent, une crete de soies de mycelium
pales aux pointes vertes sur toute l'echine, des truffes noires verruqueuses qui lui poussent sur les flancs et la croupe,
deux petits champignons sur le garrot. Groin rose-gris terreux, defenses d'ivoire jauni, petits yeux verts.

Attaques : boutoir (baisse la hure et donne deux coups de defenses vers le haut), fouille (fouit la terre du groin puis
releve la tete d'un coup : trois truffes volent et crevent en nuages puants), herissement (dresse sa crete et se secoue :
les soies de mycelium partent en couronne tout autour de lui)."""
import math

import entity_kit as ek
from entity_kit import stamp
from style import (C, POIL, POIL_SOMBRE, GROIN, TRUFFE, DEFENSE, SOIE, SABOT, PIED, CHAPEAU_PETIT, CHAPEAU_DOME)

KEY = 'truffard'
TITLE = 'Truffard'
CLS = 'Truffard'
ENTITY_CLASS = 'TruffardEntity'
VISIBLE_BOX = (1.2, 1.2, 0)
VIEW_SCALE = 5.0
SHEET_SCALE = 3.2
GIF_SCALE = 3.2
NOMS = ('Truffard', 'Truffle Boar')
SONS = {
    'pas': (4, 'Des sabots trottent', 'Hooves trot'),
    'grogne': (3, 'Le Truffard grogne', 'The Truffle Boar grunts'),
    'renifle': (2, 'Le Truffard renifle', 'The Truffle Boar sniffs'),
    'boutoir': (2, 'Un coup de défenses', 'A tusk strike'),
    'touche': (2, 'Les défenses déchirent', 'Tusks gore'),
    'fouille': (2, 'Le Truffard fouille la terre', 'The Truffle Boar roots in the dirt'),
    'lance': (1, 'Des truffes volent', 'Truffles fly'),
    'creve': (3, 'Une truffe crève', 'A truffle bursts'),
    'herisse': (1, 'Le Truffard se hérisse', 'The Truffle Boar bristles'),
    'soies': (1, 'Des soies sifflent', 'Bristles whistle out'),
    'cri': (2, 'Le Truffard couine', 'The Truffle Boar squeals'),
    'mort': (1, 'Le Truffard s’effondre', 'The Truffle Boar collapses'),
    'ambiance': (2, 'Le Truffard fouine en grognant', 'The Truffle Boar snuffles'),
}
FRAPPES = {'boutoir': 0.4, 'fouille': 1.05, 'herissement': 1.0}

PATTES = ['cuisse_av_d', 'jambe_av_d', 'cuisse_av_g', 'jambe_av_g', 'cuisse_ar_d', 'jambe_ar_d', 'cuisse_ar_g', 'jambe_ar_g']
OEIL = stamp(['kG', 'kk'], C, glow='G', ax='r', ay='t', dx=-2, dy=3)
OEIL_G = stamp(['Gk', 'kk'], C, glow='G', ax='l', ay='t', dx=2, dy=3)


def build():
    m = ek.Model(KEY, TITLE)
    m.bone('racine', (0, 0, 0))
    co = m.bone('corps', (0, 17, 0), 'racine')
    # croupe et ventre
    m.cube(co, 'croupe', (-6.5, 12, 0), (13, 12, 13), POIL)
    m.cube(co, 'croupe_b', (-5.5, 13, -1), (11, 10, 15), POIL)
    m.cube(co, 'ventre', (-6, 11, -10), (12, 9, 11), POIL_SOMBRE)
    # avant : epaules et garrot massifs
    to = m.bone('torse', (0, 19, -4), co)
    m.cube(to, 'garrot', (-7.5, 13, -17), (15, 15, 12), POIL)
    m.cube(to, 'garrot_b', (-6.5, 14, -18), (13, 14, 14), POIL)
    m.cube(to, 'poitrail', (-5.5, 10, -18), (11, 6, 7), POIL_SOMBRE)
    # crete de soies de mycelium sur l'echine (elle se dresse au herissement)
    cr = m.bone('crete', (0, 27, -6), to)
    for k, (z, h) in enumerate(((-16, 4), (-13, 6), (-10, 7), (-7, 7), (-4, 6), (-1, 5), (2, 5), (5, 4), (8, 3), (11, 2))):
        m.cube(cr, f'soie_{k}', (-1, 26 if z < 0 else 23 - (z > 6), z), (2, h, 2), SOIE, share=f'soie_{h}')
        if h >= 5:
            m.cube(cr, f'soie_{k}_d', (1, 25 if z < 0 else 22, z + 1), (1, h - 2, 1), SOIE, share=f'soie_l_{h - 2}')
            m.cube(cr, f'soie_{k}_g', (-2, 25 if z < 0 else 22, z + 1), (1, h - 2, 1), SOIE, share=f'soie_l_{h - 2}')
    # truffes sur les flancs et la croupe, deux petits champignons au garrot
    for k, (x, y, z, s) in enumerate(((6.5, 17, 4, 5), (7, 21, -3, 4), (-7, 16, 6, 4), (-8, 19, -9, 5), (3, 24, 8, 4), (-3, 23.5, 3, 4), (6, 14, 10, 3), (-2, 27.5, -14, 3))):
        m.cube(co if z >= 0 else to, f'truffe_{k}', (x - s / 2, y, z - s / 2), (s, s - 1, s), TRUFFE, share=f'truffe_{s}')
    for k, (x, z, h, w) in enumerate(((4, -12, 3, 5), (-4.5, -9, 2, 4))):
        m.cube(to, f'champi_{k}_pied', (x - 1, 28, z - 1), (2, h, 2), PIED, share=f'champi_pied_{h}')
        m.cube(to, f'champi_{k}', (x - w / 2, 28 + h, z - w / 2), (w, 2, w), CHAPEAU_PETIT, share=f'champi_{w}')
    # hure : crane, groin, machoire aux defenses, oreilles
    te = m.bone('tete', (0, 21, -17), to)
    m.cube(te, 'crane', (-5.5, 14, -27), (11, 12, 11), POIL, deco={'east': [OEIL], 'west': [OEIL_G]})
    m.cube(te, 'front', (-4.5, 21, -29), (9, 4, 3), POIL_SOMBRE)
    m.cube(te, 'museau', (-4, 14, -34), (8, 7, 8), POIL_SOMBRE)
    m.cube(te, 'groin', (-3.5, 14.5, -36), (7, 6, 2), GROIN)
    ma = m.bone('machoire', (0, 16, -26), te)
    m.cube(ma, 'machoire_c', (-4, 11, -34), (8, 4, 9), POIL_SOMBRE)
    for side, sx in (('d', 1), ('g', -1)):
        de = m.bone(f'defense_{side}', (3.5 * sx, 14, -32), ma, rot=(0, 0, 0))
        m.cube(de, f'defense_{side}_base', (3.5 * sx - 1, 13, -33), (2, 2, 3), DEFENSE, share='defense_base')
        m.cube(de, f'defense_{side}_pointe', (3.5 * sx + 0.5 * sx - 1, 15, -34), (2, 4, 2), DEFENSE, share='defense_pointe')
        m.cube(de, f'defense_{side}_bout', (4.5 * sx + 0.5 * sx - 0.5, 19, -34.5), (1, 2, 1), DEFENSE, share='defense_bout')
        orl = m.bone(f'oreille_{side}', (4.5 * sx, 25, -21), te, rot=(-20, 0, -30 * sx))
        m.cube(orl, f'oreille_{side}_c', (4.5 * sx - 1.5, 25, -22), (3, 6, 2), POIL_SOMBRE, share='oreille')
    # pattes courtes et puissantes, sabots
    for side, sx in (('d', 1), ('g', -1)):
        for av, z, bone in (('av', -12, 'torse'), ('ar', 7, 'corps')):
            cu = m.bone(f'cuisse_{av}_{side}', (4.5 * sx, 13, z), bone)
            m.cube(cu, f'cuisse_{av}_{side}_c', (4.5 * sx - 2.5, 6, z - 2.5), (5, 9, 5), POIL, share=f'cuisse_{av}')
            ja = m.bone(f'jambe_{av}_{side}', (4.5 * sx, 7, z), cu)
            m.cube(ja, f'jambe_{av}_{side}_c', (4.5 * sx - 1.5, 2, z - 1.5), (3, 6, 3), POIL_SOMBRE, share='jambe')
            m.cube(ja, f'sabot_{av}_{side}', (4.5 * sx - 2, 0, z - 2.5), (4, 2, 4), SABOT, share='sabot')
    qu = m.bone('queue', (0, 22, 13), co, rot=(50, 0, 0))
    m.cube(qu, 'queue_c', (-0.5, 21.5, 13), (1, 1, 6), POIL_SOMBRE)
    m.cube(qu, 'queue_touffe', (-1, 21, 18), (2, 2, 3), SOIE)
    return m


COLORS = {'racine': 0, 'corps': 1, 'torse': 1, 'tete': 2, 'crete': 3, 'machoire': 2}


def animations(m):
    M, SC = ek.M, ek.SC
    L = 'linear'
    ALL = PATTES + ['corps', 'torse', 'tete', 'machoire', 'crete', 'queue', 'oreille_d', 'oreille_g']

    def S(base, d):
        out = dict(base)
        out.update(d)
        return out

    def P(a, frames, channel='rotation', interp=None, bones=None):
        return ek.key_poses(a, frames, channel, interp, bones)

    # garde : hure basse, oreilles en arriere ; tete x>0 = groin vers le HAUT
    garde = {'tete': (-10, 0, 0), 'machoire': (4, 0, 0), 'oreille_d': (-10, 0, 0), 'oreille_g': (-10, 0, 0), 'queue': (0, 0, 0)}

    # --- repos (2,4 s) : il fouine le sol, le groin fremit, la queue bat
    a = m.anim('repos', 2.4, 'loop')
    P(a, [(0, garde), (0.5, M(garde, {'tete': (-16, 6, 0), 'machoire': (4, 0, 0)})), (0.7, M(garde, {'tete': (-12, 4, 0)})),
          (0.9, M(garde, {'tete': (-17, 3, 0), 'machoire': (6, 0, 0)})), (1.3, M(garde, {'tete': (4, -8, 4), 'oreille_d': (10, 0, 0)})),
          (1.7, M(garde, {'tete': (2, -6, 0)})), (2.4, garde)], bones=ALL)
    ek.sway(a, ['queue'], 0.8, 18, axis=2)

    # --- marche (0,7 s) : trot, diagonales ensemble
    a = m.anim('marche', 0.7, 'loop')
    fr, po = [], []
    for i in range(9):
        ph = 2 * math.pi * i / 8
        s, c = math.sin(ph), math.cos(ph)
        fr.append((0.7 * i / 8, S(garde, {'cuisse_av_d': (28 * s, 0, 0), 'cuisse_ar_g': (28 * s, 0, 0), 'cuisse_av_g': (-28 * s, 0, 0),
                                           'cuisse_ar_d': (-28 * s, 0, 0), 'jambe_av_d': (-max(0, 30 * c), 0, 0), 'jambe_ar_g': (-max(0, 30 * c), 0, 0),
                                           'jambe_av_g': (-max(0, -30 * c), 0, 0), 'jambe_ar_d': (-max(0, -30 * c), 0, 0),
                                           'tete': (-10 + 4 * c, 4 * s, 0), 'torse': (0, 0, 3 * s), 'oreille_d': (-10 + 10 * c, 0, 0),
                                           'oreille_g': (-10 + 10 * c, 0, 0), 'queue': (10 * c, 0, 20 * s)}), 'catmullrom'))
        po.append((0.7 * i / 8, {'corps': (0, 0.7 * abs(c) - 0.2, 0)}, 'catmullrom'))
    P(a, fr, bones=ALL)
    P(a, po, 'position', bones=['corps'])

    # --- boutoir (1,1 s, coups 0,4 et 0,7) : hure baissee, deux coups de defenses vers le haut
    a = m.anim('boutoir', 1.1, 'once')
    bas = S(garde, {'tete': (-34, 0, 0), 'torse': (-8, 0, 0), 'machoire': (10, 0, 0), 'cuisse_av_d': (-24, 0, 0), 'cuisse_av_g': (-24, 0, 0),
                    'jambe_av_d': (30, 0, 0), 'jambe_av_g': (30, 0, 0), 'cuisse_ar_d': (16, 0, 0), 'cuisse_ar_g': (16, 0, 0),
                    'oreille_d': (-30, 0, 0), 'oreille_g': (-30, 0, 0), 'queue': (-30, 0, 0)})
    haut = S(garde, {'tete': (30, 18, 0), 'torse': (10, 8, 0), 'machoire': (22, 0, 0), 'cuisse_av_d': (20, 0, 0), 'cuisse_av_g': (-10, 0, 0),
                     'oreille_d': (10, 0, 0), 'oreille_g': (10, 0, 0)})
    haut2 = S(haut, {'tete': (30, -18, 0), 'torse': (10, -8, 0), 'cuisse_av_d': (-10, 0, 0), 'cuisse_av_g': (20, 0, 0)})
    P(a, [(0, garde), (0.28, bas), (0.4, haut, L), (0.52, S(bas, {'tete': (-26, 0, 0)})), (0.7, haut2, L), (0.85, M(haut2, {'tete': (-6, 0, 0)})), (1.1, garde)],
      bones=ALL)
    P(a, [(0, {}), (0.28, {'corps': (0, -1.5, 1)}), (0.4, {'corps': (0, 1, -4)}, L), (0.52, {'corps': (0, -1, -3)}), (0.7, {'corps': (0, 1, -6)}, L),
          (1.1, {})], 'position', bones=['corps'])

    # --- fouille (1,6 s, jet 1,05) : trois coups de groin dans la terre, puis releve la hure d'un coup
    a = m.anim('fouille', 1.6, 'once')
    fouit = S(garde, {'tete': (-46, 0, 0), 'torse': (-12, 0, 0), 'machoire': (14, 0, 0), 'cuisse_av_d': (-30, 0, 0), 'cuisse_av_g': (-30, 0, 0),
                      'jambe_av_d': (40, 0, 0), 'jambe_av_g': (40, 0, 0), 'cuisse_ar_d': (20, 0, 0), 'cuisse_ar_g': (20, 0, 0), 'queue': (20, 0, 0)})
    tire = M(fouit, {'tete': (16, 0, 0)})
    jet = S(garde, {'tete': (44, 0, 0), 'torse': (14, 0, 0), 'machoire': (26, 0, 0), 'cuisse_av_d': (14, 0, 0), 'cuisse_av_g': (14, 0, 0),
                    'cuisse_ar_d': (-8, 0, 0), 'cuisse_ar_g': (-8, 0, 0), 'oreille_d': (20, 0, 0), 'oreille_g': (20, 0, 0)})
    P(a, [(0, garde), (0.25, fouit), (0.38, M(tire, {'tete': (0, 10, 0)})), (0.5, fouit), (0.63, M(tire, {'tete': (0, -10, 0)})), (0.75, fouit),
          (0.9, M(fouit, {'tete': (-4, 0, 0)})), (1.05, jet, L), (1.2, M(jet, {'tete': (-6, 0, 0)})), (1.6, garde)], bones=ALL)
    P(a, [(0, {}), (0.25, {'corps': (0, -2, 0)}), (0.9, {'corps': (0, -2.5, 1)}), (1.05, {'corps': (0, 1, -1)}, L), (1.6, {})], 'position', bones=['corps'])

    # --- herissement (1,6 s, frappe 1,0) : la crete se dresse, il se tasse puis se secoue violemment
    a = m.anim('herissement', 1.6, 'once')
    tasse = S(garde, {'tete': (-24, 0, 0), 'torse': (-6, 0, 0), 'machoire': (18, 0, 0), 'oreille_d': (-40, 0, 0), 'oreille_g': (-40, 0, 0),
                      'cuisse_av_d': (-14, 0, 6), 'cuisse_av_g': (-14, 0, -6), 'cuisse_ar_d': (14, 0, 6), 'cuisse_ar_g': (14, 0, -6),
                      'jambe_av_d': (20, 0, 0), 'jambe_av_g': (20, 0, 0), 'jambe_ar_d': (-20, 0, 0), 'jambe_ar_g': (-20, 0, 0), 'queue': (60, 0, 0)})
    fr = [(0, garde), (0.5, tasse), (0.85, M(tasse, {'torse': (0, 0, 4)}))]
    for i in range(7):
        t = 0.9 + 0.36 * i / 6
        sgn = 1 if i % 2 == 0 else -1
        fr.append((t, M(tasse, {'corps': (0, 0, 9 * sgn), 'torse': (0, 0, 8 * sgn), 'tete': (6, 16 * sgn, 0), 'machoire': (8, 0, 0)}), L))
    fr += [(1.3, tasse), (1.6, garde)]
    P(a, fr, bones=ALL)
    P(a, [(0, {}), (0.5, {'corps': (0, -2.5, 0)}), (1.3, {'corps': (0, -2.5, 0)}), (1.6, {})], 'position', bones=['corps'])
    P(a, [(0, {'crete': SC(1)}), (0.25, {'crete': SC(1)}), (0.6, {'crete': (1.15, 1.9, 1.0)}), (0.95, {'crete': (1.15, 2.0, 1.0)}),
          (1.0, {'crete': (1.0, 0.5, 1.0)}, L), (1.3, {'crete': (1.0, 0.6, 1.0)}), (1.6, {'crete': SC(1)})], 'scale', bones=['crete'])

    # --- degats (0,4 s)
    a = m.anim('degats', 0.4, 'once')
    choc = M(garde, {'tete': (18, -14, 0), 'torse': (6, 0, -6), 'machoire': (20, 0, 0), 'oreille_d': (30, 0, 0), 'oreille_g': (30, 0, 0)})
    P(a, [(0, garde), (0.05, choc, L), (0.18, M(choc, {'tete': (-8, 6, 0)})), (0.4, garde)], bones=ALL)
    P(a, [(0, {}), (0.05, {'corps': (0, 0, 1.5)}, L), (0.4, {})], 'position', bones=['corps'])

    # --- mort (2,0 s, figee) : chancelle, s'affale sur le flanc, les pattes raidies
    a = m.anim('mort', 2.0, 'hold')
    chancelle = S(garde, {'tete': (10, 0, 14), 'corps': (0, 0, -10), 'machoire': (24, 0, 0), 'cuisse_av_d': (-10, 0, 10), 'cuisse_ar_d': (10, 0, 10)})
    flanc = S(garde, {'corps': (0, 0, 86), 'tete': (-10, 0, -10), 'machoire': (30, 0, 0), 'oreille_d': (-40, 0, 0), 'oreille_g': (-40, 0, 0),
                      'cuisse_av_d': (-30, 0, 0), 'cuisse_av_g': (-20, 0, 0), 'cuisse_ar_d': (30, 0, 0), 'cuisse_ar_g': (20, 0, 0), 'queue': (0, 0, 0)})
    P(a, [(0, garde), (0.35, chancelle), (0.55, M(chancelle, {'corps': (0, 0, 8)})), (0.95, flanc, L), (1.05, M(flanc, {'corps': (0, 0, -6), 'tete': (6, 0, 0)})),
          (1.2, flanc), (1.5, M(flanc, {'cuisse_av_d': (-10, 0, 0), 'cuisse_ar_d': (10, 0, 0)})), (2.0, flanc)], bones=ALL)
    P(a, [(0, {}), (0.35, {'corps': (0, -1, 0)}), (0.95, {'corps': (0, -8, 0)}, L), (2.0, {'corps': (0, -8, 0)})], 'position', bones=['corps'])
