# -*- coding: utf-8 -*-
"""Fauvarene : lion d'arene en harnais. Attaques : griffes, bond (saute sur sa proie), rugissement (onde qui ralentit)."""
import entity_kit as ek
from style import *
from style import S, poser, hauteur

KEY, TITLE, CLS = 'fauvarene', 'Fauvarène', 'Fauvarene'
ENTITY_CLASS = 'FauvareneEntity'
VISIBLE_BOX = (3.4, 2.6, 0)
VIEW_SCALE, SHEET_SCALE, GIF_SCALE = 2.3, 1.8, 1.8
NOMS = ('Fauvarène', 'Arena Lion')
SONS = {'pas': (3, 'Des pattes feutrées', 'Padded paws'), 'voix': (2, 'La Fauvarène grogne', 'The Arena Lion growls'), 'griffes': (1, 'Des griffes lacèrent', 'Claws rake'), 'bond': (1, 'Un fauve bondit', 'A beast leaps'), 'rugissement': (1, 'Un lion rugit', 'A lion roars'), 'eclat': (1, 'Un fauve retombe', 'A beast lands'), 'cri': (2, 'La Fauvarène feule', 'The Arena Lion snarls'), 'mort': (1, "La Fauvarène s'éteint", 'The Arena Lion dies'), 'ambiance': (2, 'Un fauve ronronne', 'A big cat rumbles')}
FRAPPES = {'griffes': 0.55, 'bond': 0.45, 'rugissement': 0.45}
L = 'linear'


def build():
    m = ek.Model(KEY, TITLE)
    m.bone('racine', (0, 0, 0))
    co = m.bone('corps', (0, 14, 0), 'racine')
    m.cube(co, 'poitrail', (-6, 11, -10), (12, 12, 10), FAUVE)
    m.cube(co, 'flancs', (-5, 12, 0), (10, 10, 12), FAUVE)
    m.cube(co, 'ventre', (-4, 11, 0), (8, 1, 12), BLANC)
    m.cube(co, 'harnais', (-6.5, 10.5, -4), (13, 13, 3), CUIR)
    m.cube(co, 'medaillon', (-2, 13, -10.8), (4, 4, 1), BRONZE)
    m.cube(co, 'dossiere', (-3, 23, -5), (6, 1, 6), BRONZE)
    te = m.bone('tete', (0, 21, -9), co)
    m.cube(te, 'criniere', (-8, 14, -14), (16, 16, 8), CRIN)
    m.cube(te, 'criniere2', (-6, 12, -12), (12, 3, 6), CRIN)
    m.cube(te, 'crane', (-5, 17, -18), (10, 10, 7), FAUVE)
    m.cube(te, 'museau', (-3, 18, -22), (6, 4, 4), BLANC)
    m.cube(te, 'truffe', (-1.5, 21, -22.6), (3, 2, 1), OMBRE)
    for side, sx in (('d', 1), ('g', -1)):
        m.cube(te, f'oeil_{side}', (2.8 * sx - 1, 23, -18.5), (2, 2, 1), YEUX, share='oeil')
        m.cube(te, f'oreille_{side}', (5 * sx - 1.5, 28, -13), (3, 3, 2), FAUVE, share='oreille')
        m.cube(te, f'croc_{side}', (1.8 * sx - 0.5, 16, -21.5), (1, 2, 1), MARBRE, share='croc')
    mc = m.bone('machoire', (0, 18, -15), te)
    m.cube(mc, 'menton', (-3, 14, -21), (6, 2, 7), FAUVE)
    for side, sx in (('d', 1), ('g', -1)):
        for nom, z in (('av', -7), ('ar', 9)):
            p = m.bone(f'patte_{nom}_{side}', (4.5 * sx, 14, z), 'racine')
            m.cube(p, f'cuisse_{nom}_{side}', (4.5 * sx - 2.5, 7, z - 3), (5, 9, 6), FAUVE, share=f'cuisse_{nom}')
            b = m.bone(f'bas_{nom}_{side}', (4.5 * sx, 7, z), p)
            m.cube(b, f'jambe_{nom}_{side}', (4.5 * sx - 2, 2, z - 2), (4, 6, 4), FAUVE, share=f'jambe_{nom}')
            m.cube(b, f'patte_{nom}_{side}_p', (4.5 * sx - 3, 0, z - 4), (6, 3, 7), FAUVE, share=f'pied_{nom}')
            for k in (-2, 0, 2):
                m.cube(b, f'griffe_{nom}_{side}{k}', (4.5 * sx + k - 0.5, 0, z - 5), (1, 1, 1), MARBRE, share='griffe')
    q = m.bone('queue', (0, 20, 12), co)
    m.cube(q, 'q1', (-1, 19, 12), (2, 2, 9), FAUVE)
    q2 = m.bone('queue2', (0, 20, 21), q)
    m.cube(q2, 'q2', (-1, 19, 21), (2, 2, 7), FAUVE)
    m.cube(q2, 'touffe', (-2, 18, 28), (4, 4, 4), CRIN)
    return m


COLORS = {"racine": 0, "corps": 1, "tete": 2}


