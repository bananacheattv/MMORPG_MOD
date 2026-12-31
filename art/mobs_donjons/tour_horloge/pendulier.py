# -*- coding: utf-8 -*-
"""Pendulier : horloge a balancier animee, lame en croissant. Attaques : balance (fauchage), pendule (lame lancee), minuit (onde)."""
import entity_kit as ek
from style import *
from style import S, poser, hauteur

KEY, TITLE, CLS = 'pendulier', 'Pendulier', 'Pendulier'
ENTITY_CLASS = 'PendulierEntity'
VISIBLE_BOX = (3.2, 3.4, 0)
VIEW_SCALE, SHEET_SCALE, GIF_SCALE = 2.0, 1.6, 1.6
NOMS = ('Pendulier', 'Pendulum Reaper')
SONS = {'pas': (3, 'Du bois cogne la pierre', 'Wood thuds on stone'), 'voix': (2, 'Le Pendulier fait tic-tac', 'The reaper ticks'), 'balance': (1, 'La lame balance', 'The blade swings'), 'pendule': (1, 'Une lame siffle', 'A blade whistles'), 'minuit': (1, 'Minuit sonne', 'Midnight strikes'), 'eclat': (1, 'La lame tinte', 'The blade rings'), 'cri': (2, 'Le bois craque', 'Wood cracks'), 'mort': (1, "L'horloge se brise", 'The clock shatters'), 'ambiance': (2, 'Tic, tac', 'Tick, tock')}
FRAPPES = {'balance': 0.65, 'pendule': 0.7, 'minuit': 0.9}
L = 'linear'


def build():
    m = ek.Model(KEY, TITLE)
    m.bone('racine', (0, 0, 0))
    co = m.bone('corps', (0, 10, 0), 'racine')
    m.cube(co, 'socle', (-6, 9, -4), (12, 3, 8), NOYER)
    m.cube(co, 'caisse', (-5, 12, -3), (10, 16, 6), NOYER)
    m.cube(co, 'vitre', (-3, 14, -3.6), (6, 12, 1), NOIR)
    m.cube(co, 'corniche', (-6, 28, -4), (12, 2, 8), LAITON)
    pe = m.bone('balancier', (0, 25, -4), co)
    m.cube(pe, 'tige', (-0.5, 16, -4.6), (1, 9, 1), LAITON)
    m.cube(pe, 'lentille', (-2.5, 13, -4.8), (5, 5, 1), YEUX)
    te = m.bone('tete', (0, 30, 0), co)
    m.cube(te, 'boitier', (-6, 30, -4), (12, 12, 7), NOYER)
    m.cube(te, 'cadran', (-5, 31, -4.6), (10, 10, 1), EMAIL)
    m.cube(te, 'aiguille_h', (-0.5, 36, -5.2), (4, 1, 1), NOIR)
    m.cube(te, 'aiguille_m', (-0.5, 36, -5.3), (1, 5, 1), NOIR)
    m.cube(te, 'oeil_d', (1.5, 37.5, -5), (2, 2, 1), YEUX, share='oeil')
    m.cube(te, 'oeil_g', (-3.5, 37.5, -5), (2, 2, 1), YEUX, share='oeil')
    m.cube(te, 'fronton', (-4, 42, -3), (8, 3, 5), LAITON)
    m.cube(te, 'pointe', (-1, 45, -1), (2, 4, 2), LAITON)
    for side, sx in (('d', 1), ('g', -1)):
        x = lambda x0, w: x0 if sx > 0 else -x0 - w
        br = m.bone(f'bras_{side}', (6.5 * sx, 26, 0), co)
        m.cube(br, f'haut_{side}', (x(5, 3), 17, -1.5), (3, 10, 3), ACIER, share='haut')
        m.cube(br, f'rotule_{side}', (x(4.5, 4), 24, -2), (4, 4, 4), LAITON, share='rotule')
        av = m.bone(f'avant_{side}', (6.5 * sx, 17, 0), br)
        m.cube(av, f'av_{side}', (x(5, 3), 9, -1.5), (3, 8, 3), LAITON, share='av')
        j = m.bone(f'jambe_{side}', (3 * sx, 10, 0), 'racine')
        m.cube(j, f'cuisse_{side}', (x(1.5, 3), 2, -1.5), (3, 8, 3), ACIER, share='cuisse')
        m.cube(j, f'patte_{side}', (x(1, 4), 0, -3), (4, 2, 6), LAITON, share='patte')
    la = m.bone('lame', (6.5, 10, 0), 'avant_d')
    m.cube(la, 'hampe', (6, 9.5, -16), (1, 1, 18), NOYER)
    m.cube(la, 'croissant', (6, 3, -20), (1, 12, 4), ACIER)
    m.cube(la, 'corne_h', (6, 14, -17), (1, 3, 3), ACIER)
    m.cube(la, 'corne_b', (6, 1, -17), (1, 3, 3), ACIER)
    m.cube(la, 'fil', (6, 4, -21), (1, 10, 1), TEMPS)
    return m


COLORS = {"racine": 0, "corps": 1, "tete": 2}


