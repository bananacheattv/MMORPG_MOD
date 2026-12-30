# -*- coding: utf-8 -*-
"""Sphinxet : petit sphinx de gres du Tombeau des Sables, gardien des portes, anime par la priere des pretres. Corps de
lion de gres ocre fissure ou luisent des hieroglyphes turquoise ; tete humaine sereine coiffee du nemes raye d'or et de
lapis (deux pans qui tombent sur la poitrine), barbe postiche tressee, uraeus d'or au front ; grand collier pectoral d'or,
de lapis et de cornaline ; griffes d'or ; queue a touffe de lapis. Ses yeux fardes de khol brulent d'or.

Attaques : griffes (se dresse sur ses pattes arriere et frappe deux fois des pattes avant), rugissement (ouvre la gueule,
une onde de sable et de hieroglyphes part de lui, ralentit), sceau (fixe sa proie, leve une patte : un sceau solaire se
grave au sol sous elle puis une colonne de lumiere en jaillit)."""
import math

import entity_kit as ek
from style import GRES, GRES_GRAVE, VISAGE, NEMES, COLLIER, BARBE, GRIFFE, OR, LAPIS

KEY = 'sphinxet'
TITLE = 'Sphinxet'
CLS = 'Sphinxet'
ENTITY_CLASS = 'SphinxetEntity'
VISIBLE_BOX = (1.0, 1.5, 0)
VIEW_SCALE = 4.5
SHEET_SCALE = 3.0
GIF_SCALE = 3.0
NOMS = ('Sphinxet', 'Sphinxling')
SONS = {
    'pas': (4, 'Des pattes de pierre', 'Stone paws'),
    'gronde': (2, 'Le Sphinxet gronde', 'The Sphinxling growls'),
    'griffe': (2, 'Des griffes fendent l\'air', 'Claws slash'),
    'touche': (2, 'Des griffes dechirent', 'Claws tear'),
    'rugit': (1, 'Le Sphinxet rugit', 'The Sphinxling roars'),
    'onde': (1, 'Une onde de sable', 'A wave of sand'),
    'sceau': (1, 'Un sceau se grave', 'A seal is carved'),
    'colonne': (1, 'Une colonne de lumiere', 'A pillar of light'),
    'cri': (2, 'La pierre se fend', 'Stone cracks'),
    'mort': (1, 'Le Sphinxet s\'effondre en sable', 'The Sphinxling crumbles to sand'),
    'ambiance': (2, 'Un ronronnement de pierre', 'A stony purr'),
}
FRAPPES = {'griffes': 0.45, 'rugissement': 0.7, 'sceau': 0.8}

PATTES = [f'{p}_{av}_{s}' for p in ('cuisse', 'jambe') for av in ('av', 'ar') for s in 'dg']


