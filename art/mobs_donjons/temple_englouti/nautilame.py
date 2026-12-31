# -*- coding: utf-8 -*-
"""Nautilame : nautile cuirasse aux deux lames de nacre. Attaques : lames (double taillade), roulade (charge en boule), encre."""
import entity_kit as ek
from style import *
from style import S, poser, hauteur

KEY, TITLE, CLS = 'nautilame', 'Nautilame', 'Nautilame'
ENTITY_CLASS = 'NautilameEntity'
VISIBLE_BOX = (2.4, 2.4, 0)
VIEW_SCALE, SHEET_SCALE, GIF_SCALE = 2.6, 2.0, 2.0
NOMS = ('Nautilame', 'Bladeshell')
SONS = {'pas': (3, 'Des pattes raclent', 'Legs scrape'), 'claque': (2, 'Le Nautilame claque du bec', 'The Bladeshell clacks'),
        'lames': (1, 'Des lames de nacre sifflent', 'Nacre blades slash'), 'roulade': (1, 'La coquille roule', 'The shell rolls'),
        'encre': (1, "L'encre jaillit", 'Ink spurts'), 'cri': (2, 'Le Nautilame grince', 'The Bladeshell grinds'),
        'mort': (1, 'La coquille se brise', 'The shell cracks'), 'ambiance': (2, 'Une coquille résonne', 'A shell echoes')}
FRAPPES = {'lames': 0.5, 'roulade': 0.6, 'encre': 0.75}


def build():
    m = ek.Model(KEY, TITLE)
    m.bone('racine', (0, 0, 0))
    co = m.bone('corps', (0, 14, 2), 'racine')
    sh = m.bone('coquille', (0, 17, 3), co)
    m.cube(sh, 'disque', (-6, 7, -6), (12, 20, 18), RAYE)
    m.cube(sh, 'haut', (-5, 27, -3), (10, 4, 12), RAYE)
    m.cube(sh, 'bas', (-5, 4, -2), (10, 3, 10), NACRE)
    m.cube(sh, 'dos', (-5, 10, 12), (10, 14, 4), RAYE)
    for side, sx in (('d', 1), ('g', -1)):
        m.cube(sh, f'spire1_{side}', (6.5 * sx - 1, 11, -1), (2, 12, 11), NACRE, share='sp1')
        m.cube(sh, f'spire2_{side}', (8 * sx - 1, 14, 1), (2, 7, 7), CORAIL, share='sp2')
        m.cube(sh, f'spire3_{side}', (9.2 * sx - 0.7, 16, 3), (1.4, 3, 3), LUEUR, share='sp3')
    for i, (y, z) in enumerate(((31, 0), (30, 9), (22, 16), (13, 16))):
        m.cube(sh, f'pic{i}', (-1, y, z), (2, 4, 2), OS, share='pic')
    te = m.bone('tete', (0, 12, -6), co)
    m.cube(te, 'face', (-5, 8, -11), (10, 8, 6), PEAU)
    m.cube(te, 'capuche', (-6, 16, -12), (12, 3, 8), CORAIL)
    m.cube(te, 'bec', (-1.5, 9, -13), (3, 3, 2), OS)
    for side, sx in (('d', 1), ('g', -1)):
        m.cube(te, f'oeil_{side}', (4.5 * sx - 1.5, 12, -11.6), (3, 3, 1), YEUX, share='oeil')
    for i, x in enumerate((-4, -1.5, 1, 3.5)):
        b = m.bone(f'barbe{i}', (x + 0.5, 9, -10), te)
        m.cube(b, f'vr{i}', (x, 1 + (i % 3), -11), (1, 8 - (i % 3), 1), TACHES, share=f'vr{i % 3}')
    for side, sx in (('d', 1), ('g', -1)):
        br = m.bone(f'bras_{side}', (6 * sx, 12, -5), co)
        m.cube(br, f'haut_{side}', (7.5 * sx - 1.5, 10, -12), (3, 4, 8), PEAU, share='haut')
        av = m.bone(f'lame_{side}', (7.5 * sx, 12, -11), br)
        m.cube(av, f'garde_{side}', (7.5 * sx - 2, 9, -15), (4, 6, 4), BRONZE, share='garde')
        m.cube(av, f'fil_{side}', (7.5 * sx - 0.5, 9, -27), (1, 5, 12), NACRE, share='fil')
        m.cube(av, f'pointe_{side}', (7.5 * sx - 0.5, 11, -31), (1, 3, 4), LUEUR, share='pointe')
        for j, z in enumerate((-4, 6)):
            p = m.bone(f'patte_{side}{j}', (4 * sx, 8, z), 'racine')
            m.cube(p, f'pc_{side}{j}', (6 * sx - 3, 6, z - 1.5), (6, 3, 3), PEAU, share='pc')
            m.cube(p, f'pt_{side}{j}', (8.5 * sx - 1, 0, z - 1), (2, 7, 2), TACHES, share='pt')
    return m


COLORS = {"racine": 0, "corps": 1, "coquille": 2, "tete": 3}


