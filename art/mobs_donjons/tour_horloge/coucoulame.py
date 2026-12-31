# -*- coding: utf-8 -*-
"""Coucoulame : coucou mecanique volant aux ailes-lames. Attaques : plumes (eventail), pique (ruee), coucou (cri en onde)."""
import entity_kit as ek
from style import *
from style import S, poser, hauteur

KEY, TITLE, CLS = 'coucoulame', 'Coucoulame', 'Coucoulame'
ENTITY_CLASS = 'CoucoulameEntity'
VISIBLE_BOX = (3.4, 2.6, 0)
VIEW_SCALE, SHEET_SCALE, GIF_SCALE = 2.3, 1.8, 1.8
NOMS = ('Coucoulame', 'Bladed Cuckoo')
SONS = {'pas': (3, 'Des ailes de métal battent', 'Metal wings beat'), 'voix': (2, 'Coucou !', 'Cuckoo!'), 'plumes': (1, 'Des lames fusent', 'Blades fly'), 'pique': (1, 'Un coucou fond', 'A cuckoo dives'), 'coucou': (1, 'Le coucou crie', 'The cuckoo shrieks'), 'eclat': (1, 'Une lame se plante', 'A blade sticks'), 'cri': (2, 'Le coucou couine', 'The cuckoo squawks'), 'mort': (1, 'Le coucou se détraque', 'The cuckoo breaks'), 'ambiance': (2, 'Un petit mécanisme', 'A tiny mechanism')}
FRAPPES = {'plumes': 0.55, 'pique': 0.6, 'coucou': 0.75}
L = 'linear'


def build():
    m = ek.Model(KEY, TITLE)
    m.bone('racine', (0, 0, 0))
    co = m.bone('corps', (0, 14, 0), 'racine')
    m.cube(co, 'ventre', (-4.5, 9, -4), (9, 9, 9), NOYER)
    m.cube(co, 'plastron', (-3, 10, -5), (6, 6, 1), EMAIL)
    m.cube(co, 'coeur', (-1, 12, -5.6), (2, 2, 1), YEUX)
    m.cube(co, 'dos', (-3.5, 17, -2), (7, 2, 6), LAITON)
    te = m.bone('tete', (0, 18, -3), co)
    m.cube(te, 'crane', (-3.5, 18, -7), (7, 7, 7), ROUGE)
    for side, sx in (('d', 1), ('g', -1)):
        m.cube(te, f'oeil_{side}', (2.4 * sx - 1, 21, -7.6), (2, 2, 1), YEUX, share='oeil')
    m.cube(te, 'huppe', (-0.5, 25, -5), (1, 4, 6), LAITON)
    hb = m.bone('bec_haut', (0, 20.5, -7), te)
    m.cube(hb, 'bec_h', (-1.5, 20, -12), (3, 2, 5), LAITON)
    bb = m.bone('bec_bas', (0, 19.5, -7), te)
    m.cube(bb, 'bec_b', (-1, 18.5, -11), (2, 1, 4), CUIVRE)
    q = m.bone('queue', (0, 13, 5), co)
    for k, x in enumerate((-3.5, -0.5, 2.5)):
        m.cube(q, f'plume_q{k}', (x, 12, 5), (1, 3, 10), ACIER, share='pq')
    m.cube(q, 'cadran_q', (-2.5, 10, 4.5), (5, 5, 1), EMAIL)
    cle = m.bone('cle', (0, 19, 1), co)
    m.cube(cle, 'axe', (-0.5, 19, 0.5), (1, 4, 1), ACIER)
    m.cube(cle, 'anneau', (-3, 23, 0.5), (6, 3, 1), LAITON)
    for side, sx in (('d', 1), ('g', -1)):
        x = lambda x0, w: x0 if sx > 0 else -x0 - w
        a1 = m.bone(f'aile_{side}', (4.5 * sx, 15, 0), co)
        m.cube(a1, f'bras_{side}', (x(4, 8), 14, -2), (8, 2, 4), LAITON, share='br')
        m.cube(a1, f'lame_{side}0', (x(5, 7), 14.5, 2), (7, 1, 5), ACIER, share='l0')
        a2 = m.bone(f'bout_{side}', (12 * sx, 15, 0), a1)
        m.cube(a2, f'os_{side}', (x(12, 6), 14, -2), (6, 2, 3), CUIVRE, share='os')
        for k, (x0, ln) in enumerate(((12, 8), (14, 7), (16, 6))):
            m.cube(a2, f'rem_{side}{k}', (x(x0, 2), 14.5, 1 + k), (2, 1, ln), ACIER, share=f'r{k}')
        m.cube(a2, f'pointe_{side}', (x(18, 5), 14.5, -1), (5, 1, 2), TEMPS, share='pt')
        pa = m.bone(f'patte_{side}', (2 * sx, 9, 0), co)
        m.cube(pa, f'jambe_{side}', (x(1.5, 1), 5, -0.5), (1, 4, 1), LAITON, share='jb')
        m.cube(pa, f'serre_{side}', (x(1, 2), 4, -3), (2, 1, 4), ACIER, share='sr')
    return m


