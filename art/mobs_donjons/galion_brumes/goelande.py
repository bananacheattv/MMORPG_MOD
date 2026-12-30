# -*- coding: utf-8 -*-
"""Goelande : goeland spectral du Galion des Brumes. Une des mouettes qui suivaient le galion et se sont noyees avec lui ;
elles hantent encore les vergues. Grand goeland marin : manteau gris ardoise, tete et ventre blancs bleuis par la brume,
primaires noires a miroir blanc, bec jaune a crochet et tache rouge, pattes palmees. Spectre : le flanc est creve (cotes
nues sur une lueur de brume), les yeux luisent, le bout des plumes s'effiloche en brume et la queue se prolonge d'une
traine de brume qui ondule.

Attaques : rase-vagues (monte, plonge et file au ras du sol a travers la cible, serres en avant, laissant un sillage de
brume), nuee (se dresse, rejette la tete en arriere et crie : quatre mouettes spectrales jaillissent, tournoient et
fondent sur la cible), bourrasque (se dresse ailes rejetees en arriere, puis les rabat d'un coup : un cone de vent et
d'embruns qui repousse loin)."""
import math

import entity_kit as ek
from entity_kit import stamp
from style import (C, PLUME, MANTEAU, POINTE, BEC, PALME, BRUME_FILETS, aile_goeland)

KEY = 'goelande'
TITLE = 'Goélande'
CLS = 'Goelande'
ENTITY_CLASS = 'GoelandeEntity'
VISIBLE_BOX = (1.3, 1.0, 0)
VIEW_SCALE = 2.6
SHEET_SCALE = 2.2
GIF_SCALE = 2.2
NOMS = ('Goélande', 'Spectral Gull')
SONS = {
    'aile': (3, 'De grandes ailes battent', 'Great wings flap'),
    'piaule': (3, 'La Goélande piaule', 'Spectral Gull calls'),
    'plonge': (1, 'La Goélande plonge', 'Spectral Gull dives'),
    'griffe': (2, 'Des serres lacèrent', 'Talons rake'),
    'sillage': (1, 'La brume siffle dans son sillage', 'Mist hisses in its wake'),
    'cri': (1, 'La Goélande hurle', 'Spectral Gull screams'),
    'nuee': (2, 'Des mouettes spectrales fondent', 'Spectral gulls swoop'),
    'touche': (2, 'Une mouette spectrale se dissipe', 'A spectral gull bursts'),
    'bourrasque': (1, 'Une bourrasque', 'A gust of wind'),
    'blesse': (2, 'La Goélande glapit', 'Spectral Gull squawks'),
    'mort': (1, 'La Goélande se dissipe', 'Spectral Gull fades away'),
    'ambiance': (2, 'Des mouettes crient au loin', 'Gulls cry in the distance'),
}
FRAPPES = {'rase': 0.6, 'nuee': 0.8, 'bourrasque': 0.7}

Y = 8                                                              # vol : les pattes pendantes ne passent pas sous les pieds
AILES = ['aile_d', 'avant_aile_d', 'main_d', 'aile_g', 'avant_aile_g', 'main_g']
TRAINE = ['traine', 'traine_1', 'traine_2']
JAMBES = ['jambe_d', 'jambe_g']
SPAN = 54.0


def _lerp(pts, x):
    for (x1, y1), (x2, y2) in zip(pts, pts[1:]):
        if x <= x2:
            t = (x - x1) / (x2 - x1)
            return y1 + (y2 - y1) * t
    return pts[-1][1]


LEAD = [(5, -5.0), (19, -6.5), (31, -5.0), (43, -1.5), (SPAN, 4.5)]
TRAIL = [(5, 9.0), (9, 11.0), (25, 11.0), (33, 9.5), (44, 7.0), (SPAN, 4.5)]
PRIM = 31.0


