# -*- coding: utf-8 -*-
"""Chauvelame : chauve-souris d'amethyste de la Mine. Elle niche au plafond des salles de geodes et se nourrit de la
vibration des cristaux : des eclats ont pousse dans sa peau, le long du bord d'attaque de ses ailes (les « lames ») et au
bout de ses oreilles, qui resonnent quand elle crie. Fourrure violet-noir, collerette plus claire, grandes ailes de cuir
nervurees au bord festonne entre les doigts, museau a feuille nasale, crocs de quartz, yeux d'amethyste.

Attaques : piqué (remonte, replie les ailes en fleche, fond sur la cible et mord), cri de resonance (deploie les ailes,
gonfle la poitrine et hurle : une onde circulaire qui blesse et etourdit, les oreilles vibrent), lames (balaie l'air de
ses ailes et en detache deux eclats en croissant qui tournoient vers la cible)."""
import math

import entity_kit as ek
from style import (C, GLOW, AME, QUARTZ, FOURRURE, FOURRURE_CLAIRE, PEAU, OREILLE, CROC, TETE_CHAUVE, membrane)
from entity_kit import stamp

KEY = 'chauvelame'
TITLE = 'Chauvelame'
CLS = 'Chauvelame'
ENTITY_CLASS = 'ChauvelameEntity'
VISIBLE_BOX = (1.2, 0.9, 0)
VIEW_SCALE = 3.6
SHEET_SCALE = 2.6
GIF_SCALE = 2.6
NOMS = ('Chauvelame', 'Bladewing')
SONS = {
    'aile': (3, 'Des ailes de cuir battent', 'Leathery wings flap'),
    'piaille': (2, 'La Chauvelame piaille', 'Bladewing squeaks'),
    'pique': (1, 'La Chauvelame pique', 'Bladewing dives'),
    'morsure': (2, 'La Chauvelame mord', 'Bladewing bites'),
    'inspire': (1, 'La Chauvelame gonfle sa poitrine', 'Bladewing draws breath'),
    'resonance': (1, 'Un cri de résonance', 'A resonant shriek'),
    'lames': (1, 'Des lames de cristal fendent l\'air', 'Crystal blades slice the air'),
    'lame': (2, 'Une lame de cristal se brise', 'A crystal blade shatters'),
    'cri': (2, 'La Chauvelame crie', 'Bladewing screeches'),
    'mort': (1, 'La Chauvelame s\'écrase', 'Bladewing crashes down'),
    'ambiance': (2, 'Des cristaux tintent au loin', 'Crystals chime in the distance'),
}
FRAPPES = {'pique': 0.62, 'cri': 0.9, 'lames': 0.65}

Y = 8                                                              # vol : les pattes pendantes ne passent pas sous les pieds
AILES = ['aile_d', 'avant_aile_d', 'main_d', 'aile_g', 'avant_aile_g', 'main_g']
OREILLES = ['oreille_d', 'oreille_g']
JAMBES = ['jambe_d', 'jambe_g']
# contour de l'aile droite vu de dessus (|x|, z) : bord d'attaque devant (z < 0), festons entre les pointes des doigts
WRIST = (22.0, -2.0)
DOIGTS = [(5.0, 15), (35.0, 15), (68.0, 13)]                        # (angle vers l'arriere en degres, longueur)
TIPS = [(WRIST[0] + l * math.cos(math.radians(a)), WRIST[1] + l * math.sin(math.radians(a))) for a, l in DOIGTS]


def _scallop(p, q, depth):
    """Feston entre deux points : arc creuse vers le corps (vers le poignet)."""
    out = []
    for k in range(1, 6):
        t = k / 6
        x, z = p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t
        dx, dz = WRIST[0] - x, WRIST[1] - z
        n = math.hypot(dx, dz) or 1.0
        s = depth * math.sin(math.pi * t)
        out.append((x + dx / n * s, z + dz / n * s))
    return out


