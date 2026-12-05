#!/usr/bin/env python3
"""Style Tank : harnois complet tres lourd, symetrique et defensif. Heaume ferme (sauf la Garde), larges spallieres a lames,
gorgerin epais, plastron a embleme, faudes et tassettes en deux rangs, genouilleres et solerets articules, tabard ou cape a embleme.
Chaque panoplie choisit son casque, ses spallieres, ses matieres et ses emblemes (voir panoplies_tank.py)."""
import math

from kit import CF, CR
from kit_panoplie import Panoplie, grille, texte, trous
from armure_paladin_solaire import aile, spirale, miroir

H, B, A, J = 'head', 'body', 'right_arm|left_arm', 'right_leg|left_leg'
R = dict(rot=(0, 0, -22.5), pivot=(5, 22, 0))       # spallieres inclinees sur l'epaule (cote +x, miroir automatique)


def plume(w, h):
    """Masque de panache vu de cote (colonne 0 = arriere) : touffe partant du bas-avant, s'evasant vers le haut et retombant en arriere."""
    g = grille(w, h)
    for i in range(300):
        t = i / 299
        x = (w - 3) * (1 - t) + 1.5                                    # de l'avant (droite) vers l'arriere (gauche)
        y = (h - 1) * (1 - math.sin(t * math.pi * .75) * .92) - 1      # monte puis retombe en arriere
        r = 1.4 + (h * .2) * math.sin(math.pi * min(1, t * 1.05)) ** .6
        for yy in range(h):
            for xx in range(w):
                if math.hypot(xx + .5 - x, (yy + .5 - y) * 1.1) <= r:
                    g[yy][xx] = '#'
    for yy in range(h):                                                # meches : petites encoches en bas de la touffe
        for xx in range(2, w - 4, 4):
            if g[yy][xx] == '#' and (yy + 1 >= h or g[yy + 1][xx] == '.'):
                g[yy][xx] = '.'
    return texte(g)


def visiere_t(w=36, h=25):
    """Visiere en T : fente horizontale des yeux, fente verticale jusqu'au menton, arete et rivets."""
    g = grille(w, h)
    m = w // 2
    for x in range(4, w - 4):
        if abs(x + .5 - m) > 1:
            g[7][x] = 'k'
            g[8][x] = 'k'
            g[9][x] = '4'
    for y in range(7, h - 4):
        g[y][m - 1] = 'k'
        g[y][m] = 'k'
    for y in (4, h - 3):
        for x in (3, w - 4):
            g[y][x] = '5'
    return texte(g)


def visiere_fentes(w=38, h=35, y=17):
    """Grand heaume : deux fentes des yeux (de part et d'autre de la croix) et respirations en quinconce a droite."""
    g = grille(w, h)
    m = w // 2
    for x in range(3, w - 3):
        if abs(x + .5 - m) > 2.5:
            g[y][x] = 'k'
            g[y + 1][x] = 'k'
            g[y + 2][x] = '4'
    for j in range(5):
        for i in range(4 - j % 2):
            g[y + 6 + j * 2][m + 5 + i * 3 + (j % 2)] = 'k'
            g[y + 6 + j * 2][m - 6 - i * 3 - (j % 2)] = 'k'
    return texte(g)


def visiere_bec(w=36, h=26):
    """Bassinet a bec : fente des yeux et respirations."""
    g = grille(w, h)
    for x in range(5, w - 5):
        if abs(x + .5 - w / 2) > 1.5:
            g[5][x] = 'k'
            g[6][x] = 'k'
            g[7][x] = '4'
    return texte(g)


def tank(name, seed, description, c):
    """c : matieres (P plaques, S plaques secondaires, G garnitures, L joyaux lumineux ou None, C etoffe ou None, M mailles, K cuir),
    pal (palette des decalques), casque, cimier, epaules, emblemes et options (voir panoplies_tank)."""
    p = Panoplie(name, seed, description)
    P, S, G, L, C, M, K = c['P'], c['S'], c['G'], c.get('L'), c.get('C'), c.get('M', ('mailles', 'fer')), c.get('K', ('cuir', 'cuir'))
    pal = c['pal']
    casque(p, c, P, S, G, L, M, pal)
    torse(p, c, P, S, G, L, C, M, K, pal)
    bras(p, c, P, S, G, L, M, pal)
    jambes(p, c, P, S, G, L, M, K, pal)
    if c.get('extra'):
        c['extra'](p)
    return p


