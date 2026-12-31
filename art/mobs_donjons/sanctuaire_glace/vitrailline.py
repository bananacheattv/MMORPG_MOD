# -*- coding: utf-8 -*-
"""Vitrailline : colosse d'eclats de vitrail. Attaques : eclats (volee), rosace (sceau qui explose), tournoi (lames de verre)."""
import entity_kit as ek
from style import *
from style import S, poser, hauteur

KEY, TITLE, CLS = 'vitrailline', 'Vitrailline', 'Vitrailline'
ENTITY_CLASS = 'VitraillineEntity'
VISIBLE_BOX = (3.2, 3.2, 0)
VIEW_SCALE, SHEET_SCALE, GIF_SCALE = 2.2, 1.7, 1.7
NOMS = ('Vitrailline', 'Stained Glass Wraith')
SONS = {'pas': (3, 'Du verre tinte', 'Glass chinks'), 'voix': (2, 'La Vitrailline vibre', 'The wraith hums'), 'eclats': (1, 'Des éclats de verre fusent', 'Glass shards fly'), 'rosace': (1, 'Une rosace explose', 'A rose window bursts'), 'tournoi': (1, 'Le verre tournoie', 'Glass whirls'), 'eclat': (1, 'Du verre se brise', 'Glass breaks'), 'cri': (2, 'Le verre se fêle', 'Glass cracks'), 'mort': (1, 'La Vitrailline vole en éclats', 'The wraith shatters'), 'ambiance': (2, 'Un verre chante', 'Glass sings')}
FRAPPES = {'eclats': 0.6, 'rosace': 0.8, 'tournoi': 0.55}
L = 'linear'


def build():
    m = ek.Model(KEY, TITLE)
    m.bone('racine', (0, 0, 0))
    co = m.bone('corps', (0, 18, 0), 'racine')
    m.cube(co, 'noyau', (-2.5, 21, -2.5), (5, 5, 5), YEUX)
    m.cube(co, 'ogive_h', (-6, 27, -1), (12, 3, 2), ARGENT)
    m.cube(co, 'ogive_b', (-5, 17, -1), (10, 2, 2), ARGENT)
    m.cube(co, 'pan_d', (2.5, 19, -1.5), (4, 8, 2), ROSE)
    m.cube(co, 'pan_g', (-6.5, 19, -1.5), (4, 8, 2), VERT)
    m.cube(co, 'pan_h', (-3, 26, -2), (6, 5, 2), AMBRE)
    m.cube(co, 'pan_b', (-3, 13, -1), (6, 5, 2), GIVRE)
    m.cube(co, 'pointe', (-1.5, 8, -1), (3, 5, 2), ROSE)
    te = m.bone('tete', (0, 33, 0), co)
    m.cube(te, 'masque', (-3, 33, -2), (6, 8, 3), NEIGE)
    m.cube(te, 'mitre', (-2, 41, -1.5), (4, 4, 2), AMBRE)
    m.cube(te, 'fente', (-2, 37, -2.4), (4, 1, 1), YEUX)
    m.cube(te, 'larme', (-0.5, 34, -2.4), (1, 3, 1), YEUX)
    au = m.bone('aureole', (0, 37, 2), co)
    for k, (x, y, mat) in enumerate(((-1, 45, AMBRE), (5, 42, ROSE), (8, 36, VERT), (-7, 42, GIVRE), (-10, 36, ROSE), (5, 29, GIVRE), (-7, 29, AMBRE))):
        m.cube(au, f'rayon{k}', (x, y, 2), (2, 5, 1), mat)
    for side, sx in (('d', 1), ('g', -1)):
        x = lambda x0, w: x0 if sx > 0 else -x0 - w
        br = m.bone(f'bras_{side}', (10 * sx, 27, 0), co)
        m.cube(br, f'epaule_{side}', (x(8, 5), 24, -2), (5, 6, 4), GIVRE, share='epaule')
        m.cube(br, f'eclat_{side}', (x(10, 2), 30, -1), (2, 5, 2), AMBRE if sx > 0 else VERT)
        av = m.bone(f'main_{side}', (11 * sx, 22, 0), br)
        m.cube(av, f'lame_{side}', (x(10, 3), 11, -1), (3, 11, 2), ROSE if sx > 0 else VERT)
        m.cube(av, f'bout_{side}', (x(11, 1), 4, -0.5), (1, 7, 1), GIVRE, share='bout')
        j = m.bone(f'jambe_{side}', (4 * sx, 13, 0), 'racine')
        m.cube(j, f'tesson_{side}', (x(3, 4), 6, -1.5), (4, 8, 3), AMBRE if sx < 0 else GIVRE)
        m.cube(j, f'pied_{side}', (x(4, 2), 0, -1), (2, 6, 2), ARGENT, share='pied')
    return m


COLORS = {"racine": 0, "corps": 1, "tete": 2}


