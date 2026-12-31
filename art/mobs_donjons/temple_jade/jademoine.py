# -*- coding: utf-8 -*-
"""Jademoine : moine dont la peau tourne au jade, robe safran-vermillon, chapelet de grosses perles, chapeau conique.
Attaques : paume (onde qui repousse), chapelet (perles en couronne), sceaux (sceaux de jade tombes du ciel, soigne)."""
import entity_kit as ek
from style import JADE, JADE_S, PALE, OR, ROUGE, NOIR, PEAU, BLANC, YEUX_OR, poser, S, hauteur

KEY, TITLE, CLS = 'jademoine', 'Jademoine', 'Jademoine'
ENTITY_CLASS = 'JademoineEntity'
VISIBLE_BOX = (1.4, 2.4, 0)
VIEW_SCALE, SHEET_SCALE, GIF_SCALE = 3.4, 2.4, 2.4
NOMS = ('Jademoine', 'Jade Monk')
SONS = {
    'pas': (4, 'Des sandales glissent sur la pierre', 'Sandals glide on stone'),
    'mantra': (2, 'Le Jademoine psalmodie', 'The Jade Monk chants'),
    'paume': (1, 'La paume frappe l’air', 'The palm strikes the air'),
    'chapelet': (1, 'Les perles s’envolent', 'The beads fly'),
    'perle': (2, 'Une perle éclate', 'A bead bursts'),
    'gong': (1, 'Un gong résonne', 'A gong rings'),
    'sceau': (1, 'Un sceau de jade tombe', 'A jade seal falls'),
    'cri': (2, 'Le moine grogne', 'The monk grunts'),
    'mort': (1, 'Le moine se fige en jade', 'The monk turns to jade'),
    'ambiance': (2, 'Un bol chante', 'A bowl sings'),
}
FRAPPES = {'paume': 0.6, 'chapelet': 0.75, 'sceaux': 1.1}


