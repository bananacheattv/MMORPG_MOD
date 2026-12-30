# -*- coding: utf-8 -*-
"""Libellame : libellule geante des serres des Jardins Suspendus, elevee jadis pour garder les bassins. Thorax d'emeraude
metallique, long abdomen bleu-turquoise annele de noir et tache d'or, termine par un dard en lame ; enormes yeux composes
turquoise qui luisent ; quatre ailes longues et fines, affutees comme des lames d'acier (bord d'attaque presque blanc,
nervures sombres, cellules irisees, pterostigma turquoise). Elle vole sur place en bourdonnant, puis fonce d'un coup.

Attaques : fauche (recule, puis traverse sa cible en ligne droite, ailes en avant comme des lames), essaim de lames (fait
vibrer ses ailes et en arrache des eclats d'acier qui tournoient vers la cible), pique (monte a la verticale de sa proie,
recourbe l'abdomen sous elle et tombe dard en avant)."""
import math

import entity_kit as ek
from entity_kit import Mat
from style import THORAX, ABDO, OEIL, PATTE, OR, DARD, P_AILE, aile_lame

KEY = 'libellame'
TITLE = 'Libellame'
CLS = 'Libellame'
ENTITY_CLASS = 'LibellameEntity'
VISIBLE_BOX = (1.6, 0.8, 0)
VIEW_SCALE = 3.4
SHEET_SCALE = 2.4
GIF_SCALE = 2.4
NOMS = ('Libellame', 'Bladefly')
SONS = {
    'bourdon': (3, 'Des ailes bourdonnent', 'Wings buzz'),
    'crisse': (2, 'La Libellame crisse', 'The Bladefly chitters'),
    'fonce': (1, 'La Libellame fonce', 'The Bladefly darts'),
    'tranche': (2, 'Des ailes tranchent', 'Wings slice'),
    'vibre': (1, 'Des ailes vibrent', 'Wings vibrate'),
    'lames': (1, 'Des lames tournoient', 'Blades whirl'),
    'touche': (2, 'Un eclat de lame frappe', 'A blade shard hits'),
    'pique': (1, 'La Libellame pique', 'The Bladefly dives'),
    'impact': (1, 'Le dard frappe le sol', 'The stinger strikes the ground'),
    'cri': (2, 'La Libellame grince', 'The Bladefly screeches'),
    'mort': (1, 'Les ailes de la Libellame se brisent', 'The Bladefly\'s wings shatter'),
    'ambiance': (2, 'Un bourdonnement', 'A buzzing'),
}
FRAPPES = {'fauche': 0.45, 'essaim': 0.7, 'pique': 0.8}

Y = 8                                                              # vol : les pattes ne passent pas sous les pieds
AILES = ['aile_av_d', 'aile_ar_d', 'aile_av_g', 'aile_ar_g']
ABDOMEN = ['abdo_0', 'abdo_1', 'abdo_2', 'abdo_3', 'dard']
PATTES = [f'patte_{s}{k}' for s in 'dg' for k in range(3)]


def _round_tip(u, ch):
    return ch * math.sqrt(max(0.0, 1.0 - ((u - 0.8) / 0.2) ** 2)) if u > 0.8 else ch


def wing_front(ax, z):
    """Aile avant (racine ax = 3, 26 texels) : etroite, bord d'attaque presque droit, bout arrondi."""
    if not 3.0 <= ax <= 29.0:
        return False, 0, 0, 0
    u = (ax - 3.0) / 26.0
    ch = _round_tip(u, 3.2 + 1.4 * math.sin(math.pi * min(1.0, u * 1.1)))
    lead = -4.6 + 0.5 * u + (1.0 - (ch / max(0.01, 3.2 + 1.4 * math.sin(math.pi * min(1.0, u * 1.1))))) * 1.4
    if not lead <= z <= lead + ch:
        return False, 0, 0, 0
    return True, z - lead, lead + ch - z, u


