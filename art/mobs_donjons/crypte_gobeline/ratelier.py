# -*- coding: utf-8 -*-
"""Ratelier : rat des cryptes, gros comme un loup. Il a grandi a l'ombre des ossuaires en rongeant ce que les gobelins
laissaient, et il s'est fait une armure de son garde-manger : des os ronges plantes dans le poil emmele de son echine,
comme les barreaux d'un ratelier. Les gobelins l'ont dresse pour garder la crypte : collier de cuir clouté, bout de chaine
arrache, couverture rouge rapiecee nouee sur le dos. Poil sombre et galeux, cicatrices, longue queue nue annelee, gros
incisives jaunes, yeux rouges qui brillent dans le noir.

Attaques : morsure (se tasse et bondit, crocs en avant), ruee (detale en ligne droite, mord tout ce qu'il croise et laisse
une trainee de vermine), nuee (se dresse sur ses pattes arriere et couine : une horde de rats deferle vers la cible)."""
import math

import entity_kit as ek
from entity_kit import stamp
from style import (C, GLOW, POIL, POIL_DOS, POIL_CLAIR, PEAU_RAT, QUEUE, DENT, GRIFFE, CUIR, FER, OS, TOILE_ROUGE, P_OEIL_RAT, Mat)

KEY = 'ratelier'
TITLE = 'Ratelier'
CLS = 'Ratelier'
ENTITY_CLASS = 'RatelierEntity'
VISIBLE_BOX = (1.3, 0.9, 0)
VIEW_SCALE = 6.0
SHEET_SCALE = 3.8
GIF_SCALE = 3.8
NOMS = ('Ratelier', 'Bonegnaw')
SONS = {
    'pas': (4, 'Des griffes grattent la pierre', 'Claws scrape stone'),
    'couine': (3, 'Le Ratelier couine', 'Bonegnaw squeaks'),
    'siffle': (2, 'Le Ratelier siffle', 'Bonegnaw hisses'),
    'morsure': (2, 'Le Ratelier mord', 'Bonegnaw bites'),
    'ruee': (1, 'Le Ratelier détale', 'Bonegnaw scurries'),
    'nuee': (1, 'Le Ratelier appelle la horde', 'Bonegnaw calls the horde'),
    'horde': (2, 'Une horde de rats déferle', 'A horde of rats surges'),
    'chaine': (2, 'Une chaîne cliquette', 'A chain rattles'),
    'cri': (2, 'Le Ratelier glapit', 'Bonegnaw yelps'),
    'mort': (1, 'Le Ratelier meurt', 'Bonegnaw dies'),
    'ambiance': (2, 'Le Ratelier renifle et ronge', 'Bonegnaw sniffs and gnaws'),
}
FRAPPES = {'morsure': 0.38, 'ruee': 0.35, 'nuee': 0.8}

AVANT = ['patte_avant_droite', 'avant_droite', 'patte_avant_gauche', 'avant_gauche']
ARRIERE = ['cuisse_droite', 'jarret_droit', 'pied_droit', 'cuisse_gauche', 'jarret_gauche', 'pied_gauche']
QUEUE_OS = [f'queue_{k}' for k in range(4)]
OREILLES = ['oreille_droite', 'oreille_gauche']
CHAINE = [f'chaine_{k}' for k in range(3)]
PANS = ['pan_droit', 'pan_gauche']
OS_DOS = [f'os_dos_{k}' for k in range(5)]
OEIL = Mat(P_OEIL_RAT, level=0.7, noise=0.1, grad=0.2, glow=True,
           decos=[stamp(['f'], {'f': P_OEIL_RAT[4]}, ax='l', ay='t', glow='f')])
OREILLE_INT = stamp(['.rrr.', '.RRR.', '.RRR.', '..R..'], C, ay='b')


