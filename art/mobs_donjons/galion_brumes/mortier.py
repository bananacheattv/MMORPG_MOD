# -*- coding: utf-8 -*-
"""Mortier : spectre d'un canonnier gobelin du Galion des Brumes. Il flotte sur une traine de brume (plus de jambes),
la chair bleu-gris marbree de brume, foulard rouge et tablier de cuir noirci de poudre ; il porte sur le dos son mortier
de bronze vert-de-gris, sangle en travers du torse, et tient un boutefeu dont la meche rougeoie.

Attaques : bombarde (se courbe en avant, allume la lumiere du mortier par-dessus l'epaule : une bombe part en cloche et
tombe la ou etait la cible, un cercle l'annonce), salve (s'agenouille sur sa brume, trois coups rapides qui encadrent la
cible), boutefeu (fauche avec la meche ardente : brule)."""
import math

import entity_kit as ek
from entity_kit import stamp
from style import C, SPECTRE, CUIR, BRONZE_SUIE, FER, BOIS, CORDE, BONNET, FEU, BRUME_FILETS, CREUX, OS

KEY = 'mortier'
TITLE = 'Mortier'
CLS = 'Mortier'
ENTITY_CLASS = 'MortierEntity'
VISIBLE_BOX = (1.0, 2.0, 0)
VIEW_SCALE = 5.0
SHEET_SCALE = 3.2
GIF_SCALE = 3.2
NOMS = ('Mortier', 'Spectral Gunner')
SONS = {
    'flotte': (2, 'La brume du spectre siffle', 'The spectre’s mist hisses'),
    'meche': (2, 'Une mèche grésille', 'A fuse sizzles'),
    'tir': (3, 'Le mortier tonne', 'The mortar booms'),
    'sifflement': (2, 'Une bombe siffle en tombant', 'A shell whistles down'),
    'explosion': (3, 'Une bombe explose', 'A shell explodes'),
    'fauche': (2, 'Le boutefeu fend l’air', 'The linstock swings'),
    'brule': (1, 'La mèche brûle', 'The match burns'),
    'ricane': (2, 'Le Mortier ricane', 'The Spectral Gunner cackles'),
    'cri': (2, 'Le Mortier hurle', 'The Spectral Gunner wails'),
    'mort': (1, 'Le Mortier se dissipe', 'The Spectral Gunner fades away'),
    'ambiance': (2, 'Un gémissement dans la brume', 'A moan in the mist'),
}
FRAPPES = {'bombarde': 0.8, 'salve': 1.1, 'boutefeu': 0.45}

VISAGE = stamp(['.....', 'BB.BB', 'bk.kb', '..k..', '.kkk.', 'kokok'], C, glow='Bb', ay='t', dy=1)


