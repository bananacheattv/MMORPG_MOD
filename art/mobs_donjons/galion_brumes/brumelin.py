# -*- coding: utf-8 -*-
"""Brumelin : spectre de brume du Galion des Brumes. Un mousse noye, cousu dans sa voile comme on immerge les morts en
mer, qui a remonte du fond avec elle : un linceul de toile a voile delavee, coutures et taches de sel, qui se defait en
brume vers le bas ; sous la capuche, rien qu'un creux noir, deux yeux et une bouche de brume. Il garde le cordage qui
lestait le linceul noue au cou et les fers aux poignets ; ses bras ne sont plus que des os longs aux griffes d'os nu.
De la main gauche il agite la cloche de brume du galion, rouillee et vert-de-gris : quand elle sonne, le brouillard monte.

Attaques : griffes (taillade puis revers de ses longues griffes), evanescence (se dissout en brume, glisse dans le dos de
sa cible, en ressurgit et taillade), glas de brume (leve la cloche et la sonne trois fois : un banc de brouillard monte
autour de la cible, aveugle et ralentit)."""
import math

import entity_kit as ek
from entity_kit import stamp
from style import C, LINCEUL, LINCEUL_BAS, CAPUCHE, SPECTRE, OS, FER, CORDE, BRONZE, ALGUE, BRUME_FILETS

KEY = 'brumelin'
TITLE = 'Brumelin'
CLS = 'Brumelin'
ENTITY_CLASS = 'BrumelinEntity'
VISIBLE_BOX = (1.0, 1.9, 0)
VIEW_SCALE = 4.8
SHEET_SCALE = 3.0
GIF_SCALE = 3.0
NOMS = ('Brumelin', 'Mist Wraith')
SONS = {
    'flotte': (2, 'Le linceul bruisse', 'The shroud rustles'),
    'griffe': (3, 'Des griffes d’os fendent l’air', 'Bone claws slash'),
    'touche': (2, 'Des griffes lacèrent', 'Claws rend'),
    'dissout': (1, 'Le Brumelin se dissout en brume', 'The Mist Wraith dissolves'),
    'surgit': (1, 'Le Brumelin surgit de la brume', 'The Mist Wraith emerges'),
    'cloche': (3, 'Une cloche de brume sonne', 'A fog bell tolls'),
    'brouillard': (1, 'Le brouillard monte', 'Fog rises'),
    'murmure': (2, 'Le Brumelin murmure', 'The Mist Wraith whispers'),
    'cri': (2, 'Le Brumelin gémit', 'The Mist Wraith wails'),
    'mort': (1, 'Le linceul retombe, vide', 'The shroud falls empty'),
    'ambiance': (2, 'Une cloche au loin dans la brume', 'A distant bell in the mist'),
}
FRAPPES = {'griffes': 0.4, 'evanescence': 1.7, 'glas': 1.0}

Y = 4                                                              # il flotte : la brume du bas ne touche pas le sol
VISAGE = stamp(['.kkkkkk.', 'kkkkkkkk', 'kkkkkkkk', 'kBbkkbBk', 'kkBkkBkk', 'kkkkkkkk', 'kkkbbkkk', '.kkkkkk.'], C, glow='Bb', ay='t', dy=1)