def build():
    m = ek.Model(KEY, TITLE)
    m.bone('racine', (0, 0, 0))
    co = m.bone('corps', (0, 17, 6), 'racine')
    # croupe bossue, echine herissee d'os ronges (le ratelier), couverture rouge des gobelins nouee sur le dos
    m.cube(co, 'croupe', (-8, 9, -2), (16, 15, 18), POIL_DOS)
    m.cube(co, 'ventre', (-6.5, 7, 0), (13, 3, 13), POIL_CLAIR)
    m.cube(co, 'croupe_dos', (-6.5, 24, 6), (13, 2, 10), POIL_DOS)
    m.cube(co, 'croupe_fesse', (-7, 10, 16), (14, 12, 3), POIL_DOS)
    m.cube(co, 'couverture', (-7.5, 23, -3), (15, 2, 11), TOILE_ROUGE)
    m.cube(co, 'sangle', (-8.5, 11, 4), (17, 13, 2), CUIR)
    for k, sx in enumerate((1, -1)):
        b = m.bone(PANS[k], (7.5 * sx, 24, 2.5), co)
        m.cube(b, f'{PANS[k]}_toile', (7.5 * sx - (0 if sx > 0 else 1), 16, -2.5), (1, 8, 10), TOILE_ROUGE, mirror=sx < 0)
    for k, (z, h, rx, rz) in enumerate(((-1, 7, -30, 12), (3, 9, -24, -8), (7, 8, -32, 10), (11, 10, -22, -14), (15, 6, -40, 6))):
        b = m.bone(OS_DOS[k], (0, 23, z), co, rot=(rx, 0, rz))
        m.cube(b, f'{OS_DOS[k]}_fut', (-1, 23, z - 1), (2, h, 2), OS, share=f'os_{h}')
        m.cube(b, f'{OS_DOS[k]}_tete', (-1.5, 23 + h, z - 1.5), (3, 2, 3), OS, share='os_tete')
    # pattes arriere : grosse cuisse, jarret, long pied rose aux griffes noires
    for side, sx in (('droit', 1), ('gauche', -1)):
        cs = 'droite' if sx > 0 else 'gauche'
        cu = m.bone(f'cuisse_{cs}', (6 * sx, 15, 9), co)
        m.cube(cu, f'cuisse_{cs}_bloc', (6 * sx - 3, 7, 4), (6, 11, 10), POIL, share='cuisse', mirror=sx < 0)
        ja = m.bone(f'jarret_{side}', (6 * sx, 8, 11), cu)
        m.cube(ja, f'jarret_{side}_bloc', (6 * sx - 1.5, 2, 9), (3, 7, 4), POIL, share='jarret', mirror=sx < 0)
        pi = m.bone(f'pied_{side}', (6 * sx, 2, 10), ja)
        m.cube(pi, f'pied_{side}_plante', (6 * sx - 2, 0, 3), (4, 2, 9), PEAU_RAT, share='pied')
        for j, ox in enumerate((-1.5, 0, 1.5)):
            m.cube(pi, f'pied_{side}_griffe_{j}', (6 * sx + ox - 0.5, 0, 2), (1, 1, 1), GRIFFE, share='griffe')
    # queue nue, annelee, en quatre segments qui s'affinent
    q = co
    for k, (w, z) in enumerate(((3, 16), (2, 26), (2, 36), (1, 46))):
        q = m.bone(QUEUE_OS[k], (0, 17, z), q, rot=(0, 0, 0))
        m.cube(q, f'{QUEUE_OS[k]}_seg', (-w / 2, 17 - w / 2, z), (w, w, 10), QUEUE, share=f'queue_{w}')
    # buste : poitrail, collier de cuir a clous, bout de chaine arrache
    to = m.bone('torse', (0, 17, -2), co)
    m.cube(to, 'poitrail', (-7, 7, -18), (14, 13, 17), POIL)
    m.cube(to, 'poitrail_gorge', (-5.5, 6, -19), (11, 6, 6), POIL_CLAIR)
    m.cube(to, 'garrot', (-6, 20, -14), (12, 2, 12), POIL_DOS)
    m.cube(to, 'collier', (-6.5, 11, -22), (13, 10, 3), CUIR, deco={'sides': [ek.rivets(ek.hexc('#a7a294'), ek.hexc('#1d1b18'), every=3, rows=('t', 'b'))]})
    for k, (x, y, rz) in enumerate(((0, 21, 0), (-5, 19, 40), (5, 19, -40), (-6.5, 14, 90), (6.5, 14, -90))):
        b = m.bone(f'clou_{k}', (x, y, -20.5), to, rot=(0, 0, rz))
        m.cube(b, f'clou_{k}_pic', (x - 0.5, y, -21), (1, 3, 1), FER, share='clou_pic')
    ch = to
    for k in range(3):
        ch = m.bone(CHAINE[k], (0, 11 - 3 * k, -22.5), ch)
        m.cube(ch, f'{CHAINE[k]}_maillon', (-1, 8 - 3 * k, -23 - (k % 2)), (2, 3, 1) if k % 2 == 0 else (1, 3, 2), FER, share=f'maillon_{k % 2}')
    # tete : crane, long museau, truffe rose, incisives jaunes, oreilles dechirees, yeux rouges, moustaches
    te = m.bone('tete', (0, 16, -20), to)
    m.cube(te, 'crane', (-5.5, 10, -30), (11, 10, 10), POIL)
    m.cube(te, 'front', (-4.5, 19, -29), (9, 2, 7), POIL_DOS)
    m.cube(te, 'museau', (-3.5, 9, -37), (7, 7, 7), POIL_CLAIR)
    m.cube(te, 'museau_dessus', (-2.5, 15, -36), (5, 2, 6), POIL)
    m.cube(te, 'truffe', (-2, 13, -38.5), (4, 3, 2), PEAU_RAT)
    m.cube(te, 'incisives', (-1.5, 6, -37.5), (3, 4, 1), DENT)
    for sx, nm in ((1, 'droit'), (-1, 'gauche')):
        m.cube(te, f'oeil_{nm}', (5.5 if sx > 0 else -6.5, 14, -29), (1, 2, 2), OEIL)
        m.cube(te, f'joue_{nm}', (4 if sx > 0 else -6, 9, -31), (2, 5, 5), POIL_CLAIR, mirror=sx < 0)
        for j, (y, ry) in enumerate(((11.5, 12), (10.5, -8))):
            b = m.bone(f'moustache_{nm}_{j}', (3.5 * sx, y, -34), te, rot=(0, ry * sx, 0))
            m.cube(b, f'moustache_{nm}_{j}_poil', (3.5 if sx > 0 else -10.5, y, -34), (7, 0, 1), GRIFFE, share='moustache')
        b = m.bone(f'oreille_{"droite" if sx > 0 else "gauche"}', (4 * sx, 19, -24), te, rot=(0, 0, -20 * sx))
        m.cube(b, f'oreille_{nm}_pavillon', (4 * sx - 2.5, 19, -25), (5, 6, 1), PEAU_RAT, deco={'north': [OREILLE_INT]})
        m.cube(b, f'oreille_{nm}_poil', (4 * sx - 2.5, 19, -24), (5, 2, 1), POIL)
    ma = m.bone('machoire', (0, 10, -29), te)
    m.cube(ma, 'machoire_bloc', (-3, 7, -36), (6, 3, 7), POIL_CLAIR)
    m.cube(ma, 'incisives_bas', (-1, 9, -36.5), (2, 2, 1), DENT)
    # pattes avant : bras, avant-bras, main rose aux griffes
    for side, sx in (('droite', 1), ('gauche', -1)):
        pa = m.bone(f'patte_avant_{side}', (5 * sx, 11, -12), to)
        m.cube(pa, f'patte_avant_{side}_bras', (5 * sx - 2, 4, -14), (4, 8, 4), POIL, share='bras', mirror=sx < 0)
        av = m.bone(f'avant_{side}', (5 * sx, 5, -12), pa)
        m.cube(av, f'avant_{side}_bloc', (5 * sx - 1.5, 1, -13.5), (3, 4, 3), POIL, share='avant')
        m.cube(av, f'avant_{side}_main', (5 * sx - 2, 0, -16), (4, 1, 4), PEAU_RAT, share='main')
        for j, ox in enumerate((-1.5, 0, 1.5)):
            m.cube(av, f'avant_{side}_griffe_{j}', (5 * sx + ox - 0.5, 0, -17), (1, 1, 1), GRIFFE, share='griffe')
    return m


