# -*- coding: utf-8 -*-
"""Runegarde : spectre nain de la Forge des Profondeurs. Le dernier gardien des runes n'a pas fui : mort a son poste, il
veille encore. Court et large, il flotte au-dessus du sol : heaume de guerre a ailettes, longue barbe tressee a bagues de
bronze, plastron grave de runes bleues, grande hache runique a deux mains ; sous la cuirasse, une brume de braise bleue.

Attaques : taille (large coup de hache), rune (trace une rune sous l'ennemi qui explose), serment (plante la hache : un
cercle de runes le soigne et soigne les siens, et brule les intrus)."""
import entity_kit as ek
from entity_kit import stamp, pal
from style import P_FER, P_BRONZE, FER, FER_RIVE, ACIER, BRONZE, CUIR

KEY = 'runegarde'
TITLE = 'Runegarde'
CLS = 'Runegarde'
ENTITY_CLASS = 'RunegardeEntity'
VISIBLE_BOX = (1.6, 2.2, 0)
VIEW_SCALE = 3.8
SHEET_SCALE = 2.6
GIF_SCALE = 2.6
NOMS = ('Runegarde', 'Rune Warden')
SONS = {
    'flotte': (4, 'Une armure flotte en tintant', 'Floating armor chimes'),
    'murmure': (2, 'La Runegarde murmure', 'The Rune Warden murmurs'),
    'taille': (1, 'La hache runique fend l’air', 'The rune axe cleaves'),
    'trace': (1, 'Une rune se trace', 'A rune is drawn'),
    'rune': (1, 'La rune explose', 'The rune explodes'),
    'serment': (1, 'Le serment résonne', 'The oath resounds'),
    'cri': (2, 'La Runegarde gronde', 'The Rune Warden grunts'),
    'mort': (1, 'La Runegarde s’éteint', 'The Rune Warden fades'),
    'ambiance': (2, 'Des voix naines chuchotent', 'Dwarven voices whisper'),
}
FRAPPES = {'taille': 0.7, 'rune': 0.8, 'serment': 0.9}

P_SPECTRE = pal('#0a1830', '#123058', '#1c5084', '#2c7ab4', '#50a8dc', '#8cd4f8', '#e0f8ff')
P_BARBE = pal('#3a4650', '#56646e', '#78868e', '#9aa8ae', '#bcc8cc', '#dde6e8')
C = {'K': P_FER[0], 'V': P_SPECTRE[6], 'v': P_SPECTRE[4], 'r': P_SPECTRE[3], 'b': P_BRONZE[5]}
YEUX = stamp(['KKKKKKKK', 'KVvKKvVK', 'KKKKKKKK'], C, glow='Vvr')
RUNE = stamp(['r..r..r', '.r.V.r.', '..rVr..', '...V...', '..rVr..', '.r.V.r.', '...r...'], C, glow='Vvr')
RUNE_PETITE = stamp(['V.V', '.v.', 'V.V'], C, glow='Vv')


def brume(f):
    """Brume d'ame effilochee vers le bas."""
    r = f.rng
    if not f.side:
        if f.name == 'down':
            for x in range(f.w):
                for y in range(f.h):
                    if r.random() < 0.6:
                        f.clear(x, y)
        return
    for x in range(f.w):
        for y in range(f.h):
            if r.random() < 0.7 * (y + 1) / f.h:
                f.clear(x, y)


BRUME = ek.Mat(P_SPECTRE, level=0.55, noise=0.3, scale=1.5, grad=0.5, glow=True, decos=[brume])
BARBE = ek.Mat(P_BARBE, level=0.55, noise=0.25, scale=(1, 4), grad=0.2, up=0.2, rim=0.1)
LAME = ek.Mat(ACIER.pal, level=0.6, noise=0.1, scale=2.0, grad=0.2, up=0.2, rim=0.25)


