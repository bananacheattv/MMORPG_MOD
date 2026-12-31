# -*- coding: utf-8 -*-
"""Soufflet : automate-soufflet de la Forge des Profondeurs. Le grand soufflet qui attisait le foyer royal a garde son
travail : il trottine sur deux pattes d'acier, ses flancs de cuir plisses se gonflent et se vident, sa tuyere de bronze
lui sert de museau, deux poignees de bois battent dans son dos.

Attaques : souffle (gonfle puis crache un long cone de flammes), bourrasque (se vide d'un coup : une rafale qui repousse),
braises (leve la tuyere et mortier de trois braises qui laissent des flaques ardentes)."""
import entity_kit as ek
from entity_kit import stamp
from style import P_FER, P_BRAISE, P_BRONZE, P_CUIR, FER, FER_RIVE, ACIER, BRONZE, CUIR, BRAISE

KEY = 'soufflet'
TITLE = 'Soufflet'
CLS = 'Soufflet'
ENTITY_CLASS = 'SouffletEntity'
VISIBLE_BOX = (1.6, 1.8, 0)
VIEW_SCALE = 4.0
SHEET_SCALE = 2.7
GIF_SCALE = 2.7
NOMS = ('Soufflet', 'Bellows Automaton')
SONS = {
    'pas': (4, 'De petites pattes d’acier cliquettent', 'Small steel legs clatter'),
    'halete': (2, 'Le Soufflet halète', 'The Bellows wheezes'),
    'gonfle': (1, 'Le cuir se gonfle', 'Leather swells'),
    'flamme': (1, 'Un jet de flammes rugit', 'A jet of flame roars'),
    'rafale': (1, 'Une rafale jaillit', 'A gust bursts out'),
    'crache': (1, 'Des braises sont crachées', 'Embers are spat'),
    'braise': (2, 'Une braise éclate', 'An ember bursts'),
    'cri': (2, 'Le Soufflet couine', 'The Bellows squeaks'),
    'mort': (1, 'Le Soufflet rend son dernier souffle', 'The Bellows breathes its last'),
    'ambiance': (2, 'Un soufflet respire', 'A bellows breathes'),
}
FRAPPES = {'souffle': 0.8, 'bourrasque': 0.7, 'braises': 0.7}

C = {'K': P_FER[0], 'V': P_BRAISE[6], 'v': P_BRAISE[4], 'b': P_BRONZE[5], 'd': P_BRONZE[1], 'c': P_CUIR[1], 'C': P_CUIR[4]}
OEIL = stamp(['dbbd', 'bVvb', 'bvVb', 'dbbd'], C, glow='Vv')


def plis_cuir(f):
    """Soufflet : bandes horizontales (crete claire, creux sombre)."""
    if not f.side:
        return
    for y in range(f.h):
        col = (P_CUIR[4], P_CUIR[3], P_CUIR[1])[y % 3]
        for x in range(f.w):
            if (x + y) % 7:
                f.px(x, y, col)


PLIS = ek.Mat(P_CUIR, level=0.5, noise=0.1, scale=1.5, grad=0.1, up=0.2, decos=[plis_cuir])


def build():
    m = ek.Model(KEY, TITLE)
    m.bone('racine', (0, 0, 0))
    ba = m.bone('bassin', (0, 10, 1), 'racine')
    m.cube(ba, 'chassis', (-5, 9, -3), (10, 3, 8), FER_RIVE)
    for side, sx in (('d', 1), ('g', -1)):
        c = m.bone(f'cuisse_{side}', (5.5 * sx, 10, 1), ba)
        m.cube(c, f'hanche_{side}', (5.5 * sx - 1.5, 8.5, -0.5), (3, 3, 3), BRONZE, share='hanche')
        m.cube(c, f'femur_{side}', (5.5 * sx - 1, 4, 0), (2, 6, 2), ACIER, share='femur')
        t = m.bone(f'tibia_{side}', (5.5 * sx, 4, 1), c)
        m.cube(t, f'canon_{side}', (5.5 * sx - 1, 1, 0.5), (2, 4, 2), FER, share='canon')
        m.cube(t, f'pied_{side}', (5.5 * sx - 2, 0, -3), (4, 2, 6), FER_RIVE, share='pied')
    co = m.bone('corps', (0, 12, 1), ba)
    m.cube(co, 'planche_bas', (-8, 12, -6), (16, 2, 14), BRONZE)
    so = m.bone('soufflet', (0, 14, 1), co)
    m.cube(so, 'cuir', (-7, 14, -5), (14, 8, 13), PLIS)
    ha = m.bone('planche', (0, 22, -5), so)
    m.cube(ha, 'planche_haut', (-8, 22, -6), (16, 2, 15), BRONZE)
    m.cube(ha, 'clapet', (-3, 24, 0), (6, 1, 6), FER_RIVE)
    for side, sx in (('d', 1), ('g', -1)):
        p = m.bone(f'poignee_{side}', (5 * sx, 23, 8), ha)
        m.cube(p, f'bras_{side}', (5 * sx - 1, 22.5, 8), (2, 2, 7), FER, share='manche')
        m.cube(p, f'bois_{side}', (5 * sx - 1.5, 22, 14), (3, 3, 4), CUIR, share='bois')
    te = m.bone('tete', (0, 17, -6), co)
    m.cube(te, 'culasse', (-4, 13.5, -11), (8, 8, 6), FER_RIVE, deco={'east': [OEIL], 'west': [OEIL]})
    m.cube(te, 'oeil_d', (1, 21.5, -10), (3, 3, 2), FER, deco={'north': [OEIL]})
    m.cube(te, 'oeil_g', (-4, 21.5, -10), (3, 3, 2), FER, deco={'north': [OEIL]})
    m.cube(te, 'tuyere', (-2.5, 15, -16), (5, 5, 5), BRONZE)
    m.cube(te, 'bouche', (-3.5, 14, -18), (7, 7, 2), ACIER)
    m.cube(te, 'gueule', (-2, 15.5, -18.5), (4, 4, 1), BRAISE)
    return m


