# -*- coding: utf-8 -*-
"""Foudrelin : lutin de foudre. Attaques : griffes (coup), eclairs (trois traits), bond (surgit dans le dos)."""
import entity_kit as ek
from style import *
from style import S, poser, hauteur

KEY, TITLE, CLS = 'foudrelin', 'Foudrelin', 'Foudrelin'
ENTITY_CLASS = 'FoudrelinEntity'
VISIBLE_BOX = (2.4, 2.4, 0)
VIEW_SCALE, SHEET_SCALE, GIF_SCALE = 2.6, 2.0, 2.0
NOMS = ('Foudrelin', 'Sparkling Imp')
SONS = {'pas': (3, 'De petits pieds crépitent', 'Tiny feet crackle'), 'voix': (2, 'Le lutin ricane', 'The imp cackles'), 'griffes': (1, 'Des griffes électriques', 'Electric claws'), 'eclairs': (1, 'Des éclairs fusent', 'Bolts fly'), 'bond': (1, 'Le lutin disparaît', 'The imp blinks'), 'eclat': (1, 'Un arc claque', 'A spark snaps'), 'cri': (2, 'Le lutin couine', 'The imp squeals'), 'mort': (1, 'Le lutin se décharge', 'The imp fizzles out'), 'ambiance': (2, 'Un grésillement', 'A faint crackle')}
FRAPPES = {'griffes': 0.45, 'eclairs': 0.6, 'bond': 0.5}
L = 'linear'


def build():
    m = ek.Model(KEY, TITLE)
    m.bone('racine', (0, 0, 0))
    co = m.bone('corps', (0, 9, 0), 'racine')
    m.cube(co, 'bassin', (-3, 8, -2), (6, 3, 4), NUIT)
    m.cube(co, 'torse', (-4, 11, -3), (8, 7, 6), PEAU)
    m.cube(co, 'coeur', (-1.5, 13, -4), (3, 3, 1), FOUDRE)
    m.cube(co, 'ceinture', (-3.5, 10, -2.5), (7, 2, 5), OR)
    te = m.bone('tete', (0, 18, 0), co)
    m.cube(te, 'crane', (-5, 18, -5), (10, 8, 9), PEAU)
    m.cube(te, 'bouche', (-3, 19.5, -5.5), (6, 2, 1), NOIR)
    m.cube(te, 'croc_d', (1, 20.5, -5.8), (1, 2, 1), BLANC, share='croc')
    m.cube(te, 'croc_g', (-2, 20.5, -5.8), (1, 2, 1), BLANC, share='croc')
    for side, sx in (('d', 1), ('g', -1)):
        x = lambda x0, w: x0 if sx > 0 else -x0 - w
        m.cube(te, f'oeil_{side}', (x(1.5, 2), 22.5, -5.5), (2, 2, 1), YEUX, share='oeil')
        o = m.bone(f'oreille_{side}', (5 * sx, 23, 0), te)
        m.cube(o, f'or_{side}', (x(5, 5), 22, -1), (5, 3, 1), PEAU, share='or')
        m.cube(o, f'orp_{side}', (x(10, 3), 23, -1), (3, 2, 1), FOUDRE, share='orp')
        m.cube(te, f'corne_{side}a', (x(2, 2), 26, -2), (2, 3, 2), FOUDRE, share='c1')
        m.cube(te, f'corne_{side}b', (x(3, 3), 28, -2), (3, 2, 2), FOUDRE, share='c2')
        m.cube(te, f'corne_{side}c', (x(5, 2), 29, -2), (2, 4, 2), FOUDRE, share='c3')
        br = m.bone(f'bras_{side}', (4.5 * sx, 17, 0), co)
        m.cube(br, f'haut_{side}', (x(4, 3), 11, -1.5), (3, 7, 3), PEAU, share='haut')
        av = m.bone(f'avant_{side}', (5.5 * sx, 12, 0), br)
        m.cube(av, f'main_{side}', (x(4.5, 4), 5, -2), (4, 7, 4), PEAU, share='main')
        m.cube(av, f'bague_{side}', (x(4, 5), 10, -2.5), (5, 2, 5), OR, share='bg')
        for k in range(2):
            m.cube(av, f'griffe_{side}{k}', (x(5 + 2 * k, 1), 3, -2), (1, 3, 2), FOUDRE, share='gr')
        j = m.bone(f'jambe_{side}', (2 * sx, 9, 0), 'racine')
        m.cube(j, f'cuisse_{side}', (x(1, 3), 4, -1.5), (3, 5, 3), NUIT, share='cuisse')
        t = m.bone(f'tibia_{side}', (2.5 * sx, 4.5, 0), j)
        m.cube(t, f'jam_{side}', (x(1.5, 2), 1, -1), (2, 4, 2), PEAU, share='jam')
        m.cube(t, f'pied_{side}', (x(1, 3), 0, -4), (3, 2, 5), PEAU, share='pied')
    q = m.bone('queue', (0, 9, 2), co)
    m.cube(q, 'q1', (-1, 8, 2), (2, 2, 6), PEAU)
    q2 = m.bone('queue2', (0, 9, 8), q)
    m.cube(q2, 'q2', (-0.5, 8.5, 8), (1, 1, 5), PEAU)
    m.cube(q2, 'q_pointe', (-2, 8, 13), (4, 2, 3), FOUDRE)
    return m


COLORS = {"racine": 0, "corps": 1, "tete": 2}