# ====================================================================== casque
def casque(p, c, P, S, G, L, M, pal):
    p.slot = 'head'
    forme = c['casque']
    if forme == 'chapel':
        # chapeau de fer a large bord, coiffe de mailles, baviere : visage visible
        p.cube(H, 'coif_nuque', (-5, 23, 1), (5, 31, 5), M, base=2.8)
        p.sym(H, 'coif_cote', (4.5, 23, -4.75), (5, 31, 1), M, base=2.8)
        p.cube(H, 'coif_col', (-5.5, 22.75, -5.25), (5.5, 24, 5.5), M, base=2.4)
        p.cube(H, 'baviere', (-4.75, 23.25, -5.5), (4.75, 25.75, -4.75), S, base=3.5)
        p.cube(H, 'baviere_bord', (-4.5, 25.75, -5.25), (4.5, 26, -4.75), G, base=3.6)
        p.cube(H, 'calotte', (-4.75, 30.75, -4.75), (4.75, 33.25, 4.75), P, base=3.4)
        p.cube(H, 'calotte_haut', (-3.75, 33.25, -3.75), (3.75, 34, 3.75), P, base=3.7)
        p.cube(H, 'calotte_crete', (-.5, 34, -3.5), (.5, 34.5, 3.5), G, base=3.6)
        p.cube(H, 'bord', (-6.75, 30.25, -6.75), (6.75, 30.75, 6.75), S, base=3.4)
        p.cube(H, 'bandeau', (-5, 30.75, -5), (5, 31.5, 5), c.get('K', ('cuir', 'cuir')), base=2.4)
        p.sym(H, 'bandeau_rivet', (5, 30.75, -2.25), (5.25, 31.5, -1.5), G, base=4)
    else:
        haut = 32.5 if forme == 'grand_heaume' else 33
        p.cube(H, 'heaume', (-5, 23.5, -5), (5, haut, 5), P, base=3.2)
        p.cube(H, 'nuque_lame1', (-5, 24.5, 5), (5, 27.5, 5.5), S, base=3.4)
        p.cube(H, 'nuque_lame2', (-5.25, 23, 5.25), (5.25, 24.75, 5.75), P, base=3.0)
        if forme != 'bascinet':
            p.cube(H, 'bordure_basse', (-5.25, 23.25, -5.25), (5.25, 23.75, 4.75), G, base=3.0)

    if forme == 'bascinet':
        p.cube(H, 'calotte1', (-4.5, 33, -4.5), (4.5, 34, 4.5), P, base=3.5)
        p.cube(H, 'calotte2', (-3.25, 34, -3.25), (3.25, 35, 3.25), P, base=3.8)
        p.cube(H, 'calotte3', (-1.75, 35, -1.75), (1.75, 35.75, 1.75), S, base=4)
        p.cube(H, 'fleuron', (-.5, 35.75, -.5), (.5, 37, .5), G, base=3.8)
        p.cube(H, 'visiere', (-4.5, 24, -5.5), (4.5, 30.5, -5), S, base=3.6, filet=False)
        p.embleme('visiere', 'north', visiere_bec(), pal, 0, 27.25)
        p.cube(H, 'museau1', (-3.5, 24.5, -6), (3.5, 28.75, -5.5), S, base=3.8, filet=False, rivets=False)
        p.cube(H, 'museau2', (-2.25, 25, -6.75), (2.25, 28, -6), S, base=4.0, filet=False, rivets=False)
        p.cube(H, 'museau3', (-1, 25.5, -7.5), (1, 27.25, -6.75), S, base=4.2, filet=False, rivets=False)
        p.embleme('museau1', 'north', trous(28, 6, 3), pal, 0, 25.5)
        p.embleme('museau2', 'north', trous(18, 8, 3), pal, 0, 26.25)
        p.sym(H, 'charniere', (5, 27.25, -1.25), (5.5, 28.75, .25), G, base=3.6)
        p.sym(H, 'charniere_bras', (5, 27.75, -5), (5.25, 28.25, -1.25), G, base=3.4)
        p.cube(H, 'camail', (-5.5, 22.75, -5.5), (5.5, 24.25, 5.5), M, base=2.6)
    elif forme in ('armet', 'cornu', 'couronne'):
        p.cube(H, 'calotte', (-4.5, 33, -4.5), (4.5, 33.75, 4.5), P, base=3.6)
        p.cube(H, 'visiere', (-4.5, 24, -5.5), (4.5, 30.25, -5), S, base=3.8, filet=False)
        if forme == 'armet':
            p.embleme('visiere', 'north', visiere_t(), pal, 0, 27.125)
        p.cube(H, 'sourcil', (-4.75, 29.75, -5.75), (4.75, 30.5, -5.25), G, base=3.6)
        p.sym(H, 'joue', (5, 24, -4.75), (5.5, 29.75, 1), S, base=3.6)
        for i, (y, z) in enumerate(((28.25, -4.25), (24.75, -4.25), (28.25, 0), (24.75, 0))):
            p.sym(H, f'rivet_joue{i}', (5.5, y, z), (5.75, y + .5, z + .5), G, base=4)
        p.sym(H, 'oreillette', (5.5, 25.75, 1.25), (5.75, 28.75, 4.25), G, base=3.4)
        if L:
            p.sym(H, 'oreillette_lueur', (5.75, 26.75, 2.25), (6, 27.75, 3.25), L, base=4.3)
        if forme == 'cornu':
            p.cube(H, 'arcade', (-5, 28.75, -6.25), (5, 30, -5.25), P, base=3.0)
            p.cube(H, 'machoire', (-4.75, 23.25, -6), (4.75, 25.75, -5.25), S, base=3.4, filet=False)
            dents = grille(38, 10)
            for x in range(3, 35, 3):
                for y in range(2, 9):
                    dents[y][x] = 'k'
            p.embleme('machoire', 'north', texte(dents), pal, 0, 24.5)
            p.sym(H, 'yeux', (.75, 27, -5.75), (3.75, 28.25, -5.5), ('uni', 'obsidienne'), base=.5)
            if L:
                p.sym(H, 'yeux_lueur', (1, 27.25, -6), (3.5, 28, -5.75), L, base=4.4)
            cornes(p, c)
        if forme == 'couronne':
            p.sym(H, 'fente_lueur' if L else 'fente', (.75, 27.25, -5.75), (3.5, 28, -5.5), L or G, base=4.3)
            couronne(p, c, G, L)
    elif forme == 'grand_heaume':
        p.cube(H, 'sommet', (-4.75, 32.5, -4.75), (4.75, 33.25, 4.75), S, base=3.6)
        p.cube(H, 'face', (-4.75, 23.5, -5.5), (4.75, 32.25, -5), S, base=3.7, filet=False)
        if c.get('grille'):
            p.cube(H, 'fenetre', (-4, 26.25, -5.75), (4, 29.75, -5.5), ('uni', 'obsidienne'), base=.6)
            for i, x in enumerate((-3, -1.5, 0, 1.5, 3)):
                p.cube(H, f'barreau{i}', (x - .25, 26, -6), (x + .25, 30, -5.75), G, base=3.6)
            p.cube(H, 'grille_haut', (-4.25, 29.75, -6), (4.25, 30.5, -5.5), G, base=3.4)
            p.cube(H, 'grille_bas', (-4.25, 25.5, -6), (4.25, 26.25, -5.5), G, base=3.2)
            p.embleme('face', 'north', trous(30, 8, 3), pal, 0, 24.5)
        else:
            p.embleme('face', 'north', visiere_fentes(), pal, 0, 27.875)
            p.cube(H, 'croix_v', (-.5, 23.75, -6), (.5, 31.75, -5.5), G, base=3.8)
            if c.get('croix_face', True):
                p.cube(H, 'croix_h', (-4.25, 29.5, -6), (4.25, 30.25, -5.5), G, base=3.6)
            else:
                p.cube(H, 'sourcil', (-4.75, 29.5, -5.75), (4.75, 30.25, -5.5), G, base=3.4)
        p.sym(H, 'renfort', (5, 23.5, -4.75), (5.5, 32, -3.25), S, base=3.4)
    if forme in ('armet', 'grand_heaume') and c.get('fronteau'):
        p.cube(H, 'fronteau', (-1.75, 30.5, -5.75), (1.75, 32.75, -5.5), G, base=3.0)
        p.embleme('fronteau', 'north', c['fronteau'], pal, 0, 31.625)
        if L:
            p.cube(H, 'fronteau_lueur', (-.5, 31.25, -6), (.5, 32, -5.75), L, base=4.4)

    cim = c.get('cimier')
    if cim == 'crete':
        p.cube(H, 'crete', (-.5, 33.5 if forme != 'grand_heaume' else 33.25, -4.5), (.5, 35, 4.5), G, base=3.5)
        p.cube(H, 'crete_bord', (-.25, 35, -4), (.25, 35.5, 4), G, base=4.2)
    elif cim == 'panache':
        p.cube(H, 'panache_socle', (-.75, 33.75, -2.5), (.75, 34.75, .5), G, base=3.4)
        Pl = ('plumes', c.get('plume', 'plume_blanche'))
        segs = [((-.75, 34.5, -2.75), (.75, 36, -.75)), ((-1, 35.25, -1.25), (1, 37.25, 1.5)), ((-1, 35.5, 1), (1, 37.5, 3.75)),
                ((-.75, 34.5, 3.25), (.75, 36.75, 5.75)), ((-.5, 31.75, 5.25), (.5, 35, 6.75)), ((-.25, 29.5, 6), (.25, 32, 7))]
        for i, (a, b) in enumerate(segs):
            p.cube(H, f'panache{i}', a, b, Pl, base=3.9 - .25 * abs(i - 2), l=4, h=3)
    elif cim == 'creneaux':
        y0 = 33.25 if forme == 'grand_heaume' else 33.75
        p.cube(H, 'creneau_bande', (-5.25, y0 - .75, -5.25), (5.25, y0 + .25, 5.25), G, base=3.2)
        X = ((-5.25, -3.75), (-.75, .75), (3.75, 5.25))
        boites = [(x, (-5.25, -4)) for x in X] + [(x, (4, 5.25)) for x in X] + [((-5.25, -4), (-.75, .75)), ((4, 5.25), (-.75, .75))]
        for i, ((x0, x1), (z0, z1)) in enumerate(boites):
            p.cube(H, f'merlon{i}', (x0, y0 + .25, z0), (x1, y0 + 1.5, z1), S, base=3.6)
    elif cim == 'aureole':
        from kit_panoplie import rayons_aureole
        p.cube(H, 'aureole_lueur', (-8.5, 24.5, 6.25), (8.5, 41.5, 6.75), ('plan', c.get('aureole', 'lueur_or')), base=3.6, masque=rayons_aureole(68, 68, .6, 16),
               no_ao=True, **CF)