def build():
    m = ek.Model(KEY, TITLE)
    m.bone('racine', (0, 0, 0))
    ba = m.bone('bassin', (0, 11, 0), 'racine')
    m.cube(ba, 'brume', (-6, 2, -4), (12, 8, 8), BRUME)
    m.cube(ba, 'brume_bas', (-3, 0, -2), (6, 5, 4), BRUME)
    m.cube(ba, 'faulds', (-7, 9, -5), (14, 4, 10), FER_RIVE)
    m.cube(ba, 'pan', (-3, 4, -5.5), (6, 7, 1), CUIR, deco={'north': [RUNE_PETITE]})
    co = m.bone('corps', (0, 13, 0), ba)
    m.cube(co, 'plastron', (-8, 13, -5), (16, 11, 10), FER, deco={'north': [RUNE]})
    m.cube(co, 'collier', (-9, 23, -6), (18, 2, 12), BRONZE)
    te = m.bone('tete', (0, 25, -1), co)
    m.cube(te, 'heaume', (-5, 25, -6), (10, 9, 10), FER_RIVE, deco={'north': [YEUX]})
    m.cube(te, 'bandeau', (-5.5, 30, -6.5), (11, 2, 11), BRONZE)
    m.cube(te, 'nasal', (-1, 25, -7), (2, 6, 1), BRONZE)
    for side, sx in (('d', 1), ('g', -1)):
        m.cube(te, f'aile_{side}', (5.5 * sx - 0.5, 29, -3), (1, 8, 5), BRONZE, share='aile', rot=(-20, 0, -24 * sx), origin=(5.5 * sx, 29, 0))
    bb = m.bone('barbe', (0, 26, -6), te)
    m.cube(bb, 'barbe_haut', (-5, 19, -8), (10, 7, 2), BARBE)
    for side, sx in (('d', 1), ('g', -1)):
        m.cube(bb, f'tresse_{side}', (3 * sx - 1.5, 12, -8.5), (3, 8, 2), BARBE, share='tresse')
        m.cube(bb, f'bague_{side}', (3 * sx - 2, 13, -9), (4, 2, 3), BRONZE, share='bague')
    for side, sx in (('d', 1), ('g', -1)):
        b = m.bone(f'bras_{side}', (10 * sx, 23, 0), co)
        m.cube(b, f'epaule_{side}', (10.5 * sx - 3.5, 20, -4), (7, 6, 8), BRONZE, share='epaule', deco={'north': [RUNE_PETITE]})
        m.cube(b, f'humerus_{side}', (10.5 * sx - 2, 15, -2), (4, 6, 4), FER, share='humerus')
        ab = m.bone(f'avant_bras_{side}', (10.5 * sx, 15, 0), b)
        m.cube(ab, f'gant_{side}', (10.5 * sx - 2.5, 8, -2.5), (5, 8, 5), FER_RIVE, share='gant')
    mn = m.bone('hache', (10.5, 9, 0), 'avant_bras_d')
    m.cube(mn, 'manche', (9.5, 8, -16), (2, 2, 26), CUIR)
    m.cube(mn, 'pommeau', (9, 7.5, 10), (3, 3, 3), BRONZE)
    m.cube(mn, 'tete_hache', (9, 7, -18), (3, 4, 5), BRONZE)
    m.cube(mn, 'lame_haut', (10, 11, -21), (1, 7, 10), LAME, deco={'east': [RUNE], 'west': [RUNE]})
    m.cube(mn, 'lame_bas', (10, 1, -20), (1, 6, 8), LAME, deco={'east': [RUNE_PETITE], 'west': [RUNE_PETITE]})
    return m


COLORS = {'racine': 0, 'bassin': 1, 'corps': 2, 'tete': 3, 'bras_d': 4, 'hache': 5, 'bras_g': 6, 'barbe': 7}