COLORS = {"racine": 0, "corps": 1, "tete": 2}


def animations(m):
    M = ek.M
    ALL = ['corps', 'tete', 'bec_haut', 'bec_bas', 'queue', 'aile_d', 'aile_g', 'bout_d', 'bout_g', 'patte_d', 'patte_g']
    P = poser(('corps', 'tete'))

    def pose(w, v=None, extra=None):
        v = w if v is None else v
        d = {'aile_d': (0, 0, w), 'aile_g': (0, 0, -w), 'bout_d': (0, 0, v), 'bout_g': (0, 0, -v), 'patte_d': (-16, 0, 0), 'patte_g': (-16, 0, 0), 'queue': (8, 0, 0)}
        d.update(extra or {})
        return d
    g = pose(8)

    def cle(a, dur, tours):
        P(a, [(0, {'cle': (0, 0, 0)}), (dur / 2, {'cle': (0, 180 * tours, 0)}), (dur, {'cle': (0, 360 * tours, 0)})], bones=['cle'])
    a = m.anim('repos', 1.2, 'loop')
    P(a, [(0, pose(36, 20)), (0.3, pose(0, 24)), (0.6, pose(-28, -16, {'tete': (4, 14, 0)})), (0.9, pose(4, -26)), (1.2, pose(36, 20))], 'rotation', 'catmullrom', bones=ALL)
    hauteur(P, a, 'corps', [(0, -1.5), (0.6, 1.8), (1.2, -1.5)])
    cle(a, 1.2, 1)
    a = m.anim('vol', 0.6, 'loop')
    v = {'corps': (18, 0, 0), 'tete': (-14, 0, 0), 'patte_d': (-60, 0, 0), 'patte_g': (-60, 0, 0)}
    P(a, [(0, pose(44, 24, v)), (0.3, pose(-36, -30, v)), (0.6, pose(44, 24, v))], 'rotation', 'catmullrom', bones=ALL)
    hauteur(P, a, 'corps', [(0, -1), (0.3, 1.5), (0.6, -1)])
    cle(a, 0.6, 1)
    a = m.anim('plumes', 1.5, 'once')
    arme = pose(60, 40, {'corps': (-30, 0, 0), 'tete': (20, 0, 0), 'queue': (-30, 0, 0)})
    jet = pose(-30, -44, {'corps': (20, 0, 0), 'tete': (-16, 0, 0), 'queue': (30, 0, 0), 'bec_haut': (-20, 0, 0), 'bec_bas': (20, 0, 0)})
    P(a, [(0, g), (0.42, arme), (0.58, jet, L), (1.1, jet), (1.5, g)], bones=ALL)
    cle(a, 1.5, 2)
    a = m.anim('pique', 1.6, 'once')
    monte = pose(56, 50, {'corps': (-28, 0, 0), 'tete': (30, 0, 0), 'patte_d': (30, 0, 0), 'patte_g': (30, 0, 0)})
    fond = pose(18, -50, {'corps': (52, 0, 0), 'tete': (-30, 0, 0), 'aile_d': (0, 56, 14), 'aile_g': (0, -56, -14), 'patte_d': (-70, 0, 0), 'patte_g': (-70, 0, 0)})
    P(a, [(0, g), (0.48, monte), (0.62, fond, L), (1.15, fond), (1.6, g)], bones=ALL)
    cle(a, 1.6, 3)
    a = m.anim('coucou', 1.8, 'once')
    inspire = pose(-34, -20, {'corps': (16, 0, 0), 'tete': (30, 0, 0)})
    cri = pose(40, 10, {'corps': (-22, 0, 0), 'tete': (-24, 0, 0), 'bec_haut': (-32, 0, 0), 'bec_bas': (38, 0, 0), 'queue': (-30, 0, 0)})
    P(a, [(0, g), (0.55, inspire), (0.75, cri, L), (0.95, M(cri, {'tete': (0, 10, 0)})), (1.15, M(cri, {'tete': (0, -10, 0)})), (1.35, cri), (1.8, g)], bones=ALL)
    hauteur(P, a, 'corps', [(0, 0), (0.55, -2), (0.75, 2), (1.8, 0)])
    cle(a, 1.8, 3)
    a = m.anim('degats', 0.45, 'once')
    P(a, [(0, g), (0.08, pose(50, 40, {'corps': (-26, 16, 20), 'tete': (-20, -20, 0), 'bec_bas': (30, 0, 0)}), L), (0.45, g)], bones=ALL)
    a = m.anim('mort', 2.0, 'hold')
    fin = pose(-52, -40, {'corps': (60, 30, 30), 'tete': (34, 0, 20), 'bec_haut': (-24, 0, 0), 'bec_bas': (30, 0, 0), 'patte_d': (40, 0, 0), 'patte_g': (60, 0, 0)})
    P(a, [(0, g), (0.4, pose(60, 40, {'corps': (-40, 0, -30), 'tete': (-20, 0, 0)})), (1.2, fin, L), (2.0, fin)], bones=ALL)
    hauteur(P, a, 'corps', [(0, 0), (0.4, 4), (1.2, -9), (2.0, -10)])