def animations(m):
    M = ek.M
    ALL = ['corps', 'tete', 'aureole', 'bras_d', 'bras_g', 'main_d', 'main_g', 'jambe_d', 'jambe_g']
    P = poser(('corps', 'tete'))
    g = {'bras_d': (6, 0, 16), 'bras_g': (6, 0, -16), 'main_d': (24, 0, 0), 'main_g': (24, 0, 0)}

    def tour(a, keys):
        P(a, [(t, {'aureole': (0, 0, z)}) for t, z in keys], bones=['aureole'])
    AUTRES = [b for b in ALL if b != 'aureole']
    a = m.anim('repos', 2.6, 'loop')
    P(a, [(0, g), (0.9, M(g, {'corps': (2, 8, 0), 'tete': (0, 14, 6), 'bras_d': (0, 0, 14), 'bras_g': (0, 0, -6)})), (1.8, M(g, {'corps': (2, -8, 0), 'tete': (0, -14, -6), 'bras_d': (0, 0, 6), 'bras_g': (0, 0, -14)})), (2.6, g)], 'rotation', 'catmullrom', bones=AUTRES)
    tour(a, [(0, 0), (1.3, 180), (2.6, 360)])
    hauteur(P, a, 'corps', [(0, 0), (1.3, 2.5), (2.6, 0)])
    a = m.anim('marche', 1.0, 'loop')
    w = lambda s: S(g, {'jambe_d': (30 * s, 0, 0), 'jambe_g': (-30 * s, 0, 0), 'bras_d': (-20 * s, 0, 16), 'bras_g': (20 * s, 0, -16), 'corps': (10, 6 * s, 0)})
    P(a, [(0, w(1)), (0.5, w(-1)), (1.0, w(1))], bones=AUTRES)
    tour(a, [(0, 0), (0.5, 180), (1.0, 360)])
    hauteur(P, a, 'corps', [(0, 0), (0.25, 1.5), (0.5, 0), (0.75, 1.5), (1.0, 0)])
    a = m.anim('eclats', 1.5, 'once')
    arme = S(g, {'corps': (-18, 0, 0), 'bras_d': (-30, 0, 90), 'bras_g': (-30, 0, -90), 'main_d': (70, 0, 0), 'main_g': (70, 0, 0)})
    jet = S(g, {'corps': (22, 0, 0), 'tete': (-10, 0, 0), 'bras_d': (96, 0, 0), 'bras_g': (96, 0, 0), 'main_d': (0, 0, 0), 'main_g': (0, 0, 0)})
    P(a, [(0, g), (0.45, arme), (0.62, jet, L), (1.1, jet), (1.5, g)], bones=AUTRES)
    tour(a, [(0, 0), (0.6, 540), (1.5, 720)])
    a = m.anim('rosace', 2.0, 'once')
    haut = S(g, {'corps': (-14, 0, 0), 'tete': (18, 0, 0), 'bras_d': (170, 0, -24), 'bras_g': (170, 0, 24), 'main_d': (10, 0, 0), 'main_g': (10, 0, 0)})
    bas = S(g, {'corps': (34, 0, 0), 'tete': (-20, 0, 0), 'bras_d': (50, 0, 30), 'bras_g': (50, 0, -30), 'jambe_d': (-26, 0, 0), 'jambe_g': (-26, 0, 0)})
    P(a, [(0, g), (0.65, haut), (0.82, bas, L), (1.45, bas), (2.0, g)], bones=AUTRES)
    tour(a, [(0, 0), (0.8, 720), (2.0, 720)])
    hauteur(P, a, 'corps', [(0, 0), (0.65, 5), (0.82, -5), (1.45, -5), (2.0, 0)])
    a = m.anim('tournoi', 1.4, 'once')
    ouvre = S(g, {'corps': (0, -90, 0), 'bras_d': (0, 0, 90), 'bras_g': (0, 0, -90), 'main_d': (0, 0, 10), 'main_g': (0, 0, -10)})
    P(a, [(0, g), (0.45, ouvre), (0.6, S(ouvre, {'corps': (0, 90, 0)}), L), (0.75, S(ouvre, {'corps': (0, 270, 0)}), L), (0.95, S(ouvre, {'corps': (0, 360, 0)}), L), (1.4, S(g, {'corps': (0, 360, 0)}))], bones=AUTRES)
    tour(a, [(0, 0), (0.95, 360), (1.4, 360)])
    a = m.anim('degats', 0.45, 'once')
    P(a, [(0, g), (0.08, M(g, {'corps': (-22, 14, 10), 'tete': (-20, -16, 12), 'bras_d': (-10, 0, 34), 'bras_g': (-10, 0, -34), 'aureole': (0, 0, 40)}), L), (0.45, g)], bones=ALL)
    a = m.anim('mort', 2.0, 'hold')
    brise = {'corps': (60, 20, 14), 'tete': (60, 40, 30), 'aureole': (60, 0, 140), 'bras_d': (30, 0, 130), 'bras_g': (-20, 0, -130), 'main_d': (80, 0, 40), 'main_g': (-60, 0, -40), 'jambe_d': (-50, 0, 40), 'jambe_g': (40, 0, -40)}
    P(a, [(0, g), (0.4, M(g, {'corps': (-24, 0, -16), 'bras_d': (0, 0, 70), 'bras_g': (0, 0, -70)})), (1.2, brise, L), (2.0, brise)], bones=ALL)
    hauteur(P, a, 'corps', [(0, 0), (0.4, 5), (1.2, -14), (2.0, -15)])