def animations(m):
    M = ek.M
    ALL = ['corps', 'tete', 'machoire', 'queue', 'queue2'] + [f'{p}_{n}_{s}' for p in ('patte', 'bas') for n in ('av', 'ar') for s in 'dg']
    P = poser(('corps', 'tete', 'machoire', 'queue', 'queue2'))
    g = {'tete': (0, 0, 0), 'queue': (-24, 0, 0), 'queue2': (30, 0, 0)}

    def pattes(ad, ag, rd, rg, bad=0, bag=0, brd=0, brg=0):
        return {'patte_av_d': (ad, 0, 0), 'patte_av_g': (ag, 0, 0), 'patte_ar_d': (rd, 0, 0), 'patte_ar_g': (rg, 0, 0),
                'bas_av_d': (bad, 0, 0), 'bas_av_g': (bag, 0, 0), 'bas_ar_d': (brd, 0, 0), 'bas_ar_g': (brg, 0, 0)}
    a = m.anim('repos', 2.8, 'loop')
    P(a, [(0, g), (0.7, M(g, {'tete': (0, 18, 0), 'queue': (0, 24, 0), 'queue2': (0, 26, 0)})), (1.4, M(g, {'corps': (2, 0, 0), 'machoire': (18, 0, 0)})),
          (2.1, M(g, {'tete': (0, -18, 0), 'queue': (0, -24, 0), 'queue2': (0, -26, 0)})), (2.8, g)], 'rotation', 'catmullrom', bones=ALL)
    a = m.anim('marche', 0.8, 'loop')
    p1 = M(g, pattes(34, -30, -30, 34, -10, -45, -35, -5), {'queue': (0, 14, 0), 'corps': (0, 0, 2)})
    p2 = M(g, pattes(-30, 34, 34, -30, -45, -10, -5, -35), {'queue': (0, -14, 0), 'corps': (0, 0, -2)})
    P(a, [(0, p1), (0.4, p2), (0.8, p1)], bones=ALL)
    hauteur(P, a, 'corps', [(0, 0), (0.2, 1), (0.4, 0), (0.6, 1), (0.8, 0)])
    a = m.anim('griffes', 1.1, 'once')
    leve = S(g, M(pattes(92, -8, -10, -10, -60, 0, 0, 0), {'corps': (-20, 14, 0), 'tete': (12, -12, 0), 'machoire': (36, 0, 0), 'queue': (10, 30, 0)}))
    abat = S(g, M(pattes(20, -8, -10, -10, 0, 0, 0, 0), {'corps': (10, -22, 0), 'tete': (6, 18, 0), 'machoire': (10, 0, 0), 'patte_av_d': (0, 0, -30)}))
    P(a, [(0, g), (0.45, leve), (0.6, abat, L), (0.85, abat), (1.1, g)], bones=ALL)
    a = m.anim('bond', 1.6, 'once')
    tapi = S(g, M(pattes(-36, -36, 50, 50, 66, 66, -100, -100), {'corps': (10, 0, 0), 'tete': (-12, 0, 0), 'queue': (30, 0, 0)}))
    vol = S(g, M(pattes(84, 84, -60, -60, -10, -10, 10, 10), {'corps': (-18, 0, 0), 'tete': (18, 0, 0), 'machoire': (40, 0, 0), 'queue': (-30, 0, 0)}))
    pique = S(vol, M({'corps': (20, 0, 0)}, pattes(40, 40, -30, -30, 0, 0, -30, -30)))
    P(a, [(0, g), (0.55, tapi), (0.72, vol, L), (0.95, vol), (1.15, pique, L), (1.3, tapi, L), (1.6, g)], bones=ALL)
    hauteur(P, a, 'corps', [(0, 0), (0.55, -4), (0.72, 2), (1.15, 0), (1.3, -3), (1.6, 0)])
    a = m.anim('rugissement', 2.2, 'once')
    inspire = S(g, M(pattes(-10, -10, 16, 16, 20, 20, -36, -36), {'corps': (8, 0, 0), 'tete': (24, 0, 0), 'queue': (-30, 0, 0)}))
    rugit = S(g, M(pattes(14, 14, -6, -6), {'corps': (-14, 0, 0), 'tete': (-30, 0, 0), 'machoire': (58, 0, 0), 'queue': (30, 0, 0), 'queue2': (-20, 0, 0)}))
    cles = [(0, g), (0.7, inspire), (1.0, rugit, L)]
    for i in range(5):
        cles.append((1.12 + 0.12 * i, M(rugit, {'tete': (0, 8 if i % 2 else -8, 4 if i % 2 else -4)}), L))
    cles.append((2.2, g))
    P(a, cles, bones=ALL)
    a = m.anim('degats', 0.45, 'once')
    P(a, [(0, g), (0.08, M(g, pattes(-14, -14, 16, 16), {'corps': (-10, 10, 8), 'tete': (-18, -16, 10), 'machoire': (30, 0, 0)}), L), (0.45, g)], bones=ALL)
    a = m.anim('mort', 2.2, 'hold')
    plie = S(g, M(pattes(-50, -50, 44, 44, 100, 100, -96, -96), {'tete': (8, 0, 8), 'machoire': (24, 0, 0)}))
    couche = S(g, M(pattes(70, 70, -64, -64, 12, 12, -12, -12), {'corps': (0, 0, 14), 'tete': (30, 0, 16), 'machoire': (20, 0, 0), 'queue': (30, 0, 0), 'queue2': (-6, 30, 0)}))
    P(a, [(0, g), (0.5, M(g, {'tete': (-30, 0, 0), 'machoire': (50, 0, 0)})), (1.0, plie), (1.6, couche, L), (2.2, couche)], bones=ALL)
    hauteur(P, a, 'corps', [(0, 0), (1.0, -6), (1.6, -11), (2.2, -11.5)])
    for s in 'dg':
        for n in ('av', 'ar'):
            hauteur(P, a, f'patte_{n}_{s}', [(0, 0), (1.0, -6), (1.6, -11), (2.2, -11.5)])
