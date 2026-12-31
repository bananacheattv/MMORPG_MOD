# -*- coding: utf-8 -*-
"""Remontoir : soldat a cle. Attaques : baionnette (estoc), salve (mousquet), ressort (bond ecrasant)."""
import entity_kit as ek
from style import *
from style import S, poser, hauteur, humain, HUM, pas

KEY, TITLE, CLS = 'remontoir', 'Remontoir', 'Remontoir'
ENTITY_CLASS = 'RemontoirEntity'
VISIBLE_BOX = (3.0, 3.0, 0)
VIEW_SCALE, SHEET_SCALE, GIF_SCALE = 2.2, 1.7, 1.7
NOMS = ('Remontoir', 'Windup Soldier')
SONS = {'pas': (3, 'Un soldat marche au pas', 'A toy soldier marches'), 'voix': (2, 'La clé se remonte', 'The key winds'), 'baionnette': (1, 'Une baïonnette pique', 'A bayonet stabs'), 'salve': (1, 'Un mousquet tonne', 'A musket fires'), 'ressort': (1, 'Un ressort se détend', 'A spring releases'), 'eclat': (1, 'La balle éclate', 'The shot bursts'), 'cri': (2, 'Le fer-blanc résonne', 'Tin rings'), 'mort': (1, 'Le soldat se démonte', 'The soldier falls apart'), 'ambiance': (2, 'Un cliquetis', 'A ratchet clicks')}
FRAPPES = {'baionnette': 0.55, 'salve': 0.75, 'ressort': 0.7}
L = 'linear'


def build():
    m = ek.Model(KEY, TITLE)
    m.bone('racine', (0, 0, 0))
    co, te, bd, bg, ad, ag = humain(m, 16, ROUGE, ACIER, ROUGE, NOIR)
    m.cube(co, 'baudrier_d', (-4, 25, -4.2), (2, 8, 1), EMAIL, share='baud')
    m.cube(co, 'baudrier_g', (2, 25, -4.2), (2, 8, 1), EMAIL, share='baud')
    m.cube(co, 'boucle', (-1.5, 18, -4.4), (3, 3, 1), LAITON)
    m.cube(te, 'visage', (-4, 33, -4), (8, 8, 8), EMAIL)
    m.cube(te, 'oeil_d', (1, 37, -4.4), (2, 2, 1), NOIR, share='oeil')
    m.cube(te, 'oeil_g', (-3, 37, -4.4), (2, 2, 1), NOIR, share='oeil')
    m.cube(te, 'joue_d', (2, 35, -4.3), (2, 1, 1), ROUGE, share='joue')
    m.cube(te, 'joue_g', (-4, 35, -4.3), (2, 1, 1), ROUGE, share='joue')
    m.cube(te, 'moustache', (-3, 34, -4.8), (6, 1, 1), NOYER)
    m.cube(te, 'shako', (-4.5, 41, -4.5), (9, 7, 9), NOIR)
    m.cube(te, 'bande', (-5, 41, -5), (10, 2, 10), LAITON)
    m.cube(te, 'plumet', (-1, 48, -1), (2, 5, 2), ROUGE)
    m.cube(te, 'plaque', (-1.5, 43, -5.2), (3, 3, 1), YEUX)
    for side, sx in (('d', 1), ('g', -1)):
        x = lambda x0, w: x0 if sx > 0 else -x0 - w
        m.cube('bras_' + side, f'epaulette_{side}', (x(5, 7), 31, -3), (7, 3, 6), LAITON, share='ep')
    cle = m.bone('cle', (0, 27, 4), co)
    m.cube(cle, 'axe', (-0.5, 26.5, 3), (1, 1, 6), ACIER)
    m.cube(cle, 'aile_h', (-1, 27.5, 9), (2, 4, 1), LAITON, share='al')
    m.cube(cle, 'aile_b', (-1, 22.5, 9), (2, 4, 1), LAITON, share='al')
    m.cube(cle, 'noeud', (-1, 25.5, 8.5), (2, 3, 2), LAITON)
    fu = m.bone('fusil', (8, 18, 0), ad)
    m.cube(fu, 'crosse', (7, 15, -1), (2, 4, 7), NOYER)
    m.cube(fu, 'fut', (7, 17, -12), (2, 2, 11), NOYER)
    m.cube(fu, 'canon', (7.5, 18.5, -18), (1, 1, 17), ACIER)
    m.cube(fu, 'baionnette', (7.5, 18.5, -25), (1, 1, 7), EMAIL)
    m.cube(fu, 'bague', (6.5, 16.5, -8), (3, 3, 1), LAITON)
    return m


COLORS = {"racine": 0, "corps": 1, "tete": 2}