def animations(m):
    M = ek.M
    ALL = ['corps', 'tete', 'oreille_d', 'oreille_g', 'bras_d', 'bras_g', 'avant_d', 'avant_g', 'jambe_d', 'jambe_g', 'tibia_d', 'tibia_g', 'queue', 'queue2']
    P = poser(('corps', 'tete'))
    g = {'corps': (18, 0, 0), 'tete': (-16, 0, 0), 'bras_d': (16, 0, 20), 'bras_g': (16, 0, -20), 'avant_d': (30, 0, 0), 'avant_g': (30, 0, 0),
         'jambe_d': (30, 0, 0), 'jambe_g': (30, 0, 0), 'tibia_d': (-34, 0, 0), 'tibia_g': (-34, 0, 0), 'queue': (24, 0, 0), 'queue2': (30, 0, 0)}
    a = m.anim('repos', 1.6, 'loop')
    P(a, [(0, g), (0.4, M(g, {'tete': (0, 18, 12), 'oreille_d': (0, 0, 16), 'queue': (0, 30, 0)})), (0.55, M(g, {'tete': (0, 18, 12), 'oreille_d': (0, 0, -8)})),
          (1.1, M(g, {'tete': (0, -16, -10), 'oreille_g': (0, 0, -16), 'queue': (0, -30, 0), 'corps': (4, 0, 0)})), (1.6, g)], 'rotation', 'catmullrom', bones=ALL)
    hauteur(P, a, 'corps', [(0, 0), (0.4, 0.8), (0.8, 0), (1.2, 0.8), (1.6, 0)])
    a = m.anim('marche', 0.6, 'loop')
    mk = lambda s: M(g, {'jambe_d': (44 * s, 0, 0), 'jambe_g': (-44 * s, 0, 0), 'bras_d': (-40 * s, 0, 0), 'bras_g': (40 * s, 0, 0), 'corps': (14, 8 * s, 0), 'queue': (0, 26 * s, 0)})
    P(a, [(0, mk(1)), (0.3, mk(-1)), (0.6, mk(1))], bones=ALL)
    hauteur(P, a, 'corps', [(0, 0), (0.15, 1.6), (0.3, 0), (0.45, 1.6), (0.6, 0)])
    a = m.anim('griffes', 0.95, 'once')
    arme = S(g, {'corps': (-12, 22, 0), 'bras_d': (150, 0, 40), 'bras_g': (60, 0, -40), 'tete': (6, -14, 0)})
    coup = S(g, {'corps': (38, -26, 0), 'bras_d': (50, 0, -36), 'bras_g': (130, 0, 20), 'avant_d': (0, 0, 0), 'tete': (-26, 16, 0)})
    P(a, [(0, g), (0.3, arme), (0.46, coup, L), (0.65, coup), (0.95, g)], bones=ALL)
    a = m.anim('eclairs', 1.5, 'once')
    charge = S(g, {'corps': (-22, 0, 0), 'tete': (18, 0, 0), 'bras_d': (30, 0, 96), 'bras_g': (30, 0, -96), 'avant_d': (60, 0, 0), 'avant_g': (60, 0, 0), 'oreille_d': (0, 0, 26), 'oreille_g': (0, 0, -26)})
    jet = S(g, {'corps': (30, 0, 0), 'tete': (-22, 0, 0), 'bras_d': (100, 0, -10), 'bras_g': (100, 0, 10), 'avant_d': (0, 0, 0), 'avant_g': (0, 0, 0)})
    P(a, [(0, g), (0.45, charge), (0.62, jet, L), (1.1, jet), (1.5, g)], bones=ALL)
    hauteur(P, a, 'corps', [(0, 0), (0.45, 2.5), (0.62, 0), (1.5, 0)])
    a = m.anim('bond', 1.3, 'once')
    ram = S(g, {'corps': (50, 0, 0), 'tete': (-30, 0, 0), 'bras_d': (-40, 0, 30), 'bras_g': (-40, 0, -30), 'jambe_d': (70, 0, 0), 'jambe_g': (70, 0, 0), 'tibia_d': (-90, 0, 0), 'tibia_g': (-90, 0, 0)})
    surg = S(g, {'corps': (-20, 0, 0), 'bras_d': (130, 0, 50), 'bras_g': (130, 0, -50), 'jambe_d': (-30, 0, 0), 'jambe_g': (-30, 0, 0)})
    P(a, [(0, g), (0.4, ram), (0.55, surg, L), (0.8, S(surg, {'corps': (36, 0, 0), 'bras_d': (60, 0, -20), 'bras_g': (60, 0, 20)})), (1.3, g)], bones=ALL)
    hauteur(P, a, 'corps', [(0, 0), (0.4, -3), (0.55, 4), (0.8, 0), (1.3, 0)])
    a = m.anim('degats', 0.4, 'once')
    P(a, [(0, g), (0.08, M(g, {'corps': (-30, 14, 10), 'tete': (-16, -18, 14), 'bras_d': (0, 0, 40), 'bras_g': (0, 0, -40)}), L), (0.4, g)], bones=ALL)
    a = m.anim('mort', 1.8, 'hold')
    sec = S(g, {'corps': (-30, 0, 0), 'tete': (30, 0, 0), 'bras_d': (20, 0, 120), 'bras_g': (20, 0, -120)})
    sol = S(g, {'corps': (80, 0, 16), 'tete': (10, 20, 30), 'bras_d': (80, 0, 70), 'bras_g': (60, 0, -60), 'jambe_d': (-60, 0, 20), 'jambe_g': (-40, 0, -20), 'queue': (-10, 40, 0)})
    P(a, [(0, g), (0.25, sec), (0.4, M(sec, {'corps': (0, 20, 0)})), (0.55, M(sec, {'corps': (0, -20, 0)})), (1.1, sol, L), (1.8, sol)], bones=ALL)
    hauteur(P, a, 'corps', [(0, 0), (0.25, 3), (0.55, 4), (1.1, -6), (1.8, -6.5)])
