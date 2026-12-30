# -*- coding: utf-8 -*-
"""Horakhet : faucon solaire du Tombeau des Sables, « Horus de l'horizon », comme echappe d'un pectoral royal. Plumage
d'or cisele, ailes cloisonnees (couvertures de lapis, bandes de faience et de cornaline, grandes remiges alternees or et
lapis), masque de l'oeil oudjat (larme de lapis sous l'oeil d'or), bec de lapis a cire d'or, disque solaire de
cornaline incandescente au-dessus de la tete, serres d'or.

Attaques : serres (monte, plonge et file a travers sa proie serres en avant, laissant un sillage de lumiere), rayon de
Re (se dresse sur place, le disque se charge puis darde un rayon brulant sur sa proie), plumes d'or (rejette les ailes en
arriere puis les rabat : cinq plumes d'or partent en eventail)."""
import math

import entity_kit as ek
from style import PLUME_OR, TETE_F, BEC_F, CIRE, DISQUE, SERRE, QUEUE_F, OR, aile_faucon

KEY = 'horakhet'
TITLE = 'Horakhet'
CLS = 'Horakhet'
ENTITY_CLASS = 'HorakhetEntity'
VISIBLE_BOX = (1.2, 1.0, 0)
VIEW_SCALE = 2.6
SHEET_SCALE = 2.2
GIF_SCALE = 2.2
NOMS = ('Horakhet', 'Horakhet')
SONS = {
    'aile': (3, 'De grandes ailes battent', 'Great wings flap'),
    'cri': (3, 'Horakhet glatit', 'Horakhet screeches'),
    'plonge': (1, 'Horakhet plonge', 'Horakhet dives'),
    'serre': (2, 'Des serres lacerent', 'Talons rake'),
    'charge': (1, 'Le disque solaire se charge', 'The sun disk charges'),
    'rayon': (1, 'Un rayon brulant', 'A burning ray'),
    'brule': (1, 'Le sol brule', 'The ground burns'),
    'plumes': (1, 'Des plumes d\'or fusent', 'Golden feathers fly'),
    'touche': (2, 'Une plume d\'or se plante', 'A golden feather strikes'),
    'blesse': (2, 'Horakhet glapit', 'Horakhet squawks'),
    'mort': (1, 'Horakhet s\'abat', 'Horakhet falls'),
    'ambiance': (2, 'Un cri de rapace au loin', 'A distant raptor call'),
}
FRAPPES = {'serres': 0.6, 'rayon': 0.8, 'plumes': 0.6}

Y = 8
AILES = ['aile_d', 'avant_aile_d', 'main_d', 'aile_g', 'avant_aile_g', 'main_g']
JAMBES = ['jambe_d', 'jambe_g']
SPAN = 46.0


def _lerp(pts, x):
    for (x1, y1), (x2, y2) in zip(pts, pts[1:]):
        if x <= x2:
            t = (x - x1) / (x2 - x1)
            return y1 + (y2 - y1) * t
    return pts[-1][1]


LEAD = [(4, -5.0), (16, -6.0), (28, -4.5), (38, -1.0), (SPAN, 3.0)]
TRAIL = [(4, 9.0), (8, 11.0), (22, 11.0), (30, 9.0), (39, 6.0), (SPAN, 3.0)]
PRIM = 27.0


def wing_shape(ax, z):
    if ax < 4 or ax > SPAN:
        return False, 0.0, 0.0
    lead, trail = _lerp(LEAD, ax), _lerp(TRAIL, ax)
    if ax < PRIM:
        fr, depth = ((ax - 4) / 3.0) % 1.0, 1.2
    else:
        fr, depth = ((ax - PRIM) / 3.5) % 1.0, 2.0
    trail -= depth * (2 * abs(fr - 0.5)) ** 2
    if not lead <= z <= trail:
        return False, 0.0, 0.0
    return True, min(z - lead, trail - z, (SPAN - ax) * 0.6), trail - z


PLUMES_AILE = aile_faucon(wing_shape, PRIM)


