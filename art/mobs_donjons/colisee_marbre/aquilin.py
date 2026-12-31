# -*- coding: utf-8 -*-
"""Aquilin : aigle imperial en armure, volant. Attaques : serres (pique), plumes (eventail), tempete (onde de vent)."""
import entity_kit as ek
from style import *
from style import S, poser, hauteur

KEY, TITLE, CLS = 'aquilin', 'Aquilin', 'Aquilin'
ENTITY_CLASS = 'AquilinEntity'
VISIBLE_BOX = (4.2, 2.4, 0)
VIEW_SCALE, SHEET_SCALE, GIF_SCALE = 2.2, 1.7, 1.7
NOMS = ('Aquilin', 'Imperial Eagle')
SONS = {'pas': (3, 'Des ailes battent', 'Wings beat'), 'voix': (2, "L'Aquilin glatit", 'The Eagle screeches'), 'serres': (1, 'Un aigle pique', 'An eagle dives'), 'plumes': (1, 'Des plumes fusent', 'Feathers fly'), 'tempete': (1, 'Le vent se lève', 'A gale rises'), 'eclat': (1, 'Une plume se plante', 'A feather strikes'), 'cri': (2, "L'Aquilin crie", 'The Eagle cries'), 'mort': (1, "L'Aquilin chute", 'The Eagle falls'), 'ambiance': (2, "Un cri d'aigle au loin", 'A distant eagle call')}
FRAPPES = {'serres': 0.45, 'plumes': 0.6, 'tempete': 0.6}
L = 'linear'


def build():
    m = ek.Model(KEY, TITLE)
    m.bone('racine', (0, 0, 0))
    co = m.bone('corps', (0, 16, 0), 'racine')
    m.cube(co, 'poitrail', (-5, 11, -7), (10, 10, 9), PLUME)
    m.cube(co, 'croupe', (-4, 13, 2), (8, 7, 7), PLUME)
    m.cube(co, 'cuirasse', (-5.5, 11.5, -7.8), (11, 8, 3), BRONZE)
    m.cube(co, 'medaillon', (-2, 13, -8.6), (4, 4, 1), MARBRE)
    m.cube(co, 'etendard', (-3, 8, -7.5), (6, 4, 1), POURPRE)
    te = m.bone('tete', (0, 21, -5), co)
    m.cube(te, 'cou', (-3.5, 18, -9), (7, 6, 6), BLANC)
    m.cube(te, 'crane', (-3.5, 22, -12), (7, 7, 8), BLANC)
    m.cube(te, 'bec', (-1.5, 23, -16), (3, 3, 4), BRONZE)
    m.cube(te, 'crochet', (-1.5, 21, -17), (3, 3, 2), BRONZE)
    m.cube(te, 'casque', (-4, 28, -12), (8, 2, 8), BRONZE)
    m.cube(te, 'aigrette', (-1, 30, -10), (2, 4, 8), POURPRE)
    for side, sx in (('d', 1), ('g', -1)):
        m.cube(te, f'oeil_{side}', (3 * sx - 0.5, 25, -11), (1, 2, 2), YEUX, share='oeil')
    mc = m.bone('bec_bas', (0, 23, -12), te)
    m.cube(mc, 'mandibule', (-1, 22, -15), (2, 1, 3), BRONZE)
    for side, sx in (('d', 1), ('g', -1)):
        x = lambda x0, w: x0 if sx > 0 else -x0 - w
        a1 = m.bone(f'aile_{side}', (5 * sx, 19, -2), co)
        m.cube(a1, f'bras_{side}', (x(5, 11), 18, -5), (11, 3, 5), PLUME, share='bras')
        m.cube(a1, f'couv_{side}', (x(5, 11), 18.5, 0), (11, 2, 7), BLANC, share='couv')
        m.cube(a1, f'plaque_{side}', (x(5, 6), 21, -5), (6, 1, 5), BRONZE, share='plaque')
        a2 = m.bone(f'bout_{side}', (16 * sx, 19.5, -2), a1)
        m.cube(a2, f'main_{side}', (x(16, 9), 18.5, -5), (9, 2, 4), PLUME, share='main')
        for k in range(5):
            m.cube(a2, f'remige_{side}{k}', (x(16 + 3 * k, 3), 19, -1), (3, 1, 11 - k), PLUME if k % 2 else CUIR, share=f'rem{k}')
        p = m.bone(f'patte_{side}', (3 * sx, 12, 0), co)
        m.cube(p, f'cuisse_{side}', (3 * sx - 2, 8, -2), (4, 5, 4), PLUME, share='cuisse')
        m.cube(p, f'tarse_{side}', (3 * sx - 1, 3, -1), (2, 5, 2), BRONZE, share='tarse')
        for k, dx in enumerate((-2, 0, 2)):
            m.cube(p, f'serre_{side}{k}', (3 * sx + dx - 0.5, 1, -5), (1, 2, 5), BRONZE, share='doigt')
            m.cube(p, f'ongle_{side}{k}', (3 * sx + dx - 0.5, 0, -6), (1, 2, 1), MARBRE, share='ongle')
    q = m.bone('queue', (0, 17, 8), co)
    for k, (x, w) in enumerate(((-6, 4), (-2, 4), (2, 4))):
        m.cube(q, f'rectrice{k}', (x, 16 - (k == 1), 8), (w, 1, 11), BLANC, share='rec')
    return m