def build():
    m = ek.Model(KEY, TITLE)
    m.bone('racine', (0, 0, 0))
    ba = m.bone('bassin', (0, 14, 0), 'racine')
    m.cube(ba, 'jupe', (-5.5, 7, -4), (11, 8, 8), ROUGE)
    m.cube(ba, 'ourlet', (-6, 6, -4.5), (12, 1.5, 9), OR)
    m.cube(ba, 'ceinture', (-5.8, 14, -4.3), (11.6, 2, 8.6), NOIR)
    co = m.bone('corps', (0, 15, 0), ba)
    m.cube(co, 'torse', (-5, 16, -3), (10, 11, 6), PEAU)
    m.cube(co, 'toge', (-5.4, 15.5, -3.4), (6.5, 12, 6.8), ROUGE)
    m.cube(co, 'lisere', (0.8, 16, -3.6), (1.2, 11.5, 7.2), OR)
    m.cube(co, 'veine', (2.5, 20, -3.2), (2, 5, 0.4), JADE)
    for i, (x, y) in enumerate(((-4, 25), (-3.5, 22.5), (-2, 20.5), (0.5, 19.5), (2.8, 20.8), (3.8, 23), (4, 25.2))):
        m.cube(co, f'perle{i}', (x - 1, y - 1, -5.4), (2.2, 2.2, 2.2), JADE_S if i % 2 else PALE, share='perle%d' % (i % 2))
    te = m.bone('tete', (0, 27, 0), co)
    m.cube(te, 'visage', (-4, 27, -4), (8, 8, 8), PEAU)
    m.cube(te, 'jade_joue', (0.5, 27, -4.2), (3.5, 3, 0.4), JADE)
    for side, sx in (('d', 1), ('g', -1)):
        m.cube(te, f'oeil_{side}', (2 * sx - 1, 31, -4.3), (2, 1, 0.4), YEUX_OR, share='oeil')
        m.cube(te, f'sourcil_{side}', (2.3 * sx - 1.5, 32.5, -4.8), (3, 1, 1), BLANC, share='sourcil')
        m.cube(te, f'meche_{side}', (3 * sx - 0.5, 23, -5), (1, 6, 1), BLANC, share='meche')
    m.cube(te, 'barbe', (-2.5, 24, -5), (5, 4.5, 1.5), BLANC)
    ch = m.bone('chapeau', (0, 35, 0), te)
    m.cube(ch, 'bord', (-9, 34, -9), (18, 1.2, 18), JADE_S)
    m.cube(ch, 'milieu', (-6, 35, -6), (12, 2, 12), JADE)
    m.cube(ch, 'sommet', (-3, 37, -3), (6, 2, 6), JADE)
    m.cube(ch, 'bouton', (-1, 39, -1), (2, 2, 2), OR)
    for side, sx in (('d', 1), ('g', -1)):
        b = m.bone(f'bras_{side}', (6.5 * sx, 26, 0), co)
        m.cube(b, f'epaule_{side}', (6.5 * sx - 2, 21, -2), (4, 6, 4), PEAU if sx > 0 else ROUGE, share='epaule_%s' % side)
        ab = m.bone(f'avant_bras_{side}', (6.5 * sx, 21, 0), b)
        m.cube(ab, f'manche_{side}', (6.5 * sx - 2.5, 16, -2.5), (5, 5.5, 5), ROUGE, share='manche')
        m.cube(ab, f'bracelet_{side}', (6.5 * sx - 2.7, 15.2, -2.7), (5.4, 1.2, 5.4), OR, share='bracelet')
        m.cube(ab, f'main_{side}', (6.5 * sx - 1.5, 11, -2), (3, 4.5, 4), JADE, share='main')
        j = m.bone(f'jambe_{side}', (2.5 * sx, 14, 0), 'racine')
        m.cube(j, f'mollet_{side}', (2.5 * sx - 1.5, 1.5, -1.5), (3, 9, 3), PEAU, share='mollet')
        m.cube(j, f'sandale_{side}', (2.5 * sx - 2, 0, -3.5), (4, 1.5, 6), NOIR, share='sandale')
    return m


COLORS = {'racine': 0, 'bassin': 1, 'corps': 2, 'tete': 3, 'chapeau': 4, 'bras_d': 5, 'bras_g': 6}