def build():
    m = ek.Model(KEY, TITLE)
    m.bone('racine', (0, 0, 0))
    co = m.bone('corps', (0, 14 + Y, 0), 'racine')
    m.cube(co, 'torse', (-4.5, 9.5 + Y, -6), (9, 8, 13), PLUME_OR)
    m.cube(co, 'poitrail', (-4, 9 + Y, -9), (8, 8, 4), PLUME_OR)
    m.cube(co, 'ventre', (-3.5, 8.5 + Y, -5), (7, 2, 10), PLUME_OR)
    m.cube(co, 'croupe', (-3, 10.5 + Y, 7), (6, 5, 4), PLUME_OR)
    cou = m.bone('cou', (0, 16 + Y, -8), co)
    m.cube(cou, 'cou_c', (-3, 14 + Y, -12), (6, 7, 5), PLUME_OR)
    te = m.bone('tete', (0, 20 + Y, -11), cou)
    m.cube(te, 'crane', (-3.5, 18 + Y, -17), (7, 7, 7), TETE_F)
    m.cube(te, 'bec', (-1.5, 19 + Y, -20), (3, 3, 3), BEC_F)
    m.cube(te, 'crochet', (-1, 17.5 + Y, -21), (2, 3, 1), BEC_F)
    m.cube(te, 'cire', (-1.5, 21.5 + Y, -18.5), (3, 1, 2), CIRE)
    ma = m.bone('machoire', (0, 19 + Y, -17), te)
    m.cube(ma, 'mandibule', (-1, 18 + Y, -19.5), (2, 1, 3), BEC_F)
    di = m.bone('disque', (0, 29.5 + Y, -13.5), te)
    m.cube(di, 'disque_c', (-4, 26 + Y, -14), (8, 8, 1), DISQUE)
    m.cube(di, 'disque_tige', (-0.5, 24.5 + Y, -14), (1, 2, 1), OR)
    for side, sx in (('d', 1), ('g', -1)):
        def X(a, w):
            return a if sx > 0 else -a - w
        a = m.bone(f'aile_{side}', (sx * 4.5, 17 + Y, -3), co)
        m.cube(a, f'bras_{side}', (X(4, 13), 16 + Y, -6.5), (13, 2, 2), PLUME_OR, share='bras_os')
        m.cube(a, f'plumes_bras_{side}', (X(4, 13), 16.5 + Y, -7), (13, 1, 19), PLUME_OR, deco={'*': [PLUMES_AILE]})
        b = m.bone(f'avant_aile_{side}', (sx * 17, 17 + Y, -3), a)
        m.cube(b, f'avant_bras_{side}', (X(17, 11), 16 + Y, -7), (11, 2, 2), PLUME_OR, share='avant_os')
        m.cube(b, f'plumes_avant_{side}', (X(17, 11), 16.5 + Y, -7), (11, 1, 19), PLUME_OR, deco={'*': [PLUMES_AILE]})
        h = m.bone(f'main_{side}', (sx * 28, 17 + Y, -3), b)
        m.cube(h, f'main_os_{side}', (X(28, 8), 16.5 + Y, -5), (8, 1, 2), PLUME_OR, share='main_os')
        m.cube(h, f'plumes_main_{side}', (X(28, 18), 16.5 + Y, -5), (18, 1, 14), PLUME_OR, deco={'*': [PLUMES_AILE]})
    for side, sx in (('d', 1), ('g', -1)):
        j = m.bone(f'jambe_{side}', (sx * 2.5, 10 + Y, 2), co, rot=(-50, 0, 0))
        m.cube(j, f'culotte_{side}', (sx * 2.5 - 1.5, 6 + Y, 0.5), (3, 4, 3), PLUME_OR, share='culotte')
        m.cube(j, f'tarse_{side}', (sx * 2.5 - 0.5, 4 + Y, 1.5), (1, 2, 1), SERRE, share='tarse')
        m.cube(j, f'serres_{side}', (sx * 2.5 - 1.5, 3 + Y, -1), (3, 1, 4), SERRE, share='serres')
    q = m.bone('queue', (0, 13 + Y, 10), co)
    m.cube(q, 'queue_plumes', (-4, 12.5 + Y, 10), (8, 1, 10), QUEUE_F)
    return m


