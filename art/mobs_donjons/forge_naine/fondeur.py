# -*- coding: utf-8 -*-
"""Fondeur : scorie en fusion de la Forge des Profondeurs. La derniere coulee n'a jamais ete moulee : elle s'est dressee.
Un torse de fonte brute ou la lave affleure, une croute de basalte sur les epaules, un creuset renverse en guise de
heaume, deux longs bras coulants dont l'un porte une louche a fonte ; pas de jambes, une trainee de metal en fusion.

Attaques : louche (balaie devant lui une nappe de fonte), coulee (verse le creuset : une riviere ardente file au sol),
irruption (s'enfonce puis explose en gerbe : anneau de feu et flaques)."""
import entity_kit as ek
from entity_kit import stamp
from style import P_FER, P_BRAISE, P_BRONZE, FER, FER_RIVE, ACIER, BRONZE, BASALTE, BRAISE

KEY = 'fondeur'
TITLE = 'Fondeur'
CLS = 'Fondeur'
ENTITY_CLASS = 'FondeurEntity'
VISIBLE_BOX = (1.6, 2.2, 0)
VIEW_SCALE = 3.8
SHEET_SCALE = 2.6
GIF_SCALE = 2.6
NOMS = ('Fondeur', 'Slag Smelter')
SONS = {
    'glisse': (4, 'Du métal en fusion glisse', 'Molten metal slides'),
    'bouillonne': (2, 'Le Fondeur bouillonne', 'The Smelter bubbles'),
    'louche': (1, 'Une louche de fonte balaie', 'A ladle of iron sweeps'),
    'verse': (1, 'La fonte se déverse', 'Molten iron pours'),
    'enfonce': (1, 'Le Fondeur s’enfonce', 'The Smelter sinks'),
    'irruption': (1, 'La fonte explose', 'Molten iron erupts'),
    'brule': (2, 'La fonte grésille', 'Molten iron sizzles'),
    'cri': (2, 'Le Fondeur gronde', 'The Smelter groans'),
    'mort': (1, 'Le Fondeur se fige', 'The Smelter hardens'),
    'ambiance': (2, 'La lave clapote', 'Lava laps'),
}
FRAPPES = {'louche': 0.7, 'coulee': 0.9, 'irruption': 1.3}

C = {'K': P_BRAISE[0], 'V': P_BRAISE[6], 'v': P_BRAISE[5], 'b': P_BRONZE[5]}
FACE = stamp(['KKK..KKK', 'KVVKKVVK', '.KvKKvK.', '........', 'KvVVVVvK', '.KKvvKK.'], C, glow='Vv')


def coulures(f):
    """Fonte qui degouline : filets lumineux depuis le haut, plus denses vers le bas."""
    r = f.rng
    if not f.side:
        return
    for x in range(f.w):
        if r.random() < 0.45:
            for y in range(r.randrange(1, max(2, f.h))):
                f.px(x, y, P_BRAISE[5 if y < 2 else 4 if r.random() < 0.6 else 3], glow=True)


FONTE = ek.Mat(P_BRAISE, level=0.45, noise=0.55, scale=2.0, grad=-0.3, glow=True, decos=[ek.blotches(5.0, (P_FER[1], P_FER[2]), (1, 1.8))])
CROUTE = ek.Mat(BASALTE.pal, level=0.55, noise=0.25, scale=2.0, grad=0.3, up=0.2, rim=0.12, decos=[coulures])


