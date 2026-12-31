# -*- coding: utf-8 -*-
"""Tempestaire : pretre des tempetes. Attaques : orbes (chercheurs), colonnes (foudres annoncees), tempete (grande onde)."""
import entity_kit as ek
from style import *
from style import S, poser, hauteur

KEY, TITLE, CLS = 'tempestaire', 'Tempestaire', 'Tempestaire'
ENTITY_CLASS = 'TempestaireEntity'
VISIBLE_BOX = (3.4, 3.6, 0)
VIEW_SCALE, SHEET_SCALE, GIF_SCALE = 2.0, 1.6, 1.6
NOMS = ('Tempestaire', 'Tempest Priest')
SONS = {'pas': (3, 'Une robe glisse', 'A robe swishes'), 'voix': (2, 'Le prêtre psalmodie', 'The priest chants'), 'orbes': (1, 'Des orbes jaillissent', 'Orbs surge'), 'colonnes': (1, 'Le ciel répond', 'The sky answers'), 'tempete': (1, 'La tempête éclate', 'The storm breaks'), 'eclat': (1, 'Un orbe éclate', 'An orb bursts'), 'cri': (2, 'Le prêtre grogne', 'The priest grunts'), 'mort': (1, "Le prêtre s'effondre", 'The priest collapses'), 'ambiance': (2, 'Une prière dans le vent', 'A prayer on the wind')}
FRAPPES = {'orbes': 0.6, 'colonnes': 0.8, 'tempete': 1.0}
L = 'linear'


def build():
    m = ek.Model(KEY, TITLE)
    m.bone('racine', (0, 0, 0))
    co = m.bone('corps', (0, 18, 0), 'racine')
    jupe = m.bone('robe', (0, 18, 0), co)
    m.cube(jupe, 'haut_robe', (-5, 11, -3.5), (10, 8, 7), NUIT)
    m.cube(jupe, 'milieu', (-6, 5, -4.5), (12, 6, 9), NUIT)
    m.cube(jupe, 'bas', (-7, 1, -5.5), (14, 4, 11), NUIT)
    m.cube(jupe, 'ourlet', (-7.5, 1, -6), (15, 1, 12), OR)
    m.cube(jupe, 'pan', (-2, 5, -6.5), (4, 13, 1), BLANC)
    m.cube(jupe, 'sceau', (-1, 9, -7), (2, 4, 1), FOUDRE)
    m.cube(co, 'ceinture', (-5.5, 18, -4), (11, 2, 8), OR)
    m.cube(co, 'torse', (-5, 20, -3), (10, 10, 6), NUIT)
    m.cube(co, 'etole', (-3, 20, -4), (6, 10, 1), BLANC)
    m.cube(co, 'medaille', (-1.5, 25, -4.6), (3, 3, 1), OR)
    te = m.bone('tete', (0, 30, 0), co)
    m.cube(te, 'capuche', (-4.5, 30, -4), (9, 9, 9), NUIT)
    m.cube(te, 'ombre', (-3, 31, -4.5), (6, 6, 1), NOIR)
    m.cube(te, 'oeil_d', (0.8, 34, -4.8), (2, 1, 1), YEUX, share='oeil')
    m.cube(te, 'oeil_g', (-2.8, 34, -4.8), (2, 1, 1), YEUX, share='oeil')
    m.cube(te, 'barbe', (-2, 27, -5), (4, 5, 2), BLANC)
    m.cube(te, 'mitre', (-3, 39, -2), (6, 4, 5), BLANC)
    m.cube(te, 'mitre_or', (-1, 43, -1), (2, 3, 3), OR)
    ha = m.bone('halo', (0, 36, 5), co)
    for k, (x0, y0, w, h) in enumerate(((-6, 43, 12, 1), (-6, 30, 12, 1), (-8, 31, 1, 12), (7, 31, 1, 12))):
        m.cube(ha, f'halo{k}', (x0, y0, 6), (w, h, 1), OR, share='hh' if w > 1 else 'hv')
    for k, (x0, y0) in enumerate(((-1, 46), (-11, 36), (9, 36))):
        m.cube(ha, f'rayon{k}', (x0, y0, 6), (2, 3, 1), FOUDRE, share='ray')
    for side, sx in (('d', 1), ('g', -1)):
        x = lambda x0, w: x0 if sx > 0 else -x0 - w
        br = m.bone(f'bras_{side}', (6 * sx, 28, 0), co)
        m.cube(br, f'epaule_{side}', (x(4.5, 5), 27, -3.5), (5, 3, 7), OR, share='ep')
        m.cube(br, f'manche_{side}', (x(5, 4), 20, -2), (4, 8, 4), NUIT, share='manche')
        av = m.bone(f'avant_{side}', (7 * sx, 21, 0), br)
        m.cube(av, f'revers_{side}', (x(4.5, 5), 16, -2.5), (5, 6, 5), BLANC, share='revers')
        m.cube(av, f'main_{side}', (x(5.5, 3), 13, -1.5), (3, 3, 3), PEAU, share='mn')
    st = m.bone('baton', (7, 14, 0), 'avant_d')
    m.cube(st, 'hampe', (6.5, 2, -1.5), (1, 36, 1), BRONZE)
    for k, (x0, w) in enumerate(((3.5, 2), (8.5, 2))):
        m.cube(st, f'corne{k}', (x0, 38, -2), (w, 7, 2), OR, share='cn')
    m.cube(st, 'socle', (3.5, 37, -2), (7, 2, 2), OR)
    orb = m.bone('orbe', (7, 42, -1), st)
    m.cube(orb, 'noyau', (5.5, 40.5, -2.5), (3, 3, 3), FOUDRE)
    return m


