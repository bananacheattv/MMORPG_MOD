# -*- coding: utf-8 -*-
"""Relieur : golem de livres relies de chaines. Brute. Attaques : ecrasement, dictionnaire (tome lance), rayonnage (ligne)."""
import math
import entity_kit as ek
from style import *
from style import S, poser, hauteur

KEY, TITLE, CLS = 'relieur', 'Relieur', 'Relieur'
ENTITY_CLASS = 'RelieurEntity'
VISIBLE_BOX = (3.2, 3.2, 0)
VIEW_SCALE, SHEET_SCALE, GIF_SCALE = 2.1, 1.6, 1.6
NOMS = ('Relieur', 'Binder')
SONS = {'pas': (3, 'De lourds pas de bois', 'Heavy wooden steps'), 'voix': (2, 'Le Relieur murmure', 'The Binder whispers'), 'ecrasement': (1, "Des tomes s'abattent", 'Heavy tomes crash'), 'lancer': (1, 'Un tome est lancé', 'A tome is hurled'), 'rayonnage': (1, 'Des rayonnages surgissent', 'Shelves burst up'), 'eclat': (1, 'Un tome explose', 'A tome bursts'), 'cri': (2, 'Le Relieur crie', 'The Binder cries'), 'mort': (1, 'Le Relieur se défait', 'The Binder falls apart'), 'ambiance': (2, 'Des pages bruissent', 'Pages rustle')}
FRAPPES = {'ecrasement': 0.6, 'dictionnaire': 0.65, 'rayonnage': 0.7}
L = 'linear'


def livre(m, bone, name, x, y, z, w, h, d, couv):
    m.cube(bone, name + 'p', (x + 0.5, y + 1, z + 0.5), (w - 1, max(1, h - 2), d - 1), PARCH)
    m.cube(bone, name + 'b', (x, y, z), (w, 1, d), couv)
    m.cube(bone, name + 'h', (x, y + h - 1, z), (w, 1, d), couv)
    m.cube(bone, name + 's', (x, y + 1, z), (1, max(1, h - 2), d), couv)


def build():
    m = ek.Model(KEY, TITLE)
    m.bone('racine', (0, 0, 0))
    co = m.bone('corps', (0, 16, 0), 'racine')
    livre(m, co, 'bassin', -8, 14, -5, 16, 6, 10, VERT)
    livre(m, co, 'ventre', -9, 20, -7, 18, 7, 13, BLEU)
    livre(m, co, 'torse', -12, 27, -8, 24, 9, 15, CUIR)
    livre(m, co, 'col', -8, 36, -6, 17, 4, 12, VERT)
    m.cube(co, 'rune', (-3, 29, -9), (6, 6, 1), LUEUR)
    m.cube(co, 'chaine1', (-12.5, 27, -8.5), (25, 2, 1), OR)
    m.cube(co, 'chaine2', (-9.5, 20, -7.5), (19, 2, 1), OR)
    te = m.bone('tete', (0, 40, -2), co)
    livre(m, te, 'tete', -6, 40, -8, 12, 10, 11, BLEU)
    m.cube(te, 'fente', (-4.5, 43, -8.6), (9, 3, 1), ENCRE)
    for side, sx in (('d', 1), ('g', -1)):
        m.cube(te, f'oeil_{side}', (2.5 * sx - 1, 43.5, -9), (2, 2, 1), YEUX, share='oeil')
    m.cube(te, 'bougie', (2, 50, -3), (3, 4, 3), PARCH)
    m.cube(te, 'flamme', (2.5, 54, -2.5), (2, 3, 2), YEUX)
    for side, sx in (('d', 1), ('g', -1)):
        br = m.bone(f'bras_{side}', (14 * sx, 33, 0), co)
        livre(m, br, f'ep_{side}', 16 * sx - 6, 31, -6, 12, 8, 12, VERT if sx > 0 else CUIR)
        m.cube(br, f'haut_{side}', (16 * sx - 3, 20, -3), (6, 11, 6), PARCH, share='haut')
        av = m.bone(f'avant_{side}', (16 * sx, 21, 0), br)
        livre(m, av, f'av_{side}', 17 * sx - 4, 14, -4, 8, 7, 8, BLEU)
        livre(m, av, f'poing_{side}', 17 * sx - 6, 4, -6, 12, 10, 12, CUIR if sx > 0 else BLEU)
        j = m.bone(f'jambe_{side}', (5 * sx, 14, 0), 'racine')
        livre(m, j, f'cuisse_{side}', 5.5 * sx - 3.5, 7, -4, 7, 7, 8, CUIR)
        livre(m, j, f'pied_{side}', 6 * sx - 5, 0, -7, 10, 7, 12, VERT)
    return m


COLORS = {"racine": 0, "corps": 1, "tete": 2}