def animations(m):
    M = ek.M
    L = 'linear'
    PATTES = ['patte_d0', 'patte_d1', 'patte_g0', 'patte_g1']
    ALL = ['corps', 'coquille', 'tete', 'bras_d', 'bras_g', 'lame_d', 'lame_g'] + [f'barbe{i}' for i in range(4)] + PATTES
    P = poser(('corps', 'coquille', 'tete'))

    def barbes(v):
        return {f'barbe{i}': (v if i % 2 else -v, 0, 0) for i in range(4)}
    g = {'bras_d': (6, -8, 0), 'bras_g': (6, 8, 0), 'lame_d': (-10, 0, 0), 'lame_g': (-10, 0, 0)}
    a = m.anim('repos', 2.4, 'loop')
    P(a, [(0, S(g, barbes(10))), (0.6, M(S(g, barbes(-14)), {'coquille': (4, 0, 0), 'tete': (0, 12, 0), 'bras_d': (10, 0, 0)})), (1.2, S(g, barbes(10))),
          (1.8, M(S(g, barbes(-14)), {'coquille': (4, 0, 0), 'tete': (0, -12, 0), 'bras_g': (10, 0, 0)})), (2.4, S(g, barbes(10)))], 'rotation', 'catmullrom', bones=ALL)
    hauteur(P, a, 'corps', [(0, 0), (0.6, -0.8), (1.2, 0), (1.8, -0.8), (2.4, 0)])
    a = m.anim('marche', 0.8, 'loop')

    def pas(s):
        return S(g, {'coquille': (6, 0, 5 * s), 'patte_d0': (26 * s, 0, 8 * max(0, s)), 'patte_g1': (26 * s, 0, -8 * max(0, s)),
                     'patte_g0': (-26 * s, 0, -8 * max(0, -s)), 'patte_d1': (-26 * s, 0, 8 * max(0, -s)), **barbes(22 * s)})
    P(a, [(0, pas(1)), (0.4, pas(-1)), (0.8, pas(1))], bones=ALL)
    hauteur(P, a, 'corps', [(0, 0), (0.2, 1.4), (0.4, 0), (0.6, 1.4), (0.8, 0)])
    a = m.anim('lames', 1.3, 'once')
    arme = S(g, {'corps': (-14, 0, 0), 'bras_d': (60, -50, 0), 'bras_g': (60, 50, 0), 'lame_d': (30, -20, 0), 'lame_g': (30, 20, 0), 'tete': (-10, 0, 0)})
    x = S(g, {'corps': (18, 0, 0), 'bras_d': (-14, 36, 0), 'bras_g': (-14, -36, 0), 'lame_d': (-20, 26, 0), 'lame_g': (-20, -26, 0), 'tete': (8, 0, 0)})
    P(a, [(0, g), (0.35, arme), (0.5, x, L), (0.66, arme), (0.82, x, L), (1.3, g)], bones=ALL)
    a = m.anim('roulade', 1.8, 'once')
    rentre = S(g, {'tete': (20, 0, 0), 'bras_d': (-60, 30, 0), 'bras_g': (-60, -30, 0), 'patte_d0': (0, 0, 70), 'patte_d1': (0, 0, 70), 'patte_g0': (0, 0, -70), 'patte_g1': (0, 0, -70)})
    P(a, [(0, g), (0.45, S(rentre, {'corps': (-22, 0, 0)})), (0.6, S(rentre, {'corps': (90, 0, 0)}), L), (0.75, S(rentre, {'corps': (270, 0, 0)}), L),
          (0.9, S(rentre, {'corps': (450, 0, 0)}), L), (1.05, S(rentre, {'corps': (630, 0, 0)}), L), (1.2, S(rentre, {'corps': (720, 0, 0)}), L),
          (1.8, S(g, {'corps': (720, 0, 0)}))], bones=ALL)
    hauteur(P, a, 'corps', [(0, 0), (0.45, -3), (0.6, 0), (1.2, 0), (1.45, -3), (1.8, 0)])
    a = m.anim('encre', 1.7, 'once')
    gonfle = S(g, {'corps': (-22, 0, 0), 'tete': (-18, 0, 0), 'bras_d': (30, -36, 0), 'bras_g': (30, 36, 0), **barbes(-30)})
    jet = S(g, {'corps': (16, 0, 0), 'tete': (6, 0, 0), 'bras_d': (-20, -20, 0), 'bras_g': (-20, 20, 0), **barbes(-70)})
    P(a, [(0, g), (0.6, gonfle), (0.75, jet, L), (1.2, jet), (1.7, g)], bones=ALL)
    a = m.anim('degats', 0.45, 'once')
    P(a, [(0, g), (0.08, S(g, {'corps': (-20, 0, 12), 'tete': (18, 0, 0), 'bras_d': (30, -20, 0), 'bras_g': (30, 20, 0), **barbes(30)}), L), (0.45, g)], bones=ALL)
    a = m.anim('mort', 2.2, 'hold')
    ecarte = {'patte_d0': (0, 0, 76), 'patte_d1': (0, 0, 76), 'patte_g0': (0, 0, -76), 'patte_g1': (0, 0, -76)}
    fin = S(g, {'corps': (10, 0, 82), 'tete': (30, 0, 0), 'bras_d': (-20, -40, 0), 'bras_g': (-40, 30, 0), **ecarte, **barbes(36)})
    P(a, [(0, g), (0.5, S(g, {'corps': (-24, 0, -14), **barbes(-30)})), (1.2, fin, L), (1.4, S(fin, {'corps': (10, 0, 70)})), (1.6, fin), (2.2, fin)], bones=ALL)
    hauteur(P, a, 'corps', [(0, 0), (0.5, 2), (1.2, -6), (2.2, -6)])