PLAN = ([(4.0, -1.0), (12.0, -2.2), WRIST, (TIPS[0][0], TIPS[0][1] - 1.0), TIPS[0]] + _scallop(TIPS[0], TIPS[1], 3.6) + [TIPS[1]]
        + _scallop(TIPS[1], TIPS[2], 3.2) + [TIPS[2]] + _scallop(TIPS[2], (4.5, 8.5), 3.0) + [(4.5, 8.5)])


def plan_shape(ax, z):
    inside = False
    n = len(PLAN)
    best = 99.0
    for k in range(n):
        (x1, z1), (x2, z2) = PLAN[k], PLAN[(k + 1) % n]
        if (z1 > z) != (z2 > z) and ax < x1 + (z - z1) * (x2 - x1) / (z2 - z1):
            inside = not inside
        vx, vz = x2 - x1, z2 - z1
        t = max(0.0, min(1.0, ((ax - x1) * vx + (z - z1) * vz) / (vx * vx + vz * vz or 1.0)))
        best = min(best, math.hypot(ax - x1 - vx * t, z - z1 - vz * t))
    return inside, best


MEMB = membrane(plan_shape)
YEUX = stamp(['AAA..AAA', 'Aaa..aaA', '.k....k.'], C, glow=GLOW, ay='t', dy=1)


