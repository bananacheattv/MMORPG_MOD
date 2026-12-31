# -*- coding: utf-8 -*-
"""Carpelong : carpe-dragon des bassins, ecailles vermillon et or, longues moustaches, nageoires de soie ; elle nage dans
l'air. Attaques : jet (boule d'eau qui laisse une flaque), queue (coup circulaire), torrent (geysers en ligne)."""
import entity_kit as ek
from style import ROUGE, OR, BLANC, PALE, NOIR, EAU, JADE, YEUX_OR, poser, S, hauteur

KEY, TITLE, CLS = 'carpelong', 'Carpelong', 'Carpelong'
ENTITY_CLASS = 'CarpelongEntity'
VISIBLE_BOX = (1.8, 2.2, 0)
VIEW_SCALE, SHEET_SCALE, GIF_SCALE = 3.2, 2.2, 2.2
NOMS = ('Carpelong', 'Dragon Carp')
SONS = {
    'pas': (3, 'Des nageoires battent l’air', 'Fins beat the air'),
    'bulle': (2, 'La Carpelong glougloute', 'The Dragon Carp gurgles'),
    'jet': (1, 'Un jet d’eau jaillit', 'A water jet bursts'),
    'eclabousse': (2, 'L’eau éclabousse', 'Water splashes'),
    'queue': (1, 'La grande queue fouette', 'The great tail lashes'),
    'torrent': (1, 'Les geysers montent', 'Geysers rise'),
    'geyser': (1, 'Un geyser jaillit', 'A geyser erupts'),
    'cri': (2, 'La Carpelong claque de la queue', 'The Dragon Carp flaps'),
    'mort': (1, 'La carpe s’échoue', 'The carp is stranded'),
    'ambiance': (2, 'Un clapotis de bassin', 'A pond ripples'),
}
FRAPPES = {'jet': 0.7, 'queue': 0.65, 'torrent': 1.0}


def build():
    m = ek.Model(KEY, TITLE)
    m.bone('racine', (0, 0, 0))
    co = m.bone('corps', (0, 18, 0), 'racine')
    m.cube(co, 'flanc', (-5, 12, -6), (10, 13, 12), ROUGE)
    m.cube(co, 'ventre', (-4, 11, -5), (8, 2, 10), BLANC)
    for i in range(3):
        m.cube(co, f'ecaille{i}', (-5.5, 17 + (i % 2) * 2, -4 + 3.5 * i), (11, 4, 2.5), OR, share='ecaille')
    m.cube(co, 'crete', (-0.5, 25, -4), (1, 5, 9), OR)
    te = m.bone('tete', (0, 18, -6), co)
    m.cube(te, 'crane', (-4.5, 13, -13), (9, 11, 7), ROUGE)
    m.cube(te, 'levres', (-3.5, 14, -16), (7, 3, 3), BLANC)
    m.cube(te, 'front', (-4.8, 21, -13.5), (9.6, 3.5, 4), OR)
    for side, sx in (('d', 1), ('g', -1)):
        m.cube(te, f'oeil_{side}', (4.2 * sx - 1.5, 18, -12), (3, 3.5, 3.5), BLANC, share='oeil')
        m.cube(te, f'iris_{side}', (5.2 * sx - 1, 18.7, -11.3), (2, 2, 2), NOIR, share='iris')
        m.cube(te, f'corne_{side}', (3 * sx - 0.75, 24, -10), (1.5, 6, 1.5), JADE, share='corne')
        mo = m.bone(f'moustache_{side}', (3 * sx, 15, -15), te)
        m.cube(mo, f'brin_{side}', (3 * sx - 0.5, 6, -16), (1, 9, 1), OR, share='brin')
        nag = m.bone(f'nageoire_{side}', (5 * sx, 16, -3), co)
        m.cube(nag, f'voile_{side}', (5 * sx + (0 if sx > 0 else -8), 15, -4), (8, 1, 7), PALE, share='voile')
    mc = m.bone('machoire', (0, 14, -12), te)
    m.cube(mc, 'menton', (-3, 11.5, -15), (6, 2, 5), ROUGE)
    m.cube(mc, 'gorge', (-2, 13.4, -14), (4, 0.6, 4), EAU)
    q1 = m.bone('queue1', (0, 18, 6), co)
    m.cube(q1, 'anneau1', (-4, 13.5, 6), (8, 10, 7), ROUGE)
    m.cube(q1, 'bande1', (-4.5, 17, 8), (9, 4, 2), OR)
    q2 = m.bone('queue2', (0, 18, 13), q1)
    m.cube(q2, 'anneau2', (-2.5, 15, 13), (5, 7, 6), BLANC)
    q3 = m.bone('queue3', (0, 18, 19), q2)
    m.cube(q3, 'lobe_haut', (-0.5, 19, 19), (1, 9, 9), PALE)
    m.cube(q3, 'lobe_bas', (-0.5, 9, 19), (1, 9, 9), PALE)
    m.cube(q3, 'pedoncule', (-1.5, 16, 18), (3, 4, 4), ROUGE)
    return m


COLORS = {'racine': 0, 'corps': 1, 'tete': 2, 'machoire': 3, 'queue1': 4, 'queue2': 5, 'queue3': 6}