def build():
    m = ek.Model(KEY, TITLE)
    m.bone('racine', (0, 0, 0))
    co = m.bone('corps', (0, 24 + Y, 0), 'racine')
    # linceul : epaules drapees, buste etroit, cordage de lest noue au cou, algues qui pendent
    m.cube(co, 'epaules', (-7, 31 + Y, -4.5), (14, 5, 9), LINCEUL)
    m.cube(co, 'buste', (-5, 24 + Y, -3.5), (10, 8, 7), LINCEUL)
    m.cube(co, 'cordage', (-4.5, 35.5 + Y, -4.5), (9, 1, 8), CORDE)
    m.cube(co, 'noeud', (-1, 32 + Y, -5.5), (2, 3, 1), CORDE)
    for k, (x, h) in enumerate(((-5.5, 6), (4.5, 5), (-3, 4))):
        m.cube(co, f'algue_{k}', (x, 31 + Y - h, -5), (1, h, 1), ALGUE)
    # pans du linceul qui s'evasent un peu puis s'effilent et se defont en brume ; une longue loque dans le dos
    pa = m.bone('pans', (0, 24 + Y, 0), co)
    m.cube(pa, 'pans_c', (-5.5, 14 + Y, -3.5), (11, 10, 8), LINCEUL)
    pb = m.bone('pans_bas', (0, 14 + Y, 0), pa)
    m.cube(pb, 'pans_bas_c', (-4.5, 6 + Y, -3), (9, 8, 7), LINCEUL_BAS)
    tr = m.bone('traine', (0, 6 + Y, 0), pb)
    m.cube(tr, 'traine_c', (-3, 0 + Y, -2), (6, 6, 5), BRUME_FILETS)
    t1 = m.bone('traine_1', (0, 0 + Y, 0), tr)
    m.cube(t1, 'traine_1c', (-1.5, -4 + Y, -1), (3, 4, 3), BRUME_FILETS)
    ca = m.bone('cape', (0, 35 + Y, 4), co)
    m.cube(ca, 'cape_c', (-6.5, 12 + Y, 4), (13, 23, 1), LINCEUL_BAS)
    # capuche : creux noir, yeux et souffle de brume ; bord rabattu devant, pointe qui retombe dans le dos
    te = m.bone('tete', (0, 36 + Y, -1), co)
    m.cube(te, 'capuche', (-5, 35 + Y, -7.5), (10, 9, 9), CAPUCHE, deco={'north': [VISAGE]})
    m.cube(te, 'calotte', (-4, 44 + Y, -6.5), (8, 1, 7), CAPUCHE)
    m.cube(te, 'rabat', (-5.5, 42 + Y, -8.5), (11, 2, 2), CAPUCHE)
    po = m.bone('pointe', (0, 43 + Y, 1.5), te, rot=(40, 0, 0))
    m.cube(po, 'pointe_c', (-2.5, 42 + Y, 1.5), (5, 2, 5), CAPUCHE)
    m.cube(po, 'pointe_bout', (-1, 41.5 + Y, 6.5), (2, 2, 3), CAPUCHE)
    # bras : manche en loques, avant-bras d'os bleui, fers aux poignets ; main droite aux trois longues griffes
    for side, sx in (('d', 1), ('g', -1)):
        b = m.bone(f'bras_{side}', (7 * sx, 34 + Y, -1), co)
        m.cube(b, f'manche_{side}', (7 * sx - 2.5, 27 + Y, -3.5), (5, 8, 5), LINCEUL, share='manche')
        ab = m.bone(f'avant_bras_{side}', (7.5 * sx, 28 + Y, -1), b)
        m.cube(ab, f'avant_bras_{side}_c', (7.5 * sx - 1.5, 18 + Y, -2.5), (3, 10, 3), SPECTRE, share='avant_bras')
        m.cube(ab, f'fers_{side}', (7.5 * sx - 2, 20 + Y, -3), (4, 2, 4), FER, share='fers')
        mn = m.bone(f'main_{side}', (7.5 * sx, 18 + Y, -1), ab)
        m.cube(mn, f'paume_{side}', (7.5 * sx - 2, 15 + Y, -3), (4, 3, 4), SPECTRE, share='paume')
    for k in range(3):
        m.cube('main_d', f'griffe_{k}', (6 + 1.5 * (k - 1) + 0.5, 7 + Y, -2.5 - (k == 1)), (1, 8, 1), OS, share='griffe',
               rot=(-10, 0, 6 * (k - 1)), origin=(7.5 + 1.5 * (k - 1), 15 + Y, -2))
    # main gauche : la cloche de brume, anse de corde, levre evasee, battant
    cl = m.bone('cloche', (-7.5, 15 + Y, -1), 'main_g')
    m.cube(cl, 'anse', (-8, 12 + Y, -1.5), (1, 3, 1), CORDE)
    m.cube(cl, 'cloche_c', (-10, 6 + Y, -3.5), (5, 6, 5), BRONZE)
    m.cube(cl, 'cloche_cou', (-9, 11 + Y, -2.5), (3, 1, 3), BRONZE)
    m.cube(cl, 'levre', (-10.5, 5 + Y, -4), (6, 1, 6), BRONZE)
    ba = m.bone('battant', (-7.5, 10 + Y, -1), cl)
    m.cube(ba, 'battant_c', (-8, 4 + Y, -1.5), (1, 3, 1), FER)
    return m


COLORS = {'racine': 0, 'corps': 1, 'tete': 2, 'pans': 3, 'bras_d': 4, 'cloche': 5, 'traine': 6}