def build():
    m = ek.Model(KEY, TITLE)
    m.bone('racine', (0, 0, 0))
    co = m.bone('corps', (0, 14 + Y, 0), 'racine')
    # corps : torse, collerette plus claire, ventre, eclats d'amethyste sur le dos
    m.cube(co, 'torse', (-4.5, 10 + Y, -5), (9, 8, 12), FOURRURE)
    m.cube(co, 'collerette', (-5, 10.5 + Y, -6.5), (10, 8, 4), FOURRURE_CLAIRE)
    m.cube(co, 'croupe', (-3.5, 10.5 + Y, 7), (7, 6, 3), FOURRURE)
    for i, (x, z, h, rx, rz) in enumerate(((-1, -2, 5, 18, -14), (1.5, 1, 4, 24, 16), (-0.5, 3.5, 3, 30, -8))):
        m.cube(co, f'eclat_dos_{i}', (x - 1, 17.5 + Y, z - 1), (2, h, 2), AME, rot=(rx, 0, rz), origin=(x, 17.5 + Y, z))
    # tete : crane, museau a feuille nasale, yeux, crocs, machoire ; grandes oreilles a pointe de cristal
    te = m.bone('tete', (0, 15 + Y, -6), co)
    m.cube(te, 'crane', (-4, 12 + Y, -12), (8, 7, 7), TETE_CHAUVE, deco={'north': [YEUX]})
    m.cube(te, 'museau', (-2.5, 12 + Y, -15), (5, 4, 3), FOURRURE, deco={'north': [stamp(['k...k', '.....', 'm...m'], C, glow=GLOW, ay='t', dy=0)]})
    m.cube(te, 'feuille', (-1, 16 + Y, -14.5), (2, 3, 1), PEAU)
    for k, x in enumerate((-2, 1)):
        m.cube(te, f'croc_{k}', (x, 10.5 + Y, -14.5), (1, 2, 1), CROC, share='croc')
    ma = m.bone('machoire', (0, 12.5 + Y, -9), te)
    m.cube(ma, 'machoire_cube', (-2, 11 + Y, -14.5), (4, 1, 5), FOURRURE_CLAIRE, deco={'up': [stamp(['kkkk'], C)]})
    for side, sx in (('d', 1), ('g', -1)):
        o = m.bone(f'oreille_{side}', (sx * 2.5, 18.5 + Y, -9), te, rot=(-10, 0, -sx * 18))
        m.cube(o, f'oreille_{side}_pavillon', (sx * 2.5 - 2, 18.5 + Y, -9.5), (4, 8, 1), OREILLE, share='pavillon')
        m.cube(o, f'oreille_{side}_cristal', (sx * 2.5 - 0.5, 26 + Y, -9.5), (1, 3, 1), AME, share='oreille_cristal')
    # ailes : bras, avant-bras (deux lames de cristal sur le bord d'attaque), main (pouce griffu, trois doigts, lame au bout)
    for side, sx in (('d', 1), ('g', -1)):
        def X(a, w):
            return a if sx > 0 else -a - w
        a = m.bone(f'aile_{side}', (sx * 4, 16 + Y, -2), co, rot=(0, 0, 4 * sx))
        m.cube(a, f'bras_{side}', (X(4, 8), 15 + Y, -3), (8, 2, 2), PEAU, share='bras_os')
        m.cube(a, f'membrane_bras_{side}', (X(4, 9), 15.5 + Y, -2), (9, 1, 12), PEAU, deco={'*': [MEMB]})
        b = m.bone(f'avant_aile_{side}', (sx * 12, 16 + Y, -2), a, rot=(0, 0, -4 * sx))
        m.cube(b, f'avant_bras_{side}', (X(12, 10), 15.5 + Y, -3), (10, 1, 2), PEAU, share='avant_os')
        m.cube(b, f'membrane_avant_{side}', (X(12, 11), 15.5 + Y, -3), (11, 1, 15), PEAU, deco={'*': [MEMB]})
        for k, xl in enumerate((15, 19)):
            m.cube(b, f'lame_{side}_{k}', (sx * xl - 1, 15.5 + Y, -7), (2, 1, 4), AME, share='lame_aile', rot=(0, -sx * (10 + 8 * k), 0),
                   origin=(sx * xl, 16 + Y, -3))
        h = m.bone(f'main_{side}', (sx * 22, 16 + Y, -2), b, rot=(0, 0, 3 * sx))
        m.cube(h, f'pouce_{side}', (sx * 22 - 0.5, 15.5 + Y, -5), (1, 1, 3), CROC, share='pouce')
        m.cube(h, f'membrane_main_{side}', (X(22, 16), 15.5 + Y, -3.5), (16, 1, 15), PEAU, deco={'*': [MEMB]})
        for k, (ang, ln) in enumerate(DOIGTS):
            m.cube(h, f'doigt_{side}_{k}', (X(22, ln), 15.6 + Y, -2.5), (ln, 1, 1), PEAU, rot=(0, -sx * ang, 0), origin=(sx * 22, 16 + Y, -2))
        m.cube(h, f'lame_bout_{side}', (X(22 + 13, 6), 15.2 + Y, -3.6), (6, 1, 2), AME, rot=(0, -sx * 8, 0), origin=(sx * 22, 16 + Y, -2))
    # pattes repliees sous le ventre, griffes ; queue et sa petite membrane
    for side, sx in (('d', 1), ('g', -1)):
        j = m.bone(f'jambe_{side}', (sx * 2.5, 11 + Y, 5), co, rot=(40, 0, 0))
        m.cube(j, f'jambe_{side}_cube', (sx * 2.5 - 0.5, 6 + Y, 4.5), (1, 5, 1), PEAU, share='jambe')
        m.cube(j, f'pied_{side}', (sx * 2.5 - 1, 5 + Y, 3.5), (2, 1, 2), CROC, share='pied')
    q = m.bone('queue', (0, 12 + Y, 9), co, rot=(10, 0, 0))
    m.cube(q, 'queue_os', (-0.5, 11.5 + Y, 9), (1, 1, 6), PEAU)
    m.cube(q, 'queue_membrane', (-4, 11.6 + Y, 9), (8, 1, 6), PEAU,
           deco={'*': [membrane(lambda ax, z: (ax < 4.0 - (z - 9) * 0.55 and z < 15, min(4.0 - (z - 9) * 0.55 - ax, 15 - z)))]})
    return m


COLORS = {'racine': 0, 'corps': 1, 'tete': 2, 'aile_d': 4, 'aile_g': 4, 'machoire': 5, 'oreille_d': 3}


