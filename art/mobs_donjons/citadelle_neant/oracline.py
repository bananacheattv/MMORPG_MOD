# -*- coding: utf-8 -*-
"""Oracline : oracle aveugle aux trois yeux. Attaques : orbes (astres chercheurs), presage (colonnes annoncees), regard (rayon)."""
import entity_kit as ek
from style import *
from style import S, poser, hauteur

KEY, TITLE, CLS = 'oracline', 'Oracline', 'Oracline'
ENTITY_CLASS = 'OraclineEntity'
VISIBLE_BOX = (3.4, 3.8, 0)
VIEW_SCALE, SHEET_SCALE, GIF_SCALE = 2.0, 1.6, 1.6
NOMS = ('Oracline', 'Oracle of the Void')
SONS = {'pas': (3, 'Une robe glisse', 'A robe sweeps'), 'voix': (2, "L'oracle murmure", 'The oracle mutters'), 'orbes': (1, 'Des astres filent', 'Orbs streak'), 'presage': (1, 'Un présage résonne', 'An omen tolls'), 'regard': (1, 'Un regard brûle', 'A gaze sears'), 'eclat': (1, 'Le présage frappe', 'The omen strikes'), 'cri': (2, "L'oracle crie", 'The oracle cries out'), 'mort': (1, "L'oracle s'éteint", 'The oracle fades'), 'ambiance': (2, 'Des cristaux tintent', 'Crystals chime')}
FRAPPES = {'orbes': 0.6, 'presage': 0.8, 'regard': 0.75}
L = 'linear'


def build():
    m = ek.Model(KEY, TITLE)
    m.bone('racine', (0, 0, 0))
    co = m.bone('corps', (0, 18, 0), 'racine')
    m.cube(co, 'jupe_bas', (-7, 3, -6), (14, 7, 12), VOILE)
    m.cube(co, 'ourlet', (-7.5, 3, -6.5), (15, 2, 13), OR)
    m.cube(co, 'jupe', (-5, 10, -4), (10, 8, 8), VOILE)
    m.cube(co, 'torse', (-4.5, 18, -3), (9, 10, 6), PURPUR)
    m.cube(co, 'etole', (-2, 9, -4.6), (4, 19, 1), OR)
    m.cube(co, 'sceau', (-1.5, 22, -5), (3, 3, 1), FEU)
    te = m.bone('tete', (0, 29, 0), co)
    m.cube(te, 'visage', (-3.5, 28, -3.5), (7, 8, 7), END)
    m.cube(te, 'bandeau', (-4, 31, -4), (8, 2, 8), NOIR)
    m.cube(te, 'oeil_c', (-1, 34, -4.2), (2, 2, 1), YEUX)
    m.cube(te, 'mitre', (-4, 36, -2), (8, 5, 4), VOILE)
    m.cube(te, 'mitre_h', (-2, 41, -1), (4, 4, 2), OR)
    halo = m.bone('halo', (0, 34, 4), te)
    for k, (x, y, w, h) in enumerate(((-8, 41, 16, 1), (-8, 27, 16, 1), (-9, 28, 1, 13), (8, 28, 1, 13))):
        m.cube(halo, f'halo{k}', (x, y, 4), (w, h, 1), FEU, share=f'h{k // 2}')
    for side, sx in (('d', 1), ('g', -1)):
        x = lambda x0, w: x0 if sx > 0 else -x0 - w
        br = m.bone(f'bras_{side}', (5.5 * sx, 27, 0), co)
        m.cube(br, f'manche_{side}', (x(4.5, 4), 19, -2), (4, 9, 4), PURPUR, share='manche')
        av = m.bone(f'avant_{side}', (6.5 * sx, 20, 0), br)
        m.cube(av, f'large_{side}', (x(4, 6), 13, -3), (6, 7, 6), VOILE, share='large')
        m.cube(av, f'main_{side}', (x(6, 2), 10, -1), (2, 3, 2), END, share='main')
        o = m.bone(f'astre_{side}', (13 * sx, 26, 0), co)
        m.cube(o, f'astre_{side}_c', (x(11.5, 3), 24.5, -1.5), (3, 3, 3), YEUX, share='astre')
        m.cube(o, f'astre_{side}_a', (x(10.5, 5), 25.5, -0.5), (5, 1, 1), OR, share='axe')
    return m


COLORS = {"racine": 0, "corps": 1, "tete": 2}