COLORS = {"racine": 0, "corps": 1, "tete": 2}


def animations(m):
    M = ek.M
    ALL = ['corps', 'tete', 'bec_bas', 'queue', 'aile_d', 'aile_g', 'bout_d', 'bout_g', 'patte_d', 'patte_g']
    P = poser(('corps', 'tete', 'bec_bas', 'queue'))

    def ail(v, b=None, extra=None):
        b = v * 0.6 if b is None else b
        d = {'aile_d': (0, 0, v), 'aile_g': (0, 0, -v), 'bout_d': (0, 0, b), 'bout_g': (0, 0, -b), 'corps': (0, 0, 0), 'patte_d': (-20, 0, 0), 'patte_g': (-20, 0, 0)}
        d.update(extra or {})
        return d
    g = ail(8)
    a = m.anim('repos', 1.2, 'loop')
    P(a, [(0, ail(36, 14)), (0.3, ail(10, 30)), (0.6, ail(-24, -8, {'tete': (4, 10, 0), 'queue': (8, 0, 0)})), (0.9, ail(6, -24)), (1.2, ail(36, 14))], 'rotation', 'catmullrom', bones=ALL)
    hauteur(P, a, 'corps', [(0, -1.5), (0.3, 0), (0.6, 2), (0.9, 0), (1.2, -1.5)])
    a = m.anim('vol', 0.7, 'loop')
    P(a, [(0, ail(46, 24, {'corps': (20, 0, 0), 'tete': (-18, 0, 0), 'patte_d': (-60, 0, 0), 'patte_g': (-60, 0, 0)})),
          (0.35, ail(-34, -18, {'corps': (16, 0, 0), 'tete': (-14, 0, 0), 'patte_d': (-60, 0, 0), 'patte_g': (-60, 0, 0)})),
          (0.7, ail(46, 24, {'corps': (20, 0, 0), 'tete': (-18, 0, 0), 'patte_d': (-60, 0, 0), 'patte_g': (-60, 0, 0)}))], bones=ALL)
    hauteur(P, a, 'corps', [(0, -2), (0.35, 2), (0.7, -2)])
    a = m.anim('serres', 1.6, 'once')
    cabre = ail(-52, -20, {'corps': (-24, 0, 0), 'tete': (16, 0, 0), 'bec_bas': (30, 0, 0)})
    pique = ail(-16, -58, {'corps': (38, 0, 0), 'tete': (-26, 0, 0), 'patte_d': (48, 0, 0), 'patte_g': (48, 0, 0), 'queue': (-20, 0, 0)})
    saisie = ail(40, 30, {'corps': (-30, 0, 0), 'tete': (20, 0, 0), 'patte_d': (90, 0, 0), 'patte_g': (90, 0, 0), 'queue': (30, 0, 0), 'bec_bas': (30, 0, 0)})
    P(a, [(0, g), (0.55, cabre), (0.72, pique, L), (1.0, saisie, L), (1.25, saisie), (1.6, g)], bones=ALL)
    a = m.anim('plumes', 1.5, 'once')
    arme = ail(-60, -30, {'corps': (-30, 0, 0), 'tete': (14, 0, 0), 'queue': (30, 0, 0)})
    jet = ail(62, 40, {'corps': (14, 0, 0), 'tete': (-10, 0, 0), 'bec_bas': (30, 0, 0)})
    P(a, [(0, g), (0.7, arme), (0.9, jet, L), (1.15, jet), (1.5, g)], bones=ALL)
    hauteur(P, a, 'corps', [(0, 0), (0.7, 3), (0.9, -1), (1.5, 0)])
    a = m.anim('tempete', 2.2, 'once')
    cles = [(0, g), (0.5, ail(-60, -20, {'corps': (-36, 0, 0), 'bec_bas': (36, 0, 0), 'tete': (-10, 0, 0)}))]
    for i in range(6):
        cles.append((0.7 + 0.2 * i, ail(56 if i % 2 == 0 else -50, None, {'corps': (-30, 0, 0), 'bec_bas': (30, 0, 0), 'queue': (20, 0, 0)}), L))
    cles.append((2.2, g))
    P(a, cles, bones=ALL)
    hauteur(P, a, 'corps', [(0, 0), (0.5, 4), (1.8, 3), (2.2, 0)])
    a = m.anim('degats', 0.45, 'once')
    P(a, [(0, g), (0.08, ail(60, 50, {'corps': (-28, 14, 20), 'tete': (-20, -20, 0), 'bec_bas': (30, 0, 0)}), L), (0.45, g)], bones=ALL)
    a = m.anim('mort', 2.0, 'hold')
    plat = ail(-4, -10, {'corps': (14, 30, 10), 'tete': (36, 20, 0), 'patte_d': (60, 0, 0), 'patte_g': (30, 0, 0), 'queue': (10, 0, 0)})
    P(a, [(0, g), (0.35, ail(72, 50, {'corps': (-40, 0, -24), 'bec_bas': (40, 0, 0)})), (1.1, plat, L), (2.0, plat)], bones=ALL)
    hauteur(P, a, 'corps', [(0, 0), (0.35, 4), (1.1, -10), (2.0, -10.5)])