def build():
    m = ek.Model(KEY, TITLE)
    m.bone('racine', (0, 0, 0))
    co = m.bone('corps', (0, 13, 0), 'racine')
    # corps de lion : croupe, flancs graves, ventre
    m.cube(co, 'croupe', (-5, 9, 0), (10, 9, 11), GRES_GRAVE)
    m.cube(co, 'dos', (-4, 18, 1), (8, 1, 9), GRES)
    m.cube(co, 'ventre', (-4.5, 8, -6), (9, 7, 7), GRES)
    to = m.bone('torse', (0, 14, -4), co)
    m.cube(to, 'poitrail', (-5.5, 9, -14), (11, 11, 10), GRES_GRAVE)
    m.cube(to, 'garrot', (-4.5, 20, -13), (9, 1, 8), GRES)
    # grand collier pectoral en demi-lune sur le poitrail
    m.cube(to, 'collier', (-6, 13, -15), (12, 6, 2), COLLIER)
    m.cube(to, 'collier_bas', (-4, 11, -15.5), (8, 2, 2), COLLIER)
    # tete : visage serein, nemes raye (coiffe + deux pans), uraeus, barbe tressee
    te = m.bone('tete', (0, 20, -12), to)
    m.cube(te, 'visage', (-3.5, 19, -19), (7, 7, 6), VISAGE)
    m.cube(te, 'nez', (-0.5, 21, -19.5), (1, 2, 1), GRES)
    m.cube(te, 'nemes', (-4.5, 23, -18), (9, 5, 7), NEMES)
    m.cube(te, 'nemes_front', (-4, 25, -19), (8, 2, 1), NEMES)
    m.cube(te, 'nemes_dos', (-4, 19, -12), (8, 8, 2), NEMES)
    m.cube(te, 'nemes_queue', (-1.5, 17, -11), (3, 4, 2), NEMES)
    for k, sx in enumerate((1, -1)):
        m.cube(te, f'nemes_pan_{k}', (sx * 4 - (0 if sx > 0 else 2), 16, -17), (2, 9, 4), NEMES, share='nemes_pan')
        m.cube(te, f'nemes_aile_{k}', (sx * 4.5 - (0 if sx > 0 else 1), 23, -17), (1, 4, 5), NEMES, share='nemes_aile')
    m.cube(te, 'uraeus', (-0.5, 27, -19.5), (1, 2, 1), OR)
    m.cube(te, 'uraeus_tete', (-1, 28.5, -20), (2, 1, 1), OR)
    ba = m.bone('barbe', (0, 19, -17), te)
    m.cube(ba, 'barbe_c', (-1, 15, -18), (2, 4, 2), BARBE)
    m.cube(ba, 'barbe_bout', (-1, 14, -18.5), (2, 1, 2), OR)
    ma = m.bone('machoire', (0, 20, -14), te)
    m.cube(ma, 'menton', (-2.5, 18, -18.5), (5, 1, 4), GRES)
    # pattes de lion : cuisses puissantes, pattes larges aux griffes d'or
    for side, sx in (('d', 1), ('g', -1)):
        for av, z, bone, w in (('av', -10, 'torse', 4), ('ar', 6, 'corps', 5)):
            cu = m.bone(f'cuisse_{av}_{side}', (3.5 * sx, 12, z), bone)
            m.cube(cu, f'cuisse_{av}_{side}_c', (3.5 * sx - w / 2, 6, z - w / 2 - 0.5), (w, 8, w + 1), GRES, share=f'cuisse_{av}')
            ja = m.bone(f'jambe_{av}_{side}', (3.5 * sx, 6, z), cu)
            m.cube(ja, f'jambe_{av}_{side}_c', (3.5 * sx - 1.5, 2, z - 1.5), (3, 5, 3), GRES, share='jambe')
            m.cube(ja, f'patte_{av}_{side}', (3.5 * sx - 2, 0, z - 3), (4, 2, 5), GRES, share='patte')
            for j in range(3):
                m.cube(ja, f'griffe_{av}_{side}{j}', (3.5 * sx - 1.5 + 1.2 * j, 0, z - 3.5), (1, 1, 1), GRIFFE, share='griffe')
    # queue de lion a touffe de lapis
    qu = m.bone('queue', (0, 16, 11), co, rot=(40, 0, 0))
    m.cube(qu, 'queue_c', (-0.5, 15.5, 11), (1, 1, 8), GRES)
    qb = m.bone('queue_bout', (0, 16, 19), qu)
    m.cube(qb, 'queue_b', (-0.5, 15.5, 19), (1, 1, 4), GRES)
    m.cube(qb, 'queue_touffe', (-1, 15, 22), (2, 2, 3), LAPIS)
    return m


COLORS = {'racine': 0, 'corps': 1, 'torse': 1, 'tete': 2, 'barbe': 3, 'machoire': 2, 'queue': 3}


