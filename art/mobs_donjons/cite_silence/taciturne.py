# -*- coding: utf-8 -*-
"""Taciturne : chevalier muet. Attaques : taille (arc), estoc (charge), baillon (onde de silence)."""
import entity_kit as ek
from style import *
from style import S, poser, hauteur

KEY, TITLE, CLS = 'taciturne', 'Taciturne', 'Taciturne'
ENTITY_CLASS = 'TaciturneEntity'
VISIBLE_BOX = (3.8, 3.8, 0)
VIEW_SCALE, SHEET_SCALE, GIF_SCALE = 1.9, 1.4, 1.4
NOMS = ('Taciturne', 'Mute Knight')
SONS = {'pas': (3, "Un pas d'armure", 'An armoured step'), 'voix': (2, "L'armure grince", 'The armour creaks'), 'taille': (1, 'La lame taille', 'The blade slashes'), 'estoc': (1, 'Le chevalier charge', 'The knight charges'), 'baillon': (1, 'Le silence tombe', 'Silence falls'), 'eclat': (1, 'La lame porte', 'The blade lands'), 'cri': (2, 'Le métal sonne', 'Metal rings'), 'mort': (1, "L'armure s'écroule", 'The armour falls'), 'ambiance': (2, 'Une armure respire', 'An armour breathes')}
FRAPPES = {'taille': 0.65, 'estoc': 0.6, 'baillon': 0.9}
L = 'linear'


def build():
    m = ek.Model(KEY, TITLE)
    m.bone('racine', (0, 0, 0))
    co = m.bone('corps', (0, 17, 0), 'racine')
    m.cube(co, 'bassin', (-4.5, 16, -3), (9, 4, 6), FER)
    m.cube(co, 'tassette', (-5, 12, -3.5), (10, 5, 1), ARDOISE)
    m.cube(co, 'torse', (-7, 20, -4), (14, 12, 8), FER)
    m.cube(co, 'plastron', (-4, 22, -5), (8, 8, 1), ARDOISE)
    m.cube(co, 'rune', (-1, 23, -5.5), (2, 6, 1), AME)
    m.cube(co, 'col', (-5, 32, -4), (10, 2, 8), BRONZE)
    ca = m.bone('cape', (0, 32, 4), co)
    m.cube(ca, 'drap', (-7, 8, 4), (14, 24, 1), VOILE)
    te = m.bone('tete', (0, 34, 0), co)
    m.cube(te, 'heaume', (-4.5, 34, -5), (9, 9, 9), FER)
    m.cube(te, 'fente', (-3.5, 38, -5.5), (7, 1, 1), YEUX)
    m.cube(te, 'baillon', (-4, 35, -6), (8, 2, 1), TOILE)
    m.cube(te, 'cimier', (-0.5, 43, -3), (1, 3, 9), AME)
    for side, sx in (('d', 1), ('g', -1)):
        x = lambda x0, w: x0 if sx > 0 else -x0 - w
        m.cube(te, f'corne_{side}', (x(4.5, 2), 41, -2), (2, 6, 2), OS, share='corne')
        br = m.bone(f'bras_{side}', (8.5 * sx, 30, 0), co)
        m.cube(br, f'spalliere_{side}', (x(6.5, 7), 28, -4.5), (7, 6, 9), ARDOISE, share='spal')
        m.cube(br, f'lisere_{side}', (x(6.5, 7), 27, -5), (7, 1, 10), BRONZE, share='lis')
        m.cube(br, f'haut_{side}', (x(8, 4), 20, -2), (4, 8, 4), FER, share='haut')
        av = m.bone(f'avant_{side}', (10 * sx, 21, 0), br)
        m.cube(av, f'gant_{side}', (x(7.5, 5), 12, -2.5), (5, 9, 5), ARDOISE, share='gant')
        j = m.bone(f'jambe_{side}', (3.5 * sx, 17, 0), 'racine')
        m.cube(j, f'cuisse_{side}', (x(1.5, 4), 9, -2), (4, 8, 4), FER, share='cuisse')
        t = m.bone(f'tibia_{side}', (3.5 * sx, 9, 0), j)
        m.cube(t, f'greve_{side}', (x(1, 5), 0, -3), (5, 9, 6), ARDOISE, share='greve')
    # grande epee dans la main droite, lame vers l'avant
    ep = m.bone('epee', (10, 13, 0), 'avant_d')
    m.cube(ep, 'poignee', (9.5, 12.5, -3), (1, 1, 7), TOILE)
    m.cube(ep, 'pommeau', (9, 12, 4), (2, 2, 2), BRONZE)
    m.cube(ep, 'garde', (6.5, 12, -5), (7, 2, 2), BRONZE)
    m.cube(ep, 'lame', (9.5, 11, -27), (1, 4, 22), FER)
    m.cube(ep, 'fil', (9.5, 10, -25), (1, 1, 20), AME)
    m.cube(ep, 'pointe', (9.5, 12, -29), (1, 2, 2), OS)
    return m


COLORS = {"racine": 0, "corps": 1, "tete": 2}