def build():
    m = ek.Model(KEY, TITLE)
    m.bone('racine', (0, 0, 0))
    fl = m.bone('flaque', (0, 0, 0), 'racine')
    m.cube(fl, 'nappe', (-10, 0, -9), (20, 1, 20), FONTE)
    m.cube(fl, 'trainee', (-6, 0, 10), (12, 1, 6), CROUTE)
    ba = m.bone('bassin', (0, 3, 0), 'racine')
    m.cube(ba, 'pied', (-8, 1, -7), (16, 5, 14), FONTE)
    m.cube(ba, 'taille', (-6, 6, -5), (12, 7, 11), CROUTE)
    co = m.bone('corps', (0, 13, 0), ba)
    m.cube(co, 'torse', (-8, 13, -6), (16, 12, 12), FONTE)
    m.cube(co, 'plastron', (-6, 15, -7), (12, 7, 1), CROUTE, rot=(0, 0, 4), origin=(0, 18, -7))
    m.cube(co, 'croute_d', (3, 22, -7), (10, 6, 13), CROUTE)
    m.cube(co, 'croute_g', (-13, 21, -6), (9, 7, 12), CROUTE)
    m.cube(co, 'roc', (-8, 27, 0), (5, 4, 5), CROUTE, rot=(0, 20, 15), origin=(-5, 29, 2))
    m.cube(co, 'dos', (-6, 17, 6), (12, 9, 3), CROUTE)
    te = m.bone('tete', (0, 25, -2), co)
    m.cube(te, 'visage', (-4, 24, -8), (8, 8, 8), FONTE, deco={'north': [FACE]})
    m.cube(te, 'creuset', (-5, 30, -9), (10, 5, 10), FER_RIVE)
    m.cube(te, 'levre', (-6, 30, -10), (12, 2, 2), ACIER)
    m.cube(te, 'fond', (-4, 35, -8), (8, 1, 8), FER)
    for side, sx in (('d', 1), ('g', -1)):
        b = m.bone(f'bras_{side}', (10.5 * sx, 23, 0), co)
        m.cube(b, f'humerus_{side}', (10.5 * sx - 2.5, 15, -2.5), (5, 9, 5), FONTE, share=None)
        ab = m.bone(f'avant_bras_{side}', (10.5 * sx, 15, 0), b)
        m.cube(ab, f'radius_{side}', (10.5 * sx - 3, 6, -3), (6, 10, 6), CROUTE, share='radius')
        mn = m.bone(f'main_{side}', (10.5 * sx, 6, 0), ab)
        m.cube(mn, f'goutte_{side}', (10.5 * sx - 2, 2, -2), (4, 5, 4), FONTE, share='goutte')
        if side == 'd':
            m.cube(mn, 'manche', (9.5, 3, -13), (2, 2, 12), FER)
            m.cube(mn, 'louche', (6.5, 1, -20), (8, 6, 8), FER_RIVE)
            m.cube(mn, 'fonte_louche', (7.5, 6.5, -19), (6, 1, 6), BRAISE)
    return m


COLORS = {'racine': 0, 'bassin': 1, 'corps': 2, 'tete': 3, 'bras_d': 4, 'main_d': 5, 'bras_g': 6, 'flaque': 7}