def cornes(p, c):
    """Cornes du titan : cinq troncons en escalier qui s'ecartent puis remontent et reviennent vers l'avant."""
    Mc = c.get('corne', ('corne', 'obsidienne'))
    segs = [((5, 28.25, -1.5), (7.5, 30.75, 1.5)), ((7, 28.75, -1.25), (9.25, 31, 1.25)), ((8.75, 29.5, -1), (10.5, 31.75, 1)),
            ((9.75, 31, -1), (11.25, 33.5, 1)), ((10, 33, -.75), (11, 35.5, .75)), ((9.75, 35, -.5), (10.5, 37, .5))]
    for i, (a, b) in enumerate(segs):
        p.sym(H, f'corne{i}', a, b, Mc, base=1.6 + i * .5, anneaux=3)
    if c.get('corne_bout'):
        p.sym(H, 'corne_bout_lueur', (9.5, 37, -.25), (10, 38, .25), c['corne_bout'], base=4.2)


def couronne(p, c, G, L):
    p.cube(H, 'couronne', (-5.25, 32.25, -5.25), (5.25, 33.5, 5.25), G, base=3.4)
    pts = [(0, -5.25, 3), (-3, -5.25, 1.75), (3, -5.25, 1.75), (0, 5.25, 2), (-3, 5.25, 1.25), (3, 5.25, 1.25)]
    for i, (x, z, h) in enumerate(pts):
        zz = (-5.5, -5) if z < 0 else (5, 5.5)
        p.cube(H, f'fleuron{i}', (x - .5, 33.5, zz[0]), (x + .5, 33.5 + h, zz[1]), G, base=3.8)
    for s, n in ((1, 'g'), (-1, 'd')):
        for j, (z, h) in enumerate(((-2.5, 1.75), (0, 2.5), (2.5, 1.75))):
            x0 = (5, 5.5) if s > 0 else (-5.5, -5)
            p.cube(H, f'fleuron_cote_{n}{j}', (x0[0], 33.5, z - .5), (x0[1], 33.5 + h, z + .5), G, base=3.8)
    if L:
        p.cube(H, 'couronne_lueur', (-.75, 32.5, -5.5), (.75, 33.25, -5.25), L, base=4.4)
        p.cube(H, 'fleuron_lueur', (-.25, 35.25, -5.75), (.25, 36, -5.5), L, base=4.4)


