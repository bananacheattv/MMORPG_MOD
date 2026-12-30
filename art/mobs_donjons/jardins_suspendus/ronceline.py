# -*- coding: utf-8 -*-
"""Ronceline : dryade de ronces des Jardins Suspendus. Une silhouette fine d'ecorce lisse gris-brun, enlacee de tiges de ronce
rouge sombre herissees d'epines ; une jupe de feuilles dentees ; une chevelure de ronces qui se dresse et ondule, chargee de
mures noires et de fleurs blanches ; deux yeux d'ambre. Son bras droit se defait en un long fouet de ronce qui traine au
sol ; sa main gauche a des doigts de brindilles.

Attaques : fouet (cingle loin devant elle et ramene sa proie), epines (lance une gerbe d'epines en eventail), entrave (plaque
les mains au sol : des ronces jaillissent sous sa cible et l'enserrent)."""
import math

import entity_kit as ek
from style import ECORCE, VISAGE_DRYADE, RONCE, FEUILLE, MURE, FLEUR, SEVE

KEY = 'ronceline'
TITLE = 'Ronceline'
CLS = 'Ronceline'
ENTITY_CLASS = 'RoncelineEntity'
VISIBLE_BOX = (0.8, 2.0, 0)
VIEW_SCALE = 4.2
SHEET_SCALE = 2.8
GIF_SCALE = 2.8
NOMS = ('Ronceline', 'Bramble Dryad')
SONS = {
    'pas': (4, 'Des pas legers dans les feuilles', 'Light footsteps in leaves'),
    'souffle': (3, 'La Ronceline souffle', 'The Bramble Dryad breathes'),
    'fouet': (2, 'Le fouet de ronce cingle', 'The bramble whip cracks'),
    'touche': (1, 'Le fouet ecorche', 'The whip lashes'),
    'lance': (1, 'La Ronceline lance des epines', 'The Bramble Dryad hurls thorns'),
    'epine': (3, 'Une epine se plante', 'A thorn sticks'),
    'entrave': (1, 'La Ronceline invoque les ronces', 'The Bramble Dryad calls the brambles'),
    'jaillit': (1, 'Des ronces jaillissent', 'Brambles burst out'),
    'serre': (1, 'Les ronces enserrent', 'Brambles tighten'),
    'cri': (2, 'La Ronceline siffle', 'The Bramble Dryad hisses'),
    'mort': (1, 'La Ronceline se fane', 'The Bramble Dryad withers'),
    'ambiance': (2, 'La Ronceline fredonne', 'The Bramble Dryad murmurs'),
}
FRAPPES = {'fouet': 0.5, 'epines': 0.6, 'entrave': 0.8}

BRAS = ['bras_droit', 'avant_bras_droit', 'main_droit', 'bras_gauche', 'avant_bras_gauche', 'main_gauche']
JAMBES = ['cuisse_droite', 'jambe_droite', 'cuisse_gauche', 'jambe_gauche']
FOUET = [f'fouet_{k}' for k in range(6)]
MECHES = [f'meche_{k}' for k in range(7)]
SEG = 6