COLORS = {"racine": 0, "corps": 1, "tete": 2}


def animations(m):
    M = ek.M
    ALL = ['corps', 'robe', 'tete', 'bras_d', 'bras_g', 'avant_d', 'avant_g', 'baton']
    P = poser(('corps', 'tete'))
    g = {'corps': (0, 0, 0), 'bras_d': (10, 0, 8), 'bras_g': (8, 0, -8), 'avant_d': (44, 0, 0), 'avant_g': (30, 0, 0), 'baton': (-50, 0, -4)}

    def halo(a, dur, deg):
        P(a, [(0, {'halo': (0, 0, 0), 'orbe': (0, 0, 0)}), (dur / 2, {'halo': (0, 0, deg / 2), 'orbe': (0, deg, 0)}), (dur, {'halo': (0, 0, deg), 'orbe': (0, deg * 2, 0)})], bones=['halo', 'orbe'])
    a = m.anim('repos', 3.0, 'loop')
    P(a, [(0, g), (1.0, M(g, {'corps': (3, 6, 0), 'tete': (8, 10, 0), 'bras_g': (20, 0, -10), 'avant_g': (20, 0, 0)})), (2.0, M(g, {'corps': (0, -6, 0), 'tete': (0, -10, 0)})), (3.0, g)], 'rotation', 'catmullrom', bones=ALL)
    hauteur(P, a, 'corps', [(0, 0), (1.5, 1.2), (3.0, 0)])
    halo(a, 3.0, 360)
    a = m.anim('marche', 1.2, 'loop')
    mk = lambda s: M(g, {'robe': (-8, 0, 3 * s), 'corps': (10, 5 * s, 2 * s), 'bras_g': (16 * s, 0, 0), 'tete': (-4, -4 * s, 0)})
    P(a, [(0, mk(1)), (0.6, mk(-1)), (1.2, mk(1))], 'rotation', 'catmullrom', bones=ALL)
    hauteur(P, a, 'corps', [(0, 0), (0.3, 1), (0.6, 0), (0.9, 1), (1.2, 0)])
    halo(a, 1.2, 180)
    a = m.anim('orbes', 1.6, 'once')
    arme = S(g, {'corps': (-10, -24, 0), 'bras_g': (110, 0, -50), 'avant_g': (60, 0, 0), 'bras_d': (30, 0, 30), 'baton': (-60, 0, -10)})
    jet = S(g, {'corps': (16, 16, 0), 'bras_g': (96, 0, 10), 'avant_g': (0, 0, 0), 'bras_d': (70, 0, 6), 'avant_d': (10, 0, 0), 'baton': (-30, 0, 0)})
    P(a, [(0, g), (0.45, arme), (0.62, jet, L), (1.15, jet), (1.6, g)], bones=ALL)
    halo(a, 1.6, 540)
    a = m.anim('colonnes', 2.0, 'once')
    leve = S(g, {'corps': (-12, 0, 0), 'tete': (-22, 0, 0), 'bras_d': (150, 0, 12), 'avant_d': (10, 0, 0), 'baton': (-150, 0, 0), 'bras_g': (150, 0, -24), 'avant_g': (10, 0, 0)})
    frappe = S(g, {'corps': (18, 0, 0), 'tete': (-10, 0, 0), 'bras_d': (60, 0, 0), 'avant_d': (20, 0, 0), 'baton': (-20, 0, 0), 'bras_g': (60, 0, 0), 'avant_g': (10, 0, 0)})
    P(a, [(0, g), (0.55, leve), (0.66, M(leve, {'corps': (-6, 0, 0)})), (0.82, frappe, L), (1.4, frappe), (2.0, g)], bones=ALL)
    hauteur(P, a, 'corps', [(0, 0), (0.55, 2.5), (0.82, -1), (2.0, 0)])
    halo(a, 2.0, 720)
    a = m.anim('tempete', 2.6, 'once')
    ouvre = S(g, {'corps': (-16, 0, 0), 'tete': (-26, 0, 0), 'bras_d': (60, 0, 110), 'bras_g': (60, 0, -110), 'avant_d': (20, 0, 0), 'avant_g': (20, 0, 0), 'baton': (-70, 0, -80)})
    clos = S(g, {'corps': (30, 0, 0), 'tete': (6, 0, 0), 'bras_d': (80, 0, -26), 'bras_g': (80, 0, 26), 'baton': (-44, 0, 20)})
    P(a, [(0, g), (0.6, ouvre), (0.85, M(ouvre, {'corps': (-6, 0, 0)})), (1.02, clos, L), (1.8, clos), (2.6, g)], bones=ALL)
    hauteur(P, a, 'corps', [(0, 0), (0.6, 5), (0.85, 6), (1.02, -1), (2.6, 0)])
    halo(a, 2.6, 1080)
    a = m.anim('degats', 0.45, 'once')
    P(a, [(0, g), (0.08, M(g, {'corps': (-16, 10, 8), 'tete': (-18, -14, 10), 'bras_g': (0, 0, -30)}), L), (0.45, g)], bones=ALL)
    a = m.anim('mort', 2.2, 'hold')
    cambre = S(g, {'corps': (-24, 0, 0), 'tete': (-34, 0, 0), 'bras_d': (30, 0, 90), 'bras_g': (30, 0, -90), 'baton': (10, 0, -60)})
    sol = S(g, {'corps': (76, 0, 6), 'tete': (20, 20, 16), 'robe': (-60, 0, 0), 'bras_d': (80, 0, 50), 'bras_g': (80, 0, -40), 'avant_d': (0, 0, 0), 'baton': (10, 0, 60)})
    P(a, [(0, g), (0.6, cambre), (1.5, sol, L), (2.2, sol)], bones=ALL)
    hauteur(P, a, 'corps', [(0, 0), (0.6, 4), (1.5, -13), (2.2, -13.5)])
    P(a, [(0, {'halo': (1, 1, 1)}), (0.8, {'halo': (1.3, 1.3, 1)}), (1.6, {'halo': (0, 0, 0)}), (2.2, {'halo': (0, 0, 0)})], 'scale', bones=['halo'])