# ====================================================================== torse (piece plastron)
def torse(p, c, P, S, G, L, C, M, K, pal):
    p.slot = 'chest'
    p.cube(B, 'cuirasse', (-4.5, 12, -2.5), (4.5, 24, 2.5), P, base=2.8, filet=False)
    if c.get('surcot'):
        p.cube(B, 'surcot', (-4.75, 11.5, -2.75), (4.75, 22.5, 2.75), C, base=3.0, bord=1, motif=False)
        p.embleme('surcot', 'north', c['emb_torse'], pal, 0, 17.5)
        p.embleme('surcot', 'south', c['emb_torse'], pal, 0, 17.5)
        p.cube(B, 'surcot_avant', (-3.25, 3.5, -3.25), (3.25, 11.5, -2.75), C, base=2.8, bord=1, motif=False)
        p.cube(B, 'surcot_arriere', (-3.25, 3.5, 2.75), (3.25, 11.5, 3), C, base=2.6, bord=1, motif=False)
        p.cube(B, 'plastron_haut', (-4.25, 21.25, -3.25), (4.25, 23.75, -2.75), S, base=3.6)
    else:
        p.cube(B, 'plastron', (-4.25, 17, -3), (4.25, 23.75, -2.5), c.get('plastron', S), base=3.4)
        if c.get('rinceaux'):
            for y in (22.25, 19.75):
                p.embleme('plastron', 'north', spirale(7), pal, 3.125, y - .875)
                p.embleme('plastron', 'north', miroir(spirale(7)), pal, -3.125, y - .875)
        if c.get('emb_torse'):
            p.cube(B, 'medaillon', (-2, 17.75, -3.5), (2, 22.25, -3), ('metal', c.get('medaillon', 'argent')), base=3.8, reflet=False)
            p.embleme('medaillon', 'north', c['emb_torse'], pal, 0, 20)
            if L:
                p.cube(B, 'medaillon_lueur', (-.5, 19.5, -3.75), (.5, 20.5, -3.5), L, base=4.4)
        elif not c.get('sans_arete'):
            p.cube(B, 'arete', (-.25, 17.25, -3.25), (.25, 23.5, -3), G, base=3.8)
        for i in range(3):
            w, y1 = 3.75 - .25 * i, 17 - 1.25 * i
            p.cube(B, f'faude{i}', (-w, y1 - 1.25, -3), (w, y1, -2.5), S if i % 2 == 0 else P, base=3.6 - .2 * i)
    p.cube(B, 'gorgerin', (-4.75, 22.75, -3.25), (4.75, 24.5, 3.25), S, base=3.7)
    p.cube(B, 'gorgerin_col', (-4.25, 24.5, -2.75), (4.25, 25.25, 2.75), G, base=3.2)
    p.cube(B, 'gorgerin_lame', (-4.5, 22.25, -3.5), (4.5, 22.75, -3), G, base=3.4)
    p.sym(B, 'agrafe', (3, 21.75, -3.75), (4.25, 23, -3.25), G, base=3.6)
    if L:
        p.sym(B, 'agrafe_lueur', (3.25, 22, -4), (4, 22.75, -3.75), L, base=4.3)
    p.cube(B, 'dossiere', (-4.25, 14, 2.5), (4.25, 23.5, 3), S, base=3.3)
    if not c.get('emb_dos') or c.get('cape'):
        p.cube(B, 'dossiere_arete', (-.25, 14.5, 3), (.25, 23, 3.25), G, base=3.6)
    if c.get('cape'):
        p.cube(B, 'cape', (-4.5, 2.5, 3.25), (4.5, 23.25, 3.75), C if not c.get('cape_C') else c['cape_C'], base=2.2, bord=2, motif=True)
        if c.get('emb_cape'):
            p.embleme('cape', 'south', c['emb_cape'], pal, 0, 15)
        p.cube(B, 'cape_col', (-5, 21.5, 2.75), (5, 23.25, 4), C if not c.get('cape_C') else c['cape_C'], base=2.6, bord=1, motif=False)
    elif c.get('emb_dos'):
        p.embleme('dossiere', 'south', c['emb_dos'], pal, 0, 19)
    if c.get('tabard') and not c.get('surcot'):
        p.cube(B, 'tabard', (-2, 3.25, -3.5), (2, 11.5, -3), C, base=2.4, bord=1, motif=False)
        if c.get('emb_tabard'):
            p.embleme('tabard', 'north', c['emb_tabard'], pal, 0, 8)