def wing_rear(ax, z):
    """Aile arriere (25 texels) : base large (champ anal), puis effilee."""
    if not 3.0 <= ax <= 28.0:
        return False, 0, 0, 0
    u = (ax - 3.0) / 25.0
    base = 3.0 + 4.2 * (1.0 - u) ** 2.2 + 1.0 * math.sin(math.pi * u)
    ch = _round_tip(u, base)
    lead = 0.4 + 0.4 * u + (1.0 - ch / max(0.01, base)) * 1.4
    if not lead <= z <= lead + ch:
        return False, 0, 0, 0
    return True, z - lead, lead + ch - z, u


AILE_AV = Mat(P_AILE, level=0.7, noise=0.05, decos=[aile_lame(wing_front)])
AILE_AR = Mat(P_AILE, level=0.7, noise=0.05, decos=[aile_lame(wing_rear)])


def build():
    m = ek.Model(KEY, TITLE)
    m.bone('racine', (0, 0, 0))
    co = m.bone('corps', (0, 14 + Y, 0), 'racine')
    # thorax trapu d'emeraude (penche, plus haut a l'arriere ou s'attachent les ailes)
    m.cube(co, 'thorax', (-3, 11 + Y, -4), (6, 6, 8), THORAX)
    m.cube(co, 'thorax_dos', (-2.5, 17 + Y, -2), (5, 1, 5), THORAX)
    m.cube(co, 'prothorax', (-2, 12 + Y, -5), (4, 4, 1), THORAX)
    # tete : deux enormes yeux composes qui se touchent sur le dessus, front et levre d'or, mandibules
    te = m.bone('tete', (0, 15 + Y, -5), co)
    m.cube(te, 'front', (-2.5, 11.5 + Y, -9), (5, 4, 4), THORAX)
    m.cube(te, 'oeil_d', (0.5, 13 + Y, -10), (3, 4, 5), OEIL, rot=(0, 0, -8), origin=(0.5, 13 + Y, -7.5))
    m.cube(te, 'oeil_g', (-3.5, 13 + Y, -10), (3, 4, 5), OEIL, rot=(0, 0, 8), origin=(-0.5, 13 + Y, -7.5))
    m.cube(te, 'levre', (-1.5, 11 + Y, -10), (3, 2, 1), OR)
    ma = m.bone('machoire', (0, 11.5 + Y, -9.5), te)
    for k, sx in enumerate((1, -1)):
        m.cube(ma, f'mandibule_{k}', (sx * 1.0 - 0.5, 9.5 + Y, -10.5), (1, 2, 1), DARD, share='mandibule', rot=(0, 0, 12 * sx),
               origin=(sx * 1.0, 11.5 + Y, -10))
    # ailes-lames : plaques d'un texel, avant etroites, arriere a base large
    for side, sx in (('d', 1), ('g', -1)):
        def X(a, w):
            return a if sx > 0 else -a - w
        av = m.bone(f'aile_av_{side}', (sx * 3, 17 + Y, -2.5), co)
        m.cube(av, f'aile_av_{side}_c', (X(3, 26), 16.5 + Y, -5), (26, 1, 6), AILE_AV)
        ar = m.bone(f'aile_ar_{side}', (sx * 3, 17 + Y, 1.0), co)
        m.cube(ar, f'aile_ar_{side}_c', (X(3, 25), 16.5 + Y, 0), (25, 1, 8), AILE_AR)
    # six pattes epineuses repliees sous le thorax (panier de chasse)
    for side, sx in (('d', 1), ('g', -1)):
        for k, z in enumerate((-3.0, -0.5, 2.0)):
            p = m.bone(f'patte_{side}{k}', (sx * 2, 11.5 + Y, z), co, rot=(-35 + 15 * k, 0, sx * 25))
            m.cube(p, f'cuisse_{side}{k}', (sx * 2 - 0.5, 8.5 + Y, z - 0.5), (1, 3, 1), PATTE, share='cuisse')
            m.cube(p, f'tibia_{side}{k}', (sx * 2 - 0.5, 7.5 + Y, z - 2.5), (1, 1, 3), PATTE, share='tibia')
    # long abdomen annele, en quatre troncons qui ondulent, termine par un dard en lame et deux cerques
    widths = ((4, 3, 6), (3, 3, 7), (2, 2, 7), (2, 2, 6))
    prev, z = co, 4.0
    for k, (w, h, ln) in enumerate(widths):
        b = m.bone(f'abdo_{k}', (0, 14 + Y, z), prev)
        m.cube(b, f'abdo_{k}_c', (-w / 2, 14 + Y - h / 2 - (0.5 if k == 0 else 0), z), (w, h, ln), ABDO)
        prev, z = b, z + ln
    da = m.bone('dard', (0, 14 + Y, z), prev)
    m.cube(da, 'lame_dard', (-0.5, 13 + Y, z), (1, 2, 6), DARD)
    for k, sx in enumerate((1, -1)):
        m.cube(da, f'cerque_{k}', (sx * 1.0 - 0.5, 14 + Y, z), (1, 1, 4), DARD, share='cerque', rot=(0, 14 * sx, 0), origin=(sx * 1.0, 14.5 + Y, z))
    return m