def wing_shape(ax, z):
    """(dedans, distance au bord, distance au bord de fuite) : bord d'attaque arrondi, plumes du bord de fuite separees
    (secondaires tous les 3 texels, primaires tous les 3,5), pointe effilee."""
    if ax < 5 or ax > SPAN:
        return False, 0.0, 0.0
    lead, trail = _lerp(LEAD, ax), _lerp(TRAIL, ax)
    if ax < PRIM:
        fr, depth = ((ax - 5) / 3.0) % 1.0, 1.4
    else:
        fr, depth = ((ax - PRIM) / 3.5) % 1.0, 2.0
    trail -= depth * (2 * abs(fr - 0.5)) ** 2
    if not lead <= z <= trail:
        return False, 0.0, 0.0
    return True, min(z - lead, trail - z, (SPAN - ax) * 0.6), trail - z


PLUMES_AILE = aile_goeland(wing_shape, (49.0, 3.5), PRIM)
OEIL_E = stamp(['.kBb', 'kkBB'], C, glow='Bb', ax='r', dx=-1, ay='t', dy=2)
OEIL_O = stamp(['bBk.', 'BBkk'], C, glow='Bb', ax='l', dx=1, ay='t', dy=2)
PLAIE = stamp(['..kkk..', '.kBoBk.', 'kBoBoBk', 'kBoBoBk', '.kBoBk.', '..kkk..'], C, glow='Bb', ax='c', ay='c', dx=1)
GONYS = stamp(['r.'], C, ax='r', ay='c')
GONYS_O = stamp(['.r'], C, ax='l', ay='c')


def build():
    m = ek.Model(KEY, TITLE)
    m.bone('racine', (0, 0, 0))
    co = m.bone('corps', (0, 14 + Y, 0), 'racine')
    # corps fusele : poitrail bombe, ventre, croupe ; manteau gris sur le dos ; flanc droit creve (cotes sur la brume)
    m.cube(co, 'torse', (-5, 9.5 + Y, -7), (10, 9, 15), PLUME, deco={'east': [PLAIE]})
    m.cube(co, 'dos', (-4.5, 18 + Y, -5), (9, 1, 12), MANTEAU)
    m.cube(co, 'poitrail', (-4.5, 9 + Y, -10.5), (9, 9, 4), PLUME)
    m.cube(co, 'ventre', (-4, 8.5 + Y, -5), (8, 2, 11), PLUME)
    m.cube(co, 'croupe', (-3.5, 10.5 + Y, 8), (7, 6, 4), PLUME)
    # cou, tete ronde (front bombe) ; bec jaune a crochet, mandibule a tache rouge
    cou = m.bone('cou', (0, 16 + Y, -9), co)
    m.cube(cou, 'cou_c', (-3.5, 14 + Y, -13.5), (7, 8, 5), PLUME)
    te = m.bone('tete', (0, 20 + Y, -12), cou)
    m.cube(te, 'crane', (-4, 18 + Y, -19), (8, 7, 8), PLUME, deco={'east': [OEIL_E], 'west': [OEIL_O]})
    m.cube(te, 'front', (-3, 24.5 + Y, -18), (6, 1, 6), PLUME)
    m.cube(te, 'bec', (-1.5, 19.5 + Y, -24.5), (3, 2, 6), BEC)
    m.cube(te, 'crochet', (-1.5, 18.5 + Y, -25.5), (3, 2, 1), BEC)
    ma = m.bone('machoire', (0, 19.5 + Y, -19), te)
    m.cube(ma, 'mandibule', (-1.5, 18.5 + Y, -24), (3, 1, 5), BEC, deco={'east': [GONYS], 'west': [GONYS_O]})
    # ailes : bras, avant-bras, main ; plaques de plumes d'un texel (contour, miroir, pointes noires)
    for side, sx in (('d', 1), ('g', -1)):
        def X(a, w):
            return a if sx > 0 else -a - w
        a = m.bone(f'aile_{side}', (sx * 5, 17 + Y, -3), co)
        m.cube(a, f'bras_{side}', (X(5, 14), 16 + Y, -6.5), (14, 2, 2), MANTEAU, share='bras_os')
        m.cube(a, f'plumes_bras_{side}', (X(5, 14), 16.5 + Y, -7), (14, 1, 19), PLUME, deco={'*': [PLUMES_AILE]})
        b = m.bone(f'avant_aile_{side}', (sx * 19, 17 + Y, -3), a)
        m.cube(b, f'avant_bras_{side}', (X(19, 14), 16 + Y, -7), (14, 2, 2), MANTEAU, share='avant_os')
        m.cube(b, f'plumes_avant_{side}', (X(19, 14), 16.5 + Y, -7), (14, 1, 19), PLUME, deco={'*': [PLUMES_AILE]})
        h = m.bone(f'main_{side}', (sx * 33, 17 + Y, -3), b)
        m.cube(h, f'main_os_{side}', (X(33, 9), 16.5 + Y, -5), (9, 1, 2), POINTE, share='main_os')
        m.cube(h, f'plumes_main_{side}', (X(33, 21), 16.5 + Y, -5), (21, 1, 15), PLUME, deco={'*': [PLUMES_AILE]})
    # pattes palmees (repliees en vol)
    for side, sx in (('d', 1), ('g', -1)):
        j = m.bone(f'jambe_{side}', (sx * 2.5, 10 + Y, 3), co, rot=(-50, 0, 0))
        m.cube(j, f'jambe_{side}_c', (sx * 2.5 - 0.5, 5 + Y, 2.5), (1, 5, 1), PALME, share='jambe')
        m.cube(j, f'palme_{side}', (sx * 2.5 - 1.5, 4 + Y, -0.5), (3, 1, 4), PALME, share='palme')
    # queue en eventail, prolongee d'une traine de brume en trois troncons
    q = m.bone('queue', (0, 13 + Y, 11), co)
    m.cube(q, 'queue_plumes', (-4.5, 12.5 + Y, 11), (9, 1, 7), PLUME)
    t0 = m.bone('traine', (0, 13 + Y, 18), q)
    m.cube(t0, 'traine_0', (-3, 12 + Y, 18), (6, 2, 6), BRUME_FILETS)
    t1 = m.bone('traine_1', (0, 13 + Y, 24), t0)
    m.cube(t1, 'traine_1c', (-2, 12.5 + Y, 24), (4, 1, 6), BRUME_FILETS)
    t2 = m.bone('traine_2', (0, 13 + Y, 30), t1)
    m.cube(t2, 'traine_2c', (-1, 12.5 + Y, 30), (2, 1, 5), BRUME_FILETS)
    return m