def animations(m):
    M = ek.M
    L = 'linear'
    ALL = ['bassin', 'corps', 'tete', 'barbe', 'bras_d', 'avant_bras_d', 'hache', 'bras_g', 'avant_bras_g']
    DOS = ('corps', 'tete', 'bassin')

    def S(base, d):
        out = dict(base)
        out.update(d)
        return out

    def P(a, frames, channel='rotation', interp=None, bones=None):
        if channel == 'rotation':
            frames = [(f[0], {k: ((-v[0], v[1], v[2]) if k in DOS else v) for k, v in f[1].items()}) + tuple(f[2:]) for f in frames]
        return ek.key_poses(a, frames, channel, interp, bones)

    def Y(a, keys):
        P(a, [(t, {'bassin': (0, y, 0)}) for t, y in keys], 'position', bones=['bassin'])

    garde = {'corps': (4, -12, 0), 'tete': (0, 10, 0), 'bras_d': (24, 0, 14), 'avant_bras_d': (38, 0, -8), 'bras_g': (20, 0, -12), 'avant_bras_g': (40, 0, 16)}

    a = m.anim('repos', 3.0, 'loop')
    P(a, [(0, garde), (0.75, M(garde, {'barbe': (6, 0, 0), 'tete': (2, 10, 0)})), (1.5, garde), (2.25, M(garde, {'barbe': (4, 0, 0), 'tete': (2, -16, 0)})),
          (3.0, garde)], 'rotation', 'catmullrom', bones=ALL)
    Y(a, [(0, 2), (0.75, 3.5), (1.5, 2), (2.25, 3.5), (3.0, 2)])

    a = m.anim('marche', 1.6, 'loop')
    p1 = S(garde, {'corps': (16, -6, 4), 'barbe': (18, 0, 6), 'bras_g': (30, 0, -16)})
    p2 = S(garde, {'corps': (16, -18, -4), 'barbe': (18, 0, -6), 'bras_g': (6, 0, -16)})
    P(a, [(0, p1), (0.8, p2), (1.6, p1)], bones=ALL)
    Y(a, [(0, 2), (0.4, 3.5), (0.8, 2), (1.2, 3.5), (1.6, 2)])

    a = m.anim('taille', 1.5, 'once')
    arme = S(garde, {'corps': (-4, -60, 0), 'tete': (0, 52, 0), 'bras_d': (80, 0, 70), 'avant_bras_d': (20, 0, 0), 'bras_g': (80, 0, 30), 'barbe': (-6, 0, 10)})
    fauche = S(garde, {'corps': (20, 46, 0), 'tete': (-8, -38, 0), 'bras_d': (70, 0, -34), 'avant_bras_d': (10, 0, 0), 'bras_g': (60, 0, -50),
                       'barbe': (10, 0, -16)})
    P(a, [(0, garde), (0.45, arme), (0.6, M(arme, {'corps': (0, -5, 0)})), (0.7, S(fauche, {'corps': (16, 0, 0), 'bras_d': (80, 0, 16)}), L), (0.82, fauche, L),
          (1.1, fauche), (1.5, garde)], bones=ALL)
    Y(a, [(0, 2), (0.45, 4), (0.7, 0.5), (1.1, 1), (1.5, 2)])

    a = m.anim('rune', 1.6, 'once')
    trace = S(garde, {'corps': (0, 14, 0), 'bras_g': (110, 0, -20), 'avant_bras_g': (10, 0, 0), 'tete': (-8, 0, 0)})
    t2 = M(trace, {'bras_g': (0, 0, 30)})
    t3 = M(trace, {'bras_g': (-30, 0, 6)})
    serre = S(trace, {'corps': (16, 8, 0), 'bras_g': (60, 0, -6), 'avant_bras_g': (80, 0, 0), 'tete': (8, 0, 0)})
    P(a, [(0, garde), (0.3, trace), (0.45, t2), (0.62, t3), (0.8, serre, L), (1.2, serre), (1.6, garde)], bones=ALL)
    Y(a, [(0, 2), (0.3, 5), (0.62, 5.5), (0.8, 2), (1.6, 2)])

    a = m.anim('serment', 2.0, 'once')
    leve = S(garde, {'corps': (-14, 0, 0), 'tete': (-18, 0, 0), 'bras_d': (160, 0, 6), 'avant_bras_d': (30, 0, 0), 'hache': (60, 0, 0),
                     'bras_g': (160, 0, -6), 'avant_bras_g': (30, 0, 0), 'barbe': (-12, 0, 0)})
    plante = S(garde, {'corps': (26, 0, 0), 'tete': (14, 0, 0), 'bras_d': (60, 0, -14), 'avant_bras_d': (20, 0, 0), 'hache': (-86, 0, 0),
                       'bras_g': (60, 0, 14), 'avant_bras_g': (20, 0, 0), 'barbe': (14, 0, 0)})
    P(a, [(0, garde), (0.6, leve), (0.76, leve), (0.9, plante, L), (1.6, M(plante, {'tete': (-6, 0, 0)})), (2.0, garde)], bones=ALL)
    Y(a, [(0, 2), (0.6, 7), (0.76, 7), (0.9, -1.5), (1.6, -1.5), (2.0, 2)])

    a = m.anim('degats', 0.5, 'once')
    P(a, [(0, garde), (0.07, M(garde, {'corps': (-18, 10, 6), 'tete': (-14, -14, 0), 'barbe': (-18, 0, 8), 'bras_d': (-14, 0, 12)}), L),
          (0.25, M(garde, {'corps': (8, -4, -2)})), (0.5, garde)], bones=ALL)
    Y(a, [(0, 2), (0.07, 4), (0.5, 2)])

    a = m.anim('mort', 2.6, 'hold')
    leve2 = S(garde, {'corps': (-20, 0, 0), 'tete': (-30, 0, 0), 'bras_d': (30, 0, 60), 'bras_g': (30, 0, -60), 'barbe': (-20, 0, 0)})
    tombe = S(garde, {'corps': (50, 10, 14), 'tete': (30, 20, 24), 'bras_d': (20, 0, 40), 'bras_g': (60, 0, -30), 'hache': (-50, 30, 0), 'barbe': (30, 0, 14)})
    P(a, [(0, garde), (0.8, leve2), (1.2, leve2), (1.8, tombe, L), (2.6, tombe)], bones=ALL)
    Y(a, [(0, 2), (0.8, 8), (1.2, 8.5), (1.8, -7), (2.6, -8)])