COLORS = {'racine': 0, 'corps': 1, 'tete': 2, 'aile_av_d': 4, 'aile_av_g': 4, 'abdo_0': 3, 'machoire': 5}


def wings(fa, ra, sweep_f=0.0, sweep_r=0.0, pitch=0.0):
    """Ailes : fa/ra = levee (degres) avant/arriere, sweep > 0 = vers l'avant, pitch = incidence (bord d'attaque en bas)."""
    out = {}
    for s, sx in (('d', 1), ('g', -1)):
        out[f'aile_av_{s}'] = (pitch, sweep_f * sx, fa * sx)
        out[f'aile_ar_{s}'] = (pitch, -sweep_r * sx, ra * sx)
    return out


def buzz(ph, amp=34, mid=6):
    """Battement rapide : avant et arriere en opposition de phase (vol de libellule)."""
    c = math.cos(2 * math.pi * ph)
    return wings(mid + amp * c, mid - amp * c, 0, 0, 8 * math.sin(2 * math.pi * ph))


def tail(ph, amp=1.0, up=0.0):
    """Abdomen : legere onde verticale qui court vers le dard ; up > 0 releve tout l'abdomen."""
    w = 2 * math.pi * ph
    return {f'abdo_{k}': (-up * (0.3 + 0.2 * k) + amp * (2 + k) * math.sin(w - 0.7 * k), amp * 1.5 * math.sin(w * 0.5 - 0.5 * k), 0)
            for k in range(4)}