def build():
    m = ek.Model(KEY, TITLE)
    m.bone('racine', (0, 0, 0))
    co = m.bone('corps', (0, 22, 0), 'racine')
    # traine de brume : trois paliers qui s'effilent vers le sol
    tr = m.bone('traine', (0, 22, 0), co)
    m.cube(tr, 'traine_0', (-5, 16, -3.5), (10, 6, 7), BRUME_FILETS)
    t1 = m.bone('traine_1', (0, 16, 0), tr)
    m.cube(t1, 'traine_1c', (-3.5, 10, -2.5), (7, 6, 5), BRUME_FILETS)
    t2 = m.bone('traine_2', (0, 10, 0), t1)
    m.cube(t2, 'traine_2c', (-2, 4, -1.5), (4, 6, 3), BRUME_FILETS)
    m.cube(t2, 'traine_2b', (-1, 1, -0.5), (2, 3, 2), BRUME_FILETS)
    # bassin, tablier, ceinture et corne a poudre
    m.cube(co, 'bassin', (-5, 21, -3.5), (10, 5, 7), CUIR)
    m.cube(co, 'tablier', (-4.5, 15, -4.2), (9, 10, 1), CUIR)
    m.cube(co, 'ceinture', (-5.5, 24, -4), (11, 2, 8), CORDE)
    m.cube(co, 'corne', (4.5, 19, -1.5), (2, 5, 3), OS)
    # torse voute, sangle du mortier en travers
    to = m.bone('torse', (0, 26, 0), co)
    m.cube(to, 'torse_c', (-5.5, 26, -3.5), (11, 9, 7), SPECTRE)
    m.cube(to, 'gilet', (-6, 28, -4), (12, 7, 8), CUIR)
    m.cube(to, 'sangle', (-1, 26, -4.6), (2, 10, 1), CORDE)
    m.cube(to, 'sangle_b', (-6.2, 33, -4.2), (12, 2, 1), CORDE)
    # mortier de bronze sur le dos, bouche par-dessus l'epaule droite
    mo = m.bone('mortier', (2, 32, 4), to, rot=(-25, 0, -12))
    m.cube(mo, 'affut', (-2.5, 28, 3), (9, 3, 7), BOIS)
    m.cube(mo, 'tube', (-1, 30, 3.5), (6, 11, 6), BRONZE_SUIE)
    m.cube(mo, 'bouche', (-2, 40, 2.5), (8, 2, 8), BRONZE_SUIE)
    m.cube(mo, 'ame', (0, 41.5, 4.5), (4, 1, 4), CREUX)
    m.cube(mo, 'tourillons', (-2, 32, 5.5), (8, 2, 2), FER)
    m.cube(mo, 'lumiere', (3.5, 32, 5), (1, 1, 1), FEU)
    # tete : visage creux aux yeux de brume, foulard rouge noue, natte d'algues
    te = m.bone('tete', (0, 35, -2), to)
    m.cube(te, 'crane', (-4, 35, -7), (8, 7, 7), SPECTRE, deco={'north': [VISAGE]})
    m.cube(te, 'nez', (-1, 37, -8.5), (2, 3, 2), SPECTRE)
    for side, sx in (('d', 1), ('g', -1)):
        m.cube(te, f'oreille_{side}', (4 * sx - (0 if sx > 0 else 3), 38, -4.5), (3, 2, 1), SPECTRE, share='oreille')
    m.cube(te, 'foulard', (-4.5, 41, -7.5), (9, 3, 8), BONNET)
    fn = m.bone('foulard_noeud', (0, 42, 0.5), te)
    m.cube(fn, 'foulard_pans', (-1.5, 37, 0.5), (3, 5, 1), BONNET)
    # bras ; le droit tient le boutefeu (hampe verticale, fourche, meche ardente)
    for side, sx in (('d', 1), ('g', -1)):
        b = m.bone(f'bras_{side}', (7 * sx, 34, -1), to)
        m.cube(b, f'bras_{side}_epaule', (7 * sx - 2, 31, -3), (4, 4, 4), CUIR, share='epaule')
        m.cube(b, f'bras_{side}_haut', (7 * sx - 1.5, 26, -2.5), (3, 6, 3), SPECTRE, share='bras_haut')
        ab = m.bone(f'avant_bras_{side}', (7 * sx, 27, -1), b)
        m.cube(ab, f'avant_bras_{side}_c', (7 * sx - 1.5, 20, -2.5), (3, 7, 3), SPECTRE, share='avant_bras')
        m.cube(ab, f'main_{side}', (7 * sx - 2, 17, -3), (4, 4, 4), SPECTRE, share='main')
    bf = m.bone('boutefeu', (7, 19, -1), 'avant_bras_d')
    m.cube(bf, 'boutefeu_hampe', (6.5, 6, -1.5), (1, 28, 1), BOIS)
    m.cube(bf, 'boutefeu_fourche', (5.5, 34, -1.5), (3, 1, 1), FER)
    m.cube(bf, 'boutefeu_branches', (5.5, 35, -1.5), (1, 2, 1), FER, share='branche')
    m.cube(bf, 'boutefeu_branches_b', (7.5, 35, -1.5), (1, 2, 1), FER, share='branche')
    m.cube(bf, 'boutefeu_meche', (5, 36, -2), (4, 2, 2), FEU)
    return m


COLORS = {'racine': 0, 'corps': 1, 'torse': 1, 'tete': 2, 'mortier': 3, 'boutefeu': 4, 'traine': 5}