def animations(m):
    M = ek.M
    L = 'linear'
    ALL = ['corps', 'pans', 'pans_bas', 'traine', 'traine_1', 'cape', 'tete', 'pointe', 'bras_d', 'avant_bras_d', 'main_d', 'bras_g', 'avant_bras_g', 'main_g',
           'cloche', 'battant']
    DOS = ('corps', 'tete', 'pointe')

    def S(base, d):
        out = dict(base)
        out.update(d)
        return out

    def P(a, frames, channel='rotation', interp=None, bones=None):
        if channel == 'rotation':
            frames = [(f[0], {k: ((-v[0], v[1], v[2]) if k in DOS else v) for k, v in f[1].items()}) + tuple(f[2:]) for f in frames]
        return ek.key_poses(a, frames, channel, interp, bones)

    def hang(pose):
        """La cloche pend toujours a peu pres verticalement sous la main gauche."""
        tilt = pose.get('bras_g', (0, 0, 0))[0] + pose.get('avant_bras_g', (0, 0, 0))[0] + pose.get('main_g', (0, 0, 0))[0]
        c = pose.get('cloche', (0, 0, 0))
        out = dict(pose)
        out['cloche'] = (c[0] - tilt + pose.get('corps', (0, 0, 0))[0] * 0.0, c[1], c[2])
        return out

    garde = hang({'corps': (6, 0, 0), 'tete': (-6, 0, 0), 'bras_d': (24, 0, 12), 'avant_bras_d': (30, 0, 0), 'main_d': (14, 0, 0),
                  'bras_g': (10, 0, -10), 'avant_bras_g': (22, 0, 0), 'pans': (-2, 0, 0), 'pans_bas': (-2, 0, 0), 'traine': (-2, 0, 0)})

    def flotte(a, length, amp=1.0, n=8):
        P(a, [(length * k / n, {'corps': (0, amp * math.sin(2 * math.pi * k / n), 0)}, 'catmullrom') for k in range(n + 1)], 'position', bones=['corps'])

    def drape(a, length, amp=3.0, n=8, base=None):
        base = base or garde
        P(a, [(length * k / n, {'pans_bas': (base['pans_bas'][0] + amp * math.sin(2 * math.pi * k / n), 0, amp * 0.5 * math.cos(2 * math.pi * k / n)),
                                'traine': (base['traine'][0] + amp * 1.5 * math.sin(2 * math.pi * k / n - 1), 0, amp * math.cos(2 * math.pi * k / n - 1)),
                                'traine_1': (amp * 2 * math.sin(2 * math.pi * k / n - 2), 0, amp * 1.5 * math.cos(2 * math.pi * k / n - 2)),
                                'cape': (base.get('cape', (-6, 0, 0))[0] - amp * 1.2 * (1 + math.sin(2 * math.pi * k / n - 0.6)), 0,
                                         amp * 0.5 * math.cos(2 * math.pi * k / n - 0.6))}, 'catmullrom')
               for k in range(n + 1)], bones=['pans_bas', 'traine', 'traine_1', 'cape'])

    # --- repos (2,4 s) : flotte, le linceul ondule, les griffes s'agitent, la cloche se balance doucement
    a = m.anim('repos', 2.4, 'loop')
    tic = S(garde, {'main_d': (30, 0, -8), 'tete': (-2, 14, 4)})
    P(a, [(0, garde), (0.9, tic), (1.2, tic), (1.6, S(garde, {'tete': (-8, -10, -3)})), (2.4, garde)],
      bones=['corps', 'tete', 'bras_d', 'avant_bras_d', 'main_d', 'bras_g', 'avant_bras_g', 'main_g', 'pans'])
    flotte(a, 2.4)
    drape(a, 2.4)
    ek.sway(a, ['cloche', 'battant'], 1.2, (5, 9), axis=2, phase_step=0.2, base={'cloche': garde['cloche']})
    ek.sway(a, ['pointe'], 2.4, 5, axis=0, base={'pointe': (0, 0, 0)})

    # --- marche (1,6 s) : glisse en avant, penche, le linceul et les bras trainent derriere
    a = m.anim('marche', 1.6, 'loop')
    glisse = hang(S(garde, {'corps': (12, 0, 0), 'pans': (-10, 0, 0), 'pans_bas': (-8, 0, 0), 'traine': (-12, 0, 0), 'bras_d': (-16, 0, 16),
                            'avant_bras_d': (20, 0, 0), 'bras_g': (-14, 0, -16), 'avant_bras_g': (14, 0, 0), 'tete': (-10, 0, 0), 'cape': (-16, 0, 0)}))
    P(a, [(0, glisse), (0.8, hang(M(glisse, {'corps': (-4, 0, 0), 'bras_d': (8, 0, 0), 'bras_g': (8, 0, 0)}))), (1.6, glisse)],
      bones=['corps', 'tete', 'bras_d', 'avant_bras_d', 'main_d', 'bras_g', 'avant_bras_g', 'main_g', 'pans', 'cloche'])
    flotte(a, 1.6, 1.4)
    drape(a, 1.6, 4.0, base=glisse)

    # --- griffes (1,1 s, taillade 0,4 puis revers 0,7) : arme haut a droite, taillade en diagonale, revers vers l'exterieur
    a = m.anim('griffes', 1.1, 'once')
    arme = hang(S(garde, {'corps': (-6, -30, 0), 'tete': (-10, 22, 0), 'bras_d': (150, 0, 40), 'avant_bras_d': (40, 0, 0), 'main_d': (24, 0, 0),
                          'pans': (-12, 0, 0)}))
    tranche = hang(S(garde, {'corps': (26, 30, 0), 'tete': (10, -12, 0), 'bras_d': (40, 0, -34), 'avant_bras_d': (10, 0, 0), 'main_d': (-10, 0, 0),
                             'pans': (10, 0, 0)}))
    arme2 = hang(S(tranche, {'corps': (12, 22, 0), 'bras_d': (90, 0, -56), 'avant_bras_d': (64, 0, 0), 'main_d': (20, 0, 0)}))
    revers = hang(S(garde, {'corps': (22, -32, 0), 'tete': (6, 16, 0), 'bras_d': (72, 0, 70), 'avant_bras_d': (8, 0, 0), 'main_d': (-14, 0, 0),
                            'pans': (6, 0, 8)}))
    P(a, [(0, garde), (0.25, arme), (0.4, tranche, L), (0.55, arme2), (0.7, revers, L), (0.82, M(revers, {'corps': (0, -6, 0)})), (1.1, garde)], bones=ALL)
    flotte(a, 1.1, 0.8)

    # --- evanescence (2,2 s, taillade 1,7) : s'ouvre bras en croix, se tord et se dissout (0,3 a 0,5) ; invisible ; ressurgit
    #     dans le dos de sa cible griffe levee (1,45 a 1,6) et taillade vers le bas
    a = m.anim('evanescence', 2.2, 'once')
    croix = hang(S(garde, {'corps': (-20, 0, 0), 'tete': (-24, 0, 0), 'bras_d': (60, 0, 76), 'avant_bras_d': (10, 0, 0), 'bras_g': (60, 0, -76),
                           'avant_bras_g': (10, 0, 0), 'pans': (20, 0, 0), 'pans_bas': (16, 0, 0)}))
    surgit = hang(S(garde, {'corps': (30, 0, 0), 'tete': (8, 0, 0), 'bras_d': (165, 0, 24), 'avant_bras_d': (30, 0, 0), 'main_d': (20, 0, 0),
                            'bras_g': (30, 0, -40), 'pans': (-24, 0, 0), 'pans_bas': (-20, 0, 0)}))
    fend = hang(S(surgit, {'corps': (36, 0, 0), 'bras_d': (26, 0, -18), 'avant_bras_d': (10, 0, 0), 'main_d': (-10, 0, 0), 'pans': (14, 0, 0)}))
    P(a, [(0, garde), (0.25, croix), (0.32, croix), (0.5, M(croix, {'corps': (0, 180, 0)})), (1.4, surgit), (1.6, M(surgit, {'bras_d': (6, 0, 0)})),
          (1.7, fend, L), (1.85, M(fend, {'corps': (-6, 0, 0)})), (2.2, garde)], bones=ALL)
    P(a, [(0, {'corps': ek.SC(1)}), (0.3, {'corps': ek.SC(1)}), (0.5, {'corps': ek.SC(0.01)}), (1.45, {'corps': ek.SC(0.01)}), (1.58, {'corps': (1.06, 1.08, 1.06)}),
          (1.7, {'corps': ek.SC(1)}), (2.2, {'corps': ek.SC(1)})], 'scale', bones=['corps'])
    P(a, [(0, {'corps': (0, 0, 0)}), (0.25, {'corps': (0, 2, 0)}), (0.5, {'corps': (0, 6, 0)}), (1.45, {'corps': (0, 6, 0)}), (1.6, {'corps': (0, 2, 0)}),
          (1.7, {'corps': (0, -1, -2)}, L), (2.2, {'corps': (0, 0, 0)})], 'position', bones=['corps'])

    # --- glas (1,8 s, trois coups 0,6 / 0,8 / 1,0) : leve la cloche au-dessus de sa tete et la sonne a grands coups de poignet,
    #     tete renversee ; le linceul se gonfle
    a = m.anim('glas', 1.8, 'once')
    leve = hang(S(garde, {'corps': (-10, -16, 0), 'tete': (-24, -14, 0), 'bras_g': (168, 0, -18), 'avant_bras_g': (12, 0, 0), 'main_g': (0, 0, 0),
                          'bras_d': (30, 0, 30), 'avant_bras_d': (40, 0, 0), 'pans': (8, 0, 0)}))
    fr = [(0, garde), (0.35, leve), (0.5, M(leve, {'cloche': (0, 0, -30), 'battant': (0, 0, 30)}))]
    for k, t in enumerate((0.6, 0.8, 1.0)):
        sgn = 1 if k % 2 == 0 else -1
        fr.append((t, M(leve, {'cloche': (0, 0, 36 * sgn), 'battant': (0, 0, -20 * sgn), 'corps': (-4, 0, 0), 'main_g': (0, 0, 10 * sgn)}), L))
        fr.append((t + 0.1, M(leve, {'cloche': (0, 0, -26 * sgn), 'battant': (0, 0, 34 * sgn)})))
    fr += [(1.3, M(leve, {'cloche': (0, 0, 12), 'battant': (0, 0, -14)})), (1.45, M(leve, {'cloche': (0, 0, -6)})), (1.8, garde)]
    P(a, fr, bones=ALL)
    P(a, [(0, {'pans': ek.SC(1)}), (0.6, {'pans': (1.06, 1.0, 1.06)}), (1.0, {'pans': (1.12, 1.0, 1.12)}), (1.8, {'pans': ek.SC(1)})], 'scale', bones=['pans'])
    flotte(a, 1.8, 0.8)

    # --- degats (0,45 s) : rejete en arriere, les bras battent, la capuche se renverse
    a = m.anim('degats', 0.45, 'once')
    choc = hang(M(garde, {'corps': (-24, 10, 0), 'tete': (-18, -12, 0), 'bras_d': (-20, 0, 20), 'bras_g': (-20, 0, -20), 'pans': (20, 0, 0)}))
    P(a, [(0, garde), (0.06, choc, L), (0.2, hang(M(choc, {'corps': (8, -6, 0)}))), (0.45, garde)], bones=ALL)

    # --- mort (2,4 s, figee) : se tord bras au ciel, puis le linceul s'effondre, vide, en tas sur le sol ; la cloche roule a
    #     cote ; la brume se dissipe
    a = m.anim('mort', 2.4, 'hold')
    tord = hang(S(garde, {'corps': (-30, 20, 0), 'tete': (-40, 10, 0), 'bras_d': (160, 0, 30), 'bras_g': (160, 0, -30), 'pans': (20, 0, 0)}))
    tas = {'corps': (84, 0, 6), 'tete': (30, 20, 10), 'pointe': (20, 0, 0), 'bras_d': (30, 0, 60), 'avant_bras_d': (20, 0, 0), 'bras_g': (20, 0, -70),
           'avant_bras_g': (10, 0, 0), 'main_g': (0, 0, 0), 'cloche': (-30, 0, -90), 'pans': (-70, 0, 0), 'pans_bas': (-40, 0, 0)}
    P(a, [(0, garde), (0.5, tord), (0.7, M(tord, {'corps': (-6, 0, 0)})), (1.3, tas, L), (1.42, M(tas, {'corps': (-6, 0, 0)})), (1.55, tas), (2.4, tas)],
      bones=ALL)
    P(a, [(0, {}), (0.5, {'corps': (0, 3, 0)}), (1.3, {'corps': (0, -22, 4)}, L), (1.42, {'corps': (0, -20.5, 4)}), (1.55, {'corps': (0, -22, 4)}),
          (2.4, {'corps': (0, -22, 4)})], 'position', bones=['corps'])
    P(a, [(0, {'traine': ek.SC(1)}), (0.6, {'traine': ek.SC(1)}), (1.5, {'traine': ek.SC(0.01)}), (2.4, {'traine': ek.SC(0.01)})], 'scale', bones=['traine'])
