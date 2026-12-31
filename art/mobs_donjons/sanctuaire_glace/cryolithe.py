# -*- coding: utf-8 -*-
"""Cryolithe : araignee de glace. Attaques : crocs, jet (boule de givre qui gele le sol), bond (saut sur la proie)."""
import entity_kit as ek
from style import *
from style import S, poser, hauteur

KEY, TITLE, CLS = 'cryolithe', 'Cryolithe', 'Cryolithe'
ENTITY_CLASS = 'CryolitheEntity'
VISIBLE_BOX = (4.0, 2.2, 0)
VIEW_SCALE, SHEET_SCALE, GIF_SCALE = 2.4, 1.8, 1.8
NOMS = ('Cryolithe', 'Cryolite Spider')
SONS = {'pas': (3, 'Des pattes cliquettent', 'Legs click'), 'voix': (2, 'La Cryolithe siffle', 'The spider hisses'), 'crocs': (1, 'Des crocs claquent', 'Fangs snap'), 'jet': (1, 'Du givre est craché', 'Frost is spat'), 'bond': (1, 'Une araignée bondit', 'A spider leaps'), 'eclat': (1, 'Le givre éclate', 'Frost bursts'), 'cri': (2, 'La Cryolithe stridule', 'The spider shrieks'), 'mort': (1, 'La Cryolithe se recroqueville', 'The spider curls up'), 'ambiance': (2, 'Un crissement dans la glace', 'Skittering on ice')}
FRAPPES = {'crocs': 0.5, 'jet': 0.6, 'bond': 0.6}
L = 'linear'


def build():
    m = ek.Model(KEY, TITLE)
    m.bone('racine', (0, 0, 0))
    co = m.bone('corps', (0, 10, 0), 'racine')
    m.cube(co, 'thorax', (-5, 7, -6), (10, 6, 10), NUIT)
    m.cube(co, 'carapace', (-4, 12, -5), (8, 2, 8), GIVRE)
    ab = m.bone('abdomen', (0, 11, 4), co)
    m.cube(ab, 'ventre', (-7, 7, 4), (14, 10, 13), ACIER)
    m.cube(ab, 'sac', (-5, 6, 6), (10, 2, 9), YEUX)
    for k, (x, y, z, h) in enumerate(((-2, 17, 8, 9), (3, 16, 6, 6), (-6, 16, 11, 6), (1, 16, 13, 5), (-4, 16, 5, 4), (4, 15, 11, 4))):
        m.cube(ab, f'cristal{k}', (x, y, z), (3 if k == 0 else 2, h, 3 if k == 0 else 2), GIVRE)
    te = m.bone('tete', (0, 10, -6), co)
    m.cube(te, 'face', (-4, 7, -11), (8, 6, 5), NUIT)
    for k, (x, y, s) in enumerate(((-3, 10, 2), (1, 10, 2), (-3.5, 12, 1), (2.5, 12, 1), (-1.5, 12, 1), (0.5, 12, 1))):
        m.cube(te, f'oeil{k}', (x, y, -11.5), (s, s, 1), YEUX)
    for side, sx in (('d', 1), ('g', -1)):
        x = lambda x0, w: x0 if sx > 0 else -x0 - w
        c = m.bone(f'croc_{side}', (2 * sx, 8, -11), te)
        m.cube(c, f'chelicere_{side}', (x(1, 2), 5, -13), (2, 4, 3), ACIER, share='chel')
        m.cube(c, f'dard_{side}', (x(1, 1), 2, -13), (1, 3, 1), GIVRE, share='dard')
        for k, z in enumerate((-4, -1, 1, 3)):
            p = m.bone(f'patte_{side}{k}', (4 * sx, 10, z), co)
            m.cube(p, f'femur_{side}{k}', (x(4, 11), 9, z - 1), (11, 2, 2), ACIER, share='femur')
            t = m.bone(f'tarse_{side}{k}', (14 * sx, 10, z), p)
            m.cube(t, f'tibia_{side}{k}', (x(13, 2), 1, z - 1), (2, 10, 2), NUIT, share='tibia')
            m.cube(t, f'pointe_{side}{k}', (x(13.5, 1), -1, z - 0.5), (1, 3, 1), GIVRE, share='pointe')
    return m


COLORS = {"racine": 0, "corps": 1, "tete": 2}
PATTES = [f'patte_{s}{k}' for s in 'dg' for k in range(4)]
TARSES = [f'tarse_{s}{k}' for s in 'dg' for k in range(4)]