def animations(m):
    M = ek.M
    L = 'linear'
    ALL = ['corps', 'torse', 'tete', 'mortier', 'traine', 'traine_1', 'traine_2', 'foulard_noeud', 'bras_d', 'avant_bras_d', 'bras_g', 'avant_bras_g',
           'boutefeu']
    DOS = ('corps', 'torse', 'tete')

    def S(base, d):
        out = dict(base)
        out.update(d)
        return out

    def P(a, frames, channel='rotation', interp=None, bones=None):
        if channel == 'rotation':
            frames = [(f[0], {k: ((-v[0], v[1], v[2]) if k in DOS else v) for k, v in f[1].items()}) + tuple(f[2:]) for f in frames]
        return ek.key_poses(a, frames, channel, interp, bones)

    # garde : voute, boutefeu tenu debout a cote de lui, la traine ondule
    garde = {'torse': (16, 0, 0), 'tete': (-10, 0, 0), 'bras_d': (8, 0, 6), 'avant_bras_d': (24, 0, 0), 'boutefeu': (-32, 0, 0),
             'bras_g': (6, 0, -8), 'avant_bras_g': (20, 0, 0), 'traine': (10, 0, 0), 'traine_1': (10, 0, 0), 'traine_2': (12, 0, 0)}

    def flotte(a, length, amp=1.2):
        P(a, [(length * k / 8, {'corps': (0, amp * math.sin(2 * math.pi * k / 8), 0)}, 'catmullrom') for k in range(9)], 'position', bones=['corps'])
        P(a, [(length * k / 8, {'traine_1': (10 + 8 * math.sin(2 * math.pi * k / 8), 0, 6 * math.cos(2 * math.pi * k / 8)),
                                'traine_2': (12 + 10 * math.sin(2 * math.pi * k / 8 + 1), 0, 8 * math.cos(2 * math.pi * k / 8 + 1))}, 'catmullrom')
               for k in range(9)], bones=['traine_1', 'traine_2'])

    # --- repos (3 s) : flotte, souffle sur sa meche, ricane
    a = m.anim('repos', 3.0, 'loop')
    souffle = M(garde, {'tete': (6, 20, 0), 'bras_d': (30, 0, 0), 'avant_bras_d': (40, 0, 0)})
    P(a, [(0, garde), (0.8, souffle), (1.3, souffle), (1.8, garde), (2.2, M(garde, {'tete': (-14, 0, 6), 'torse': (-4, 0, 0)})),
          (2.35, M(garde, {'tete': (-8, 0, -4)})), (2.5, M(garde, {'tete': (-14, 0, 6)})), (3.0, garde)], bones=[b for b in ALL if b not in ('corps', 'traine_1', 'traine_2')])
    flotte(a, 3.0)
    ek.sway(a, ['foulard_noeud'], 1.5, 10, axis=0)

    # --- marche (1,6 s) : glisse en avant, penche, la traine s'etire derriere
    a = m.anim('marche', 1.6, 'loop')
    glisse = S(garde, {'torse': (24, 0, 0), 'traine': (30, 0, 0), 'bras_g': (-10, 0, -14)})
    P(a, [(0, glisse), (0.8, M(glisse, {'torse': (4, 0, 0), 'bras_g': (10, 0, 0)})), (1.6, glisse)], bones=[b for b in ALL if b not in ('corps', 'traine_1', 'traine_2')])
    flotte(a, 1.6, 1.6)

    # --- bombarde (1,5 s, tir 0,8) : se courbe, le mortier vise par-dessus l'epaule, allume, recul
    a = m.anim('bombarde', 1.5, 'once')
    courbe = S(garde, {'torse': (58, 0, 0), 'tete': (-40, 0, 0), 'mortier': (-14, 0, 0), 'bras_g': (60, 0, -20), 'avant_bras_g': (30, 0, 0),
                       'bras_d': (150, 0, 30), 'avant_bras_d': (40, 0, 0), 'boutefeu': (-130, 0, 0)})
    allume = S(courbe, {'bras_d': (170, 0, 20), 'avant_bras_d': (60, 0, 0)})
    recul = S(courbe, {'torse': (40, 0, 0), 'mortier': (-34, 0, 0), 'tete': (-28, 0, 0), 'bras_d': (120, 0, 30)})
    P(a, [(0, garde), (0.4, courbe), (0.6, allume), (0.72, allume), (0.8, recul, L), (0.95, M(recul, {'torse': (8, 0, 0), 'mortier': (10, 0, 0)})),
          (1.5, garde)], bones=ALL)
    P(a, [(0, {}), (0.4, {'corps': (0, -1.5, 0)}), (0.8, {'corps': (0, -3.5, 2)}, L), (1.0, {'corps': (0, -2, 1)}), (1.5, {})], 'position', bones=['corps'])

    # --- salve (2,2 s, tirs 1,1 / 1,35 / 1,6) : s'agenouille sur sa brume, trois coups, le corps tressaute
    a = m.anim('salve', 2.2, 'once')
    bas = S(courbe, {'traine': (60, 0, 0), 'traine_1': (40, 0, 0), 'torse': (50, 0, 0)})
    fr = [(0, garde), (0.6, bas), (1.0, S(bas, {'bras_d': (170, 0, 20), 'avant_bras_d': (60, 0, 0)}))]
    for k, t in enumerate((1.1, 1.35, 1.6)):
        fr.append((t, S(bas, {'torse': (36, 0, 0), 'mortier': (-36, 0, 0), 'tete': (-24, 0, 0), 'bras_d': (130, 0, 30)}), L))
        fr.append((t + 0.15, S(bas, {'bras_d': (165, 0, 20), 'avant_bras_d': (55, 0, 0)})))
    fr.append((2.2, garde))
    P(a, fr, bones=ALL)
    P(a, [(0, {}), (0.6, {'corps': (0, -5, 0)}), (1.1, {'corps': (0, -6.5, 2)}, L), (1.25, {'corps': (0, -5, 0)}), (1.35, {'corps': (0, -6.5, 2)}, L),
          (1.5, {'corps': (0, -5, 0)}), (1.6, {'corps': (0, -6.5, 2)}, L), (1.8, {'corps': (0, -5, 0)}), (2.2, {})], 'position', bones=['corps'])

    # --- boutefeu (1,0 s, frappe 0,45) : arme le boutefeu a l'epaule et fauche en travers
    a = m.anim('boutefeu', 1.0, 'once')
    arme = S(garde, {'torse': (6, -40, 0), 'tete': (-10, 20, 0), 'bras_d': (100, 0, 70), 'avant_bras_d': (30, 0, 0), 'boutefeu': (-90, 0, 0),
                     'bras_g': (40, 0, -30)})
    fauche = S(garde, {'torse': (24, 40, 0), 'tete': (-20, -20, 0), 'bras_d': (90, 0, -30), 'avant_bras_d': (10, 0, 0), 'boutefeu': (-90, 0, 0),
                       'bras_g': (-20, 0, -20), 'traine': (30, 0, 20)})
    P(a, [(0, garde), (0.3, arme), (0.45, fauche, L), (0.6, M(fauche, {'torse': (0, 8, 0)})), (1.0, garde)], bones=ALL)
    flotte(a, 1.0, 0.8)

    # --- degats (0,45 s)
    a = m.anim('degats', 0.45, 'once')
    choc = M(garde, {'torse': (-20, 10, 0), 'tete': (-16, -14, 0), 'traine': (-20, 0, 0)})
    P(a, [(0, garde), (0.06, choc, L), (0.2, M(choc, {'torse': (6, -6, 0)})), (0.45, garde)], bones=ALL)

    # --- mort (2,2 s, figee) : se tord, la traine se defait, il retombe et s'eteint (le mortier tombe a terre)
    a = m.anim('mort', 2.2, 'hold')
    tord = S(garde, {'torse': (-30, 20, 0), 'tete': (-40, 10, 0), 'bras_d': (150, 0, 40), 'bras_g': (150, 0, -40), 'traine': (-30, 0, 0)})
    tombe = S(garde, {'torse': (80, 0, 0), 'tete': (30, 0, 0), 'bras_d': (20, 0, 30), 'bras_g': (20, 0, -30), 'traine': (90, 0, 0), 'traine_1': (60, 0, 0),
                      'traine_2': (60, 0, 0), 'mortier': (20, 0, 30), 'boutefeu': (-90, 0, 60)})
    P(a, [(0, garde), (0.5, tord), (0.7, M(tord, {'torse': (-6, 0, 0)})), (1.3, tombe, L), (1.4, M(tombe, {'torse': (-6, 0, 0)})), (1.5, tombe), (2.2, tombe)], bones=ALL)
    P(a, [(0, {}), (0.5, {'corps': (0, 3, 0)}), (1.3, {'corps': (0, -16, 4)}, L), (2.2, {'corps': (0, -16, 4)})], 'position', bones=['corps'])
    P(a, [(0, {'traine': ek.SC(1)}), (0.6, {'traine': ek.SC(1)}), (1.5, {'traine': ek.SC(0.01)}), (2.2, {'traine': ek.SC(0.01)})], 'scale', bones=['traine'])