# ====================================================================== bras (piece plastron)
def bras(p, c, P, S, G, L, M, pal):
    p.slot = 'chest'
    p.sym(A, 'arriere_bras', (4, 17.5, -2.75), (8.5, 21.75, 2.75), M if c.get('manches_mailles') else P, base=3.0)
    p.sym(A, 'cubitiere', (4.25, 15.75, -3), (8.75, 17.5, 3), S, base=3.7)
    p.sym(A, 'cubitiere_ailette', (5, 15.25, 3), (7.75, 18, 3.5), G, base=3.5)
    if L:
        p.sym(A, 'cubitiere_lueur', (5.75, 16.25, 3.5), (7, 17.25, 3.75), L, base=4.3)
    p.sym(A, 'avant_bras', (4.25, 13.25, -2.75), (8.5, 15.75, 2.75), P, base=3.3)
    p.sym(A, 'canon', (8.5, 13.5, -2), (8.75, 15.5, 2), G, base=3.4)
    p.sym(A, 'gantelet', (4, 12, -3), (8.75, 13.25, 3), S, base=3.5)
    p.sym(A, 'gantelet_revers', (3.75, 13.25, -3.25), (9, 13.75, 3.25), G, base=3.4)
    p.sym(A, 'phalanges', (4.25, 12.25, -3.25), (8.5, 12.75, -3), G, base=3.8)
    ep = c['epaules']
    big = ep in ('massif', 'pointes')
    if big:
        p.sym(A, 'spalliere', (3.25, 20.75, -4), (10, 25.75, 4), P, base=3.3, **R)
        p.sym(A, 'spalliere_haut', (4, 25.75, -3.5), (9.5, 27, 3.5), S, base=3.8, **R)
        p.sym(A, 'spalliere_haut2', (5, 27, -2.75), (8.5, 27.75, 2.75), G, base=3.6, **R)
        for i in range(4):
            mat = S if i % 2 == 0 else P
            p.sym(A, f'spalliere_lame{i + 1}', (9.25 + .25 * i, 19.25 - 1.5 * i, -3.75 + .25 * i), (10.75 + .25 * i, 21 - 1.5 * i, 3.75 - .25 * i), mat, base=3.7 - .1 * i, **R)
        p.sym(A, 'spalliere_bord', (10, 21, -4.25), (10.25, 25.75, 4.25), G, base=3.5, **R)
    else:
        p.sym(A, 'spalliere', (3.5, 21.25, -3.5), (9.5, 25.25, 3.5), P, base=3.4, **R)
        p.sym(A, 'spalliere_haut', (4.5, 25.25, -3), (9, 26.25, 3), S, base=3.8, **R)
        if ep != 'creneau':
            p.sym(A, 'spalliere_crete', (6, 26.25, -2.5), (7, 27, 2.5), G, base=3.6, **R)
        p.sym(A, 'spalliere_lame1', (8.5, 19.75, -3.25), (10, 21.5, 3.25), S, base=3.7, **R)
        p.sym(A, 'spalliere_lame2', (8.75, 18.25, -3), (10.25, 20, 3), P, base=3.3, **R)
        p.sym(A, 'spalliere_lame3', (9, 17, -2.75), (10.5, 18.5, 2.75), S, base=3.5, **R)
    xo = 10.25 if big else 9.5                          # face exterieure de la spalliere
    if ep in ('rond', 'ailes', 'pointes', 'massif') and not c.get('sans_chaton'):
        p.sym(A, 'spalliere_chaton', (xo, 22.5, -1.25), (xo + .25, 24.5, 1.25), G, base=3.4, **R)
        if L:
            p.sym(A, 'spalliere_lueur', (xo + .25, 22.75, -.75), (xo + .5, 24.25, .75), L, base=4.4, **R)
    if ep == 'bouclier':
        p.sym(A, 'ecu_attache', (9.5, 21.5, -1), (10.5, 24.5, 1), G, base=3.3, **R)
        p.sym(A, 'ecu', (10.5, 17.75, -3.25), (11, 25.25, 3.25), c.get('ecu', S), base=3.6, filet=False, **R)
        p.sym(A, 'ecu_pointe', (10.5, 16.5, -2.25), (11, 17.75, 2.25), c.get('ecu', S), base=3.4, filet=False, rivets=False, **R)
        p.sym(A, 'ecu_pointe2', (10.5, 15.5, -1), (11, 16.5, 1), c.get('ecu', S), base=3.2, filet=False, rivets=False, **R)
        if c.get('emb_epaule'):
            p.embleme('ecu_g', 'east', c['emb_epaule'], pal, 0, 21.5)
        if L:
            p.sym(A, 'ecu_lueur', (11, 23.25, -.5), (11.25, 24.25, .5), L, base=4.4, **R)
    elif ep == 'creneau':
        for i, (z0, z1) in enumerate(((-3, -1.75), (-.75, .75), (1.75, 3))):
            p.sym(A, f'merlon{i}', (5, 26.25, z0), (8.5, 27.5, z1), S, base=3.8, **R)
        p.embleme('spalliere_g', 'east', c.get('emb_epaule') or ['kk', 'kk', 'kk', 'kk', 'kk', 'kk', 'kk', 'kk'], pal, 0, 23.25)
    elif ep == 'pointes':
        Mc = c.get('corne', ('corne', 'obsidienne'))
        for i, (z, h1, h2) in enumerate(((-2.25, 1.5, 3.25), (0, 2.25, 4.75), (2.25, 1.5, 3.25))):
            p.sym(A, f'pointe{i}', (6, 27.75, z - .75), (7.5, 27.75 + h1, z + .75), Mc, base=2.0, anneaux=3, **R)
            p.sym(A, f'pointe_bout{i}', (6.25, 27.75 + h1, z - .5), (7.25, 27.75 + h2 - 1, z + .5), Mc, base=3.0, anneaux=9, **R)
            p.sym(A, f'pointe_cime{i}', (6.5, 27.75 + h2 - 1, z - .25), (7, 27.75 + h2, z + .25), Mc, base=4.0, anneaux=9, **R)
    elif ep == 'massif' and c.get('runes'):
        p.sym(A, 'runes_lueur', (10.25, 21.5, -3), (10.5, 23, 3), c.get('L_runes', L), base=.6, **R)
        p.embleme('runes_lueur_g', 'east', c['runes'], pal, 0, 22.25)
    elif ep == 'ailes':
        p.sym(A, 'spalliere_aile', (6.75, 25.75, -2.5), (7.25, 32.25, 5), ('plan', c.get('aile', 'argent')), base=4.2, masque=aile(20, 17), fil=1, no_ao=True, **R, **CR)
    if c.get('emb_spalliere'):
        p.embleme('spalliere_g', 'north', c['emb_spalliere'], pal, 6.5, 23.25)


