# -*- coding: utf-8 -*-
"""Aurorine : esprit d'aurore, volant. Attaques : lueurs (eventail), colonne (frappe du ciel), voile (onde)."""
import entity_kit as ek
from style import *
from style import S, poser, hauteur

KEY, TITLE, CLS = 'aurorine', 'Aurorine', 'Aurorine'
ENTITY_CLASS = 'AurorineEntity'
VISIBLE_BOX = (3.4, 3.0, 0)
VIEW_SCALE, SHEET_SCALE, GIF_SCALE = 2.2, 1.7, 1.7
NOMS = ('Aurorine', 'Aurora Sprite')
SONS = {'pas': (3, 'Un voile bruisse', 'A veil rustles'), 'voix': (2, "L'Aurorine chante", 'The sprite sings'), 'lueurs': (1, 'Des lueurs fusent', 'Lights dart out'), 'colonne': (1, 'La lumière tombe', 'Light falls'), 'voile': (1, "L'aurore déferle", 'The aurora surges'), 'eclat': (1, 'Une lueur éclate', 'A light bursts'), 'cri': (2, "L'Aurorine gémit", 'The sprite cries'), 'mort': (1, "L'Aurorine s'éteint", 'The sprite fades'), 'ambiance': (2, 'Un tintement lointain', 'A distant chime')}
FRAPPES = {'lueurs': 0.6, 'colonne': 0.8, 'voile': 0.75}
L = 'linear'


def build():
    m = ek.Model(KEY, TITLE)
    m.bone('racine', (0, 0, 0))
    co = m.bone('corps', (0, 16, 0), 'racine')
    m.cube(co, 'buste', (-3.5, 14, -2.5), (7, 8, 5), NEIGE)
    m.cube(co, 'coeur', (-1.5, 17, -3.2), (3, 3, 1), AURORE)
    m.cube(co, 'col', (-4.5, 21, -3), (9, 2, 6), GIVRE)
    m.cube(co, 'hanches', (-3, 11, -2), (6, 3, 4), VERT)
    te = m.bone('tete', (0, 23, 0), co)
    m.cube(te, 'visage', (-3.5, 23, -3.5), (7, 7, 7), NEIGE)
    m.cube(te, 'capuche', (-4, 26, -2), (8, 5, 6), VERT)
    for side, sx in (('d', 1), ('g', -1)):
        m.cube(te, f'oeil_{side}', (1.8 * sx - 1, 25.5, -4), (2, 2, 1), YEUX, share='oeil')
    cr = m.bone('couronne', (0, 32, 0), te)
    for k, (x, z, h) in enumerate(((-1, -5, 5), (-5, -2, 4), (3, -2, 4), (-4, 3, 3), (2, 3, 3))):
        m.cube(cr, f'eclat{k}', (x, 32, z), (2, h, 2), GIVRE)
    q = m.bone('traine', (0, 12, 0), co)
    m.cube(q, 'voile_h', (-3, 7, -1.5), (6, 5, 3), AURORE)
    q2 = m.bone('traine_bas', (0, 7, 0), q)
    m.cube(q2, 'voile_b', (-2, 2, -1), (4, 5, 2), AURORE)
    m.cube(q2, 'voile_bout', (-1, -3, -0.5), (2, 5, 1), VERT)
    for side, sx in (('d', 1), ('g', -1)):
        x = lambda x0, w: x0 if sx > 0 else -x0 - w
        br = m.bone(f'bras_{side}', (4.5 * sx, 21, 0), co)
        m.cube(br, f'manche_{side}', (x(4, 3), 14, -1.5), (3, 8, 3), NEIGE, share='manche')
        av = m.bone(f'main_{side}', (5.5 * sx, 14, 0), br)
        m.cube(av, f'avant_{side}', (x(4, 3), 9, -1.5), (3, 5, 3), AURORE, share='avant')
        r = m.bone(f'ruban_{side}', (3 * sx, 21, 3), co)
        m.cube(r, f'ruban_{side}a', (x(3, 9), 19, 3), (9, 4, 1), AURORE, share='ra')
        r2 = m.bone(f'pointe_{side}', (12 * sx, 21, 3), r)
        m.cube(r2, f'ruban_{side}b', (x(12, 8), 17, 3), (8, 3, 1), VERT, share='rb')
        m.cube(r2, f'ruban_{side}c', (x(19, 4), 14, 3), (4, 3, 1), ROSE, share='rc')
    return m


COLORS = {"racine": 0, "corps": 1, "tete": 2}