def animations(m):
    M = ek.M
    ALL = ['corps', 'tete', 'bras_d', 'bras_g', 'avant_d', 'avant_g', 'jambe_d', 'jambe_g', 'lame']
    P = poser(('corps', 'tete'))
    g = {'corps': (4, -10, 0), 'tete': (0, 10, 0), 'bras_d': (20, 0, 14), 'avant_d': (40, 0, 0), 'bras_g': (10, 0, -14), 'avant_g': (24, 0, 0), 'lame': (-48, 0, 0)}

    def pend(a, keys):
        P(a, [(t, {'balancier': (0, 0, v)}) for t, v in keys], 'rotation', 'catmullrom', bones=['balancier'])
    a = m.anim('repos', 2.0, 'loop')
    P(a, [(0, g), (0.5, M(g, {'tete': (0, 0, 5)})), (1.0, g), (1.5, M(g, {'tete': (0, 0, -5)})), (2.0, g)], bones=ALL)
    pend(a, [(0, -26), (1.0, 26), (2.0, -26)])
    a = m.anim('marche', 1.2, 'loop')
    mk = lambda s: M(g, {'jambe_d': (30 * s, 0, 0), 'jambe_g': (-30 * s, 0, 0), 'bras_g': (20 * s, 0, 0), 'corps': (6, 6 * s, 5 * s), 'tete': (0, -4 * s, -4 * s)})
    P(a, [(0, mk(1)), (0.6, mk(-1)), (1.2, mk(1))], bones=ALL)
    pend(a, [(0, -30), (0.6, 30), (1.2, -30)])
    hauteur(P, a, 'corps', [(0, 0), (0.3, 1.2), (0.6, 0), (0.9, 1.2), (1.2, 0)])
    a = m.anim('balance', 1.5, 'once')
    arme = S(g, {'corps': (-4, -70, 0), 'tete': (0, 56, 0), 'bras_d': (86, 40, 40), 'avant_d': (20, 0, 0), 'lame': (-10, 0, 0), 'bras_g': (40, 0, -30)})
    coup = S(g, {'corps': (12, 70, 0), 'tete': (0, -52, 0), 'bras_d': (86, -40, 0), 'avant_d': (6, 0, 0), 'lame': (-4, 0, 0), 'bras_g': (-20, 0, -50)})
    P(a, [(0, g), (0.52, arme), (0.7, coup, L), (1.05, coup), (1.5, g)], bones=ALL)
    pend(a, [(0, 0), (0.52, -40), (0.7, 40), (1.5, 0)])
    a = m.anim('pendule', 1.6, 'once')
    haut = S(g, {'corps': (-18, -20, 0), 'bras_d': (176, 0, 10), 'avant_d': (20, 0, 0), 'lame': (-20, 0, 0), 'bras_g': (60, 0, -20)})
    bas = S(g, {'corps': (30, 14, 0), 'tete': (-20, -10, 0), 'bras_d': (60, 0, -6), 'avant_d': (0, 0, 0), 'lame': (10, 0, 0), 'bras_g': (-20, 0, -30)})
    P(a, [(0, g), (0.55, haut), (0.72, bas, L), (1.15, bas), (1.6, g)], bones=ALL)
    pend(a, [(0, -20), (0.55, -44), (0.72, 44), (1.6, -20)])
    a = m.anim('minuit', 2.0, 'once')
    leve = S(g, {'corps': (-12, 0, 0), 'tete': (18, 0, 0), 'bras_d': (172, 0, 24), 'bras_g': (172, 0, -24), 'avant_d': (0, 0, 0), 'avant_g': (0, 0, 0), 'lame': (-90, 0, 0)})
    frappe = S(g, {'corps': (26, 0, 0), 'tete': (-14, 0, 0), 'bras_d': (50, 0, 30), 'bras_g': (50, 0, -30), 'avant_d': (20, 0, 0), 'lame': (-30, 0, 0), 'jambe_d': (-30, 0, 10), 'jambe_g': (30, 0, -10)})
    P(a, [(0, g), (0.7, leve), (0.92, frappe, L), (1.5, frappe), (2.0, g)], bones=ALL)
    pend(a, [(0, -20), (0.23, 40), (0.46, -40), (0.69, 40), (0.92, -50), (1.4, 30), (2.0, -20)])
    hauteur(P, a, 'corps', [(0, 0), (0.7, 4), (0.92, -2), (1.5, -2), (2.0, 0)])
    a = m.anim('degats', 0.45, 'once')
    P(a, [(0, g), (0.08, M(g, {'corps': (-16, 10, 8), 'tete': (-10, -8, 14), 'bras_d': (0, 0, 24), 'bras_g': (0, 0, -24)}), L), (0.45, g)], bones=ALL)
    pend(a, [(0, 0), (0.1, 44), (0.25, -30), (0.45, 0)])
    a = m.anim('mort', 2.2, 'hold')
    cede = S(g, {'corps': (-10, 0, 14), 'tete': (30, 0, -20), 'bras_d': (0, 0, 30), 'bras_g': (0, 0, -30), 'lame': (-10, 0, 0)})
    sol = S(cede, {'corps': (86, 0, 10), 'tete': (20, 30, 20), 'bras_d': (130, 0, 40), 'bras_g': (130, 0, -40), 'jambe_d': (-80, 0, 10), 'jambe_g': (-70, 0, -10)})
    P(a, [(0, g), (0.7, cede), (1.4, sol, L), (2.2, sol)], bones=ALL)
    pend(a, [(0, 0), (0.7, 30), (1.4, 80), (2.2, 80)])
    hauteur(P, a, 'corps', [(0, 0), (0.7, -1), (1.4, -6), (2.2, -6.5)])
    hauteur(P, a, 'jambe_d', [(0, 0), (1.4, -7), (2.2, -7)])
    hauteur(P, a, 'jambe_g', [(0, 0), (1.4, -7), (2.2, -7)])