def build():
    m = ek.Model(KEY, TITLE)
    m.bone('racine', (0, 0, 0))
    co = m.bone('corps', (0, 15, 0), 'racine')
    m.cube(co, 'bassin', (-3.5, 13, -2), (7, 4, 4), ECORCE)
    # jupe de feuilles dentees en deux rangs
    ju = m.bone('jupe', (0, 16, 0), co)
    for k in range(12):
        ang = k / 12 * 2 * math.pi
        x, z = round(math.sin(ang) * 3.6, 2), round(-math.cos(ang) * 2.6, 2)
        h = (9, 7, 8)[k % 3]
        m.cube(ju, f'jupe_feuille_{k}', (x - 1, 16 - h, z - 0.5), (2, h, 1), FEUILLE, share=f'jupe_feuille_{h}', rot=(22, -math.degrees(ang), 0), origin=(x, 16, z))
    for k, (x, z) in enumerate(((-1.5, -3.2), (2, 3.2), (-4.2, 1.5))):
        m.cube(ju, f'jupe_ronce_{k}', (x - 0.5, 9, z - 0.5), (1, 7, 1), RONCE, share='jupe_ronce')
    for side, sx in (('droite', 1), ('gauche', -1)):
        cu = m.bone(f'cuisse_{side}', (2 * sx, 13, 0), co)
        m.cube(cu, f'cuisse_{side}_c', (2 * sx - 1.5, 7, -1.5), (3, 7, 3), ECORCE, share='cuisse')
        ja = m.bone(f'jambe_{side}', (2 * sx, 7, 0), cu)
        m.cube(ja, f'jambe_{side}_c', (2 * sx - 1, 1, -1), (2, 7, 2), ECORCE, share='jambe')
        m.cube(ja, f'pied_{side}', (2 * sx - 1, 0, -4), (2, 1, 5), ECORCE, share='pied')
        m.cube(ja, f'racine_pied_{side}', (2 * sx - 0.5 + sx, 0, -1), (1, 1, 3), RONCE, share='racine_pied', rot=(0, 30 * sx, 0), origin=(2 * sx, 0, 0))
        m.cube(ja, f'ronce_jambe_{side}', (2 * sx - 1.5, 4, -1.5), (3, 1, 3), RONCE, share='bracelet')
    # torse fin, ronces enroulees en spirale, petite fleur sur le coeur
    to = m.bone('torse', (0, 17, 0), co)
    m.cube(to, 'taille', (-2.5, 17, -1.5), (5, 4, 3), ECORCE)
    m.cube(to, 'buste', (-3.5, 21, -2), (7, 6, 4), ECORCE)
    m.cube(to, 'epaules', (-4.5, 26, -2), (9, 2, 4), ECORCE)
    for k, (y, x, w) in enumerate(((18, -2.7, 5), (21.5, -3.7, 7), (24.5, -3.7, 7))):
        m.cube(to, f'spire_{k}', (x, y, -2.3 + 0.1 * k), (w, 1, 1), RONCE, share=f'spire_{w}', rot=(0, 0, 18 * (-1) ** k), origin=(0, y, 0))
    for k, sx in enumerate((1, -1)):
        m.cube(to, f'epaule_feuille_{k}', (4 * sx - 1, 27, -1.5), (2, 1, 3), FEUILLE, share='epaule_feuille', rot=(0, 0, -25 * sx), origin=(4 * sx, 27, 0))
    m.cube(to, 'coeur_fleur', (0.5, 23, -2.6), (2, 2, 1), FLEUR)
    m.cube(to, 'coeur_seve', (1, 23.5, -2.8), (1, 1, 1), SEVE)
    # tete : visage d'ecorce, chevelure de ronces dressee (mures, fleurs)
    te = m.bone('tete', (0, 28, -0.5), to)
    m.cube(te, 'cou', (-1, 28, -1.5), (2, 2, 2), ECORCE)
    m.cube(te, 'crane', (-2.5, 30, -3.5), (5, 6, 5), VISAGE_DRYADE)
    m.cube(te, 'menton', (-1.5, 29.5, -3.3), (3, 1, 3), ECORCE)
    hair = ((-2, -2, 9, -30, -15), (0, -2.5, 11, -40, 0), (2, -2, 9, -30, 15), (-2.5, 0, 10, 10, -30), (2.5, 0, 10, 10, 30), (-1, 1.5, 12, 35, -10),
            (1.5, 1.5, 9, 40, 18))
    for k, (x, z, h, rx, rz) in enumerate(hair):
        b = m.bone(f'meche_{k}', (x, 35, z), te, rot=(rx, 0, rz))
        m.cube(b, f'meche_{k}_c', (x - 0.5, 35, z - 0.5), (1, h, 1), RONCE, share=f'meche_{h}')
        m.cube(b, f'meche_{k}_feuille', (x - 1, 35 + h * 0.5, z - 0.5), (2, 2, 1), FEUILLE, share='meche_feuille')
        if k % 2 == 0:
            m.cube(b, f'meche_{k}_mure', (x - 0.5, 35 + h - 1, z - 1.2), (2, 2, 2), MURE, share='mure')
        else:
            m.cube(b, f'meche_{k}_fleur', (x - 1, 35 + h - 1, z - 1.0), (2, 2, 1), FLEUR, share='fleur')
    # bras : le gauche a doigts de brindilles ; le droit se defait en un long fouet de ronce
    for side, sx in (('droit', 1), ('gauche', -1)):
        b = m.bone(f'bras_{side}', (4.5 * sx, 27, 0), to)
        m.cube(b, f'bras_{side}_c', (4.5 * sx - 1, 21, -1), (2, 7, 2), ECORCE, share='bras')
        ab = m.bone(f'avant_bras_{side}', (4.5 * sx, 21, 0), b)
        m.cube(ab, f'avant_bras_{side}_c', (4.5 * sx - 1, 15, -1), (2, 6, 2), ECORCE, share='avant_bras')
        m.cube(ab, f'avant_bras_{side}_ronce', (4.5 * sx - 1.5, 18, -1.5), (3, 1, 3), RONCE, share='bracelet')
        m.bone(f'main_{side}', (4.5 * sx, 15, 0), ab)
    m.cube('main_gauche', 'paume', (-5.5, 13, -1), (2, 2, 2), ECORCE)
    for k, dz in enumerate((-1, 0, 1)):
        m.cube('main_gauche', f'doigt_{k}', (-5 - 0.5 * (k == 1), 9, dz - 0.5), (1, 4, 1), RONCE, share='doigt')
    prev = 'main_droit'
    for k in range(6):
        y = 15 - k * SEG
        b = m.bone(f'fouet_{k}', (4.5, y, 0), prev)
        w = 2 if k < 3 else 1
        m.cube(b, f'fouet_{k}_c', (4.5 - w / 2, y - SEG, -w / 2), (w, SEG, w), RONCE, share=f'fouet_seg_{w}')
        m.cube(b, f'fouet_{k}_epine_a', (4.5 + w / 2, y - 2, -0.5), (1, 1, 1), FLEUR, share='epine')
        m.cube(b, f'fouet_{k}_epine_b', (4.5 - w / 2 - 1, y - 4, -0.5), (1, 1, 1), FLEUR, share='epine')
        if k in (1, 3, 5):
            m.cube(b, f'fouet_{k}_feuille', (4.5 - 0.5, y - 3, -2), (1, 2, 2), FEUILLE, share='fouet_feuille')
        prev = b
    m.cube('fouet_5', 'fouet_bout', (4, 15 - 6 * SEG - 2, -0.5), (1, 2, 1), SEVE)
    return m