def animations(m):
    M = ek.M
    ALL = ['corps', 'tete', 'couronne', 'traine', 'traine_bas', 'bras_d', 'bras_g', 'main_d', 'main_g', 'ruban_d', 'ruban_g', 'pointe_d', 'pointe_g']
    P = poser(('corps', 'tete', 'traine', 'traine_bas'))

    def pose(w, v=None, extra=None):
        v = -w if v is None else v
        d = {'ruban_d': (0, 14, w), 'ruban_g': (0, -14, -w), 'pointe_d': (0, 18, v), 'pointe_g': (0, -18, -v), 'bras_d': (14, 0, 20), 'bras_g': (14, 0, -20),
             'main_d': (22, 0, 0), 'main_g': (22, 0, 0), 'traine': (-14, 0, 0), 'traine_bas': (-18, 0, 0)}
        d.update(extra or {})
        return d
    g = pose(8)
    a = m.anim('repos', 2.4, 'loop')
    P(a, [(0, pose(26, -10)), (0.6, pose(0, 24, {'traine': (-6, 0, 8), 'couronne': (0, 90, 0)})), (1.2, pose(-20, 6, {'tete': (4, 12, 0), 'couronne': (0, 180, 0)})), (1.8, pose(2, -24, {'traine': (-6, 0, -8), 'couronne': (0, 270, 0)})), (2.4, pose(26, -10, {'couronne': (0, 360, 0)}))], 'rotation', 'catmullrom', bones=ALL)
    hauteur(P, a, 'corps', [(0, -1.5), (0.6, 0.5), (1.2, 2), (1.8, 0.5), (2.4, -1.5)])
    a = m.anim('vol', 1.0, 'loop')
    v = {'corps': (24, 0, 0), 'tete': (-20, 0, 0), 'traine': (-44, 0, 0), 'traine_bas': (-30, 0, 0), 'bras_d': (-30, 0, 30), 'bras_g': (-30, 0, -30)}
    P(a, [(0, pose(34, 10, v)), (0.5, pose(-14, -30, v)), (1.0, pose(34, 10, v))], 'rotation', 'catmullrom', bones=ALL)
    hauteur(P, a, 'corps', [(0, -1), (0.5, 1.5), (1.0, -1)])
    a = m.anim('lueurs', 1.5, 'once')
    arme = pose(-44, -30, {'corps': (-16, 0, 0), 'bras_d': (-40, 0, 70), 'bras_g': (-40, 0, -70), 'main_d': (60, 0, 0), 'main_g': (60, 0, 0)})
    jet = pose(36, 20, {'corps': (18, 0, 0), 'tete': (-10, 0, 0), 'bras_d': (100, 0, -6), 'bras_g': (100, 0, 6), 'main_d': (0, 0, 0), 'main_g': (0, 0, 0)})
    P(a, [(0, g), (0.45, arme), (0.62, jet, L), (1.1, jet), (1.5, g)], bones=ALL)
    a = m.anim('colonne', 1.9, 'once')
    haut = pose(44, 34, {'corps': (-18, 0, 0), 'tete': (22, 0, 0), 'bras_d': (168, 0, 20), 'bras_g': (168, 0, -20), 'main_d': (8, 0, 0), 'main_g': (8, 0, 0), 'couronne': (0, 270, 0)})
    bas = pose(-30, -40, {'corps': (22, 0, 0), 'tete': (-14, 0, 0), 'bras_d': (60, 0, 6), 'bras_g': (60, 0, -6), 'couronne': (0, 360, 0)})
    P(a, [(0, g), (0.6, haut), (0.8, bas, L), (1.4, bas), (1.9, g)], bones=ALL)
    hauteur(P, a, 'corps', [(0, 0), (0.6, 4), (0.8, -2), (1.9, 0)])
    a = m.anim('voile', 2.0, 'once')
    serre = pose(60, 60, {'corps': (26, 0, 0), 'tete': (14, 0, 0), 'bras_d': (60, 0, -40), 'bras_g': (60, 0, 40), 'ruban_d': (0, 80, 20), 'ruban_g': (0, -80, -20)})
    ouvre = pose(-14, -6, {'corps': (-20, 0, 0), 'tete': (-8, 0, 0), 'bras_d': (10, 0, 110), 'bras_g': (10, 0, -110), 'ruban_d': (0, -10, 26), 'ruban_g': (0, 10, -26)})
    P(a, [(0, g), (0.6, serre), (0.78, ouvre, L), (1.5, ouvre), (2.0, g)], bones=ALL)
    hauteur(P, a, 'corps', [(0, 0), (0.6, -3), (0.78, 3), (2.0, 0)])
    a = m.anim('degats', 0.45, 'once')
    P(a, [(0, g), (0.08, pose(50, 40, {'corps': (-24, 14, 16), 'tete': (-20, -18, 0), 'bras_d': (-20, 0, 60), 'bras_g': (-20, 0, -60)}), L), (0.45, g)], bones=ALL)
    a = m.anim('mort', 2.0, 'hold')
    fin = pose(-66, -30, {'corps': (50, 30, 14), 'tete': (30, 0, 0), 'bras_d': (30, 0, 8), 'bras_g': (30, 0, -8), 'traine': (40, 0, 0), 'traine_bas': (50, 0, 0)})
    P(a, [(0, g), (0.4, pose(56, 40, {'corps': (-34, 0, -20), 'tete': (-20, 0, 0)})), (1.2, fin, L), (2.0, fin)], bones=ALL)
    hauteur(P, a, 'corps', [(0, 0), (0.4, 4), (1.2, -10), (2.0, -12)])
