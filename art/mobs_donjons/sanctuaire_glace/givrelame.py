# -*- coding: utf-8 -*-
"""Givrelame : chevalier de givre. Attaques : taille, percee (ruee), crocs (ligne de pics de glace)."""
import entity_kit as ek
from style import *
from style import S, poser, hauteur, humain, HUM, pas

KEY, TITLE, CLS = 'givrelame', 'Givrelame', 'Givrelame'
ENTITY_CLASS = 'GivrelameEntity'
VISIBLE_BOX = (3.0, 3.2, 0)
VIEW_SCALE, SHEET_SCALE, GIF_SCALE = 2.2, 1.7, 1.7
NOMS = ('Givrelame', 'Frostblade Knight')
SONS = {'pas': (3, "Une armure crisse sur la glace", 'Armor crunches on ice'), 'voix': (2, 'Givrelame gronde', 'The knight growls'), 'taille': (1, 'Une lame de glace fend l\'air', 'An ice blade slashes'), 'percee': (1, 'Un chevalier charge', 'A knight charges'), 'crocs': (1, 'La glace jaillit', 'Ice erupts'), 'eclat': (1, 'La glace éclate', 'Ice shatters'), 'cri': (2, 'Givrelame grogne de douleur', 'The knight grunts'), 'mort': (1, "L'armure se brise", 'The armor breaks'), 'ambiance': (2, 'La glace craque', 'Ice creaks')}
FRAPPES = {'taille': 0.55, 'percee': 0.65, 'crocs': 0.8}
L = 'linear'


def build():
    m = ek.Model(KEY, TITLE)
    m.bone('racine', (0, 0, 0))
    co, te, bd, bg, ad, ag = humain(m, 16, ACIER, NUIT, ACIER, ARGENT)
    m.cube(co, 'plastron', (-4.5, 26, -4.5), (9, 6, 1), ARGENT)
    m.cube(co, 'coeur', (-1.5, 27, -5.2), (3, 3, 1), YEUX)
    m.cube(co, 'tabard', (-3, 8, -4), (6, 11, 1), NUIT)
    m.cube(co, 'cape', (-6, 9, 3.6), (12, 23, 1), NUIT)
    m.cube(co, 'fourrure', (-7, 31, -4), (14, 3, 9), NEIGE)
    m.cube(te, 'heaume', (-4, 33, -4), (8, 8, 8), ACIER)
    m.cube(te, 'visiere', (-3, 36, -4.3), (6, 1, 1), YEUX)
    m.cube(te, 'nasal', (-0.5, 33, -4.8), (1, 6, 1), ARGENT)
    m.cube(te, 'cimier', (-1, 41, -3), (2, 3, 7), GIVRE)
    for side, sx in (('d', 1), ('g', -1)):
        x = lambda x0, w: x0 if sx > 0 else -x0 - w
        br = 'bras_' + side
        m.cube(br, f'spaliere_{side}', (x(5, 7), 29, -4), (7, 5, 8), ARGENT, share='spal')
        m.cube(br, f'pic_{side}0', (x(9, 2), 34, -2), (2, 5, 2), GIVRE, share='pic0')
        m.cube(br, f'pic_{side}1', (x(7, 2), 34, 1), (2, 3, 2), GIVRE, share='pic1')
        m.cube(te, f'corne_{side}', (x(4, 2), 38, -1), (2, 6, 2), GIVRE, share='corne')
    ep = m.bone('epee', (8, 18, 0), ad)
    m.cube(ep, 'poignee', (7.5, 17.5, -2), (1, 1, 6), BURE)
    m.cube(ep, 'garde', (5, 16.5, -3), (6, 3, 1), ARGENT)
    m.cube(ep, 'lame', (7.5, 16.5, -19), (1, 3, 16), GIVRE)
    m.cube(ep, 'fil', (7.5, 17.5, -23), (1, 1, 4), GIVRE)
    bo = m.bone('bouclier', (-8, 20, 0), ag)
    m.cube(bo, 'ecu', (-13, 13, -5), (8, 13, 2), ACIER)
    m.cube(bo, 'ecu_givre', (-11, 16, -6), (4, 7, 1), GIVRE)
    m.cube(bo, 'ecu_bas', (-11, 10, -5), (4, 3, 2), ARGENT)
    return m


COLORS = {"racine": 0, "corps": 1, "tete": 2}