def animations(m):
    M = ek.M
    ALL = ['corps', 'tete', 'halo', 'bras_d', 'bras_g', 'avant_d', 'avant_g', 'astre_d', 'astre_g']
    P = poser(('corps', 'tete'))
    g = {'corps': (4, 0, 0), 'bras_d': (30, 0, 14), 'bras_g': (30, 0, -14), 'avant_d': (40, 0, 0), 'avant_g': (40, 0, 0)}

    def flotte(a, t, h=1.6):
        hauteur(P, a, 'corps', [(0, 0), (t / 2, h), (t, 0)])
    a = m.anim('repos', 3.2, 'loop')
    P(a, [(0, g), (0.8, M(g, {'tete': (4, 12, 8), 'halo': (0, 0, 22.5), 'astre_d': (0, 90, 0), 'astre_g': (0, -90, 0)})), (1.6, M(g, {'halo': (0, 0, 45), 'astre_d': (0, 180, 0), 'astre_g': (0, -180, 0), 'bras_d': (8, 0, 6), 'bras_g': (8, 0, -6)})),
          (2.4, M(g, {'tete': (4, -12, -8), 'halo': (0, 0, 67.5), 'astre_d': (0, 270, 0), 'astre_g': (0, -270, 0)})), (3.2, M(g, {'halo': (0, 0, 90), 'astre_d': (0, 360, 0), 'astre_g': (0, -360, 0)}))], 'rotation', 'linear', bones=ALL)
    flotte(a, 3.2)
    a = m.anim('marche', 1.2, 'loop')
    v = M(g, {'corps': (16, 0, 0), 'tete': (-10, 0, 0), 'bras_d': (-30, 0, 10), 'bras_g': (-30, 0, -10)})
    P(a, [(0, v), (0.6, M(v, {'halo': (0, 0, 45), 'astre_d': (0, 180, 0), 'astre_g': (0, -180, 0)})), (1.2, M(v, {'halo': (0, 0, 90), 'astre_d': (0, 360, 0), 'astre_g': (0, -360, 0)}))], 'rotation', 'linear', bones=ALL)
    flotte(a, 1.2, 1.0)
    a = m.anim('orbes', 1.6, 'once')
    joint = S(g, {'corps': (-10, 0, 0), 'bras_d': (80, 0, -26), 'bras_g': (80, 0, 26), 'avant_d': (60, 0, 0), 'avant_g': (60, 0, 0), 'halo': (0, 0, 90)})
    lance = S(g, {'corps': (20, 0, 0), 'bras_d': (90, 0, 34), 'bras_g': (90, 0, -34), 'avant_d': (0, 0, 0), 'avant_g': (0, 0, 0), 'halo': (0, 0, 180)})
    P(a, [(0, g), (0.46, joint), (0.61, lance, L), (1.1, lance), (1.6, g)], bones=ALL)
    a = m.anim('presage', 2.0, 'once')
    ciel = S(g, {'corps': (-18, 0, 0), 'tete': (-36, 0, 0), 'bras_d': (170, 0, 24), 'bras_g': (170, 0, -24), 'avant_d': (0, 0, 0), 'avant_g': (0, 0, 0), 'halo': (0, 0, 180)})
    abat = S(g, {'corps': (30, 0, 0), 'tete': (14, 0, 0), 'bras_d': (50, 0, 30), 'bras_g': (50, 0, -30), 'avant_d': (0, 0, 0), 'avant_g': (0, 0, 0), 'halo': (0, 0, 360)})
    P(a, [(0, g), (0.65, ciel), (0.81, abat, L), (1.4, abat), (2.0, g)], bones=ALL)
    hauteur(P, a, 'corps', [(0, 0), (0.65, 5), (0.81, 0), (2.0, 0)])
    a = m.anim('regard', 1.9, 'once')
    recueil = S(g, {'corps': (20, 0, 0), 'tete': (30, 0, 0), 'bras_d': (60, 0, -34), 'bras_g': (60, 0, 34)})
    fixe = S(g, {'corps': (-6, 0, 0), 'tete': (-4, 0, 0), 'bras_d': (-20, 0, 70), 'bras_g': (-20, 0, -70)})
    P(a, [(0, g), (0.6, recueil), (0.76, fixe, L), (1.4, fixe), (1.9, g)], bones=ALL)
    P(a, [(0, {'halo': (1, 1, 1)}), (0.6, {'halo': (0.6, 0.6, 1)}), (0.76, {'halo': (1.6, 1.6, 1)}), (1.9, {'halo': (1, 1, 1)})], 'scale', bones=['halo'])
    a = m.anim('degats', 0.45, 'once')
    P(a, [(0, g), (0.08, M(g, {'corps': (-16, 10, 8), 'tete': (-14, -12, 12), 'halo': (0, 0, 30)}), L), (0.45, g)], bones=ALL)
    a = m.anim('mort', 2.0, 'hold')
    haut = S(g, {'corps': (-24, 40, 0), 'tete': (-30, 0, 0), 'bras_d': (20, 0, 110), 'bras_g': (20, 0, -110), 'halo': (0, 0, 180)})
    fond = S(g, {'corps': (60, 140, 20), 'tete': (40, 0, 30), 'halo': (60, 0, 360), 'bras_d': (0, 0, 20), 'bras_g': (0, 0, -20)})
    P(a, [(0, g), (0.7, haut), (2.0, fond)], bones=ALL)
    hauteur(P, a, 'corps', [(0, 0), (0.7, 5), (2.0, -12)])
    P(a, [(0, {'corps': (1, 1, 1)}), (1.1, {'corps': (1, 1, 1)}), (2.0, {'corps': (0.2, 0.2, 0.2)})], 'scale', bones=['corps'])