def wings(up, fold=0.0, sweep=0.0, tip=0.0):
    """Pose des ailes : up > 0 leve, fold replie coude/poignet vers l'arriere, sweep > 0 balaie vers l'avant, tip = retard du bout."""
    out = {}
    for s, sx in (('d', 1), ('g', -1)):
        out[f'aile_{s}'] = (0, sweep * sx, up * sx)
        out[f'avant_aile_{s}'] = (0, -fold * 0.8 * sx, (tip - fold * 0.3) * sx)
        out[f'main_{s}'] = (0, fold * 1.3 * sx, (tip * 1.4 + fold * 0.3) * sx)
    return out


def flap(ph, amp=50, mid=6, fold_amt=30):
    """Battement : phase 0..1 (0 = haut). Remontee ailes repliees (le bout trainant), descente ailes tendues."""
    c = math.cos(2 * math.pi * ph)
    lag = math.cos(2 * math.pi * (ph - 0.14))
    fold = fold_amt * max(0.0, math.sin(2 * math.pi * ph))
    return wings(mid + amp * c, fold, 0, 18 * (lag - c))


def animations(m):
    P, M, SC = ek.key_poses, ek.M, ek.SC
    L = 'linear'
    ALL = AILES + ['corps', 'tete', 'machoire', 'queue'] + OREILLES + JAMBES

    def cycle(a, T, amp, mid, extra, n=8, fold_amt=30):
        frames = []
        for i in range(n + 1):
            ph = i / n
            e = extra(ph) if callable(extra) else extra
            frames.append((T * ph, M(flap(ph, amp, mid, fold_amt), e), 'catmullrom'))
        P(a, frames, bones=ALL)

    def heave(a, T, h=1.2, n=8):
        # le corps monte quand les ailes descendent
        P(a, [(T * i / n, {'corps': (0, -h * math.cos(2 * math.pi * i / n), 0)}, 'catmullrom') for i in range(n + 1)], 'position', bones=['corps'])

    # --- repos (0,5 s) : vol stationnaire, corps cabre, pattes pendantes, oreilles qui pivotent, la tete scrute
    a = m.anim('repos', 0.5, 'loop')
    cycle(a, 0.5, 52, 8, lambda ph: {'corps': (-14, 0, 0), 'tete': (10, 6 * math.sin(2 * math.pi * ph), 0), 'jambe_d': (10, 0, 0), 'jambe_g': (10, 0, 0),
                                       'queue': (14 + 6 * math.cos(2 * math.pi * ph), 0, 0), 'oreille_d': (0, 0, -4 * math.sin(2 * math.pi * ph)),
                                       'oreille_g': (0, 0, 4 * math.sin(2 * math.pi * ph))})
    heave(a, 0.5)

    # --- vol (0,4 s) : vol de chasse, corps a plat, battements plus amples et plus rapides, oreilles couchees
    a = m.anim('vol', 0.4, 'loop')
    cycle(a, 0.4, 44, 4, lambda ph: {'corps': (-2, 0, 4 * math.sin(2 * math.pi * ph)), 'tete': (4, 0, 0), 'oreille_d': (14, 0, 0), 'oreille_g': (14, 0, 0),
                                       'jambe_d': (50, 0, 0), 'jambe_g': (50, 0, 0), 'queue': (8, 0, 0)}, fold_amt=24)
    heave(a, 0.4, 1.0)

    # --- pique (1,2 s, morsure 0,62) : deux battements pour monter, replie les ailes en fleche, fond museau en avant,
    #     gueule ouverte, mord ; rouvre les ailes en catastrophe et remonte
    a = m.anim('pique', 1.2, 'once')
    fleche = M(wings(18, 60, -20, -10), {'corps': (24, 0, 0), 'tete': (-14, 0, 0), 'oreille_d': (30, 0, 0), 'oreille_g': (30, 0, 0), 'jambe_d': (60, 0, 0),
                                          'jambe_g': (60, 0, 0), 'queue': (-10, 0, 0)})
    mord = M(fleche, {'tete': (-24, 0, 0), 'machoire': (40, 0, 0), 'corps': (30, 0, 0)})
    P(a, [(0, {}), (0.12, M(flap(0.5, 56, 8), {'corps': (-20, 0, 0)})), (0.24, M(flap(0.0, 56, 8), {'corps': (-20, 0, 0)})),
          (0.36, M(flap(0.5, 56, 8), {'corps': (-10, 0, 0)})), (0.46, fleche), (0.56, M(fleche, {'machoire': (34, 0, 0)})), (0.62, mord, L),
          (0.66, M(fleche, {'machoire': (0, 0, 0), 'tete': (-30, 6, 0)}), L), (0.76, M(flap(0.0, 60, 10), {'corps': (-16, 0, 0)})),
          (0.88, M(flap(0.5, 60, 10), {'corps': (-14, 0, 0)})), (1.0, M(flap(0.0, 52, 8), {'corps': (-14, 0, 0)})), (1.2, {})], bones=ALL)
    P(a, [(0, {'corps': (0, 0, 0)}), (0.36, {'corps': (0, 5, 3)}), (0.46, {'corps': (0, 5, 3)}), (0.62, {'corps': (0, -5, -10)}, L),
          (0.8, {'corps': (0, -2, -6)}), (1.2, {'corps': (0, 0, 0)})], 'position', bones=['corps'])

    # --- cri (1,6 s, onde 0,9) : deploie grand les ailes vers l'arriere en battant lentement, gonfle la poitrine, rejette la
    #     tete en arriere ; a 0,9 projette la tete en avant, gueule grande ouverte, oreilles dressees qui vibrent
    a = m.anim('cri', 1.6, 'once')
    gonfle = M(wings(20, 0, -26, -8), {'corps': (-26, 0, 0), 'tete': (36, 0, 0), 'oreille_d': (-20, 0, 10), 'oreille_g': (-20, 0, -10),
                                        'jambe_d': (-10, 0, 0), 'jambe_g': (-10, 0, 0), 'machoire': (10, 0, 0)})
    hurle = M(wings(-6, 0, 18, 10), {'corps': (-6, 0, 0), 'tete': (-28, 0, 0), 'machoire': (55, 0, 0), 'oreille_d': (-34, 0, -16),
                                      'oreille_g': (-34, 0, 16), 'jambe_d': (30, 0, 0), 'jambe_g': (30, 0, 0)})
    vibr = [(0.95 + 0.05 * k, M(hurle, {'oreille_d': (-34 + 6 * (-1) ** k, 0, -16 - 6 * (-1) ** k), 'oreille_g': (-34 + 6 * (-1) ** k, 0, 16 + 6 * (-1) ** k),
                                         'tete': (-28 + 3 * (-1) ** k, 0, 0)}), L) for k in range(6)]
    P(a, [(0, {}), (0.2, M(flap(0.5, 40, 10), {'corps': (-18, 0, 0)})), (0.5, gonfle), (0.7, M(gonfle, wings(30, 0, -30, -14))), (0.84, gonfle),
          (0.9, hurle, L)] + vibr + [(1.3, hurle), (1.6, {})], bones=ALL)
    P(a, [(0, {'corps': SC(1)}), (0.5, {'corps': (1.06, 1.08, 1.0)}), (0.84, {'corps': (1.1, 1.12, 1.0)}), (0.9, {'corps': (0.96, 0.94, 1.04)}, L),
          (1.3, {'corps': SC(1)}), (1.6, {'corps': SC(1)})], 'scale', bones=['corps'])
    P(a, [(0, {'corps': (0, 0, 0)}), (0.5, {'corps': (0, 2, 2)}), (0.9, {'corps': (0, 0, -3)}, L), (1.3, {'corps': (0, 0, -2)}), (1.6, {'corps': (0, 0, 0)})],
      'position', bones=['corps'])

    # --- lames (1,3 s, lancer 0,65) : ramene les ailes loin en arriere en roulant sur le flanc, puis les balaie vers l'avant
    #     d'un coup (les deux lames se detachent), et se redresse
    a = m.anim('lames', 1.3, 'once')
    arme = M(wings(10, 10, -50, -20), {'corps': (-8, 0, -18), 'tete': (6, 0, 14), 'oreille_d': (20, 0, 0), 'oreille_g': (20, 0, 0)})
    fauche = M(wings(-4, 0, 46, 24), {'corps': (6, 0, 16), 'tete': (-10, 0, -10), 'machoire': (24, 0, 0), 'oreille_d': (24, 0, 0), 'oreille_g': (24, 0, 0)})
    P(a, [(0, {}), (0.15, M(flap(0.5, 46, 8), {'corps': (-12, 0, 0)})), (0.45, arme), (0.58, M(arme, wings(14, 10, -56, -24))), (0.65, fauche, L),
          (0.75, M(fauche, wings(-8, 0, 52, 28))), (0.95, M(flap(0.0, 50, 8), {'corps': (-12, 0, 0)})), (1.1, M(flap(0.5, 50, 8), {'corps': (-14, 0, 0)})),
          (1.3, {})], bones=ALL)

    # --- degats (0,4 s) : une aile se ferme, le corps part en vrille
    a = m.anim('degats', 0.4, 'once')
    choc = M(wings(-20, 40, 0, 10), {'corps': (16, 0, 30), 'tete': (20, -16, 0), 'oreille_d': (30, 0, 0), 'oreille_g': (30, 0, 0), 'machoire': (30, 0, 0)})
    P(a, [(0, {}), (0.05, choc, L), (0.18, M(choc, {'corps': (10, 0, -20)})), (0.4, {})], bones=ALL)

    # --- mort (2,0 s, figee) : touchee, les ailes se froissent, elle tombe en vrille ; au sol, couchee sur le ventre, une
    #     aile ouverte et l'autre a moitie repliee, la tete de cote
    a = m.anim('mort', 2.0, 'hold')
    froisse = M(wings(40, 70, -20, -30), {'corps': (30, 0, 60), 'tete': (30, 20, 0), 'machoire': (40, 0, 0), 'jambe_d': (-30, 0, 0), 'jambe_g': (-30, 0, 0)})
    sol = {'aile_d': (0, -10, -8), 'avant_aile_d': (0, 6, 4), 'main_d': (0, -10, 2), 'aile_g': (0, 30, 10), 'avant_aile_g': (0, -40, 4),
           'main_g': (0, 50, 2), 'corps': (0, 0, 4), 'tete': (6, 36, -16), 'machoire': (14, 0, 0), 'oreille_d': (40, 0, 0), 'oreille_g': (30, 0, 0),
           'jambe_d': (70, 0, 20), 'jambe_g': (70, 0, -20), 'queue': (-10, 0, 0)}
    P(a, [(0, {}), (0.1, M(froisse, {'corps': (20, 0, 30)})), (0.4, froisse), (0.6, M(froisse, {'corps': (40, 0, 200)})), (0.8, M(froisse, {'corps': (30, 0, 360)})),
          (1.0, M(sol, {'corps': (-6, 0, 366)}), L), (1.12, M(sol, {'corps': (4, 0, 360)})), (1.3, M(sol, {'corps': (0, 0, 362)})),
          (2.0, M(sol, {'corps': (0, 0, 364)}))], bones=ALL)
    P(a, [(0, {'corps': (0, 0, 0)}), (0.4, {'corps': (0, 2, 0)}), (1.0, {'corps': (0, -12, 0)}, L), (1.12, {'corps': (0, -10.5, 0)}), (1.25, {'corps': (0, -12, 0)}),
          (2.0, {'corps': (0, -12, 0)})], 'position', bones=['corps'])