def animations(m):
    P, M, SC = ek.key_poses, ek.M, ek.SC
    L = 'linear'
    ALL = AILES + ABDOMEN + PATTES + ['corps', 'tete', 'machoire']

    def hover(a, T, beats, extra, amp=34, mid=6, tail_amp=1.0, up=0.0):
        n = beats * 4
        fr = []
        for i in range(n + 1):
            ph = i / 4.0
            e = extra(i / n) if callable(extra) else extra
            fr.append((T * i / n, M(buzz(ph, amp, mid), tail(i / n, tail_amp, up), e), 'catmullrom'))
        P(a, fr, bones=ALL)

    def heave(a, T, h=1.0, n=8):
        P(a, [(T * i / n, {'corps': (0, -h * math.cos(2 * math.pi * i / n), 0)}, 'catmullrom') for i in range(n + 1)], 'position', bones=['corps'])

    # --- repos (0,8 s) : vol sur place, corps legerement cabre, la tete pivote, l'abdomen ondule
    a = m.anim('repos', 0.8, 'loop')
    hover(a, 0.8, 4, lambda u: {'corps': (6, 0, 2 * math.sin(2 * math.pi * u)), 'tete': (0, 14 * math.sin(2 * math.pi * u), 0)})
    heave(a, 0.8)

    # --- vol (0,4 s) : fonce, corps pique du nez, abdomen tendu, ailes plus amples
    a = m.anim('vol', 0.4, 'loop')
    hover(a, 0.4, 2, {'corps': (-10, 0, 0), 'tete': (4, 0, 0)}, amp=40, mid=2, tail_amp=0.5, up=-4)
    heave(a, 0.4, 0.5, 4)

    # --- fauche (1,2 s, frappe 0,45) : recule cabree (abdomen releve, ailes rejetees), puis file droit, ailes tendues
    #     vers l'avant a plat comme des lames ; vire en fin de passage
    a = m.anim('fauche', 1.2, 'once')
    recul = M(wings(30, -10, -20, 10), tail(0.2, 0.5, 30), {'corps': (24, 0, 0), 'tete': (-10, 0, 0), 'machoire': (20, 0, 0)})
    lames = M(wings(4, 0, 28, -6, -12), tail(0.5, 0.2, -6), {'corps': (-14, 0, 0), 'tete': (6, 0, 0), 'machoire': (30, 0, 0),
                                                              **{f'patte_{s}{k}': (60, 0, 0) for s in 'dg' for k in range(3)}})
    vire = M(buzz(0.25, 40, 6), tail(0.7, 1.0, 10), {'corps': (10, 30, -40), 'tete': (0, 20, 0)})
    P(a, [(0, M(buzz(0, 34, 6), {'corps': (6, 0, 0)})), (0.1, M(buzz(0.5, 40, 10), {'corps': (14, 0, 0)})), (0.25, recul),
          (0.32, M(recul, wings(-14, 14))), (0.4, lames, L), (0.45, M(lames, wings(3, -3))), (0.55, lames), (0.7, vire), (0.85, M(buzz(0.75, 40, 6), {'corps': (6, 10, -10)})),
          (1.0, M(buzz(0.0, 36, 6), {'corps': (6, 0, 0)})), (1.2, M(buzz(0.5, 34, 6), {'corps': (6, 0, 0)}))], bones=ALL)

    # --- essaim (1,4 s, frappe 0,7) : se cabre, ailes qui vibrent tres vite et tres haut, l'abdomen se recourbe ; a 0,7
    #     rabat les ailes en avant d'un coup (les eclats partent) et se secoue
    a = m.anim('essaim', 1.4, 'once')
    fr = [(0, M(buzz(0, 34, 6), {'corps': (6, 0, 0)}))]
    for i in range(1, 11):
        t = 0.05 + 0.06 * i
        amp = 12 + 2 * i
        fr.append((t, M(wings(40 + amp * (-1) ** i, 40 - amp * (-1) ** i, -10, 0), tail(i / 10, 0.4, 24 + 2 * i),
                        {'corps': (20 + i, 0, 3 * (-1) ** i), 'tete': (-12, 0, 0), 'machoire': (10 + 2 * i, 0, 0)}), L))
    rabat = M(wings(-30, -20, 30, 10, -16), tail(0.4, 0.6, -10), {'corps': (-8, 0, 0), 'tete': (8, 0, 0), 'machoire': (36, 0, 0)})
    fr += [(0.7, rabat, L), (0.78, M(rabat, {'corps': (-4, 0, 6)})), (0.86, M(rabat, {'corps': (-4, 0, -6)})), (1.0, M(buzz(0.5, 40, 8), {'corps': (4, 0, 0)})),
           (1.2, M(buzz(0.0, 36, 6), {'corps': (6, 0, 0)})), (1.4, M(buzz(0.5, 34, 6), {'corps': (6, 0, 0)}))]
    P(a, fr, bones=ALL)

    # --- pique (1,6 s, frappe 0,8) : monte en bourdonnant, se met a la verticale, abdomen recourbe sous elle dard en
    #     avant ; tombe d'un bloc et frappe ; se degage en remontant
    a = m.anim('pique', 1.6, 'once')
    fr = [(0, M(buzz(0, 34, 6), {'corps': (6, 0, 0)}))]
    for i in range(1, 8):
        fr.append((0.07 * i, M(buzz(i / 2, 44, 10), tail(i / 8, 0.4, 8 * i), {'corps': (6 + 8 * i, 0, 0), 'tete': (-6, 0, 0)}), 'catmullrom'))
    arme = M(wings(50, 40, -30, -20), {'abdo_0': (10, 0, 0), 'abdo_1': (18, 0, 0), 'abdo_2': (22, 0, 0), 'abdo_3': (20, 0, 0), 'dard': (10, 0, 0)},
             {'corps': (64, 0, 0), 'tete': (-30, 0, 0), 'machoire': (20, 0, 0), **{f'patte_{s}{k}': (80, 0, 0) for s in 'dg' for k in range(3)}})
    frappe = M(wings(70, 60, -40, -30), {'abdo_0': (4, 0, 0), 'abdo_1': (4, 0, 0), 'abdo_2': (6, 0, 0), 'abdo_3': (8, 0, 0), 'dard': (0, 0, 0)},
               {'corps': (84, 0, 0), 'tete': (-34, 0, 0), 'machoire': (36, 0, 0)})
    fr += [(0.6, arme), (0.72, M(arme, wings(10, 10))), (0.8, frappe, L), (0.9, M(frappe, {'corps': (80, 0, 4)})), (1.0, M(frappe, {'corps': (82, 0, -4)})),
           (1.15, M(buzz(0.5, 44, 10), tail(0.5, 0.4, 30), {'corps': (40, 0, 0)})), (1.35, M(buzz(0.0, 40, 8), tail(0.7, 0.6, 10), {'corps': (16, 0, 0)})),
           (1.6, M(buzz(0.5, 34, 6), {'corps': (6, 0, 0)}))]
    P(a, fr, bones=ALL)

    # --- degats (0,4 s) : une aile se ferme, le corps part de travers, l'abdomen fouette
    a = m.anim('degats', 0.4, 'once')
    choc = M(wings(-20, 40, 10, -10), tail(0.6, 2.5, 20), {'corps': (-14, 10, 30), 'tete': (10, -20, 0), 'machoire': (30, 0, 0)})
    P(a, [(0, {}), (0.05, choc, L), (0.18, M(choc, {'corps': (-6, -10, -24)})), (0.4, {})], bones=ALL)

    # --- mort (2,0 s, figee) : les ailes se froissent, elle tombe en vrille ; au sol sur le flanc, ailes de travers,
    #     abdomen recourbe, pattes repliees
    a = m.anim('mort', 2.0, 'hold')
    froisse = M(wings(60, -30, -30, 20), tail(0.3, 3.0, 30), {'corps': (-20, 0, 50), 'tete': (20, 20, 0), 'machoire': (40, 0, 0)})
    sol = M({'aile_av_d': (0, 20, -4), 'aile_ar_d': (0, -10, -6), 'aile_av_g': (10, -30, 20), 'aile_ar_g': (-10, 40, 30),
             'abdo_0': (10, 10, 0), 'abdo_1': (20, 10, 0), 'abdo_2': (30, 6, 0), 'abdo_3': (30, 0, 0), 'dard': (10, 0, 0), 'tete': (10, -20, 0),
             'machoire': (24, 0, 0)}, {f'patte_{s}{k}': (90, 0, 0) for s in 'dg' for k in range(3)})
    P(a, [(0, {}), (0.1, M(froisse, {'corps': (-10, 0, 20)})), (0.4, froisse), (0.6, M(froisse, {'corps': (-30, 0, 220)})), (0.8, M(froisse, {'corps': (-20, 0, 380)})),
          (1.0, M(sol, {'corps': (0, 0, 444)}), L), (1.12, M(sol, {'corps': (0, 0, 436)})), (1.3, M(sol, {'corps': (0, 0, 440)})),
          (2.0, M(sol, {'corps': (0, 0, 440)}))], bones=ALL)
    P(a, [(0, {'corps': (0, 0, 0)}), (0.4, {'corps': (0, 2, 0)}), (1.0, {'corps': (0, -12, 0)}, L), (1.12, {'corps': (0, -10.5, 0)}), (1.25, {'corps': (0, -12, 0)}),
          (2.0, {'corps': (0, -12, 0)})], 'position', bones=['corps'])
