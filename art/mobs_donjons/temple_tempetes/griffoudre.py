# -*- coding: utf-8 -*-
"""Griffoudre : griffon d'orage. Attaques : plumes (eventail), serres (pique), tornade (trombe qui englue)."""
import entity_kit as ek
from style import *
from style import S, poser, hauteur

KEY, TITLE, CLS = 'griffoudre', 'Griffoudre', 'Griffoudre'
ENTITY_CLASS = 'GriffoudreEntity'
VISIBLE_BOX = (4.6, 3.2, 0)
VIEW_SCALE, SHEET_SCALE, GIF_SCALE = 1.9, 1.5, 1.5
NOMS = ('Griffoudre', 'Storm Griffin')
SONS = {'pas': (3, 'De grandes ailes battent', 'Great wings beat'), 'voix': (2, 'Le griffon crie', 'The griffin screeches'), 'plumes': (1, 'Des plumes foudroyantes', 'Charged feathers'), 'serres': (1, 'Le griffon fond', 'The griffin dives'), 'tornade': (1, 'Une trombe se lève', 'A whirlwind rises'), 'eclat': (1, 'Une plume claque', 'A feather snaps'), 'cri': (2, 'Le griffon glapit', 'The griffin yelps'), 'mort': (1, "Le griffon s'abat", 'The griffin falls'), 'ambiance': (2, 'Un cri au loin', 'A far cry')}
FRAPPES = {'plumes': 0.55, 'serres': 0.65, 'tornade': 0.75}
L = 'linear'


def build():
    m = ek.Model(KEY, TITLE)
    m.bone('racine', (0, 0, 0))
    co = m.bone('corps', (0, 14, 0), 'racine')
    m.cube(co, 'poitrail', (-5.5, 10, -8), (11, 10, 9), BLANC)
    m.cube(co, 'arriere', (-4.5, 11, 1), (9, 8, 10), BRONZE)
    m.cube(co, 'sangle', (-5, 10.5, 0), (10, 10, 2), OR)
    m.cube(co, 'coeur', (-1.5, 13, -8.6), (3, 3, 1), FOUDRE)
    cou = m.bone('cou', (0, 18, -6), co)
    m.cube(cou, 'gorge', (-3.5, 17, -10), (7, 8, 6), BLANC)
    te = m.bone('tete', (0, 24, -8), cou)
    m.cube(te, 'crane', (-4, 23, -13), (8, 7, 8), BLANC)
    m.cube(te, 'huppe', (-0.5, 30, -10), (1, 3, 8), FOUDRE)
    m.cube(te, 'bec', (-2, 24, -17), (4, 3, 4), OR)
    m.cube(te, 'crochet', (-1.5, 22, -17), (3, 2, 2), OR)
    bb = m.bone('bec_bas', (0, 24, -13), te)
    m.cube(bb, 'mandibule', (-1.5, 22.5, -15), (3, 1, 3), BRONZE)
    for side, sx in (('d', 1), ('g', -1)):
        x = lambda x0, w: x0 if sx > 0 else -x0 - w
        m.cube(te, f'oeil_{side}', (x(3.6, 1), 26, -12), (1, 2, 2), YEUX, share='oeil')
        m.cube(te, f'aigrette_{side}', (x(2.5, 2), 29, -8), (2, 2, 6), PLUME, share='aig')
        a1 = m.bone(f'aile_{side}', (5 * sx, 18, -3), co)
        m.cube(a1, f'bras_{side}', (x(5, 10), 17, -5), (10, 2, 4), BRONZE, share='br')
        m.cube(a1, f'couv_{side}', (x(5, 10), 17.5, -1), (10, 1, 8), PLUME, share='couv')
        a2 = m.bone(f'bout_{side}', (15 * sx, 18, -3), a1)
        m.cube(a2, f'os_{side}', (x(15, 8), 17, -5), (8, 2, 3), BRONZE, share='os')
        for k, (x0, ln) in enumerate(((15, 11), (18, 10), (21, 8))):
            m.cube(a2, f'rem_{side}{k}', (x(x0, 3), 17.5, -2), (3, 1, ln), PLUME, share=f'r{k}')
            m.cube(a2, f'ecl_{side}{k}', (x(x0 + 0.5, 2), 17.5, -2 + ln), (2, 1, 3), FOUDRE, share='ecl')
        av = m.bone(f'patte_{side}', (3.5 * sx, 11, -5), co)
        m.cube(av, f'jambe_{side}', (x(2.5, 3), 4, -6.5), (3, 7, 3), OR, share='jb')
        for k in range(2):
            m.cube(av, f'serre_{side}{k}', (x(2 + 2.5 * k, 1), 3, -9), (1, 2, 4), NUIT, share='sr')
        ar = m.bone(f'arriere_{side}', (3.5 * sx, 12, 8), co)
        m.cube(ar, f'cuisse_{side}', (x(2.5, 4), 7, 6), (4, 7, 5), BRONZE, share='cu')
        m.cube(ar, f'pied_{side}', (x(2.5, 3), 4, 6), (3, 3, 4), BRONZE, share='pd')
    q = m.bone('queue', (0, 16, 11), co)
    m.cube(q, 'q1', (-1, 15, 11), (2, 2, 8), BRONZE)
    q2 = m.bone('queue2', (0, 16, 19), q)
    m.cube(q2, 'q2', (-0.5, 15.5, 19), (1, 1, 6), BRONZE)
    m.cube(q2, 'toupet', (-2, 14.5, 25), (4, 3, 4), FOUDRE)
    return m