def animations(m):
    M = ek.M
    L = 'linear'
    ALL = PATTES + ['corps', 'torse', 'tete', 'machoire', 'barbe', 'queue', 'queue_bout']

    def S(base, d):
        out = dict(base)
        out.update(d)
        return out

    P = ek.key_poses
    # garde : tete droite (x>0 = vers le haut), queue qui ondule
    garde = {'tete': (0, 0, 0), 'queue': (0, 0, 0)}

    # --- repos (2,4 s) : assis a moitie, il tourne la tete lentement, la queue fouette
    a = m.anim('repos', 2.4, 'loop')
    P(a, [(0, garde), (0.6, S(garde, {'tete': (4, 18, 0)})), (1.2, S(garde, {'tete': (2, 0, 0)})), (1.8, S(garde, {'tete': (4, -16, 0)})), (2.4, garde)], bones=ALL)
    ek.sway(a, ['queue', 'queue_bout'], 1.2, 16, axis=2)
    P(a, [(2.4 * i / 8, {'torse': (1.5 * math.sin(2 * math.pi * i / 8), 0, 0)}, 'catmullrom') for i in range(9)], bones=['torse'])

    # --- marche (0,6 s) : pas de felin, diagonales ensemble, tete stable
    a = m.anim('marche', 0.6, 'loop')
    fr, po = [], []
    for i in range(9):
        ph = 2 * math.pi * i / 8
        s, c = math.sin(ph), math.cos(ph)
        fr.append((0.6 * i / 8, S(garde, {'cuisse_av_d': (26 * s, 0, 0), 'cuisse_ar_g': (26 * s, 0, 0), 'cuisse_av_g': (-26 * s, 0, 0),
                                           'cuisse_ar_d': (-26 * s, 0, 0), 'jambe_av_d': (-max(0, 34 * c), 0, 0), 'jambe_ar_g': (-max(0, 34 * c), 0, 0),
                                           'jambe_av_g': (-max(0, -34 * c), 0, 0), 'jambe_ar_d': (-max(0, -34 * c), 0, 0),
                                           'tete': (2 * c, -3 * s, 0), 'torse': (0, 0, 2 * s), 'queue': (8 * c, 0, 16 * s), 'queue_bout': (6 * c, 0, 10 * s)}), 'catmullrom'))
        po.append((0.6 * i / 8, {'corps': (0, 0.5 * abs(c) - 0.2, 0)}, 'catmullrom'))
    P(a, fr, bones=ALL)
    P(a, po, 'position', bones=['corps'])

    # --- griffes (1,2 s, frappes 0,45 et 0,7) : se dresse (torse cabre), patte droite puis gauche frappent en arc
    a = m.anim('griffes', 1.2, 'once')
    dresse = S(garde, {'torse': (30, 0, 0), 'tete': (-20, 0, 0), 'cuisse_av_d': (110, 0, -10), 'jambe_av_d': (-60, 0, 0), 'cuisse_av_g': (60, 0, 10),
                       'jambe_av_g': (-40, 0, 0), 'cuisse_ar_d': (-30, 0, 0), 'cuisse_ar_g': (-30, 0, 0), 'jambe_ar_d': (-10, 0, 0), 'jambe_ar_g': (-10, 0, 0),
                       'queue': (-30, 0, 0), 'machoire': (20, 0, 0)})
    frappe_d = S(dresse, {'torse': (10, 0, -6), 'cuisse_av_d': (20, 0, 20), 'jambe_av_d': (-10, 0, 0), 'cuisse_av_g': (100, 0, 0), 'jambe_av_g': (-50, 0, 0), 'tete': (-8, 12, 0)})
    frappe_g = S(dresse, {'torse': (8, 0, 6), 'cuisse_av_g': (20, 0, -20), 'jambe_av_g': (-10, 0, 0), 'cuisse_av_d': (90, 0, 0), 'jambe_av_d': (-50, 0, 0), 'tete': (-8, -12, 0)})
    P(a, [(0, garde), (0.3, dresse), (0.45, frappe_d, L), (0.55, frappe_d), (0.62, S(dresse, {'cuisse_av_g': (120, 0, 10)})), (0.7, frappe_g, L), (0.82, frappe_g),
          (1.2, garde)], bones=ALL)
    P(a, [(0, {'corps': (0, 0, 0)}), (0.3, {'corps': (0, 1.5, 1)}), (0.45, {'corps': (0, 0.5, -2)}, L), (0.7, {'corps': (0, 0, -3)}, L), (1.2, {'corps': (0, 0, 0)})],
      'position', bones=['corps'])

    # --- rugissement (1,6 s, frappe 0,7) : se ramasse tete basse, puis se tend en avant, gueule (machoire) grande ouverte,
    #     queue dressee ; tremble en rugissant
    a = m.anim('rugissement', 1.6, 'once')
    ramasse = S(garde, {'torse': (-12, 0, 0), 'tete': (-20, 0, 0), 'cuisse_av_d': (-20, 0, 0), 'cuisse_av_g': (-20, 0, 0), 'jambe_av_d': (-20, 0, 0),
                        'jambe_av_g': (-20, 0, 0), 'cuisse_ar_d': (20, 0, 0), 'cuisse_ar_g': (20, 0, 0), 'queue': (-20, 0, 0)})
    rugit = S(garde, {'torse': (6, 0, 0), 'tete': (14, 0, 0), 'machoire': (40, 0, 0), 'barbe': (-20, 0, 0), 'cuisse_av_d': (30, 0, 0), 'cuisse_av_g': (30, 0, 0),
                      'cuisse_ar_d': (-24, 0, 0), 'cuisse_ar_g': (-24, 0, 0), 'queue': (-60, 0, 0), 'queue_bout': (-30, 0, 0)})
    vib = [(0.75 + 0.06 * k, S(rugit, {'tete': (14 + 3 * (-1) ** k, 3 * (-1) ** k, 0)}), L) for k in range(8)]
    P(a, [(0, garde), (0.45, ramasse), (0.62, S(ramasse, {'tete': (-26, 0, 0)})), (0.7, rugit, L)] + vib + [(1.6, garde)], bones=ALL)

    # --- sceau (1,6 s, frappe 0,8) : fixe sa proie, se pose et leve la patte avant droite tres haut, puis la frappe au sol
    a = m.anim('sceau', 1.6, 'once')
    leve = S(garde, {'tete': (8, 0, 0), 'torse': (14, 0, 0), 'cuisse_av_d': (130, 0, -6), 'jambe_av_d': (-30, 0, 0), 'cuisse_av_g': (-10, 0, 0),
                     'cuisse_ar_d': (-14, 0, 0), 'cuisse_ar_g': (-14, 0, 0), 'queue': (-40, 0, 0)})
    pose = S(garde, {'tete': (-6, 0, 0), 'torse': (-6, 0, 0), 'cuisse_av_d': (-10, 0, 0), 'jambe_av_d': (0, 0, 0), 'cuisse_av_g': (-6, 0, 0), 'queue': (-10, 0, 0)})
    P(a, [(0, garde), (0.25, S(garde, {'tete': (4, 0, 0)})), (0.6, leve), (0.7, S(leve, {'cuisse_av_d': (140, 0, -6)})), (0.8, pose, L), (1.1, pose), (1.6, garde)],
      bones=ALL)
    P(a, [(0, {'corps': (0, 0, 0)}), (0.6, {'corps': (0, 1, 0.5)}), (0.8, {'corps': (0, -1, -0.5)}, L), (1.1, {'corps': (0, -1, -0.5)}), (1.6, {'corps': (0, 0, 0)})],
      'position', bones=['corps'])

    # --- degats (0,4 s) : recule la tete, le corps se tord
    a = m.anim('degats', 0.4, 'once')
    choc = S(garde, {'tete': (16, 14, 0), 'torse': (8, 0, 8), 'queue': (-30, 0, 20), 'machoire': (20, 0, 0)})
    P(a, [(0, garde), (0.06, choc, L), (0.2, S(choc, {'torse': (4, 0, -4)})), (0.4, garde)], bones=ALL)

    # --- mort (2,0 s, figee) : se couche comme une statue, pattes allongees, puis baisse la tete sur ses pattes
    a = m.anim('mort', 2.0, 'hold')
    couche = S(garde, {'cuisse_av_d': (80, 0, 0), 'jambe_av_d': (10, 0, 0), 'cuisse_av_g': (80, 0, 0), 'jambe_av_g': (10, 0, 0),
                       'cuisse_ar_d': (-80, 0, 10), 'jambe_ar_d': (-20, 0, 0), 'cuisse_ar_g': (-80, 0, -10), 'jambe_ar_g': (-20, 0, 0),
                       'tete': (-10, 0, 0), 'queue': (-50, 30, 0)})
    fin = S(couche, {'tete': (-34, 0, 10), 'barbe': (20, 0, 0), 'torse': (-4, 0, 6)})
    P(a, [(0, garde), (0.3, S(garde, {'tete': (20, 0, 0), 'torse': (10, 0, 0)})), (0.8, couche, L), (1.3, fin), (2.0, fin)], bones=ALL)
    P(a, [(0, {'corps': (0, 0, 0)}), (0.3, {'corps': (0, 1, 0)}), (0.8, {'corps': (0, -6, 0)}, L), (2.0, {'corps': (0, -6, 0)})], 'position', bones=['corps'])
