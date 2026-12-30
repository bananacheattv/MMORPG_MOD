# -*- coding: utf-8 -*-
"""Thalassar, le Leviathan Englouti : boss du Temple Englouti. « La mer garde le temple, et le temple garde la mer. » Le dieu
du temple englouti est un leviathan des abysses : un grand corps de serpent de mer qui jaillit du dallage inonde en S, ecailles
bleu nuit semees de points bioluminescents, ventre de plaques pales, haute nageoire dorsale, balanes et coraux sur la base.
Deux nageoires pectorales armees de griffes. Sa tete de murene geante porte le diademe d'or du temple ; collerettes de
branchies en eventail, yeux cyan, gueule a double rangee de crocs, et sur le front le leurre d'un poisson des abysses, une
perle de lumiere au bout d'une tige. Un pectoral d'or du temple pend sur son poitrail. Derriere lui, sa queue sort de l'eau.

Attaques : morsure (il se detend et mord devant lui), trombe (il crache une trombe d'eau qui file en ligne), tourbillons (des
tourbillons s'ouvrent sous les joueurs et les aspirent), queue (sa queue jaillit du sol sous les joueurs et frappe), corail (il
rugit vers la voute : une pluie de corail tombe), raz (il se dresse et retombe : raz-de-maree a sauter), abysses (au changement
de phase : il plonge a demi, invulnerable, et crache des bulles d'abysse vers les joueurs ; il faut les frapper pour les lui
renvoyer, quatre fois ; une bulle qu'on laisse passer eclate sur le joueur)."""
import math

import entity_kit as ek
from entity_kit import stamp
from style import (C_THA, GLOW_THA, ABYSSE, ABYSSE_DOS, VENTRE, NAGEOIRE, BIOLUM_T, DENTS, GUEULE, OR_TEMPLE, CORAIL_T, OR)

KEY = 'thalassar'
TITLE = 'Thalassar, le Léviathan Englouti'
CLS = 'Thalassar'
ENTITY_CLASS = 'ThalassarEntity'
VISIBLE_BOX = (3.0, 4.8, 0)
VIEW_SCALE = 2.0
SHEET_SCALE = 1.2
GIF_SCALE = 1.3
NOMS = ('Thalassar, le Léviathan Englouti', 'Thalassar, the Sunken Leviathan')
SONS = {
    'eveil': (1, 'Le léviathan surgit des eaux', 'The leviathan rises from the water'),
    'cri': (2, 'Thalassar siffle', 'Thalassar hisses'),
    'rugissement': (2, 'Thalassar rugit', 'Thalassar roars'),
    'chant': (1, 'Le chant des abysses', 'The song of the deep'),
    'morsure': (1, 'Les mâchoires claquent', 'The jaws snap'),
    'trombe': (1, 'Une trombe d’eau jaillit', 'A waterspout bursts'),
    'tourbillon': (1, 'Les eaux tourbillonnent', 'The waters swirl'),
    'queue': (3, 'La queue frappe le sol', 'The tail slams the ground'),
    'corail': (3, 'Du corail s’écrase', 'Coral crashes down'),
    'raz': (1, 'Un raz-de-marée déferle', 'A tidal wave surges'),
    'plongee': (1, 'Le léviathan plonge', 'The leviathan dives'),
    'bulle': (1, 'Une bulle d’abysse est crachée', 'An abyssal bubble is spat'),
    'renvoi': (3, 'La bulle est renvoyée', 'The bubble is sent back'),
    'eclate': (1, 'Une bulle éclate', 'A bubble bursts'),
    'touche': (3, 'Le léviathan est touché', 'The leviathan is struck'),
    'carapace': (1, 'Sa garde se brise', 'Its guard breaks'),
    'pas': (4, 'Les eaux remuent', 'The water stirs'),
    'mort': (1, 'Le léviathan sombre', 'The leviathan sinks'),
    'ambiance': (2, 'Eaux profondes et gouttes', 'Deep water and drips'),
}
FRAPPES = {'eveil': 3.0, 'morsure': 0.6, 'trombe': 0.9, 'tourbillons': 0.8, 'queue': 0.7, 'corail': 0.8, 'raz': 1.1, 'abysses': 1.0,
           'crache': 0.4}