def animations(m):
    M = ek.M
    ALL = HUM + ['epee', 'bouclier']
    P = poser(('corps', 'tete'))
    g = {'corps': (6, -12, 0), 'tete': (-4, 12, 0), 'bras_d': (24, 0, 14), 'avant_d': (48, 0, 0), 'bras_g': (30, 0, -10), 'avant_g': (44, 0, 0),
         'epee': (-60, 0, 0), 'bouclier': (-60, 0, 0), 'jambe_d': (-10, 0, 4), 'jambe_g': (16, 0, -4), 'tibia_g': (-14, 0, 0), 'tibia_d': (-6, 0, 0)}
    a = m.anim('repos', 2.8, 'loop')
    P(a, [(0, g), (1.0, M(g, {'corps': (3, 0, 0), 'tete': (0, 18, 0), 'epee': (6, 0, 0)})), (1.9, M(g, {'tete': (0, -18, 0), 'avant_d': (8, 0, 0)})), (2.8, g)], 'rotation', 'catmullrom', bones=ALL)
    a = m.anim('marche', 1.0, 'loop')
    P(a, [(0, pas(g, 1, M, 30)), (0.5, pas(g, -1, M, 30)), (1.0, pas(g, 1, M, 30))], bones=ALL)
    hauteur(P, a, 'corps', [(0, 0), (0.25, 1.2), (0.5, 0), (0.75, 1.2), (1.0, 0)])
    a = m.anim('taille', 1.2, 'once')
    arme = S(g, {'corps': (-8, -44, 0), 'tete': (0, 36, 0), 'bras_d': (150, 0, 40), 'avant_d': (40, 0, 0), 'epee': (-30, 0, 0)})
    coup = S(g, {'corps': (26, 34, 0), 'tete': (-12, -26, 0), 'bras_d': (50, 0, -34), 'avant_d': (16, 0, 0), 'epee': (-70, 0, 0), 'jambe_d': (30, 0, 0), 'jambe_g': (-24, 0, 0), 'bras_g': (-10, 0, -44)})
    P(a, [(0, g), (0.42, arme), (0.58, coup, L), (0.85, coup), (1.2, g)], bones=ALL)
    a = m.anim('percee', 1.7, 'once')
    charge = S(g, {'corps': (18, -34, 0), 'tete': (-14, 30, 0), 'bras_d': (-30, 0, 24), 'avant_d': (100, 0, 0), 'bras_g': (70, 0, 14), 'bouclier': (-80, 0, 0), 'jambe_d': (44, 0, 0), 'jambe_g': (-20, 0, 0), 'tibia_d': (-50, 0, 0)})
    fonce = S(charge, {'corps': (36, 20, 0), 'bras_d': (90, 0, -4), 'avant_d': (0, 0, 0), 'epee': (-92, 0, 0), 'jambe_d': (-34, 0, 0), 'jambe_g': (50, 0, 0), 'tibia_g': (-40, 0, 0)})
    P(a, [(0, g), (0.55, charge), (0.72, fonce, L), (1.2, fonce), (1.7, g)], bones=ALL)
    a = m.anim('crocs', 1.8, 'once')
    leve = S(g, {'corps': (-16, 0, 0), 'tete': (10, 0, 0), 'bras_d': (172, 0, -18), 'avant_d': (10, 0, 0), 'bras_g': (172, 0, 18), 'avant_g': (10, 0, 0), 'epee': (20, 0, 0), 'bouclier': (10, 0, 0)})
    plante = S(g, {'corps': (40, 0, 0), 'tete': (-24, 0, 0), 'bras_d': (56, 0, -16), 'avant_d': (20, 0, 0), 'bras_g': (56, 0, 16), 'epee': (-10, 0, 0), 'jambe_d': (-20, 0, 0), 'jambe_g': (60, 0, 0), 'tibia_g': (-70, 0, 0), 'tibia_d': (-50, 0, 0)})
    P(a, [(0, g), (0.65, leve), (0.82, plante, L), (1.35, plante), (1.8, g)], bones=ALL)
    hauteur(P, a, 'corps', [(0, 0), (0.65, 2), (0.82, -5), (1.35, -5), (1.8, 0)])
    a = m.anim('degats', 0.45, 'once')
    P(a, [(0, g), (0.08, M(g, {'corps': (-18, 12, 6), 'tete': (-12, -10, 8), 'bras_g': (10, 0, -26), 'bras_d': (10, 0, 22)}), L), (0.45, g)], bones=ALL)
    a = m.anim('mort', 2.0, 'hold')
    genoux = S(g, {'corps': (14, 0, 0), 'tete': (26, 0, 0), 'bras_d': (0, 0, 24), 'avant_d': (10, 0, 0), 'bras_g': (0, 0, -24), 'jambe_d': (10, 0, 0), 'jambe_g': (10, 0, 0), 'tibia_d': (-100, 0, 0), 'tibia_g': (-100, 0, 0), 'epee': (-20, 0, 0)})
    sol = S(genoux, {'corps': (80, 0, -10), 'jambe_d': (-70, 0, 0), 'jambe_g': (-66, 0, 0), 'tibia_d': (-16, 0, 0), 'tibia_g': (-20, 0, 0)})
    P(a, [(0, g), (0.6, genoux), (1.3, sol, L), (2.0, sol)], bones=ALL)
    hauteur(P, a, 'corps', [(0, 0), (0.6, -7), (1.3, -12), (2.0, -12.5)])
    hauteur(P, a, 'jambe_d', [(0, 0), (0.6, -7), (1.3, -13), (2.0, -13)])
    hauteur(P, a, 'jambe_g', [(0, 0), (0.6, -7), (1.3, -13), (2.0, -13)])