def animations(m):
    M = ek.M
    L = 'linear'
    ALL = ['corps', 'tete', 'machoire', 'queue1', 'queue2', 'queue3', 'nageoire_d', 'nageoire_g', 'moustache_d', 'moustache_g']
    P = poser(('corps', 'tete', 'machoire'))
    g = {'moustache_d': (20, 0, 20), 'moustache_g': (20, 0, -20)}

    def nage(k):
        return M(g, {'corps': (0, 6 * k, 0), 'queue1': (0, -18 * k, 0), 'queue2': (0, -24 * k, 0), 'queue3': (0, -30 * k, 0), 'nageoire_d': (0, 0, 22 * k),
                     'nageoire_g': (0, 0, -22 * k), 'moustache_d': (8 * k, 0, 0), 'moustache_g': (-8 * k, 0, 0)})

    a = m.anim('repos', 2.4, 'loop')
    P(a, [(0, nage(0.7)), (0.6, M(nage(0), {'machoire': (24, 0, 0)})), (1.2, nage(-0.7)), (1.8, nage(0)), (2.4, nage(0.7))], 'rotation', 'catmullrom', bones=ALL)
    hauteur(P, a, 'corps', [(0, 0), (0.6, 1.8), (1.2, 0), (1.8, -1.2), (2.4, 0)])

    a = m.anim('marche', 1.0, 'loop')
    P(a, [(0, nage(1.4)), (0.25, nage(0)), (0.5, nage(-1.4)), (0.75, nage(0)), (1.0, nage(1.4))], 'rotation', 'catmullrom', bones=ALL)
    hauteur(P, a, 'corps', [(0, 0), (0.25, 1), (0.5, 0), (0.75, 1), (1.0, 0)])

    a = m.anim('jet', 1.5, 'once')
    gonfle = S(g, {'corps': (-18, 0, 0), 'tete': (-10, 0, 0), 'machoire': (8, 0, 0), 'queue1': (-16, 0, 0), 'queue2': (-20, 0, 0), 'nageoire_d': (0, 0, 34), 'nageoire_g': (0, 0, -34)})
    crache = S(g, {'corps': (14, 0, 0), 'tete': (6, 0, 0), 'machoire': (46, 0, 0), 'queue1': (18, 0, 0), 'queue2': (14, 0, 0), 'nageoire_d': (0, 30, -10), 'nageoire_g': (0, -30, 10)})
    P(a, [(0, g), (0.55, gonfle), (0.7, crache, L), (1.05, crache), (1.5, g)], bones=ALL)

    a = m.anim('queue', 1.5, 'once')
    arme = S(g, {'corps': (0, -60, 0), 'queue1': (0, -40, 0), 'queue2': (0, -40, 0), 'queue3': (0, -30, 0)})
    fouet = S(g, {'corps': (0, 300, 14), 'queue1': (0, 36, 0), 'queue2': (0, 40, 0), 'queue3': (0, 40, 0)})
    P(a, [(0, g), (0.5, arme), (0.65, M(g, {'corps': (0, 60, 10), 'queue1': (0, 30, 0)}), L), (0.9, fouet, L), (1.5, M(g, {'corps': (0, 360, 0)}))], bones=ALL)

    a = m.anim('torrent', 2.1, 'once')
    monte = S(g, {'corps': (-60, 0, 0), 'tete': (-10, 0, 0), 'machoire': (30, 0, 0), 'queue1': (24, 0, 0), 'queue2': (30, 0, 0), 'queue3': (30, 0, 0)})
    plonge = S(g, {'corps': (46, 0, 0), 'tete': (10, 0, 0), 'machoire': (40, 0, 0), 'queue1': (-20, 0, 0), 'queue2': (-26, 0, 0)})
    P(a, [(0, g), (0.7, monte), (0.85, M(monte, {'corps': (-6, 0, 0)})), (1.0, plonge, L), (1.5, plonge), (2.1, g)], bones=ALL)
    hauteur(P, a, 'corps', [(0, 0), (0.7, 8), (1.0, -5), (1.5, -5), (2.1, 0)])

    a = m.anim('degats', 0.45, 'once')
    c = M(g, {'corps': (-10, 20, 16), 'queue1': (0, 30, 0), 'queue2': (0, 36, 0), 'machoire': (30, 0, 0)})
    P(a, [(0, g), (0.07, c, L), (0.22, M(c, {'corps': (4, -30, -20), 'queue2': (0, -60, 0)})), (0.45, g)], bones=ALL)

    a = m.anim('mort', 2.4, 'hold')
    flanc = S(g, {'corps': (0, 0, 90), 'queue1': (22, 0, 0), 'queue2': (26, 0, 0), 'machoire': (36, 0, 0)})
    P(a, [(0, g), (0.3, M(g, {'corps': (-30, 0, 30), 'queue2': (0, 40, 0)})), (0.8, flanc, L), (1.0, M(flanc, {'queue1': (-44, 0, 0), 'queue2': (-40, 0, 0)}), L),
          (1.3, flanc, L), (1.5, M(flanc, {'queue1': (-34, 0, 0)}), L), (1.8, flanc, L), (2.4, flanc)], bones=ALL)
    hauteur(P, a, 'corps', [(0, 0), (0.3, 5), (0.8, -12), (1.0, -8), (1.3, -13), (1.5, -11), (1.8, -13), (2.4, -13)])