def animations(m):
    M = ek.M
    L = 'linear'
    ALL = ['bassin', 'corps', 'tete', 'bras_d', 'avant_bras_d', 'main_d', 'bras_g', 'avant_bras_g', 'main_g']
    DOS = ('corps', 'tete', 'bassin')

    def S(base, d):
        out = dict(base)
        out.update(d)
        return out

    def P(a, frames, channel='rotation', interp=None, bones=None):
        if channel == 'rotation':
            frames = [(f[0], {k: ((-v[0], v[1], v[2]) if k in DOS else v) for k, v in f[1].items()}) + tuple(f[2:]) for f in frames]
        return ek.key_poses(a, frames, channel, interp, bones)

    def E(a, bone, keys):
        P(a, [(t, {bone: v}) for t, v in keys], 'scale', bones=[bone])

    def Y(a, keys):
        P(a, [(t, {'bassin': (0, y, 0)}) for t, y in keys], 'position', bones=['bassin'])

    garde = {'corps': (8, 0, 0), 'tete': (-6, 0, 0), 'bras_d': (14, 0, 16), 'avant_bras_d': (26, 0, -6), 'bras_g': (14, 0, -16), 'avant_bras_g': (20, 0, 6)}

    a = m.anim('repos', 3.2, 'loop')
    P(a, [(0, garde), (0.8, M(garde, {'corps': (-3, 4, 3), 'tete': (2, 8, 0)})), (1.6, garde), (2.4, M(garde, {'corps': (-3, -4, -3), 'tete': (2, -8, 0)})),
          (3.2, garde)], 'rotation', 'catmullrom', bones=ALL)
    E(a, 'corps', [(0, (1, 1, 1)), (0.8, (1.04, 0.96, 1.04)), (1.6, (0.98, 1.04, 0.98)), (2.4, (1.04, 0.96, 1.04)), (3.2, (1, 1, 1))])

    a = m.anim('marche', 1.4, 'loop')
    p1 = S(garde, {'corps': (18, 9, 6), 'bras_d': (34, 0, 16), 'bras_g': (-8, 0, -16)})
    p2 = S(garde, {'corps': (18, -9, -6), 'bras_d': (-8, 0, 16), 'bras_g': (34, 0, -16)})
    P(a, [(0, p1), (0.7, p2), (1.4, p1)], bones=ALL)
    E(a, 'flaque', [(0, (1, 1, 1)), (0.35, (0.9, 1, 1.15)), (0.7, (1.08, 1, 0.94)), (1.05, (0.9, 1, 1.15)), (1.4, (1, 1, 1))])
    Y(a, [(0, 0), (0.35, -1.5), (0.7, 0), (1.05, -1.5), (1.4, 0)])

    a = m.anim('louche', 1.4, 'once')
    arme = S(garde, {'corps': (2, -48, 0), 'tete': (-4, 40, 0), 'bras_d': (60, 0, 72), 'avant_bras_d': (20, 0, 0), 'bras_g': (40, 0, -20)})
    balaie = S(garde, {'corps': (24, 40, 0), 'tete': (-10, -32, 0), 'bras_d': (56, 0, -30), 'avant_bras_d': (10, 0, 0), 'bras_g': (-10, 0, -30)})
    P(a, [(0, garde), (0.45, arme), (0.58, M(arme, {'corps': (0, -5, 0)})), (0.7, S(balaie, {'corps': (20, 6, 0), 'bras_d': (64, 0, 24)}), L), (0.82, balaie, L),
          (1.05, balaie), (1.4, garde)], bones=ALL)

    a = m.anim('coulee', 1.9, 'once')
    cabre = S(garde, {'corps': (-18, 0, 0), 'tete': (-16, 0, 0), 'bras_d': (40, 0, 50), 'bras_g': (40, 0, -50)})
    verse = S(garde, {'corps': (38, 0, 0), 'tete': (40, 0, 0), 'bras_d': (-20, 0, 40), 'bras_g': (-20, 0, -40)})
    P(a, [(0, garde), (0.6, cabre), (0.78, cabre), (0.9, verse, L), (1.5, M(verse, {'corps': (4, 0, 0)})), (1.9, garde)], bones=ALL)
    Y(a, [(0, 0), (0.6, 1.5), (0.9, -2), (1.5, -2), (1.9, 0)])

    # irruption : fond dans sa flaque (intouchable a l'oeil), puis rejaillit bras ouverts
    a = m.anim('irruption', 2.2, 'once')
    boule = S(garde, {'corps': (30, 0, 0), 'bras_d': (70, 0, -10), 'bras_g': (70, 0, 10)})
    jaillit = S(garde, {'corps': (-22, 0, 0), 'tete': (-26, 0, 0), 'bras_d': (60, 0, 110), 'bras_g': (60, 0, -110), 'avant_bras_d': (10, 0, 0)})
    P(a, [(0, garde), (0.3, boule), (1.15, boule), (1.3, jaillit, L), (1.75, jaillit), (2.2, garde)], bones=ALL)
    Y(a, [(0, 0), (0.3, -2), (0.8, -26), (1.15, -26), (1.3, 4), (1.5, 0), (2.2, 0)])
    E(a, 'bassin', [(0, (1, 1, 1)), (0.3, (1.15, 0.8, 1.15)), (0.8, (0.6, 0.3, 0.6)), (1.15, (0.6, 0.3, 0.6)), (1.3, (1.1, 1.25, 1.1)), (1.55, (1, 1, 1)), (2.2, (1, 1, 1))])
    E(a, 'flaque', [(0, (1, 1, 1)), (0.8, (1.35, 1, 1.35)), (1.15, (1.5, 1, 1.5)), (1.45, (1, 1, 1)), (2.2, (1, 1, 1))])

    a = m.anim('degats', 0.5, 'once')
    P(a, [(0, garde), (0.07, M(garde, {'corps': (-20, 8, 6), 'tete': (-14, -12, 6), 'bras_d': (-20, 0, 18), 'bras_g': (-20, 0, -18)}), L),
          (0.25, M(garde, {'corps': (10, -5, -3)})), (0.5, garde)], bones=ALL)
    E(a, 'corps', [(0, (1, 1, 1)), (0.07, (1.12, 0.88, 1.12)), (0.25, (0.96, 1.06, 0.96)), (0.5, (1, 1, 1))])

    a = m.anim('mort', 2.6, 'hold')
    fige = S(garde, {'corps': (40, 0, 14), 'tete': (44, 20, 24), 'bras_d': (30, 0, 46), 'bras_g': (50, 0, -46), 'avant_bras_d': (0, 0, 0)})
    P(a, [(0, garde), (0.5, M(garde, {'corps': (-24, 0, 0), 'tete': (-30, 0, 0), 'bras_d': (110, 0, 20), 'bras_g': (110, 0, -20)})), (1.6, fige), (2.6, fige)],
      bones=ALL)
    Y(a, [(0, 0), (0.5, 2), (1.6, -11), (2.6, -13)])
    E(a, 'corps', [(0, (1, 1, 1)), (1.6, (1.1, 0.7, 1.1)), (2.6, (1.2, 0.6, 1.2))])
    E(a, 'flaque', [(0, (1, 1, 1)), (1.6, (1.4, 1, 1.4)), (2.6, (1.5, 1, 1.5))])