COLORS = {'racine': 0, 'corps': 1, 'tete': 2, 'aile_d': 4, 'aile_g': 4, 'machoire': 5, 'queue': 3}


def wings(up, fold=0.0, sweep=0.0, tip=0.0):
    """Pose des ailes : up > 0 leve, fold replie coude/poignet vers l'arriere, sweep > 0 balaie vers l'avant, tip = retard du bout."""
    out = {}
    for s, sx in (('d', 1), ('g', -1)):
        out[f'aile_{s}'] = (0, sweep * sx, up * sx)
        out[f'avant_aile_{s}'] = (0, -fold * 0.8 * sx, (tip - fold * 0.3) * sx)
        out[f'main_{s}'] = (0, fold * 1.3 * sx, (tip * 1.4 + fold * 0.3) * sx)
    return out


def flap(ph, amp=40, mid=6, fold_amt=22):
    """Battement ample et souple : phase 0..1 (0 = haut). Remontee poignet plie, bout trainant ; descente aile tendue."""
    c = math.cos(2 * math.pi * ph)
    lag = math.cos(2 * math.pi * (ph - 0.15))
    fold = fold_amt * max(0.0, math.sin(2 * math.pi * ph))
    return wings(mid + amp * c, fold, 0, 16 * (lag - c))


def trail(ph, amp=1.0):
    """Traine de brume : onde qui court de la queue vers le bout (verticale et laterale)."""
    w = 2 * math.pi * ph
    return {'traine': (6 * amp * math.sin(w), 8 * amp * math.sin(w + 0.5), 0),
            'traine_1': (9 * amp * math.sin(w - 0.9), 12 * amp * math.sin(w - 0.4), 0),
            'traine_2': (12 * amp * math.sin(w - 1.8), 16 * amp * math.sin(w - 1.3), 0)}