# ====================================================================== jambes (jambieres et bottes)
def jambes(p, c, P, S, G, L, M, K, pal):
    p.slot = 'legs'
    p.cube(B, 'ceinture', (-4.75, 11.75, -2.75), (4.75, 13.25, 2.75), K, base=2.4)
    for i, x in enumerate((2.25, 3.5)):
        p.sym(B, f'clou{i}', (x, 12.25, -3), (x + .5, 12.75, -2.75), G, base=4)
    p.cube(B, 'boucle', (-1.25, 11.5, -3.5), (1.25, 13.5, -2.75), G, base=3.4)
    if L:
        p.cube(B, 'boucle_lueur', (-.5, 12.25, -3.75), (.5, 13, -3.5), L, base=4.4)
    p.cube(B, 'braconniere', (-2, 9.25, -3), (2, 11.75, -2.75), M, base=2.6)
    p.sym(B, 'tassette_haut', (2, 9.5, -3.25), (4.5, 12, -2.75), P, base=3.3)
    p.sym(B, 'tassette_bas', (2.25, 7.25, -3.5), (4.75, 9.75, -3), S, base=3.6)
    p.sym(B, 'tassette_hanche', (4.5, 8.5, -2.5), (5, 12, 2.5), P, base=3.0)
    p.cube(B, 'garde_reins', (-4.25, 9.25, 2.5), (4.25, 12, 3), S, base=3.2)
    # cuisses et genoux (os des jambes, cote +x = jambe droite)
    p.sym(J, 'cuissard', (0, 7.75, -2.5), (4.5, 12, 2.5), M if c.get('cuisses_mailles') else P, base=3.1)
    p.sym(J, 'cuissard_plaque', (.75, 8.25, -3), (3.75, 11.5, -2.5), S, base=3.6)
    p.sym(J, 'genouillere', (.25, 5.5, -3.25), (4.25, 8, -2.5), S, base=3.8)
    p.sym(J, 'genouillere_ailette', (4.5, 5.75, -2.5), (4.75, 8.25, -.5), G, base=3.6)
    if L:
        p.sym(J, 'genouillere_lueur', (1.75, 6.25, -3.5), (2.75, 7.25, -3.25), L, base=4.3)
    elif c.get('genou_rivet', True):
        p.sym(J, 'genouillere_bossette', (1.75, 6.25, -3.5), (2.75, 7.25, -3.25), G, base=3.8)
    if c.get('genou_pointe'):
        Mc = c.get('corne', ('corne', 'obsidienne'))
        p.sym(J, 'genou_pointe', (1.75, 6, -4.25), (2.75, 7.5, -3.5), Mc, base=2.4, anneaux=3)
    p.slot = 'feet'
    p.sym(J, 'greve', (0, 1.75, -2.5), (4.5, 7.75, 2.5), P, base=3.2)
    p.sym(J, 'greve_plaque', (.75, 2.25, -3), (3.75, 5.5, -2.5), S, base=3.6)
    p.sym(J, 'greve_rabat', (.25, 7.25, -2.75), (4.25, 7.75, 2.75), G, base=3.4)
    p.sym(J, 'cheville', (.25, 1.5, -2.75), (4.75, 2, 2.75), G, base=3.1)
    p.sym(J, 'soleret', (0, 0, -3.5), (4.75, 1.5, 2.75), S, base=3.5)
    p.sym(J, 'soleret_lame', (.25, 0, -4.25), (4.25, 1.25, -3.5), G, base=3.4)
    p.sym(J, 'soleret_pointe', (1, 0, -5), (3.5, 1, -4.25), S, base=3.8)
    p.sym(J, 'talon', (1.25, .25, 2.75), (3.25, 1.25, 3.25), G, base=3.2)