def animations(m):
    M = ek.M
    ALL = HUM + ['fusil']
    P = poser(('corps', 'tete'))
    g = {'bras_d': (10, 0, 6), 'avant_d': (20, 0, 0), 'bras_g': (0, 0, -8), 'fusil': (60, 0, 0)}
    vise = {'corps': (0, -26, 0), 'tete': (0, 26, 0), 'bras_d': (70, 0, 0), 'avant_d': (20, 0, 0), 'bras_g': (88, -10, 30), 'avant_g': (10, 0, 0), 'fusil': (-90, 0, 0), 'jambe_d': (-14, 0, 6), 'jambe_g': (18, 0, -6)}

    def cle(a, keys):
        P(a, [(t, {'cle': (0, 0, v)}) for t, v in keys], bones=['cle'])
    a = m.anim('repos', 2.4, 'loop')
    P(a, [(0, g), (0.8, M(g, {'tete': (0, 30, 0)})), (1.0, M(g, {'tete': (0, 30, 0)})), (1.2, g), (2.0, M(g, {'tete': (0, -30, 0)})), (2.2, M(g, {'tete': (0, -30, 0)})), (2.4, g)], bones=ALL)
    cle(a, [(0, 0), (0.6, 90), (0.8, 90), (1.4, 180), (1.6, 180), (2.4, 360)])
    a = m.anim('marche', 1.0, 'loop')
    mk = lambda s: M(g, {'jambe_d': (44 * s, 0, 0), 'jambe_g': (-44 * s, 0, 0), 'bras_g': (44 * s, 0, 0)})
    P(a, [(0, mk(1)), (0.4, mk(1)), (0.5, mk(-1)), (0.9, mk(-1)), (1.0, mk(1))], bones=ALL)
    cle(a, [(0, 0), (1.0, 360)])
    hauteur(P, a, 'corps', [(0, 0), (0.4, 0), (0.45, 1.5), (0.5, 0), (0.9, 0), (0.95, 1.5), (1.0, 0)])
    a = m.anim('baionnette', 1.2, 'once')
    recul = S(vise, {'corps': (-4, -48, 0), 'tete': (0, 46, 0), 'bras_d': (30, 0, 10), 'avant_d': (70, 0, 0), 'fusil': (-100, 0, 0)})
    estoc = S(vise, {'corps': (24, -6, 0), 'tete': (-18, 6, 0), 'bras_d': (96, 0, -4), 'avant_d': (0, 0, 0), 'fusil': (-92, 0, 0), 'jambe_d': (-30, 0, 0), 'jambe_g': (50, 0, 0), 'tibia_g': (-44, 0, 0)})
    P(a, [(0, g), (0.4, recul), (0.56, estoc, L), (0.85, estoc), (1.2, g)], bones=ALL)
    cle(a, [(0, 0), (1.2, 360)])
    a = m.anim('salve', 1.8, 'once')
    choc = S(vise, {'corps': (-14, -26, 0), 'bras_d': (86, 0, 0), 'bras_g': (104, -10, 30), 'fusil': (-102, 0, 0)})
    P(a, [(0, g), (0.45, vise), (0.73, vise), (0.82, choc, L), (1.0, vise), (1.35, vise), (1.8, g)], bones=ALL)
    cle(a, [(0, 0), (0.7, -540), (0.82, -90), (1.8, 0)])
    a = m.anim('ressort', 1.8, 'once')
    tasse = S(g, {'corps': (20, 0, 0), 'bras_d': (-30, 0, 20), 'bras_g': (-30, 0, -20), 'jambe_d': (44, 0, 0), 'jambe_g': (44, 0, 0), 'tibia_d': (-84, 0, 0), 'tibia_g': (-84, 0, 0)})
    saute = S(g, {'corps': (-12, 0, 0), 'bras_d': (170, 0, 16), 'bras_g': (170, 0, -16), 'fusil': (0, 0, 0)})
    plante = S(tasse, {'corps': (34, 0, 0), 'bras_d': (60, 0, 0), 'bras_g': (60, 0, -20), 'fusil': (-20, 0, 0)})
    P(a, [(0, g), (0.55, tasse), (0.72, saute, L), (0.95, saute), (1.18, plante, L), (1.45, plante), (1.8, g)], bones=ALL)
    hauteur(P, a, 'corps', [(0, 0), (0.55, -4), (0.72, 2), (0.95, 2), (1.18, -4), (1.45, -4), (1.8, 0)])
    cle(a, [(0, 0), (0.55, -720), (0.95, 0), (1.8, 360)])
    a = m.anim('degats', 0.45, 'once')
    P(a, [(0, g), (0.08, M(g, {'corps': (-18, 14, 8), 'tete': (-10, 40, 14), 'bras_d': (0, 0, 30), 'bras_g': (0, 0, -30)}), L), (0.45, g)], bones=ALL)
    cle(a, [(0, 0), (0.45, -180)])
    a = m.anim('mort', 2.2, 'hold')
    fige = S(g, {'corps': (8, 0, 0), 'tete': (30, 40, 20), 'bras_d': (80, 0, 10), 'bras_g': (120, 0, -20), 'jambe_d': (40, 0, 0)})
    sol = S(fige, {'corps': (-84, 0, 6), 'tete': (-10, 80, 10), 'bras_d': (30, 0, 70), 'bras_g': (40, 0, -70), 'jambe_d': (60, 0, 8), 'jambe_g': (76, 0, -8), 'fusil': (0, 0, 0)})
    P(a, [(0, g), (0.5, fige), (1.0, fige), (1.6, sol, L), (2.2, sol)], bones=ALL)
    cle(a, [(0, 0), (0.5, 200), (0.7, 210), (1.0, 216), (2.2, 216)])
    hauteur(P, a, 'corps', [(0, 0), (1.0, 0), (1.6, -12.5), (2.2, -12.5)])
    hauteur(P, a, 'jambe_d', [(0, 0), (1.0, 0), (1.6, -13), (2.2, -13)])
    hauteur(P, a, 'jambe_g', [(0, 0), (1.0, 0), (1.6, -13), (2.2, -13)])