COLORS = {'racine': 0, 'corps': 1, 'torse': 1, 'tete': 2, 'jupe': 3, 'fouet_0': 4}


def animations(m):
    M, SC = ek.M, ek.SC
    L = 'linear'
    ALL = BRAS + JAMBES + FOUET + MECHES + ['corps', 'torse', 'tete', 'jupe']
    DOS = ('corps', 'torse', 'tete')

    def S(base, d):
        out = dict(base)
        out.update(d)
        return out

    def P(a, frames, channel='rotation', interp=None, bones=None):
        if channel == 'rotation':
            frames = [(f[0], {k: ((-v[0], v[1], v[2]) if k in DOS else v) for k, v in f[1].items()}) + tuple(f[2:]) for f in frames]
        return ek.key_poses(a, frames, channel, interp, bones)

    def whip(angles):
        angles = tuple(angles) + (angles[-1],)
        return {f'fouet_{k}': (a, 0, 0) for k, a in enumerate(angles)}

    T = 6
    # garde : fine, hanche de cote, le fouet traine au sol derriere sa main (segments qui se couchent vers l'arriere)
    garde = S({'torse': (T, -8, 0), 'tete': (-4, 10, 4), 'corps': (0, 8, 0), 'bras_droit': (T + 10, 0, 10), 'avant_bras_droit': (10, 0, 0),
               'bras_gauche': (T + 20, 0, -14), 'avant_bras_gauche': (40, 0, 0), 'main_gauche': (10, 0, 0), 'cuisse_droite': (-6, 0, 2), 'cuisse_gauche': (8, 0, -2)},
              whip((-10, -20, -30, -18, -10)))

    # --- repos (3 s) : la chevelure ondule, le fouet se tortille au sol
    a = m.anim('repos', 3.0, 'loop')
    P(a, [(0, garde), (1.0, M(garde, {'torse': (-2, 4, 0), 'tete': (4, -8, -4)})), (2.0, M(garde, {'tete': (-4, 6, 6), 'main_gauche': (20, 0, 0)})), (3.0, garde)], bones=ALL)
    for k, bn in enumerate(MECHES):
        ek.sway(a, [bn], 1.5 if k % 2 else 1.0, 8, axis=k % 3 == 0 and 2 or 0)
    ek.sway(a, FOUET[1:], 1.5, 8, axis=1)

    # --- marche (1,0 s) : legere, le fouet glisse derriere
    a = m.anim('marche', 1.0, 'loop')
    fr = []
    for i in range(9):
        s, c = math.sin(2 * math.pi * i / 8), math.cos(2 * math.pi * i / 8)
        fr.append((1.0 * i / 8, S(garde, {'cuisse_droite': (26 * s, 0, 2), 'jambe_droite': (-max(0, 30 * c) * (s < 0), 0, 0),
                                           'cuisse_gauche': (-26 * s, 0, -2), 'jambe_gauche': (-max(0, -30 * c) * (s > 0), 0, 0),
                                           'corps': (0, 6 * s, 0), 'torse': (T + 4, -6 * s, 0), 'jupe': (6 * s, 0, 0),
                                           'bras_gauche': (T + 20 - 20 * s, 0, -14), 'bras_droit': (T + 10 + 14 * s, 0, 10)}), 'catmullrom'))
    P(a, fr, bones=ALL)
    P(a, [(1.0 * i / 8, {'corps': (0, 0.7 * abs(math.cos(2 * math.pi * i / 8)) - 0.35, 0)}, 'catmullrom') for i in range(9)], 'position', bones=['corps'])
    ek.sway(a, FOUET[1:], 1.0, 10, axis=1)
    ek.sway(a, MECHES, 1.0, 5, axis=0)

    # --- fouet (1,0 s, frappe 0,5) : le bras part en arriere (fouet enroule), puis cingle droit devant ; ramene sa proie
    a = m.anim('fouet', 1.0, 'once')
    arme = S(garde, {'torse': (T - 10, -30, 0), 'tete': (-6, 20, 0), 'bras_droit': (-50, 0, 30), 'avant_bras_droit': (40, 0, 0), 'bras_gauche': (40, 0, -30),
                     'cuisse_droite': (14, 0, 0), 'cuisse_gauche': (-20, 0, 0), **whip((-40, -40, -30, -20, -10))})
    cingle = S(garde, {'torse': (T + 18, 26, 0), 'tete': (-16, -16, 0), 'bras_droit': (122, 0, -4), 'avant_bras_droit': (0, 0, 0), 'bras_gauche': (10, 0, -30),
                       'cuisse_droite': (-30, 0, 0), 'jambe_droite': (20, 0, 0), **whip((0, 0, -2, -2, 0))})
    claque = S(cingle, {'bras_droit': (105, 0, -4), **whip((-6, -10, -14, -18, -22))})
    tire = S(garde, {'torse': (T - 8, -12, 0), 'bras_droit': (40, 0, 10), 'avant_bras_droit': (50, 0, 0), **whip((30, 30, 20, 10, 0))})
    P(a, [(0, garde), (0.32, arme), (0.44, S(cingle, {'bras_droit': (150, 0, -4), **whip((40, 34, 26, 18, 10))})), (0.5, cingle, L), (0.56, claque, L), (0.75, tire), (1.0, garde)], bones=ALL)
    P(a, [(0, {}), (0.5, {'corps': (0, -0.5, -2)}, L), (0.75, {'corps': (0, 0, 1)}), (1.0, {})], 'position', bones=['corps'])

    # --- epines (1,2 s, jet 0,6) : ramene la main gauche contre l'epaule et lance une gerbe d'epines d'un revers
    a = m.anim('epines', 1.2, 'once')
    charge = S(garde, {'torse': (T - 4, 34, 0), 'tete': (-8, -20, 0), 'bras_gauche': (60, 0, 50), 'avant_bras_gauche': (110, 0, 0), 'main_gauche': (30, 0, 0),
                       'bras_droit': (10, 0, 20)})
    revers = S(garde, {'torse': (T + 10, -30, 0), 'tete': (-12, 20, 0), 'bras_gauche': (90, 0, -60), 'avant_bras_gauche': (0, 0, 0), 'main_gauche': (-20, 0, 0),
                       'bras_droit': (20, 0, 30), 'cuisse_gauche': (-24, 0, 0), 'jambe_gauche': (20, 0, 0)})
    P(a, [(0, garde), (0.45, charge), (0.55, M(charge, {'torse': (0, 6, 0)})), (0.6, revers, L), (0.75, M(revers, {'torse': (4, -6, 0)})), (1.2, garde)], bones=ALL)
    for k, bn in enumerate(MECHES):
        P(a, [(0, {}), (0.45, {bn: (-10, 0, 0)}), (0.6, {bn: (25, 0, 0)}, L), (0.9, {bn: (-6, 0, 0)}), (1.2, {})], bones=[bn])

    # --- entrave (1,6 s, frappe 0,8) : leve les bras, la chevelure se dresse, puis plaque les mains au sol a genoux
    a = m.anim('entrave', 1.6, 'once')
    appel = S(garde, {'torse': (-12, 0, 0), 'tete': (-24, 0, 0), 'bras_droit': (160, 0, -20), 'avant_bras_droit': (10, 0, 0), 'bras_gauche': (160, 0, 20),
                      'avant_bras_gauche': (10, 0, 0), **whip((10, 20, 20, 20, 10))})
    sol = S(garde, {'torse': (T + 46, 0, 0), 'tete': (-30, 0, 0), 'bras_droit': (T + 46 + 40, 0, 16), 'avant_bras_droit': (10, 0, 0),
                    'bras_gauche': (T + 46 + 40, 0, -16), 'avant_bras_gauche': (10, 0, 0), 'main_gauche': (-40, 0, 0),
                    'cuisse_droite': (-50, 0, 6), 'jambe_droite': (80, 0, 0), 'cuisse_gauche': (30, 0, -6), 'jambe_gauche': (40, 0, 0), **whip((-50, -20, -10, 0, 0))})
    P(a, [(0, garde), (0.55, appel), (0.68, M(appel, {'torse': (-4, 0, 0)})), (0.8, sol, L), (0.9, M(sol, {'torse': (4, 0, 0)})), (1.25, sol), (1.6, garde)], bones=ALL)
    P(a, [(0, {}), (0.55, {'corps': (0, 1, 0)}), (0.8, {'corps': (0, -4, -1)}, L), (1.25, {'corps': (0, -4, -1)}), (1.6, {})], 'position', bones=['corps'])
    for k, bn in enumerate(MECHES):
        P(a, [(0, {}), (0.55, {bn: (-25, 0, 0)}), (0.8, {bn: (-35, 0, 0)}), (1.25, {bn: (-30, 0, 0)}), (1.6, {})], bones=[bn])

    # --- degats (0,45 s)
    a = m.anim('degats', 0.45, 'once')
    choc = M(garde, {'torse': (-16, 12, -6), 'tete': (-14, -16, 6), 'bras_gauche': (-10, 0, -16)})
    P(a, [(0, garde), (0.06, choc, L), (0.2, M(choc, {'torse': (4, -6, 4)})), (0.45, garde)], bones=ALL)

    # --- mort (2,2 s, figee) : se recroqueville et se fane, la chevelure retombe, elle s'affaisse sur le cote
    a = m.anim('mort', 2.2, 'hold')
    plie = S(garde, {'torse': (40, 0, 0), 'tete': (30, 0, 0), 'bras_droit': (60, 0, 10), 'bras_gauche': (60, 0, -10), 'avant_bras_gauche': (80, 0, 0),
                     'cuisse_droite': (80, 0, 6), 'jambe_droite': (-100, 0, 0), 'cuisse_gauche': (80, 0, -6), 'jambe_gauche': (-100, 0, 0), **whip((30, 30, 30, 30, 30))})
    couche = S(plie, {'corps': (0, 0, 80), 'torse': (30, 0, 0), 'tete': (40, 0, 10)})
    P(a, [(0, garde), (0.3, M(garde, {'torse': (-14, 0, 0), 'tete': (-20, 0, 0)})), (0.8, plie, L), (1.4, couche, L), (1.5, M(couche, {'corps': (0, 0, -5)})), (2.2, couche)],
      bones=ALL)
    P(a, [(0, {}), (0.8, {'corps': (0, -7, 0)}, L), (1.4, {'corps': (0, -11, 0)}, L), (2.2, {'corps': (0, -11, 0)})], 'position', bones=['corps'])
    for k, bn in enumerate(MECHES):
        P(a, [(0, {}), (0.8, {bn: (40, 0, 0)}), (2.2, {bn: (70, 0, 0)})], bones=[bn])