COLORS = {'racine': 0, 'corps': 1, 'torse': 1, 'tete': 2, 'machoire': 2, 'queue_0': 3, 'cuisse_droite': 4, 'patte_avant_droite': 4, 'os_dos_0': 5}


def animations(m):
    M, SC = ek.M, ek.SC
    L = 'linear'
    ALL = AVANT + ARRIERE + QUEUE_OS + OREILLES + ['corps', 'torse', 'tete', 'machoire']

    def S(base, d):
        out = dict(base)
        out.update(d)
        return out

    def P(a, frames, channel='rotation', interp=None, bones=None):
        return ek.key_poses(a, frames, channel, interp, bones)

    def dangle(a, T, amp=1.0):
        """Chaine, pans de la couverture et os du dos : balancement dephase."""
        ek.sway(a, CHAINE, T, 10 * amp, axis=0, phase_step=0.2)
        ek.sway(a, PANS, T, 6 * amp, axis=2, phase_step=0.5)
        ek.sway(a, OS_DOS, T, 2 * amp, axis=2, phase_step=0.15)

    # garde : echine voutee (croupe haute), tete basse et tendue, queue qui traine au sol
    garde = {'torse': (-6, 0, 0), 'tete': (4, 0, 0), 'queue_0': (22, 0, 0), 'queue_1': (8, 0, 0), 'queue_2': (-6, 0, 0), 'queue_3': (-8, 0, 0),
             'patte_avant_droite': (6, 0, 0), 'patte_avant_gauche': (6, 0, 0), 'cuisse_droite': (-4, 0, 0), 'cuisse_gauche': (-4, 0, 0),
             'jarret_droit': (10, 0, 0), 'jarret_gauche': (10, 0, 0), 'pied_droit': (-6, 0, 0), 'pied_gauche': (-6, 0, 0)}

    # --- repos (2,4 s) : renifle (petits coups de tete rapides, la machoire tremble), oreilles qui pivotent, queue qui fouette
    a = m.anim('repos', 2.4, 'loop')
    fr = [(0, garde)]
    for k in range(6):
        t = 0.1 + 0.12 * k
        fr.append((t, M(garde, {'tete': (6 if k % 2 else 1, 6 * math.sin(k), 0), 'machoire': (-3 if k % 2 else 0, 0, 0)})))
    fr += [(1.0, M(garde, {'tete': (-2, 22, 0), 'torse': (0, 8, 0)})), (1.5, M(garde, {'tete': (-2, 22, 0), 'torse': (0, 8, 0), 'oreille_droite': (0, 0, 20)})),
           (1.9, M(garde, {'tete': (2, -12, 0), 'torse': (0, -4, 0), 'oreille_gauche': (0, 0, -20)})), (2.4, garde)]
    fr = [(t, M(p, {q: (0, w * math.sin(2 * math.pi * (t / 2.4) - 0.5 * k), 0) for k, (q, w) in enumerate(zip(QUEUE_OS, (8, 12, 16, 20)))}))
          + tuple(f[2:]) for f in fr for t, p in [(f[0], f[1])]]
    P(a, fr, bones=ALL)
    P(a, [(0, {}), (1.2, {'corps': (0, 0.6, 0)}), (2.4, {})], 'position', bones=['corps'])
    dangle(a, 2.4, 0.6)

    # --- course (0,5 s) : galop bondissant de rongeur : pattes avant ensemble, pattes arriere ensemble, l'echine se plie
    a = m.anim('course', 0.5, 'loop')
    fr = []
    for i in range(9):
        p = 2 * math.pi * i / 8
        s, c = math.sin(p), math.cos(p)
        fr.append((0.5 * i / 8, S(garde, {
            'patte_avant_droite': (6 + 46 * s, 0, 0), 'patte_avant_gauche': (6 + 40 * math.sin(p - 0.4), 0, 0),
            'avant_droite': (max(0, -30 * c), 0, 0), 'avant_gauche': (max(0, -30 * math.cos(p - 0.4)), 0, 0),
            'cuisse_droite': (-4 - 44 * s, 0, 0), 'cuisse_gauche': (-4 - 40 * math.sin(p - 0.4), 0, 0),
            'jarret_droit': (10 + max(0, 34 * c), 0, 0), 'jarret_gauche': (10 + max(0, 34 * math.cos(p - 0.4)), 0, 0),
            'corps': (8 * s, 0, 0), 'torse': (-6 - 10 * s, 0, 0), 'tete': (4 + 8 * s, 0, 0),
            'queue_0': (16 - 10 * s, 0, 0), 'queue_1': (6, 8 * c, 0), 'queue_2': (-4, 10 * c, 0), 'queue_3': (-6, 12 * c, 0)}), 'catmullrom'))
    P(a, fr, bones=ALL)
    P(a, [(0.5 * i / 8, {'corps': (0, 2.2 * max(0, math.sin(2 * math.pi * i / 8 + 0.6)), 0)}, 'catmullrom') for i in range(9)], 'position', bones=['corps'])
    dangle(a, 0.25, 1.6)

    # --- morsure (0,8 s, frappe 0,38) : se tasse sur ses pattes arriere, gueule ouverte, puis bondit et referme les crocs
    a = m.anim('morsure', 0.8, 'once')
    tasse = S(garde, {'corps': (8, 0, 0), 'torse': (6, 0, 0), 'tete': (18, 0, 0), 'machoire': (-40, 0, 0), 'cuisse_droite': (-30, 0, 0),
                      'cuisse_gauche': (-30, 0, 0), 'jarret_droit': (40, 0, 0), 'jarret_gauche': (40, 0, 0), 'patte_avant_droite': (-20, 0, 0),
                      'patte_avant_gauche': (-20, 0, 0), 'oreille_droite': (-30, 0, 0), 'oreille_gauche': (-30, 0, 0)})
    bond = S(garde, {'corps': (-6, 0, 0), 'torse': (-10, 0, 0), 'tete': (-6, 0, 0), 'machoire': (0, 0, 0), 'cuisse_droite': (40, 0, 0),
                     'cuisse_gauche': (40, 0, 0), 'jarret_droit': (-10, 0, 0), 'jarret_gauche': (-10, 0, 0), 'patte_avant_droite': (-50, 0, 0),
                     'patte_avant_gauche': (-50, 0, 0), 'avant_droite': (-30, 0, 0), 'avant_gauche': (-30, 0, 0), 'queue_0': (-10, 0, 0)})
    P(a, [(0, garde), (0.26, tasse), (0.32, M(tasse, {'machoire': (-6, 0, 0)})), (0.38, bond, L), (0.46, M(bond, {'tete': (8, 10, 0)})),
          (0.56, M(bond, {'tete': (8, -10, 0)})), (0.8, garde)], bones=ALL)
    P(a, [(0, {}), (0.26, {'corps': (0, -2, 3)}), (0.38, {'corps': (0, 3, -10)}, L), (0.56, {'corps': (0, 0, -8)}), (0.8, {})], 'position',
      bones=['corps'])
    dangle(a, 0.4, 1.4)

    # --- ruee (1,4 s, depart 0,35) : se ramasse, puis detale ventre a terre (galop tres rapide), gueule ouverte qui claque
    a = m.anim('ruee', 1.4, 'once')
    ramasse = S(tasse, {'machoire': (-20, 0, 0)})
    fr = [(0, garde), (0.3, ramasse)]
    for i in range(13):
        p = 2 * math.pi * i / 4
        s, c = math.sin(p), math.cos(p)
        fr.append((0.35 + 0.06 * i, S(garde, {
            'patte_avant_droite': (6 + 55 * s, 0, 0), 'patte_avant_gauche': (6 + 50 * math.sin(p - 0.4), 0, 0),
            'avant_droite': (max(0, -36 * c), 0, 0), 'avant_gauche': (max(0, -36 * math.cos(p - 0.4)), 0, 0),
            'cuisse_droite': (-4 - 52 * s, 0, 0), 'cuisse_gauche': (-4 - 48 * math.sin(p - 0.4), 0, 0),
            'jarret_droit': (10 + max(0, 40 * c), 0, 0), 'jarret_gauche': (10 + max(0, 40 * math.cos(p - 0.4)), 0, 0),
            'corps': (10 * s - 4, 0, 0), 'torse': (-12 - 12 * s, 0, 0), 'tete': (-2 + 6 * s, 0, 0), 'machoire': (-30 if i % 2 else -4, 0, 0),
            'oreille_droite': (-40, 0, 0), 'oreille_gauche': (-40, 0, 0), 'queue_0': (-4, 0, 0), 'queue_1': (-6, 10 * c, 0),
            'queue_2': (-4, 14 * c, 0), 'queue_3': (-2, 16 * c, 0)}), L))
    fr += [(1.4, garde)]
    P(a, fr, bones=ALL)
    P(a, [(0, {}), (0.3, {'corps': (0, -2, 2)})] + [(0.35 + 0.06 * i, {'corps': (0, 2.5 * max(0, math.sin(2 * math.pi * i / 4 + 0.6)) - 1, 0)}, L)
                                                   for i in range(13)] + [(1.4, {})], 'position', bones=['corps'])
    dangle(a, 0.24, 1.8)

    # --- nuee (1,6 s, frappe 0,8) : se dresse sur ses pattes arriere, pattes avant repliees, tete renversee, et couine ; puis
    #     retombe des pattes avant (la horde part)
    a = m.anim('nuee', 1.6, 'once')
    dresse = S(garde, {'corps': (58, 0, 0), 'torse': (8, 0, 0), 'tete': (-24, 0, 0), 'machoire': (-46, 0, 0), 'cuisse_droite': (-58, 0, 0),
                       'cuisse_gauche': (-58, 0, 0), 'jarret_droit': (30, 0, 0), 'jarret_gauche': (30, 0, 0), 'pied_droit': (-28, 0, 0),
                       'pied_gauche': (-28, 0, 0), 'patte_avant_droite': (-40, 0, 10), 'patte_avant_gauche': (-40, 0, -10),
                       'avant_droite': (-70, 0, 0), 'avant_gauche': (-70, 0, 0), 'queue_0': (-30, 0, 0), 'queue_1': (10, 0, 0),
                       'oreille_droite': (0, 0, 30), 'oreille_gauche': (0, 0, -30)})
    cri = [(0.42 + 0.07 * k, S(dresse, {'tete': (-30 + (4 if k % 2 else -4), 6 if k % 2 else -6, 0), 'machoire': (-50 if k % 2 else -38, 0, 0)}))
           for k in range(4)]
    retombe = S(garde, {'corps': (-8, 0, 0), 'torse': (-8, 0, 0), 'tete': (10, 0, 0), 'machoire': (-30, 0, 0), 'patte_avant_droite': (-16, 0, 6),
                        'patte_avant_gauche': (-16, 0, -6), 'cuisse_droite': (6, 0, 0), 'cuisse_gauche': (6, 0, 0)})
    P(a, [(0, garde), (0.36, dresse)] + cri + [(0.8, retombe, L), (0.9, M(retombe, {'corps': (4, 0, 0)})), (1.6, garde)], bones=ALL)
    P(a, [(0, {}), (0.36, {'corps': (0, 4, 4)}), (0.7, {'corps': (0, 4, 4)}), (0.8, {'corps': (0, -1, -2)}, L), (1.6, {})], 'position', bones=['corps'])
    dangle(a, 0.5, 1.4)

    # --- degats (0,45 s) : sursaute, se tord, couine
    a = m.anim('degats', 0.45, 'once')
    choc = M(garde, {'corps': (6, 14, -8), 'torse': (0, -18, 0), 'tete': (14, -20, 0), 'machoire': (-30, 0, 0), 'oreille_droite': (-30, 0, 0),
                     'oreille_gauche': (-30, 0, 0)})
    P(a, [(0, garde), (0.06, choc, L), (0.18, M(choc, {'corps': (-4, -18, 10)})), (0.45, garde)], bones=ALL)

    # --- mort (1,8 s, figee) : se cabre en couinant, roule sur le flanc, les pattes s'agitent puis se raidissent
    a = m.anim('mort', 1.8, 'hold')
    cabre = S(garde, {'corps': (24, 0, 0), 'tete': (-20, 0, 0), 'machoire': (-46, 0, 0), 'patte_avant_droite': (-30, 0, 0), 'patte_avant_gauche': (-30, 0, 0)})
    flanc = S(garde, {'corps': (0, 0, 84), 'torse': (-4, 0, 0), 'tete': (-10, 0, 6), 'machoire': (-26, 0, 0), 'queue_0': (0, 30, 0), 'queue_1': (0, 20, 0),
                      'queue_2': (0, 14, 0), 'patte_avant_droite': (40, 0, -20), 'patte_avant_gauche': (30, 0, 10), 'cuisse_droite': (30, 0, -10),
                      'cuisse_gauche': (20, 0, 10), 'oreille_droite': (-40, 0, 0), 'oreille_gauche': (-40, 0, 0)})
    agite = [(0.95 + 0.09 * k, M(flanc, {'patte_avant_droite': (20 if k % 2 else -20, 0, 0), 'cuisse_droite': (-20 if k % 2 else 20, 0, 0),
                                         'patte_avant_gauche': (-16 if k % 2 else 16, 0, 0)})) for k in range(5)]
    raide = M(flanc, {'patte_avant_droite': (14, 0, -10), 'patte_avant_gauche': (14, 0, 10), 'cuisse_droite': (14, 0, -10), 'machoire': (-10, 0, 0)})
    P(a, [(0, garde), (0.3, cabre), (0.75, flanc)] + agite + [(1.5, raide), (1.8, raide)], bones=ALL)
    P(a, [(0, {}), (0.3, {'corps': (0, 3, 0)}), (0.75, {'corps': (2, -7, 0)}), (1.8, {'corps': (2, -7, 0)})], 'position', bones=['corps'])