COLORS = {"racine": 0, "corps": 1, "tete": 2}


def animations(m):
    M = ek.M
    ALL = ['corps', 'cou', 'tete', 'bec_bas', 'aile_d', 'aile_g', 'bout_d', 'bout_g', 'patte_d', 'patte_g', 'arriere_d', 'arriere_g', 'queue', 'queue2']
    P = poser(('corps', 'cou', 'tete'))

    def pose(w, v=None, extra=None):
        v = w if v is None else v
        d = {'aile_d': (0, 0, w), 'aile_g': (0, 0, -w), 'bout_d': (0, 0, v), 'bout_g': (0, 0, -v), 'patte_d': (-20, 0, 0), 'patte_g': (-20, 0, 0),
             'arriere_d': (-24, 0, 0), 'arriere_g': (-24, 0, 0)}
        d.update(extra or {})
        return d
    g = pose(8)
    a = m.anim('repos', 1.4, 'loop')
    P(a, [(0, pose(34, 16, {'queue': (0, 20, 0)})), (0.35, pose(0, 22)), (0.7, pose(-28, -14, {'tete': (4, 16, 0), 'queue': (0, -20, 0)})), (1.05, pose(4, -26)), (1.4, pose(34, 16, {'queue': (0, 20, 0)}))], 'rotation', 'catmullrom', bones=ALL)
    hauteur(P, a, 'corps', [(0, -1.5), (0.7, 1.8), (1.4, -1.5)])
    a = m.anim('vol', 0.8, 'loop')
    v = {'corps': (10, 0, 0), 'cou': (10, 0, 0), 'tete': (-14, 0, 0), 'patte_d': (-60, 0, 0), 'patte_g': (-60, 0, 0), 'arriere_d': (-60, 0, 0), 'arriere_g': (-60, 0, 0)}
    P(a, [(0, pose(40, 22, v)), (0.4, pose(-34, -28, v)), (0.8, pose(40, 22, v))], 'rotation', 'catmullrom', bones=ALL)
    hauteur(P, a, 'corps', [(0, -1), (0.4, 1.5), (0.8, -1)])
    a = m.anim('plumes', 1.5, 'once')
    arme = pose(62, 36, {'corps': (-26, 0, 0), 'cou': (-14, 0, 0), 'tete': (20, 0, 0)})
    jet = pose(-26, -46, {'corps': (16, 0, 0), 'cou': (20, 0, 0), 'tete': (-14, 0, 0), 'bec_bas': (30, 0, 0), 'aile_d': (0, -34, -26), 'aile_g': (0, 34, 26)})
    P(a, [(0, g), (0.42, arme), (0.56, jet, L), (1.05, jet), (1.5, g)], bones=ALL)
    a = m.anim('serres', 1.8, 'once')
    monte = pose(56, 48, {'corps': (-30, 0, 0), 'cou': (14, 0, 0), 'patte_d': (30, 0, 0), 'patte_g': (30, 0, 0)})
    fond = pose(30, -40, {'corps': (24, 0, 0), 'cou': (-10, 0, 0), 'patte_d': (60, 0, 0), 'patte_g': (60, 0, 0), 'bec_bas': (34, 0, 0), 'aile_d': (0, 40, 40), 'aile_g': (0, -40, -40)})
    P(a, [(0, g), (0.55, monte), (0.68, fond, L), (1.25, fond), (1.8, g)], bones=ALL)
    a = m.anim('tornade', 2.0, 'once')
    haut = pose(70, 40, {'corps': (-34, 0, 0), 'cou': (-20, 0, 0), 'tete': (-10, 0, 0), 'bec_bas': (38, 0, 0), 'patte_d': (20, 0, 0), 'patte_g': (20, 0, 0)})
    bas = pose(-46, -30, {'corps': (-16, 0, 0), 'bec_bas': (38, 0, 0)})
    P(a, [(0, g), (0.55, haut), (0.76, bas, L), (0.98, haut), (1.2, bas), (1.45, haut), (2.0, g)], bones=ALL)
    hauteur(P, a, 'corps', [(0, 0), (0.55, -2), (0.76, 3), (1.2, 3), (2.0, 0)])
    a = m.anim('degats', 0.45, 'once')
    P(a, [(0, g), (0.08, pose(52, 40, {'corps': (-22, 14, 18), 'cou': (-18, -18, 0), 'bec_bas': (30, 0, 0)}), L), (0.45, g)], bones=ALL)
    a = m.anim('mort', 2.2, 'hold')
    fin = pose(-30, -16, {'corps': (8, 20, 24), 'cou': (60, 0, 14), 'tete': (10, 0, 30), 'bec_bas': (26, 0, 0), 'patte_d': (60, 0, 20), 'patte_g': (30, 0, -20),
                          'arriere_d': (20, 0, 20), 'arriere_g': (-40, 0, -20), 'queue': (-10, 30, 0)})
    P(a, [(0, g), (0.45, pose(66, 40, {'corps': (-36, 0, -24), 'cou': (-30, 0, 0)})), (1.3, fin, L), (2.2, fin)], bones=ALL)
    hauteur(P, a, 'corps', [(0, 0), (0.45, 4), (1.3, -8), (2.2, -9)])