OEIL = stamp(['.ee.', 'eEEe', '.ee.'], C_THA, glow=GLOW_THA, ay='c')
DIADEME = stamp(['.g...g...g.', 'gGg.gGg.gGg', 'ggggggggggg'], C_THA, glow='', ay='b')

# trace du corps : points (y, z) de la base au cou ; largeurs
PATH = [(-6, 10), (6, 15), (17, 16), (27, 13), (36, 7), (44, 0), (51, -6), (58, -10), (64, -12)]
WID = [24, 23, 21, 19, 17, 15, 14, 13]
NS = len(WID)
SEGS = [f'seg_{k}' for k in range(NS)]
ARM_SEG = 5
QUEUE = [f'queue_{k}' for k in range(3)]
BRANCHIES = ['branchie_d', 'branchie_g']
BRAS = ['bras_d', 'bras_g', 'griffe_d', 'griffe_g']
ALLB = SEGS + ['tete', 'machoire', 'leurre'] + BRANCHIES + BRAS + QUEUE


def build():
    m = ek.Model(KEY, TITLE)
    m.bone('racine', (0, 0, 0))
    parent = 'racine'
    for k in range(NS):
        (y0, z0), (y1, z1) = PATH[k], PATH[k + 1]
        ln = int(round(math.hypot(y1 - y0, z1 - z0))) + 2
        tilt = math.degrees(math.atan2(z1 - z0, y1 - y0))       # axe +Y du cube vers le point suivant
        w = WID[k]
        d = int(w * 0.85)
        b = m.bone(f'seg_{k}', (0, y0, z0), parent)
        org = (0, y0, z0)
        m.cube(b, f'seg_{k}_c', (-w / 2, y0, z0 - d / 2), (w, ln, d), ABYSSE_DOS if k < 3 else ABYSSE, rot=(tilt, 0, 0), origin=org)
        m.cube(b, f'seg_{k}_ventre', (-w / 2 + 3, y0 + 1, z0 - d / 2 - 1.5), (w - 6, ln - 2, 2), VENTRE, rot=(tilt, 0, 0), origin=org)
        m.cube(b, f'seg_{k}_dorsale', (-1, y0, z0 + d / 2 - 1), (2, ln, max(3, 8 - k // 2)), NAGEOIRE, rot=(tilt, 0, 0), origin=org)
        parent = b
        if k < 2:                                                # balanes et coraux a la base
            for j, (sx, yy, rz) in enumerate(((1, 4, -2), (-1, 8, 3), (1, 10, 5))):
                x = sx * (w / 2 - 1)
                m.cube(b, f'corail_{k}_{j}', (x - 1.5, y0 + yy, z0 + rz - 1.5), (3, 6 - j, 3), CORAIL_T, rot=(tilt, 0, 20 * sx), origin=org, share=f'corail_{6 - j}')
        if k == 3:                                               # bracelets d'or du temple autour du corps
            m.cube(b, 'bracelet', (-w / 2 - 0.5, y0 + 6, z0 - d / 2 - 0.5), (w + 1, 3, d + 1), OR_TEMPLE, rot=(tilt, 0, 0), origin=org)
        if k == ARM_SEG:                                         # pectoral d'or du temple
            m.cube(b, 'pectoral', (-6, y0 + 2, z0 - d / 2 - 3), (12, 9, 2), OR_TEMPLE, rot=(tilt, 0, 0), origin=org)
            m.cube(b, 'pectoral_perle', (-2, y0 + 4, z0 - d / 2 - 4), (4, 4, 1), BIOLUM_T, rot=(tilt, 0, 0), origin=org)
            m.cube(b, 'collier', (-w / 2 - 0.5, y0 + 9, z0 - d / 2 - 0.5), (w + 1, 2, d + 1), OR, rot=(tilt, 0, 0), origin=org)
            # nageoires pectorales a griffes
            for s, sx in (('d', 1), ('g', -1)):
                x = sx * (w / 2)
                ba = m.bone(f'bras_{s}', (x, y0 + 6, z0 - 2), b, rot=(-20, 0, 35 * sx))
                m.cube(ba, f'bras_{s}_epaule', (x - 4 + sx * 1, y0 + 1, z0 - 6), (8, 8, 8), ABYSSE_DOS, share='epaule')
                m.cube(ba, f'bras_{s}_c', (x - 3 + sx * 1, y0 - 13, z0 - 5.5), (6, 16, 7), ABYSSE, share='bras', mirror=sx < 0)
                m.cube(ba, f'bras_{s}_or', (x - 3.5 + sx * 1, y0 - 9, z0 - 6), (7, 3, 8), OR_TEMPLE, share='bras_or')
                m.cube(ba, f'bras_{s}_nageoire', (x - 0.5 + sx * 4, y0 - 15, z0 - 1), (1, 20, 14), NAGEOIRE, rot=(-10, 0, 0), origin=(x, y0 + 4, z0), share='bras_nag')
                gr = m.bone(f'griffe_{s}', (x + sx * 1, y0 - 13, z0 - 2), ba)
                for j in range(3):
                    m.cube(gr, f'griffe_{s}_{j}', (x + sx * 1 - 3 + j * 2.5, y0 - 21, z0 - 6), (1, 9, 2), DENTS, rot=(-30, 0, 0), origin=(x, y0 - 13, z0 - 4),
                           share='griffe')
    # tete de murene : crane allonge vers l'avant, arcades epaisses, diademe d'or, yeux cyan, leurre sur le front,
    # collerettes de branchies ; machoire articulee a double rangee de crocs
    y5, z5 = PATH[NS]
    te = m.bone('tete', (0, y5 - 2, z5 + 2), parent)
    m.cube(te, 'crane', (-9, y5 - 2, z5 - 14), (18, 12, 20), ABYSSE)
    m.cube(te, 'nuque', (-7, y5 + 1, z5 + 4), (14, 9, 6), ABYSSE_DOS)
    m.cube(te, 'museau', (-7, y5 - 1, z5 - 28), (14, 9, 14), ABYSSE)
    m.cube(te, 'narines', (-5, y5 + 8, z5 - 27), (10, 2, 6), ABYSSE_DOS)
    m.cube(te, 'dents_h', (-6.5, y5 - 3, z5 - 27.5), (13, 2, 22), DENTS)
    m.cube(te, 'croc_d', (4.5, y5 - 6, z5 - 27), (2, 4, 2), DENTS, share='croc')
    m.cube(te, 'croc_g', (-6.5, y5 - 6, z5 - 27), (2, 4, 2), DENTS, share='croc')
    m.cube(te, 'palais', (-6, y5 - 2, z5 - 27), (12, 1, 21), GUEULE)
    for s, sx in (('d', 1), ('g', -1)):
        m.cube(te, f'oeil_{s}', (8 if sx > 0 else -10, y5 + 4, z5 - 12), (2, 3, 5), BIOLUM_T, share='oeil')
        m.cube(te, f'arcade_{s}', (sx * 7.5 - 2.5, y5 + 8, z5 - 15), (5, 3, 9), ABYSSE_DOS, share='arcade')
        m.cube(te, f'corne_{s}', (sx * 7.5 - 1, y5 + 9, z5 - 6), (2, 3, 10), OR_TEMPLE, rot=(-20, 0, 0), origin=(sx * 7.5, y5 + 10, z5 - 6), share='corne')
    m.cube(te, 'diademe', (-9.5, y5 + 9, z5 - 9), (19, 4, 2), OR_TEMPLE, deco={'north': [DIADEME]})
    m.cube(te, 'diademe_cote', (-9.5, y5 + 9, z5 - 9), (19, 2, 13), OR)
    m.cube(te, 'diademe_joyau', (-1.5, y5 + 10, z5 - 10), (3, 3, 1), BIOLUM_T)
    m.cube(te, 'crete', (-1, y5 + 10, z5 - 4), (2, 6, 16), NAGEOIRE)
    lu = m.bone('leurre', (0, y5 + 10, z5 - 13), te)
    m.cube(lu, 'leurre_tige', (-0.5, y5 + 10, z5 - 14), (1, 14, 1), ABYSSE, rot=(-40, 0, 0), origin=(0, y5 + 10, z5 - 13))
    m.cube(lu, 'leurre_tige2', (-0.5, y5 + 20, z5 - 30), (1, 1, 8), ABYSSE)
    m.cube(lu, 'leurre_perle', (-2.5, y5 + 15, z5 - 33), (5, 5, 5), BIOLUM_T)
    for s, sx in (('d', 1), ('g', -1)):
        br = m.bone(f'branchie_{s}', (sx * 9, y5 + 3, z5 - 2), te)
        m.cube(br, f'branchie_{s}_c', (sx * 9 - 0.5 + sx * 1, y5 - 5, z5 - 4), (1, 18, 13), NAGEOIRE, rot=(0, -24 * sx, 0), origin=(sx * 9, y5 + 3, z5 - 2),
               share='branchie')
    mc = m.bone('machoire', (0, y5 - 2, z5 + 1), te)
    m.cube(mc, 'machoire_c', (-7, y5 - 8, z5 - 26), (14, 6, 24), ABYSSE)
    m.cube(mc, 'machoire_ventre', (-6, y5 - 9, z5 - 24), (12, 1, 21), VENTRE)
    m.cube(mc, 'barbillon', (-1, y5 - 14, z5 - 22), (2, 6, 2), NAGEOIRE)
    m.cube(mc, 'dents_b', (-6.5, y5 - 3, z5 - 25.5), (13, 2, 20), DENTS)
    m.cube(mc, 'langue', (-4, y5 - 3.5, z5 - 20), (8, 1, 16), GUEULE)
    # queue qui sort de l'eau derriere lui
    qp = 'racine'
    pts = [(14, -4, 26), (16, 10, 30), (17, 20, 32), (18, 27, 33)]
    for k in range(3):
        (x0, y0, z0), (x1, y1, z1) = pts[k], pts[k + 1]
        ln = int(round(math.hypot(y1 - y0, z1 - z0))) + 2
        tilt = math.degrees(math.atan2(z1 - z0, y1 - y0))
        w = (10, 8, 6)[k]
        q = m.bone(f'queue_{k}', (x0, y0, z0), qp)
        m.cube(q, f'queue_{k}_c', (x0 - w / 2, y0, z0 - w / 2), (w, ln, w), ABYSSE, rot=(tilt, 0, 0), origin=(x0, y0, z0), share=f'queue_{k}')
        qp = q
    m.cube(qp, 'queue_nageoire', (17.5, 26, 27), (1, 14, 14), NAGEOIRE, rot=(20, 0, 0), origin=(18, 27, 33))
    return m


COLORS = {'racine': 0, 'seg_0': 0, 'seg_1': 0, 'seg_2': 0, 'seg_3': 1, 'seg_4': 1, 'seg_5': 1, 'seg_6': 1, 'seg_7': 1, 'tete': 2, 'machoire': 3, 'leurre': 5, 'bras_d': 4, 'bras_g': 4}


def animations(m):
    SC = ek.SC
    L = 'linear'
    P = ek.key_poses

    MAPG = {'L1': ('seg_0', 'seg_1'), 'L2': ('seg_2', 'seg_3'), 'U1': ('seg_4', 'seg_5'), 'U2': ('seg_6', 'seg_7')}

    def M(*ds):
        """Fusionne des poses ; L1/L2 (bas du corps) et U1/U2 (cou) sont repartis sur deux segments chacun."""
        out = {}
        for d in ds:
            for k, v in d.items():
                if k in MAPG:
                    for s in MAPG[k]:
                        out[s] = tuple(x / 2 for x in v)
                else:
                    out[k] = v
        return out
    pose = {k: (0, 0, 0) for k in ALLB}
    pose.update({'bras_d': (10, 0, 0), 'bras_g': (10, 0, 0)})

    def wave(amp_x=4, amp_z=5, k0=0.0):
        """Ondulation du corps : petites rotations dephasees le long des segments."""
        out = []
        for j in range(NS):
            out.append((j, amp_x * math.sin(k0 - j * 0.8), amp_z * math.sin(k0 - j * 0.7)))
        return out

    def undulate(a, dur, n=1, ax=4, az=5, extra=None):
        ks = []
        for i in range(9):
            t = dur * i / 8
            ph = 2 * math.pi * n * i / 8
            d = dict(pose)
            if extra:
                d.update(extra)
            for j, rx, rz in wave(ax, az, ph):
                b = SEGS[j]
                base = d.get(b, (0, 0, 0))
                d[b] = (base[0] + rx, base[1], base[2] + rz)
            ks.append((t, d, 'catmullrom'))
        P(a, ks, bones=ALLB)

    def lure(a, dur, amp=10):
        ek.sway(a, ['leurre'], dur, amp, axis=0)
        ek.sway(a, BRANCHIES, dur / 2, 12, axis=1, phase_step=0.5)
        ek.sway(a, QUEUE, dur, 10, axis=2, phase_step=0.2)

    def root(a, frames):
        P(a, frames, 'position', bones=['racine'])

    # --- repos (4 s) : ondule lentement, le leurre se balance, les branchies battent, la queue fouette doucement
    a = m.anim('repos', 4.0, 'loop')
    undulate(a, 4.0, 1, 3, 4)
    lure(a, 2.0)

    # --- marche (2 s) : il glisse dans l'eau, ondulations plus fortes
    a = m.anim('marche', 2.0, 'loop')
    undulate(a, 2.0, 1, 5, 8, {'U1': (-8, 0, 0), 'tete': (-6, 0, 0)})
    lure(a, 1.0, 14)

    # --- eveil (4,4 s, frappe 3,0) : il surgit du dallage inonde en tournoyant, se deploie, ouvre la gueule et rugit
    a = m.anim('eveil', 4.4, 'once')
    replie = M(pose, {'L1': (-30, 0, 0), 'L2': (-30, 0, 0), 'U1': (-20, 0, 0), 'tete': (-30, 0, 0), 'bras_d': (-20, 0, -40), 'bras_g': (-20, 0, 40)})
    dresse = M(pose, {'L1': (6, 0, 0), 'L2': (10, 0, 0), 'U1': (14, 0, 0), 'U2': (10, 0, 0), 'tete': (30, 0, 0), 'machoire': (-40, 0, 0),
                      'bras_d': (40, 0, 50), 'bras_g': (40, 0, -50)})
    P(a, [(0, replie), (1.6, replie), (2.4, M(dresse, {'machoire': (0, 0, 0), 'tete': (10, 0, 0)})), (3.0, dresse, L), (3.8, dresse), (4.4, pose)], bones=ALLB)
    root(a, [(0, {'racine': (0, -70, 0)}), (0.6, {'racine': (0, -70, 0)}), (2.0, {'racine': (0, -8, 0)}), (2.6, {'racine': (0, 2, 0)}), (3.2, {'racine': (0, 0, 0)})])
    P(a, [(0, {'racine': (0, 0, 0)}), (0.6, {'racine': (0, 0, 0)}), (2.6, {'racine': (0, 360, 0)})], bones=['racine'])
    lure(a, 1.0, 16)

    # --- morsure (1,2 s, frappe 0,6) : se ramasse en arriere, gueule ouverte, puis se detend et mord devant lui
    a = m.anim('morsure', 1.2, 'once')
    arme = M(pose, {'L2': (10, 0, 0), 'U1': (18, 0, 0), 'U2': (12, 0, 0), 'tete': (10, 0, 0), 'machoire': (-50, 0, 0)})
    mord = M(pose, {'L1': (-14, 0, 0), 'L2': (-18, 0, 0), 'U1': (-16, 0, 0), 'U2': (-10, 0, 0), 'tete': (-14, 0, 0), 'machoire': (0, 0, 0)})
    P(a, [(0, pose), (0.4, arme), (0.55, M(mord, {'machoire': (-40, 0, 0)}), L), (0.6, mord, L), (0.9, mord), (1.2, pose)], bones=ALLB)
    lure(a, 0.6, 18)

    # --- trombe (1,8 s, frappe 0,9) : se dresse, gonfle les branchies, puis crache la trombe devant lui
    a = m.anim('trombe', 1.8, 'once')
    gonfle = M(pose, {'U1': (14, 0, 0), 'U2': (14, 0, 0), 'tete': (24, 0, 0), 'machoire': (-20, 0, 0), 'branchie_d': (0, -30, 0), 'branchie_g': (0, 30, 0)})
    crache = M(pose, {'U1': (-6, 0, 0), 'U2': (-8, 0, 0), 'tete': (-10, 0, 0), 'machoire': (-55, 0, 0), 'branchie_d': (0, 20, 0), 'branchie_g': (0, -20, 0)})
    P(a, [(0, pose), (0.7, gonfle), (0.9, crache, L), (1.4, crache), (1.8, pose)], bones=ALLB)

    # --- tourbillons (1,6 s, frappe 0,8) : il tourne sur lui-meme dans l'eau, les bras ouverts
    a = m.anim('tourbillons', 1.6, 'once')
    ouvre = M(pose, {'bras_d': (60, 0, 60), 'bras_g': (60, 0, -60), 'tete': (10, 0, 0), 'machoire': (-25, 0, 0)})
    P(a, [(0, pose), (0.5, ouvre), (1.2, ouvre), (1.6, pose)], bones=ALLB)
    P(a, [(0, {'racine': (0, 0, 0)}), (0.4, {'racine': (0, 0, 0)}), (1.3, {'racine': (0, 360, 0)}, L)], bones=['racine'])

    # --- queue (1,4 s, frappe 0,7) : plonge a demi, la queue dresse et s'abat
    a = m.anim('queue', 1.4, 'once')
    plonge = M(pose, {'L2': (-16, 0, 0), 'U1': (-16, 0, 0), 'tete': (-20, 0, 0), 'queue_0': (20, 0, 0), 'queue_1': (30, 0, 0), 'queue_2': (30, 0, 0)})
    abat = M(pose, {'L2': (-8, 0, 0), 'tete': (-6, 0, 0), 'queue_0': (-40, 0, 0), 'queue_1': (-40, 0, 0), 'queue_2': (-30, 0, 0)})
    P(a, [(0, pose), (0.5, plonge), (0.7, abat, L), (1.0, abat), (1.4, pose)], bones=ALLB)
    root(a, [(0, {}), (0.5, {'racine': (0, -10, 0)}), (0.7, {'racine': (0, -6, 0)}), (1.4, {})])

    # --- corail (1,6 s, frappe 0,8) : rugit vers la voute, la gueule grande ouverte
    a = m.anim('corail', 1.6, 'once')
    leve = M(pose, {'U1': (20, 0, 0), 'U2': (24, 0, 0), 'tete': (40, 0, 0), 'machoire': (-60, 0, 0), 'bras_d': (60, 0, 40), 'bras_g': (60, 0, -40)})
    P(a, [(0, pose), (0.6, M(leve, {'machoire': (-10, 0, 0)})), (0.8, leve, L), (1.3, leve), (1.6, pose)], bones=ALLB)
    lure(a, 0.4, 20)

    # --- raz (2,2 s, frappe 1,1) : se dresse de toute sa hauteur puis s'abat de tout son poids vers l'avant
    a = m.anim('raz', 2.2, 'once')
    haut = M(pose, {'L1': (10, 0, 0), 'L2': (12, 0, 0), 'U1': (14, 0, 0), 'tete': (20, 0, 0), 'machoire': (-30, 0, 0), 'bras_d': (120, 0, 30),
                    'bras_g': (120, 0, -30)})
    chute = M(pose, {'L1': (-24, 0, 0), 'L2': (-26, 0, 0), 'U1': (-20, 0, 0), 'tete': (-16, 0, 0), 'bras_d': (60, 0, 10), 'bras_g': (60, 0, -10)})
    P(a, [(0, pose), (0.8, haut), (1.1, chute, L), (1.6, chute), (2.2, pose)], bones=ALLB)
    root(a, [(0, {}), (0.8, {'racine': (0, 8, 0)}), (1.1, {'racine': (0, -4, 0)}, L), (1.6, {'racine': (0, -3, 0)}), (2.2, {})])

    # --- abysses (2,4 s, boucle) : a demi plonge, enroule, gueule entrouverte, le leurre brille et balance, branchies qui battent
    a = m.anim('abysses', 2.4, 'loop')
    abri = M(pose, {'L2': (-14, 0, 0), 'U1': (8, 0, 0), 'U2': (10, 0, 0), 'tete': (-6, 0, 0), 'machoire': (-15, 0, 0), 'bras_d': (30, 0, -30),
                    'bras_g': (30, 0, 30)})
    undulate(a, 2.4, 1, 2, 4, abri)
    root(a, [(0, {'racine': (0, -8, 0)}), (1.2, {'racine': (0, -10, 0)}), (2.4, {'racine': (0, -8, 0)})])
    lure(a, 1.2, 14)

    # --- crache (0,8 s, frappe 0,4) : il crache une bulle d'abysse
    a = m.anim('crache', 0.8, 'once')
    c0 = M(abri, {'tete': (14, 0, 0), 'machoire': (-10, 0, 0), 'branchie_d': (0, -30, 0), 'branchie_g': (0, 30, 0)})
    c1 = M(abri, {'tete': (-14, 0, 0), 'machoire': (-50, 0, 0)})
    P(a, [(0, abri), (0.3, c0), (0.4, c1, L), (0.6, c1), (0.8, abri)], bones=ALLB)
    root(a, [(0, {'racine': (0, -8, 0)}), (0.8, {'racine': (0, -8, 0)})])

    # --- degats (0,5 s) : se tord, gueule ouverte
    a = m.anim('degats', 0.5, 'once')
    choc = M(pose, {'U1': (14, 10, 0), 'U2': (10, 10, 0), 'tete': (20, -16, 6), 'machoire': (-40, 0, 0)})
    P(a, [(0, pose), (0.08, choc, L), (0.25, M(choc, {'tete': (6, -4, 0)})), (0.5, pose)], bones=ALLB)

    # --- mort (3,6 s, figee) : un dernier rugissement, puis il s'effondre et sombre dans les eaux
    a = m.anim('mort', 3.6, 'hold')
    cri = M(pose, {'U1': (16, 0, 0), 'U2': (20, 0, 0), 'tete': (36, 0, 0), 'machoire': (-60, 0, 0), 'bras_d': (80, 0, 60), 'bras_g': (80, 0, -60)})
    tombe = M(pose, {'L1': (-30, 0, 10), 'L2': (-30, 0, 10), 'U1': (-24, 0, 6), 'tete': (-20, 0, 10), 'machoire': (-30, 0, 0), 'bras_d': (-10, 0, -40),
                     'bras_g': (-10, 0, 40), 'queue_0': (-40, 0, 0), 'queue_1': (-40, 0, 0)})
    P(a, [(0, pose), (0.4, cri, L), (1.2, cri), (2.2, tombe), (3.6, tombe)], bones=ALLB)
    root(a, [(0, {}), (1.2, {}), (2.2, {'racine': (0, -10, 0)}), (3.6, {'racine': (0, -40, 0)})])
    return m