def animations(m):
    M = ek.M
    ALL = ['corps', 'abdomen', 'tete', 'croc_d', 'croc_g'] + PATTES + TARSES
    P = poser(('corps', 'tete', 'abdomen'))

    def pose(leve=(0, 0, 0, 0), leve_g=None, lacet=(34, 12, -12, -34), pas_=(0, 0, 0, 0), pas_g=None, extra=None):
        leve_g = leve if leve_g is None else leve_g
        pas_g = pas_ if pas_g is None else pas_g
        d = {}
        for k in range(4):
            h = 24
            d[f'patte_d{k}'] = (0, lacet[k] + pas_[k], h + leve[k])
            d[f'patte_g{k}'] = (0, -lacet[k] - pas_g[k], -h - leve_g[k])
            d[f'tarse_d{k}'] = (0, 0, -12 - leve[k] * 0.5)
            d[f'tarse_g{k}'] = (0, 0, 12 + leve_g[k] * 0.5)
        d.update(extra or {})
        return d
    g = pose()
    a = m.anim('repos', 2.2, 'loop')
    P(a, [(0, g), (0.7, pose(extra={'abdomen': (-6, 0, 0), 'croc_d': (0, 0, -12), 'croc_g': (0, 0, 12), 'tete': (0, 8, 0)})), (1.5, pose((0, 0, 0, 0), extra={'abdomen': (4, 0, 0), 'tete': (0, -8, 0)})), (2.2, g)], 'rotation', 'catmullrom', bones=ALL)
    hauteur(P, a, 'corps', [(0, 0), (1.1, -1), (2.2, 0)])
    a = m.anim('marche', 0.6, 'loop')
    a1 = pose((22, 0, 22, 0), (0, 22, 0, 22), pas_=(14, -14, 14, -14), pas_g=(-14, 14, -14, 14))
    a2 = pose((0, 22, 0, 22), (22, 0, 22, 0), pas_=(-14, 14, -14, 14), pas_g=(14, -14, 14, -14))
    P(a, [(0, a1), (0.3, a2), (0.6, a1)], bones=ALL)
    hauteur(P, a, 'corps', [(0, 0), (0.15, 0.8), (0.3, 0), (0.45, 0.8), (0.6, 0)])
    a = m.anim('crocs', 1.1, 'once')
    arme = pose((62, 6, 0, 0), extra={'corps': (-26, 0, 0), 'tete': (-10, 0, 0), 'croc_d': (-40, 0, -26), 'croc_g': (-40, 0, 26)})
    coup = pose((-6, 0, 0, 0), extra={'corps': (20, 0, 0), 'tete': (14, 0, 0), 'croc_d': (30, 0, 10), 'croc_g': (30, 0, -10), 'abdomen': (-14, 0, 0)})
    P(a, [(0, g), (0.38, arme), (0.52, coup, L), (0.75, coup), (1.1, g)], bones=ALL)
    a = m.anim('jet', 1.5, 'once')
    gonfle = pose((0, 0, 0, 0), extra={'corps': (-20, 0, 0), 'abdomen': (-28, 0, 0), 'tete': (-16, 0, 0), 'croc_d': (-20, 0, -30), 'croc_g': (-20, 0, 30)})
    crache = pose((-8, -4, 0, 0), extra={'corps': (16, 0, 0), 'abdomen': (10, 0, 0), 'tete': (8, 0, 0), 'croc_d': (-50, 0, -34), 'croc_g': (-50, 0, 34)})
    P(a, [(0, g), (0.45, gonfle), (0.62, crache, L), (1.05, crache), (1.5, g)], bones=ALL)
    a = m.anim('bond', 1.7, 'once')
    tasse = pose((30, 30, 30, 30), extra={'corps': (8, 0, 0), 'abdomen': (-10, 0, 0)})
    vol = pose((44, 24, -30, -40), lacet=(60, 30, -30, -60), extra={'corps': (-22, 0, 0), 'croc_d': (-30, 0, -30), 'croc_g': (-30, 0, 30)})
    choc = pose((20, 20, 20, 20), extra={'corps': (14, 0, 0), 'abdomen': (16, 0, 0)})
    P(a, [(0, g), (0.45, tasse), (0.62, vol, L), (0.95, vol), (1.1, choc, L), (1.7, g)], bones=ALL)
    hauteur(P, a, 'corps', [(0, 0), (0.45, -4), (0.62, 4), (0.95, 2), (1.1, -4), (1.7, 0)])
    a = m.anim('degats', 0.45, 'once')
    P(a, [(0, g), (0.08, pose((28, 14, 14, 28), extra={'corps': (-18, 10, 10), 'tete': (-18, -14, 0), 'abdomen': (14, 0, 0)}), L), (0.45, g)], bones=ALL)
    a = m.anim('mort', 2.0, 'hold')
    boule = pose((62, 68, 72, 64), extra={'corps': (0, 20, 180), 'abdomen': (30, 0, 0)})
    for n in TARSES:
        boule[n] = (0, 0, -96 if '_d' in n else 96)
    P(a, [(0, g), (0.4, pose((50, 40, 40, 50), extra={'corps': (-30, 0, 40)})), (1.2, boule, L), (2.0, boule)], bones=ALL)
    hauteur(P, a, 'corps', [(0, 0), (0.4, 8), (1.2, 1), (2.0, 1)])