def animations(m):
    M = ek.M
    L = 'linear'
    ALL = ['bassin', 'corps', 'tete', 'chapeau', 'bras_d', 'avant_bras_d', 'bras_g', 'avant_bras_g', 'jambe_d', 'jambe_g']
    P = poser(('corps', 'tete', 'bassin'))
    g = {'bras_d': (30, 0, -6), 'avant_bras_d': (80, 0, -20), 'bras_g': (30, 0, 6), 'avant_bras_g': (80, 0, 20)}

    a = m.anim('repos', 3.2, 'loop')
    P(a, [(0, g), (0.8, M(g, {'corps': (-3, 0, 0), 'tete': (6, 0, 0)})), (1.6, g), (2.4, M(g, {'corps': (-3, 0, 0), 'tete': (0, 10, 0)})), (3.2, g)], 'rotation', 'catmullrom', bones=ALL)
    hauteur(P, a, 'bassin', [(0, 0), (0.8, 0.5), (1.6, 0), (2.4, 0.5), (3.2, 0)])

    a = m.anim('marche', 1.4, 'loop')
    p1 = M(g, {'jambe_d': (28, 0, 0), 'jambe_g': (-28, 0, 0), 'corps': (6, 6, 0)})
    p2 = M(g, {'jambe_g': (28, 0, 0), 'jambe_d': (-28, 0, 0), 'corps': (6, -6, 0)})
    P(a, [(0, p1), (0.7, p2), (1.4, p1)], bones=ALL)
    hauteur(P, a, 'bassin', [(0, -0.4), (0.35, 0.8), (0.7, -0.4), (1.05, 0.8), (1.4, -0.4)])

    a = m.anim('paume', 1.3, 'once')
    recul = S(g, {'corps': (-6, -40, 0), 'bras_d': (30, 0, 10), 'avant_bras_d': (120, 0, 0), 'bras_g': (80, 0, 10), 'avant_bras_g': (10, 0, 0), 'jambe_d': (-20, 0, 8), 'jambe_g': (24, 0, -8)})
    frappe = S(g, {'corps': (16, 34, 0), 'bras_d': (92, 0, -10), 'avant_bras_d': (0, 0, 0), 'bras_g': (-20, 0, -20), 'avant_bras_g': (90, 0, 0), 'jambe_d': (34, 0, 6), 'jambe_g': (-30, 0, -6)})
    P(a, [(0, g), (0.45, recul), (0.6, frappe, L), (0.9, frappe), (1.3, g)], bones=ALL)

    a = m.anim('chapelet', 1.6, 'once')
    joint = S(g, {'corps': (14, 0, 0), 'tete': (16, 0, 0), 'bras_d': (60, 0, -20), 'bras_g': (60, 0, 20)})
    ouvre = S(g, {'corps': (-14, 0, 0), 'tete': (-14, 0, 0), 'bras_d': (50, 0, 95), 'avant_bras_d': (10, 0, 0), 'bras_g': (50, 0, -95), 'avant_bras_g': (10, 0, 0)})
    P(a, [(0, g), (0.55, joint), (0.75, ouvre, L), (1.15, ouvre), (1.6, g)], bones=ALL)
    hauteur(P, a, 'bassin', [(0, 0), (0.55, -2), (0.75, 1.5), (1.6, 0)])

    a = m.anim('sceaux', 2.2, 'once')
    leve = S(g, {'corps': (-10, 0, 0), 'tete': (-20, 0, 0), 'bras_d': (172, 0, -8), 'avant_bras_d': (6, 0, 0), 'bras_g': (172, 0, 8), 'avant_bras_g': (6, 0, 0), 'jambe_d': (44, 0, 0)})
    abat = S(g, {'corps': (26, 0, 0), 'tete': (10, 0, 0), 'bras_d': (50, 0, -14), 'avant_bras_d': (20, 0, 0), 'bras_g': (50, 0, 14), 'avant_bras_g': (20, 0, 0)})
    P(a, [(0, g), (0.6, leve), (0.95, M(leve, {'corps': (-4, 0, 0)})), (1.1, abat, L), (1.6, abat), (2.2, g)], bones=ALL)
    hauteur(P, a, 'bassin', [(0, 0), (0.6, 3), (0.95, 4), (1.1, -2.5), (1.6, -2.5), (2.2, 0)])

    a = m.anim('degats', 0.5, 'once')
    c = M(g, {'corps': (-14, 10, 4), 'tete': (-16, -10, 8), 'chapeau': (0, 0, 14)})
    P(a, [(0, g), (0.07, c, L), (0.24, M(c, {'corps': (8, -6, -2)})), (0.5, g)], bones=ALL)

    a = m.anim('mort', 2.6, 'hold')
    priere = S(g, {'corps': (10, 0, 0), 'tete': (24, 0, 0), 'bras_d': (50, 0, -24), 'bras_g': (50, 0, 24), 'jambe_d': (-86, 0, 6), 'jambe_g': (-86, 0, -6)})
    penche = S(priere, {'corps': (30, 0, 0), 'tete': (40, 0, 6), 'chapeau': (20, 0, 10)})
    P(a, [(0, g), (0.9, priere), (1.7, penche), (2.6, penche)], bones=ALL)
    hauteur(P, a, 'bassin', [(0, 0), (0.9, -9), (2.6, -9)])
    hauteur(P, a, 'jambe_d', [(0, 0), (0.9, -7), (2.6, -7)])
    hauteur(P, a, 'jambe_g', [(0, 0), (0.9, -7), (2.6, -7)])