COLORS = {'racine': 0, 'corps': 1, 'tete': 2, 'aile_d': 4, 'aile_g': 4, 'machoire': 5, 'queue': 3, 'disque': 5}


def wings(up, fold=0.0, sweep=0.0, tip=0.0):
    out = {}
    for s, sx in (('d', 1), ('g', -1)):
        out[f'aile_{s}'] = (0, sweep * sx, up * sx)
        out[f'avant_aile_{s}'] = (0, -fold * 0.8 * sx, (tip - fold * 0.3) * sx)
        out[f'main_{s}'] = (0, fold * 1.3 * sx, (tip * 1.4 + fold * 0.3) * sx)
    return out


def flap(ph, amp=40, mid=6, fold_amt=22):
    c = math.cos(2 * math.pi * ph)
    lag = math.cos(2 * math.pi * (ph - 0.15))
    fold = fold_amt * max(0.0, math.sin(2 * math.pi * ph))
    return wings(mid + amp * c, fold, 0, 16 * (lag - c))


def animations(m):
    P, M, SC = ek.key_poses, ek.M, ek.SC
    L = 'linear'
    ALL = AILES + ['corps', 'cou', 'tete', 'machoire', 'queue', 'disque'] + JAMBES

    def cycle(a, T, amp, mid, extra, n=8, fold_amt=22):
        frames = []
        for i in range(n + 1):
            ph = i / n
            e = extra(ph) if callable(extra) else extra
            frames.append((T * ph, M(flap(ph, amp, mid, fold_amt), e), 'catmullrom'))
        P(a, frames, bones=ALL)

    def heave(a, T, h=1.4, n=8):
        P(a, [(T * i / n, {'corps': (0, -h * math.cos(2 * math.pi * i / n), 0)}, 'catmullrom') for i in range(n + 1)], 'position', bones=['corps'])

    # --- repos (0,8 s) : sur place, battements amples, corps dresse, serres pendantes, la tete scrute ; le disque palpite
    a = m.anim('repos', 0.8, 'loop')
    cycle(a, 0.8, 40, 12, lambda ph: {'corps': (14, 0, 0), 'cou': (8, 0, 0), 'tete': (0, 14 * math.sin(2 * math.pi * ph), 0),
                                       'jambe_d': (40, 0, 0), 'jambe_g': (40, 0, 0), 'queue': (6 + 4 * math.cos(2 * math.pi * ph), 0, 0)})
    heave(a, 0.8)
    P(a, [(0.8 * i / 4, {'disque': SC(1.0 + 0.04 * (i % 2))}, 'catmullrom') for i in range(5)], 'scale', bones=['disque'])

    # --- vol (0,6 s) : croisiere, corps a plat, ailes pointues, serres repliees
    a = m.anim('vol', 0.6, 'loop')
    cycle(a, 0.6, 34, 6, lambda ph: {'corps': (2, 0, 3 * math.sin(2 * math.pi * ph)), 'cou': (4, 0, 0), 'tete': (-2, 0, 0),
                                       'jambe_d': (-40, 0, 0), 'jambe_g': (-40, 0, 0), 'queue': (4, 0, 0)}, fold_amt=26)
    heave(a, 0.6, 1.0)

    # --- serres (1,4 s, frappe 0,6) : monte, plonge ailes repliees en fleche, file au ras du sol, serres lancees en avant,
    #     cabre en lacerant, puis remonte a grands coups d'ailes
    a = m.anim('serres', 1.4, 'once')
    plonge = M(wings(6, 56, -24, -12), {'corps': (-34, 0, 0), 'cou': (-10, 0, 0), 'tete': (-12, 0, 0), 'jambe_d': (-40, 0, 0), 'jambe_g': (-40, 0, 0),
                                        'queue': (-6, 0, 0)})
    file_ = M(wings(8, 16, -8, -4), {'corps': (-2, 0, 0), 'cou': (-4, 0, 0), 'tete': (-8, 0, 0), 'jambe_d': (40, 0, 0), 'jambe_g': (40, 0, 0), 'queue': (6, 0, 0)})
    serre = M(wings(26, 0, -16, 4), {'corps': (18, 0, 0), 'cou': (6, 0, 0), 'tete': (-4, 0, 0), 'machoire': (30, 0, 0),
                                     'jambe_d': (105, 0, 0), 'jambe_g': (95, 0, 0), 'queue': (34, 0, 0)})
    P(a, [(0, {}), (0.1, M(flap(0.5, 46, 8), {'corps': (20, 0, 0)})), (0.22, M(flap(0.0, 46, 8), {'corps': (20, 0, 0)})),
          (0.34, plonge), (0.46, file_), (0.55, M(file_, {'jambe_d': (20, 0, 0), 'jambe_g': (20, 0, 0), 'machoire': (14, 0, 0)})), (0.6, serre, L),
          (0.7, M(serre, {'jambe_d': (-55, 0, 0), 'jambe_g': (-45, 0, 0), 'machoire': (-24, 0, 0), 'corps': (-6, 0, 0)})),
          (0.85, M(flap(0.0, 50, 10), {'corps': (18, 0, 0)})), (1.0, M(flap(0.5, 50, 10), {'corps': (16, 0, 0)})),
          (1.15, M(flap(0.0, 46, 8), {'corps': (12, 0, 0)})), (1.4, {})], bones=ALL)
    P(a, [(0, {'corps': (0, 0, 0)}), (0.22, {'corps': (0, 3, 2)}), (0.34, {'corps': (0, -2, -2)}), (0.46, {'corps': (0, -6, -6)}),
          (0.6, {'corps': (0, -5, -9)}, L), (0.85, {'corps': (0, -1, -4)}), (1.4, {'corps': (0, 0, 0)})], 'position', bones=['corps'])

    # --- rayon (1,6 s, frappe 0,8) : se dresse ailes hautes en V, tete levee vers le ciel ; le disque grossit et palpite,
    #     puis la tete s'abat vers la proie et le rayon part ; tient la pose en vibrant, puis reprend son vol
    a = m.anim('rayon', 1.6, 'once')
    dresse = M(wings(52, 0, -18, -8), {'corps': (36, 0, 0), 'cou': (18, 0, 0), 'tete': (26, 0, 0), 'queue': (20, 0, 0), 'jambe_d': (10, 0, 0),
                                       'jambe_g': (10, 0, 0)})
    darde = M(wings(30, 0, -10, 6), {'corps': (24, 0, 0), 'cou': (-22, 0, 0), 'tete': (-24, 0, 0), 'machoire': (34, 0, 0), 'queue': (10, 0, 0),
                                     'jambe_d': (30, 0, 0), 'jambe_g': (30, 0, 0)})
    vib = [(0.85 + 0.06 * k, M(darde, wings(4 * (-1) ** k, 0, 0, 0), {'tete': (-24 + 2 * (-1) ** k, 0, 0)}), L) for k in range(7)]
    P(a, [(0, {}), (0.2, M(flap(0.5, 40, 10), {'corps': (24, 0, 0)})), (0.45, dresse), (0.7, M(dresse, wings(6, 0, 0, -4), {'tete': (30, 0, 0)})),
          (0.8, darde, L)] + vib + [(1.4, M(flap(0.0, 44, 8), {'corps': (16, 0, 0)})), (1.6, {})], bones=ALL)
    P(a, [(0, {'disque': SC(1)}), (0.3, {'disque': SC(1.05)}), (0.5, {'disque': SC(1.25)}), (0.6, {'disque': SC(1.15)}), (0.7, {'disque': SC(1.4)}),
          (0.8, {'disque': SC(1.1)}, L), (1.3, {'disque': SC(1.1)}), (1.6, {'disque': SC(1)})], 'scale', bones=['disque'])
    P(a, [(0, {'corps': (0, 0, 0)}), (0.45, {'corps': (0, 3, 2)}), (0.8, {'corps': (0, 2, -1)}, L), (1.3, {'corps': (0, 2, 0)}), (1.6, {'corps': (0, 0, 0)})],
      'position', bones=['corps'])

    # --- plumes (1,2 s, frappe 0,6) : rejette les ailes en arriere, puis les rabat d'un coup vers l'avant
    a = m.anim('plumes', 1.2, 'once')
    arme = M(wings(48, 6, -56, -24), {'corps': (46, 0, 0), 'cou': (22, 0, 0), 'tete': (20, 0, 0), 'queue': (26, 0, 0), 'jambe_d': (10, 0, 0),
                                      'jambe_g': (10, 0, 0)})
    frappe = M(wings(-24, 0, 58, 30), {'corps': (24, 0, 0), 'cou': (-16, 0, 0), 'tete': (-12, 0, 0), 'machoire': (30, 0, 0), 'queue': (-12, 0, 0),
                                       'jambe_d': (-30, 0, 0), 'jambe_g': (-30, 0, 0)})
    P(a, [(0, {}), (0.15, M(flap(0.5, 44, 8), {'corps': (24, 0, 0)})), (0.42, arme), (0.52, M(arme, wings(6, 0, -4, -4))), (0.6, frappe, L),
          (0.72, M(frappe, wings(-6, 0, 4, 4))), (0.9, M(flap(0.0, 46, 8), {'corps': (16, 0, 0)})), (1.05, M(flap(0.5, 44, 8), {'corps': (14, 0, 0)})),
          (1.2, {})], bones=ALL)
    P(a, [(0, {'corps': (0, 0, 0)}), (0.42, {'corps': (0, 3, 3)}), (0.6, {'corps': (0, 1, -3)}, L), (0.72, {'corps': (0, 0, -2)}), (1.2, {'corps': (0, 0, 0)})],
      'position', bones=['corps'])

    # --- degats (0,4 s)
    a = m.anim('degats', 0.4, 'once')
    choc = M(wings(-16, 36, 0, 10), {'corps': (-14, 0, 28), 'cou': (10, -12, 0), 'tete': (16, -14, 0), 'machoire': (34, 0, 0)})
    P(a, [(0, {}), (0.05, choc, L), (0.18, M(choc, {'corps': (-8, 0, -18)})), (0.4, {})], bones=ALL)

    # --- mort (2,0 s, figee) : se froisse, tournoie et s'abat sur le flanc, une aile etalee ; le disque s'eteint (retreci)
    a = m.anim('mort', 2.0, 'hold')
    froisse = M(wings(40, 60, -20, -30), {'corps': (-30, 0, 60), 'cou': (20, 20, 0), 'tete': (20, 20, 0), 'machoire': (40, 0, 0),
                                          'jambe_d': (30, 0, 0), 'jambe_g': (30, 0, 0)})
    sol = {'aile_d': (0, -10, -10), 'avant_aile_d': (0, 6, 4), 'main_d': (0, -10, 2), 'aile_g': (0, 30, 8), 'avant_aile_g': (0, -40, 4),
           'main_g': (0, 50, 2), 'corps': (0, 0, 4), 'cou': (-10, 30, -10), 'tete': (6, 30, -20), 'machoire': (16, 0, 0),
           'jambe_d': (-70, 0, 20), 'jambe_g': (-70, 0, -20), 'queue': (-8, 0, 0)}
    P(a, [(0, {}), (0.1, M(froisse, {'corps': (-20, 0, 30)})), (0.4, froisse), (0.6, M(froisse, {'corps': (-40, 0, 200)})), (0.8, M(froisse, {'corps': (-30, 0, 360)})),
          (1.0, M(sol, {'corps': (6, 0, 366)}), L), (1.12, M(sol, {'corps': (-4, 0, 360)})), (1.3, M(sol, {'corps': (0, 0, 362)})),
          (2.0, M(sol, {'corps': (0, 0, 364)}))], bones=ALL)
    P(a, [(0, {'corps': (0, 0, 0)}), (0.4, {'corps': (0, 2, 0)}), (1.0, {'corps': (0, -12, 0)}, L), (1.12, {'corps': (0, -10.5, 0)}), (1.25, {'corps': (0, -12, 0)}),
          (2.0, {'corps': (0, -12, 0)})], 'position', bones=['corps'])
    P(a, [(0, {'disque': SC(1)}), (1.0, {'disque': SC(1)}), (1.8, {'disque': SC(0.4)}), (2.0, {'disque': SC(0.4)})], 'scale', bones=['disque'])