def animations(m):
    M = ek.M
    ALL = ['corps', 'tete', 'bras_d', 'bras_g', 'avant_d', 'avant_g', 'jambe_d', 'jambe_g']
    P = poser(('corps', 'tete'))
    g = {'corps': (8, 0, 0), 'tete': (-6, 0, 0), 'bras_d': (8, 0, 8), 'bras_g': (8, 0, -8), 'avant_d': (20, 0, 0), 'avant_g': (20, 0, 0)}
    a = m.anim('repos', 3.0, 'loop')
    P(a, [(0, g), (0.75, M(g, {'corps': (3, 0, 0), 'tete': (0, 16, 0)})), (1.5, M(g, {'avant_d': (10, 0, 0), 'avant_g': (10, 0, 0)})),
          (2.25, M(g, {'corps': (3, 0, 0), 'tete': (0, -16, 0)})), (3.0, g)], 'rotation', 'catmullrom', bones=ALL)
    a = m.anim('marche', 1.4, 'loop')

    def pas(s):
        return M(g, {'jambe_d': (24 * s, 0, 0), 'jambe_g': (-24 * s, 0, 0), 'bras_d': (-22 * s, 0, 0), 'bras_g': (22 * s, 0, 0), 'corps': (4, 6 * s, -5 * s)})
    P(a, [(0, pas(1)), (0.7, pas(-1)), (1.4, pas(1))], bones=ALL)
    hauteur(P, a, 'corps', [(0, 0), (0.35, 1.8), (0.7, -0.6), (1.05, 1.8), (1.4, 0)])
    a = m.anim('ecrasement', 2.0, 'once')
    haut = S(g, {'corps': (-24, 0, 0), 'tete': (-10, 0, 0), 'bras_d': (172, 0, 10), 'bras_g': (172, 0, -10), 'avant_d': (20, 0, 0), 'avant_g': (20, 0, 0)})
    bas = S(g, {'corps': (40, 0, 0), 'tete': (-24, 0, 0), 'bras_d': (54, 0, 4), 'bras_g': (54, 0, -4), 'avant_d': (0, 0, 0), 'avant_g': (0, 0, 0), 'jambe_d': (16, 0, 0), 'jambe_g': (16, 0, 0)})
    P(a, [(0, g), (0.8, haut), (1.0, haut), (1.2, bas, L), (1.55, bas), (2.0, g)], bones=ALL)
    hauteur(P, a, 'corps', [(0, 0), (0.8, 2.5), (1.2, -5), (1.55, -5), (2.0, 0)])
    a = m.anim('dictionnaire', 2.0, 'once')
    arme = S(g, {'corps': (-16, 36, 0), 'tete': (0, -30, 0), 'bras_d': (158, 0, 26), 'avant_d': (70, 0, 0), 'bras_g': (80, 0, -16)})
    jet = S(g, {'corps': (28, -34, 0), 'bras_d': (60, 0, 0), 'avant_d': (0, 0, 0), 'bras_g': (-30, 0, -30), 'jambe_d': (26, 0, 0), 'jambe_g': (-20, 0, 0)})
    P(a, [(0, g), (0.9, arme), (1.1, arme), (1.3, jet, L), (1.6, jet), (2.0, g)], bones=ALL)
    a = m.anim('rayonnage', 2.2, 'once')
    leve = S(g, {'corps': (-14, -26, 0), 'bras_g': (150, 0, -20), 'avant_g': (30, 0, 0), 'bras_d': (20, 0, 30), 'jambe_g': (20, 0, 0)})
    frappe = S(g, {'corps': (38, 20, 0), 'bras_g': (48, 0, 0), 'avant_g': (0, 0, 0), 'bras_d': (-30, 0, 30), 'tete': (-24, 0, 0), 'jambe_g': (30, 0, 0), 'jambe_d': (-20, 0, 0)})
    P(a, [(0, g), (1.1, leve), (1.35, leve), (1.54, frappe, L), (1.85, frappe), (2.2, g)], bones=ALL)
    hauteur(P, a, 'corps', [(0, 0), (1.35, 2), (1.54, -5), (1.85, -5), (2.2, 0)])
    a = m.anim('degats', 0.5, 'once')
    P(a, [(0, g), (0.08, M(g, {'corps': (-16, 8, 6), 'tete': (-14, -16, 12), 'bras_d': (-16, 0, 16), 'bras_g': (-16, 0, -16)}), L), (0.5, g)], bones=ALL)
    a = m.anim('mort', 2.6, 'hold')
    genou = S(g, {'corps': (10, 0, 6), 'jambe_d': (40, 0, 8), 'jambe_g': (-30, 0, -8), 'tete': (30, 0, 14)})
    tas = S(g, {'corps': (76, 14, 0), 'tete': (40, 40, 30), 'bras_d': (30, 0, 76), 'bras_g': (30, 0, -76), 'avant_d': (60, 0, 0), 'avant_g': (60, 0, 0), 'jambe_d': (76, 0, 24), 'jambe_g': (-76, 0, -24)})
    P(a, [(0, g), (0.8, genou), (1.6, tas, L), (2.6, tas)], bones=ALL)
    hauteur(P, a, 'corps', [(0, 0), (0.8, -3), (1.6, -11), (2.6, -11)])
    P(a, [(t, {'tete': p}) for t, p in ((0, (0, 0, 0)), (1.0, (0, 1, 0)), (1.6, (7, -12, -9)), (2.6, (7, -12, -9)))], 'position', bones=['tete'])