def animations(m):
    P, M, SC = ek.key_poses, ek.M, ek.SC
    L = 'linear'
    ALL = AILES + ['corps', 'cou', 'tete', 'machoire', 'queue'] + TRAINE + JAMBES

    def cycle(a, T, amp, mid, extra, n=8, fold_amt=22, trail_amp=1.0):
        frames = []
        for i in range(n + 1):
            ph = i / n
            e = extra(ph) if callable(extra) else extra
            frames.append((T * ph, M(flap(ph, amp, mid, fold_amt), trail(ph, trail_amp), e), 'catmullrom'))
        P(a, frames, bones=ALL)

    def heave(a, T, h=1.4, n=8):
        P(a, [(T * i / n, {'corps': (0, -h * math.cos(2 * math.pi * i / n), 0)}, 'catmullrom') for i in range(n + 1)], 'position', bones=['corps'])

    # --- repos (0,8 s) : sur place face au vent, battements lents et profonds, corps cabre, pattes pendantes, la tete scrute
    a = m.anim('repos', 0.8, 'loop')
    cycle(a, 0.8, 38, 12, lambda ph: {'corps': (12, 0, 0), 'cou': (8, 0, 0), 'tete': (2, 12 * math.sin(2 * math.pi * ph), 0),
                                       'jambe_d': (40, 0, 0), 'jambe_g': (40, 0, 0), 'queue': (6 + 4 * math.cos(2 * math.pi * ph), 0, 0)})
    heave(a, 0.8)

    # --- vol (0,6 s) : vol de croisiere, corps a plat, ailes en M, pattes repliees, traine qui ondule plus vite
    a = m.anim('vol', 0.6, 'loop')
    cycle(a, 0.6, 34, 6, lambda ph: {'corps': (2, 0, 3 * math.sin(2 * math.pi * ph)), 'cou': (4, 0, 0), 'tete': (-2, 0, 0),
                                       'jambe_d': (-40, 0, 0), 'jambe_g': (-40, 0, 0), 'queue': (4, 0, 0)}, fold_amt=26, trail_amp=1.3)
    heave(a, 0.6, 1.0)

    # --- rase (1,4 s, frappe 0,6) : deux battements pour monter, plonge ailes mi-repliees, se redresse au ras du sol ailes
    #     en V, serres en avant ; lacere en cabrant (queue deployee, bec ouvert), puis remonte a grands coups d'ailes
    a = m.anim('rase', 1.4, 'once')
    plonge = M(wings(10, 50, -20, -10), trail(0.25, 0.4), {'corps': (-30, 0, 0), 'cou': (-10, 0, 0), 'tete': (-12, 0, 0), 'jambe_d': (-40, 0, 0),
                                                           'jambe_g': (-40, 0, 0), 'queue': (-6, 0, 0)})
    file_ = M(wings(8, 14, -8, -4), trail(0.5, 0.6), {'corps': (-2, 0, 0), 'cou': (-4, 0, 0), 'tete': (-8, 0, 0), 'jambe_d': (40, 0, 0),
                                                      'jambe_g': (40, 0, 0), 'queue': (6, 0, 0)})
    serre = M(wings(22, 0, -14, 4), trail(0.75, 0.8), {'corps': (16, 0, 0), 'cou': (6, 0, 0), 'tete': (-4, 0, 0), 'machoire': (30, 0, 0),
                                                        'jambe_d': (100, 0, 0), 'jambe_g': (90, 0, 0), 'queue': (30, 0, 0)})
    P(a, [(0, {}), (0.1, M(flap(0.5, 46, 8), {'corps': (20, 0, 0)})), (0.22, M(flap(0.0, 46, 8), {'corps': (20, 0, 0)})),
          (0.34, plonge), (0.46, file_), (0.55, M(file_, {'jambe_d': (20, 0, 0), 'jambe_g': (20, 0, 0), 'machoire': (14, 0, 0)})), (0.6, serre, L),
          (0.7, M(serre, {'jambe_d': (-55, 0, 0), 'jambe_g': (-45, 0, 0), 'machoire': (-24, 0, 0), 'corps': (-6, 0, 0)})),
          (0.85, M(flap(0.0, 50, 10), trail(0.2), {'corps': (18, 0, 0)})), (1.0, M(flap(0.5, 50, 10), trail(0.5), {'corps': (16, 0, 0)})),
          (1.15, M(flap(0.0, 46, 8), trail(0.8), {'corps': (12, 0, 0)})), (1.4, {})], bones=ALL)
    P(a, [(0, {'corps': (0, 0, 0)}), (0.22, {'corps': (0, 3, 2)}), (0.34, {'corps': (0, -2, -2)}), (0.46, {'corps': (0, -6, -6)}),
          (0.6, {'corps': (0, -5, -9)}, L), (0.85, {'corps': (0, -1, -4)}), (1.4, {'corps': (0, 0, 0)})], 'position', bones=['corps'])

    # --- nuee (1,6 s, cri 0,8) : se dresse, ailes levees loin en arriere, rejette la tete ; a 0,8 projette la tete en avant,
    #     bec grand ouvert, ailes rabattues vers l'avant (les mouettes jaillissent), la tete tremble du cri
    a = m.anim('nuee', 1.6, 'once')
    gonfle = M(wings(54, 0, -24, -10), trail(0.3, 0.5), {'corps': (34, 0, 0), 'cou': (22, 0, 0), 'tete': (30, 0, 0), 'machoire': (10, 0, 0),
                                                        'queue': (20, 0, 0), 'jambe_d': (0, 0, 0), 'jambe_g': (0, 0, 0)})
    cri = M(wings(-14, 0, 22, 14), trail(0.6, 0.8), {'corps': (10, 0, 0), 'cou': (-18, 0, 0), 'tete': (-16, 0, 0), 'machoire': (52, 0, 0),
                                                     'queue': (-6, 0, 0), 'jambe_d': (-20, 0, 0), 'jambe_g': (-20, 0, 0)})
    vibr = [(0.85 + 0.05 * k, M(cri, {'tete': (4 * (-1) ** k, 5 * (-1) ** k, 0), 'machoire': (-6 * (k % 2), 0, 0)}), L) for k in range(6)]
    P(a, [(0, {}), (0.2, M(flap(0.5, 40, 10), {'corps': (20, 0, 0)})), (0.5, gonfle), (0.7, M(gonfle, wings(8, 0, -6, -4))), (0.8, cri, L)] + vibr
      + [(1.3, M(cri, {'machoire': (-32, 0, 0)})), (1.6, {})], bones=ALL)
    P(a, [(0, {'corps': SC(1)}), (0.5, {'corps': (1.04, 1.06, 1.0)}), (0.75, {'corps': (1.06, 1.08, 1.0)}), (0.8, {'corps': (0.97, 0.95, 1.03)}, L),
          (1.2, {'corps': SC(1)}), (1.6, {'corps': SC(1)})], 'scale', bones=['corps'])
    P(a, [(0, {'corps': (0, 0, 0)}), (0.5, {'corps': (0, 3, 2)}), (0.8, {'corps': (0, 1, -3)}, L), (1.3, {'corps': (0, 0, -2)}), (1.6, {'corps': (0, 0, 0)})],
      'position', bones=['corps'])

    # --- bourrasque (1,2 s, frappe 0,7) : se dresse ailes rejetees haut en arriere, queue deployee, puis les rabat d'un
    #     coup vers l'avant (le vent part), et se remet a battre
    a = m.anim('bourrasque', 1.2, 'once')
    arme = M(wings(46, 6, -56, -24), trail(0.2, 0.5), {'corps': (50, 0, 0), 'cou': (24, 0, 0), 'tete': (24, 0, 0), 'queue': (26, 0, 0),
                                                       'jambe_d': (10, 0, 0), 'jambe_g': (10, 0, 0)})
    frappe = M(wings(-24, 0, 58, 30), trail(0.55, 1.2), {'corps': (24, 0, 0), 'cou': (-16, 0, 0), 'tete': (-12, 0, 0), 'machoire': (30, 0, 0),
                                                         'queue': (-12, 0, 0), 'jambe_d': (-30, 0, 0), 'jambe_g': (-30, 0, 0)})
    P(a, [(0, {}), (0.15, M(flap(0.5, 44, 8), {'corps': (24, 0, 0)})), (0.45, arme), (0.6, M(arme, wings(6, 0, -4, -4))), (0.7, frappe, L),
          (0.8, M(frappe, wings(-6, 0, 4, 4))), (0.95, M(flap(0.0, 46, 8), trail(0.8), {'corps': (16, 0, 0)})),
          (1.08, M(flap(0.5, 44, 8), {'corps': (14, 0, 0)})), (1.2, {})], bones=ALL)
    P(a, [(0, {'corps': (0, 0, 0)}), (0.45, {'corps': (0, 3, 3)}), (0.7, {'corps': (0, 1, -3)}, L), (0.8, {'corps': (0, 0, -2)}), (1.2, {'corps': (0, 0, 0)})],
      'position', bones=['corps'])

    # --- degats (0,4 s) : une aile se ferme, le corps part en vrille, la traine se tord
    a = m.anim('degats', 0.4, 'once')
    choc = M(wings(-16, 36, 0, 10), trail(0.7, 1.4), {'corps': (-14, 0, 28), 'cou': (10, -12, 0), 'tete': (16, -14, 0), 'machoire': (34, 0, 0)})
    P(a, [(0, {}), (0.05, choc, L), (0.18, M(choc, {'corps': (-8, 0, -18)})), (0.4, {})], bones=ALL)

    # --- mort (2,0 s, figee) : touchee, les ailes se froissent, elle tombe en vrille ; au sol sur le ventre, une aile
    #     ouverte, l'autre a moitie repliee, le cou tordu ; la traine de brume se dissipe
    a = m.anim('mort', 2.0, 'hold')
    froisse = M(wings(40, 60, -20, -30), {'corps': (-30, 0, 60), 'cou': (20, 20, 0), 'tete': (20, 20, 0), 'machoire': (40, 0, 0),
                                          'jambe_d': (30, 0, 0), 'jambe_g': (30, 0, 0)})
    sol = {'aile_d': (0, -10, -10), 'avant_aile_d': (0, 6, 4), 'main_d': (0, -10, 2), 'aile_g': (0, 30, 8), 'avant_aile_g': (0, -40, 4),
           'main_g': (0, 50, 2), 'corps': (0, 0, 4), 'cou': (-10, 30, -10), 'tete': (6, 30, -20), 'machoire': (16, 0, 0),
           'jambe_d': (-70, 0, 20), 'jambe_g': (-70, 0, -20), 'queue': (-8, 0, 0), 'traine': (-10, 0, 0), 'traine_1': (-6, 0, 0)}
    P(a, [(0, {}), (0.1, M(froisse, {'corps': (-20, 0, 30)})), (0.4, froisse), (0.6, M(froisse, {'corps': (-40, 0, 200)})), (0.8, M(froisse, {'corps': (-30, 0, 360)})),
          (1.0, M(sol, {'corps': (6, 0, 366)}), L), (1.12, M(sol, {'corps': (-4, 0, 360)})), (1.3, M(sol, {'corps': (0, 0, 362)})),
          (2.0, M(sol, {'corps': (0, 0, 364)}))], bones=ALL)
    P(a, [(0, {'corps': (0, 0, 0)}), (0.4, {'corps': (0, 2, 0)}), (1.0, {'corps': (0, -12, 0)}, L), (1.12, {'corps': (0, -10.5, 0)}), (1.25, {'corps': (0, -12, 0)}),
          (2.0, {'corps': (0, -12, 0)})], 'position', bones=['corps'])
    P(a, [(0, {'traine': SC(1)}), (1.0, {'traine': SC(1)}), (1.8, {'traine': SC(0.01)}), (2.0, {'traine': SC(0.01)})], 'scale', bones=['traine'])