def animations(m):
    M = ek.M
    ALL = ['corps', 'cape', 'tete', 'bras_d', 'bras_g', 'avant_d', 'avant_g', 'epee', 'jambe_d', 'jambe_g', 'tibia_d', 'tibia_g']
    P = poser(('corps', 'tete'))
    g = {'corps': (4, 0, 0), 'tete': (0, 0, 0), 'bras_d': (10, 0, 10), 'bras_g': (6, 0, -8), 'avant_d': (20, 0, 0), 'avant_g': (20, 0, 0), 'epee': (-40, 0, 0), 'cape': (-8, 0, 0)}
    a = m.anim('repos', 3.2, 'loop')
    P(a, [(0, g), (1.1, M(g, {'corps': (2, 0, 0), 'tete': (0, 16, 0), 'cape': (-4, 0, 0)})), (2.2, M(g, {'tete': (0, -16, 0)})), (3.2, g)], 'rotation', 'catmullrom', bones=ALL)
    hauteur(P, a, 'corps', [(0, 0), (1.6, 0.5), (3.2, 0)])
    a = m.anim('marche', 1.2, 'loop')
    mk = lambda s: M(g, {'jambe_d': (30 * s, 0, 0), 'jambe_g': (-30 * s, 0, 0), 'bras_g': (24 * s, 0, 0), 'bras_d': (-8 * s, 0, 0), 'corps': (3, 6 * s, 0), 'cape': (-16 - 6 * abs(s), 0, 4 * s)})
    P(a, [(0, mk(1)), (0.6, mk(-1)), (1.2, mk(1))], bones=ALL)
    hauteur(P, a, 'corps', [(0, -0.4), (0.3, 1), (0.6, -0.4), (0.9, 1), (1.2, -0.4)])
    a = m.anim('taille', 1.5, 'once')
    arme = S(g, {'corps': (-8, -48, 0), 'bras_d': (90, -60, 20), 'avant_d': (10, 0, 0), 'epee': (0, 0, 0), 'bras_g': (30, 0, -40)})
    coup = S(g, {'corps': (14, 52, 0), 'bras_d': (80, 50, 0), 'avant_d': (0, 0, 0), 'epee': (0, 0, 0), 'bras_g': (-20, 0, -30), 'cape': (-40, 0, 0)})
    P(a, [(0, g), (0.52, arme), (0.66, coup, L), (1.0, coup), (1.5, g)], bones=ALL)
    a = m.anim('estoc', 1.6, 'once')
    recul = S(g, {'corps': (-10, -30, 0), 'bras_d': (30, 0, 14), 'avant_d': (60, 0, 0), 'epee': (-90, 0, 0), 'bras_g': (80, 0, -10), 'jambe_d': (-30, 0, 0), 'jambe_g': (30, 0, 0)})
    pique = S(g, {'corps': (30, 24, 0), 'tete': (-20, 0, 0), 'bras_d': (92, 0, 0), 'avant_d': (0, 0, 0), 'epee': (-90, 0, 0), 'bras_g': (-40, 0, -20), 'jambe_d': (44, 0, 0), 'jambe_g': (-40, 0, 0), 'cape': (-64, 0, 0)})
    P(a, [(0, g), (0.45, recul), (0.6, pique, L), (1.1, pique), (1.6, g)], bones=ALL)
    hauteur(P, a, 'corps', [(0, 0), (0.45, -2), (0.6, -3), (1.1, -3), (1.6, 0)])
    a = m.anim('baillon', 2.4, 'once')
    leve = S(g, {'corps': (-12, 0, 0), 'tete': (-14, 0, 0), 'bras_d': (150, 0, -8), 'bras_g': (150, 0, 20), 'avant_d': (20, 0, 0), 'avant_g': (20, 0, 0), 'epee': (-20, 0, 0)})
    plante = S(g, {'corps': (26, 0, 0), 'tete': (18, 0, 0), 'bras_d': (60, 0, -20), 'bras_g': (60, 0, 20), 'avant_d': (20, 0, 0), 'avant_g': (20, 0, 0), 'epee': (10, 0, 0), 'cape': (-30, 0, 0)})
    P(a, [(0, g), (0.7, leve), (0.91, plante, L), (1.8, plante), (2.4, g)], bones=ALL)
    hauteur(P, a, 'corps', [(0, 0), (0.7, 2), (0.91, -4), (1.8, -4), (2.4, 0)])
    a = m.anim('degats', 0.45, 'once')
    P(a, [(0, g), (0.08, M(g, {'corps': (-10, 8, 4), 'tete': (-10, -10, 6)}), L), (0.45, g)], bones=ALL)
    a = m.anim('mort', 2.2, 'hold')
    genoux = S(g, {'corps': (10, 0, 0), 'tete': (30, 0, 0), 'jambe_d': (20, 0, 0), 'tibia_d': (-100, 0, 0), 'jambe_g': (-10, 0, 0), 'tibia_g': (-90, 0, 0), 'bras_d': (40, 0, 20), 'epee': (20, 0, 0)})
    tas = S(genoux, {'corps': (74, 0, -12), 'tete': (30, 40, 20), 'bras_d': (110, 0, 50), 'bras_g': (80, 0, -50), 'epee': (50, 0, 40), 'cape': (20, 0, 0)})
    P(a, [(0, g), (0.7, genoux), (1.6, tas, L), (2.2, tas)], bones=ALL)
    hauteur(P, a, 'corps', [(0, 0), (0.7, -7), (1.6, -12), (2.2, -12.5)])