COLORS = {'racine': 0, 'bassin': 1, 'corps': 2, 'soufflet': 3, 'tete': 4, 'planche': 5}


def animations(m):
    M = ek.M
    L = 'linear'
    LEGS = ['cuisse_d', 'tibia_d', 'cuisse_g', 'tibia_g']
    ALL = ['bassin', 'corps', 'tete', 'planche', 'poignee_d', 'poignee_g'] + LEGS
    DOS = ('corps', 'tete', 'bassin')

    def S(base, d):
        out = dict(base)
        out.update(d)
        return out

    def P(a, frames, channel='rotation', interp=None, bones=None):
        if channel == 'rotation':
            frames = [(f[0], {k: ((-v[0], v[1], v[2]) if k in DOS else v) for k, v in f[1].items()}) + tuple(f[2:]) for f in frames]
        return ek.key_poses(a, frames, channel, interp, bones)

    def souffle_(a, keys):
        """keys = [(t, gonflement)] : le cuir s'etire en hauteur, la planche du dessus suit."""
        P(a, [(t, {'soufflet': (1.0 + (k - 1) * 0.15, k, 1.0 + (k - 1) * 0.15)}) for t, k in keys], 'scale', bones=['soufflet'])

    garde = {'corps': (0, 0, 0), 'cuisse_d': (-16, 0, 0), 'tibia_d': (30, 0, 0), 'cuisse_g': (-16, 0, 0), 'tibia_g': (30, 0, 0)}

    a = m.anim('repos', 2.4, 'loop')
    P(a, [(0, garde), (0.6, M(garde, {'tete': (-4, 10, 0), 'poignee_d': (8, 0, 0), 'poignee_g': (8, 0, 0)})), (1.2, garde),
          (1.8, M(garde, {'tete': (4, -10, 0), 'poignee_d': (8, 0, 0), 'poignee_g': (8, 0, 0)})), (2.4, garde)], 'rotation', 'catmullrom', bones=ALL)
    souffle_(a, [(0, 0.9), (0.6, 1.18), (1.2, 0.9), (1.8, 1.18), (2.4, 0.9)])

    a = m.anim('marche', 0.8, 'loop')
    p1 = {'corps': (6, 0, 5), 'tete': (-6, 0, -4), 'cuisse_d': (30, 0, 0), 'tibia_d': (10, 0, 0), 'cuisse_g': (-46, 0, 0), 'tibia_g': (56, 0, 0)}
    p2 = {'corps': (6, 0, -5), 'tete': (-6, 0, 4), 'cuisse_g': (30, 0, 0), 'tibia_g': (10, 0, 0), 'cuisse_d': (-46, 0, 0), 'tibia_d': (56, 0, 0)}
    P(a, [(0, p1), (0.4, p2), (0.8, p1)], bones=ALL)
    P(a, [(0, {'bassin': (0, 0, 0)}), (0.2, {'bassin': (0, 1.2, 0)}), (0.4, {'bassin': (0, 0, 0)}), (0.6, {'bassin': (0, 1.2, 0)}), (0.8, {'bassin': (0, 0, 0)})],
      'position', bones=['bassin'])
    souffle_(a, [(0, 0.95), (0.2, 1.12), (0.4, 0.95), (0.6, 1.12), (0.8, 0.95)])

    # souffle : inspire (gonfle), puis se vide lentement en crachant le feu
    a = m.anim('souffle', 2.0, 'once')
    inspire = S(garde, {'corps': (-18, 0, 0), 'tete': (-10, 0, 0), 'poignee_d': (30, 0, 0), 'poignee_g': (30, 0, 0)})
    crache = S(garde, {'corps': (16, 0, 0), 'tete': (-10, 0, 0), 'poignee_d': (-24, 0, 0), 'poignee_g': (-24, 0, 0),
                       'cuisse_d': (-30, 0, 8), 'tibia_d': (46, 0, 0), 'cuisse_g': (-30, 0, -8), 'tibia_g': (46, 0, 0)})
    P(a, [(0, garde), (0.65, inspire), (0.8, crache, L), (1.05, M(crache, {'tete': (0, 9, 0)})), (1.3, M(crache, {'tete': (0, -9, 0)})), (1.55, crache), (2.0, garde)],
      bones=ALL)
    souffle_(a, [(0, 1.0), (0.65, 1.55), (0.8, 1.3), (1.55, 0.55), (2.0, 1.0)])

    # bourrasque : gonfle a bloc puis s'aplatit d'un coup, le recul le fait glisser
    a = m.anim('bourrasque', 1.4, 'once')
    charge = S(garde, {'corps': (-22, 0, 0), 'poignee_d': (38, 0, 0), 'poignee_g': (38, 0, 0), 'cuisse_d': (-34, 0, 0), 'tibia_d': (54, 0, 0),
                       'cuisse_g': (-34, 0, 0), 'tibia_g': (54, 0, 0)})
    bang = S(garde, {'corps': (24, 0, 0), 'tete': (-16, 0, 0), 'poignee_d': (-38, 0, 0), 'poignee_g': (-38, 0, 0)})
    P(a, [(0, garde), (0.55, charge), (0.7, bang, L), (0.95, M(bang, {'corps': (-30, 0, 0)})), (1.4, garde)], bones=ALL)
    P(a, [(0, {'bassin': (0, 0, 0)}), (0.55, {'bassin': (0, -2, 0)}), (0.7, {'bassin': (0, 1, 3)}, L), (1.0, {'bassin': (0, 0, 2)}), (1.4, {'bassin': (0, 0, 0)})],
      'position', bones=['bassin'])
    souffle_(a, [(0, 1.0), (0.55, 1.65), (0.7, 0.45), (1.0, 0.6), (1.4, 1.0)])

    # braises : tuyere vers le ciel, trois hoquets
    a = m.anim('braises', 1.6, 'once')
    leve = S(garde, {'corps': (-26, 0, 0), 'tete': (-30, 0, 0), 'cuisse_d': (-34, 0, 0), 'tibia_d': (50, 0, 0)})
    hoq = M(leve, {'corps': (10, 0, 0), 'poignee_d': (-30, 0, 0), 'poignee_g': (-30, 0, 0)})
    P(a, [(0, garde), (0.5, leve), (0.7, hoq, L), (0.82, leve), (0.9, hoq, L), (1.02, leve), (1.1, hoq, L), (1.25, leve), (1.6, garde)], bones=ALL)
    souffle_(a, [(0, 1.0), (0.5, 1.5), (0.7, 1.1), (0.82, 1.3), (0.9, 0.9), (1.02, 1.05), (1.1, 0.65), (1.6, 1.0)])

    a = m.anim('degats', 0.5, 'once')
    P(a, [(0, garde), (0.07, M(garde, {'corps': (-18, 8, 6), 'tete': (-14, -10, 0)}), L), (0.22, M(garde, {'corps': (8, -4, -3)})), (0.5, garde)], bones=ALL)
    souffle_(a, [(0, 1.0), (0.07, 0.7), (0.25, 1.15), (0.5, 1.0)])

    # mort : une derniere quinte, puis tout se degonfle et il s'affaisse sur le flanc
    a = m.anim('mort', 2.4, 'hold')
    affale = S(garde, {'corps': (8, 0, 34), 'tete': (30, 20, 16), 'cuisse_d': (-70, 0, 20), 'tibia_d': (100, 0, 0), 'cuisse_g': (30, 0, -34),
                       'tibia_g': (20, 0, 0), 'poignee_d': (-36, 0, 0), 'poignee_g': (-46, 0, 0), 'planche': (0, 0, 8)})
    P(a, [(0, garde), (0.4, M(garde, {'corps': (-24, 0, 0), 'tete': (-22, 0, 0)})), (0.55, M(garde, {'corps': (14, 0, 0)})), (0.75, M(garde, {'corps': (-14, 0, 0)})),
          (1.4, affale, L), (2.4, affale)], bones=ALL)
    P(a, [(0, {'bassin': (0, 0, 0)}), (0.75, {'bassin': (0, 0, 0)}), (1.4, {'bassin': (0, -6, 0)}, L), (2.4, {'bassin': (0, -6, 0)})], 'position', bones=['bassin'])
    souffle_(a, [(0, 1.0), (0.4, 1.6), (0.55, 0.8), (0.75, 1.25), (1.4, 0.35), (2.4, 0.35)])
