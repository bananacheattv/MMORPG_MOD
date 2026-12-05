#!/usr/bin/env python3
"""Style Archer : cuir souple et etoffes de chasse, silhouette legere et asymetrique.
Capuche a pointe, chapeau a plume, calotte ou peau de loup ; collerette dentelee, echarpe ou col de fourrure ; justaucorps lace,
brigandine rivetee ou plastron de cuir moule ; sangle en travers du torse et carquois garni de fleches dans le dos ;
epauliere de lamelles sur l'epaule gauche (bras de l'arc), long brassard lace a gauche, gant de tir a droite ;
basques sur les cuisses, bourses, cor ou dague a la ceinture ; hautes bottes a revers lacees. Lueurs aux rangs eleves.
Chaque panoplie choisit ses pieces et ses matieres (voir panoplies_archer.py)."""
import math

from kit import CF, CR
from kit_panoplie import Panoplie, grille, texte, trous, runes
from kit_mage import croissant
from kit_guerrier import baudrier
from armure_paladin_solaire import aile

H, B, A, J = 'head', 'body', 'right_arm|left_arm', 'right_leg|left_leg'
RG = dict(rot=(0, 0, 22.5), pivot=(-5, 22, 0))          # epauliere gauche (bras de l'arc, -x)
RD = dict(rot=(0, 0, -22.5), pivot=(5, 22, 0))          # epaule droite
QV = dict(rot=(0, 0, -30), pivot=(0, 18, 4.5))          # carquois : ouverture vers l'epaule droite


# ---------------------------------------------------------------------- motifs
def lacage(w, h, c='3', o='k', pas=5):
    """Lacet croise entre deux rangs d'oeillets (justaucorps, bottes, brassards)."""
    g = grille(w, h)
    xl, xr = 0, w - 1
    for y0 in range(0, h - 1, pas):
        for k in range(pas):
            y = y0 + k
            if y >= h:
                break
            t = k / max(1, pas - 1)
            a, b = round(xl + t * (xr - xl)), round(xr - t * (xr - xl))
            g[y][a] = c
            g[y][b] = c
        g[y0][xl] = g[y0][xr] = o
    return texte(g)


def feuille(w, h, c='#', nervure=None):
    """Feuille en amande, pointe en haut (masque de plan ou decalque)."""
    g = grille(w, h)
    for y in range(h):
        t = 1 - (y + .5) / h
        half = (math.sin(math.pi * t) ** .75) * (w / 2) * (1.15 if t < .5 else 1)
        for x in range(w):
            if abs(x + .5 - w / 2) <= min(w / 2, half):
                g[y][x] = c
        if nervure and 0 < y < h - 1 and g[y][w // 2] != '.':
            g[y][w // 2] = nervure
    return texte(g)


def plume_masque(w, h, large=.17):
    """Plume vue de cote : du bas-avant (colonne haute) vers le haut-arriere (colonne 0), tuyau fin puis vexille."""
    g = grille(w, h)
    x0, y0, x1, y1 = w - 1.5, h - 1, 1.5, 1.0
    L = math.hypot(x1 - x0, y1 - y0)
    ux, uy = (x1 - x0) / L, (y1 - y0) / L
    for y in range(h):
        for x in range(w):
            px, py = x + .5 - x0, y + .5 - y0
            t = (px * ux + py * uy) / L
            d = abs(px * uy - py * ux)
            if 0 <= t <= 1:
                half = .7 if t < .18 else large * L * (math.sin(math.pi * (t - .18) / .82) ** .6) + .5
                if d <= half:
                    g[y][x] = '#'
    return texte(g)


def fleches(n=13, c='5', p='R', t='6'):
    """Deux fleches croisees : pointes en haut, empennes en bas."""
    g = grille(n, n)
    for i in range(n):
        g[i][i] = c
        g[i][n - 1 - i] = c
    for x, y in ((0, 0), (1, 0), (2, 0), (0, 1), (0, 2), (1, 1)):
        g[y][x] = t
        g[y][n - 1 - x] = t
    for k in range(3):
        y = n - 1 - k
        for x in (n - 1 - k - 1, n - 1 - k + 1):
            if 0 <= x < n:
                g[y][x] = p
                g[y][n - 1 - x] = p
    return texte(g)


PATTE = ['.##.##.', '.##.##.', '.......', '##...##', '##.#.##', '..###..', '.#####.', '.#####.', '..###..']
LOUP = ['#.........#', '##.......##', '###.....###', '###########', '.#########.', '.##o###o##.', '.#########.', '..#######..', '...#####...', '....###....',
        '.....#.....']


def motif(rows, plein='5', creux='k'):
    return [r.replace('#', plein).replace('o', creux) for r in rows]


def archer(name, seed, description, c):
    p = Panoplie(name, seed, description)
    tete(p, c)
    torse(p, c)
    carquois(p, c)
    bras(p, c)
    jambes(p, c)
    if c.get('extra'):
        c['extra'](p)
    return p


def mats(c):
    K, K2 = c['K'], c['K2']
    return K, K2, c.get('C', K), c.get('C2', K2), c['G'], c.get('L'), c.get('P', K2)


# ====================================================================== tete
def tete(p, c):
    p.slot = 'head'
    K, K2, C, C2, G, L, P = mats(c)
    pal = c['pal']
    formes = c['tete']
    r = 5.75 if 'capuche' in formes or 'loup' in formes else 4.75    # rayon d'un cercle pose par-dessus
    for forme in formes:
        if forme == 'capuche':
            Ch = c.get('capuche', C)
            Cb = c.get('capuche_bord', Ch)
            p.cube(H, 'capuche_dos', (-5, 23.5, .5), (5, 32.5, 5.25), Ch, base=2.8, bord=0, motif=False)
            p.cube(H, 'capuche_dos_haut', (-4.5, 32.5, .5), (4.5, 33.25, 4.75), Ch, base=3.0, bord=0, motif=False)
            p.sym(H, 'capuche_cote', (4.5, 23.5, -4.75), (5.25, 32.5, .5), Ch, base=2.9, bord=0, motif=False)
            p.cube(H, 'capuche_haut', (-4.5, 32.25, -4.75), (4.5, 33.5, .5), Ch, base=3.1, bord=0, motif=False)
            p.sym(H, 'capuche_pli', (2, 24, 5.25), (2.5, 31.5, 5.5), Ch, base=2.4, bord=0, motif=False)
            p.cube(H, 'capuche_bord', (-5.25, 31.5, -5.5), (5.25, 33, -4.75), Cb, base=3.3, bord=1, motif=False)
            p.sym(H, 'capuche_bord_cote', (4.75, 23.5, -5.5), (5.5, 31.5, -4.75), Cb, base=3.2, bord=1, motif=False)
            p.cube(H, 'capuche_ombre', (-4.5, 30.75, -4.75), (4.5, 31.5, -4.5), ('uni', 'nuit'), base=1.2)
            p.cube(H, 'capuche_pointe', (-1.5, 29.5, 5.25), (1.5, 32.75, 6.25), Ch, base=2.7, bord=0, motif=False)
            p.cube(H, 'capuche_pointe2', (-1, 27, 6), (1, 30.5, 7), Ch, base=2.5, bord=0, motif=False, rot=(-22.5, 0, 0), pivot=(0, 30.5, 6.5))
            p.cube(H, 'capuche_pointe3', (-.5, 25.5, 6.25), (.5, 27.75, 7), Ch, base=2.3, bord=0, motif=False, rot=(-35, 0, 0), pivot=(0, 27.75, 6.5))
            p.cube(H, 'capuche_couture', (-.25, 26.75, 5.25), (.25, 33.25, 5.5), K2, base=2.2, couture=False)
            if c.get('emb_capuche'):
                p.embleme('capuche_bord', 'north', c['emb_capuche'], pal, 0, 32.25)
        elif forme == 'masque_bas':                                    # etoffe qui couvre le nez et la bouche
            M = c.get('masque', C2)
            p.cube(H, 'masque', (-4.75, 23.25, -5.25), (4.75, 26.5, -4.75), M, base=2.9, bord=0, motif=False)
            p.cube(H, 'masque_nez', (-1.5, 25.75, -5.5), (1.5, 26.75, -5), M, base=3.2, bord=0, motif=False)
            p.cube(H, 'masque_pli', (-4.5, 24.25, -5.5), (4.5, 24.5, -5.25), M, base=2.3, bord=0, motif=False)
            if 'capuche' not in formes:
                p.sym(H, 'masque_cote', (4.75, 23.25, -4.75), (5.25, 26.5, 4.5), M, base=2.7, bord=0, motif=False)
                p.cube(H, 'masque_noeud', (-1, 24, 4.5), (1, 26, 5.25), M, base=3.0, bord=0, motif=False)
            if c.get('emb_masque'):
                p.embleme('masque', 'north', c['emb_masque'], pal, 0, 24.875)
        elif forme == 'demi_masque':                                   # loup de cuir sur les yeux
            M = c.get('demi_masque', K2)
            p.cube(H, 'loup_yeux', (-4.75, 27, -5.25), (4.75, 29.25, -4.75), M, base=3.0, couture=False)
            g = grille(38, 9)
            for cx in (11, 27):
                for y in range(3, 7):
                    hw = 4 if y in (4, 5) else 2
                    for x in range(cx - hw, cx + hw):
                        g[y][x] = 'k'
            p.embleme('loup_yeux', 'north', texte(g), pal, 0, 28.125)
            p.cube(H, 'loup_yeux_arete', (-.5, 26.75, -5.5), (.5, 29.5, -5.25), G, base=3.6)
            if 'capuche' not in formes:
                p.sym(H, 'loup_yeux_lien', (4.75, 27.5, -4.75), (5, 28.25, 4.5), K2, base=2.4)
        elif forme == 'chapeau_plume':
            Ch = c.get('chapeau', C)
            p.cube(H, 'chapeau_calotte', (-4.5, 31.75, -4.5), (4.5, 34.5, 4.5), Ch, base=3.0, bord=0, motif=False)
            p.cube(H, 'chapeau_sommet', (-3.5, 34.5, -3.75), (3.5, 35.5, 3.25), Ch, base=3.2, bord=0, motif=False)
            p.cube(H, 'chapeau_pli', (-.5, 35.25, -3.5), (.5, 35.75, 3), Ch, base=3.4, bord=0, motif=False)
            p.cube(H, 'chapeau_bande', (-4.75, 31.75, -4.75), (4.75, 32.75, 4.75), c.get('bande', K2), base=2.6)
            vis = dict(rot=(-10, 0, 0), pivot=(0, 31.75, -4.5))
            p.cube(H, 'chapeau_visiere', (-5, 31.25, -7.25), (5, 32, -4.5), Ch, base=3.1, bord=0, motif=False, **vis)
            p.cube(H, 'chapeau_visiere_pointe', (-2.75, 31.25, -8.5), (2.75, 32, -7.25), Ch, base=3.3, bord=0, motif=False, **vis)
            p.sym(H, 'chapeau_bord_cote', (4.5, 31.5, -4.5), (5.75, 32.25, 3.5), Ch, base=2.9, bord=0, motif=False)
            p.cube(H, 'chapeau_revers', (-5.25, 31.5, 4.5), (5.25, 35.25, 5.25), Ch, base=2.8, bord=0, motif=False, rot=(15, 0, 0), pivot=(0, 31.5, 4.5))
            p.cube(H, 'chapeau_broche', (4.75, 31.75, -2), (5.25, 33.25, -.5), G, base=3.7)
            p.cube(H, 'plume', (5.25, 32, -1.5), (5.5, 41, 8.5), ('plan', c.get('plume_chapeau', 'plume_blanche')), base=3.6,
                   masque=plume_masque(40, 36), fil=0, no_ao=True, **CR)
            if c.get('plume_chapeau2'):
                p.cube(H, 'plume2', (5.5, 32, -1), (5.75, 38.5, 5.5), ('plan', c['plume_chapeau2']), base=3.4, masque=plume_masque(26, 26, .2), fil=0,
                       no_ao=True, **CR)
        elif forme == 'calotte':
            p.cube(H, 'calotte', (-4.75, 29.5, -4.75), (4.75, 33.25, 4.75), K, base=3.0)
            p.cube(H, 'calotte_haut', (-3.75, 33.25, -3.75), (3.75, 34, 3.75), K, base=3.3)
            p.cube(H, 'calotte_crete', (-.5, 33, -4.25), (.5, 34.5, 4.25), K2, base=2.8)
            p.cube(H, 'calotte_bord', (-5, 29.25, -5), (5, 30.25, 5), K2, base=2.8)
            p.embleme('calotte_bord', 'north', trous(40, 4, 5, '5', 1), pal, 0, 29.75)
            p.sym(H, 'oreillette', (4.5, 25, -2.25), (5.25, 29.25, 2), K, base=2.8)
            p.sym(H, 'oreillette_rivet', (5.25, 27, -.25), (5.5, 27.5, .25), G, base=4)
            p.sym(H, 'jugulaire', (4.5, 23.5, -1.25), (5, 25, -.25), K2, base=2.4)
        elif forme == 'loup':                                          # peau de loup portee en capuche
            F = c.get('F', 'fourrure_brune')
            fur = lambda y0, y1: dict(base=3.2, y=(y0, y1))
            p.cube(H, 'loup_crane', (-5, 31, -5), (5, 34, 5.25), ('fourrure', F), **fur(31, 34))
            p.cube(H, 'loup_front', (-3, 31.25, -6), (3, 34, -5), ('fourrure', F), base=3.4, y=(31.25, 34))
            p.cube(H, 'loup_museau', (-2, 30.5, -7.75), (2, 32.75, -6), ('fourrure', F), base=3.6, y=(30.5, 32.75))
            p.cube(H, 'loup_museau_haut', (-1.5, 32.75, -7.25), (1.5, 33.25, -6), ('fourrure', F), base=3.8, y=(32.75, 33.25))
            p.cube(H, 'loup_truffe', (-.75, 32, -8), (.75, 32.75, -7.75), ('uni', 'nuit'), base=1.6)
            p.sym(H, 'loup_croc', (1.25, 29.5, -7.5), (1.75, 30.5, -7), ('os', 'os'), base=3.9)
            p.sym(H, 'loup_croc_arriere', (1.25, 29.75, -6.25), (1.75, 30.5, -5.75), ('os', 'os'), base=3.6)
            p.sym(H, 'loup_oreille', (2.25, 34, -2.5), (4, 36.75, -.5), ('fourrure', F), base=3.4, y=(34, 36.75), rot=(0, 0, -15), pivot=(3, 34, -1.5))
            p.sym(H, 'loup_oreille_int', (2.75, 34, -2.75), (3.5, 36, -2.5), ('uni', 'museau_rose'), base=2.8, rot=(0, 0, -15), pivot=(3, 34, -1.5))
            p.sym(H, 'loup_peau_cote', (4.5, 25, -4.75), (5.5, 31, 3), ('fourrure', F), base=3.0, y=(25, 31))
            p.cube(H, 'loup_peau_dos', (-4.75, 24, 4.75), (4.75, 31, 6), ('poils_longs', F), base=3.0, l=2, h=10)
            p.sym(H, 'loup_oeil_lueur' if L else 'loup_oeil', (2, 32.5, -6.25), (3, 33, -6), L or ('uni', 'ambre'), base=4.3)
        elif forme == 'cercle_lune':                                   # cercle d'argent au croissant lumineux
            p.cube(H, 'cercle', (-r, 30.5, -r), (r, 31.25, r), G, base=3.4)
            p.cube(H, 'cercle_joyau', (-1, 30.25, -r - .5), (1, 31.75, -r), G, base=3.8)
            p.cube(H, 'croissant_lueur' if L else 'croissant', (-2, 31, -r - .5), (2, 35, -r - .25), ('plan', c.get('lune', 'argent')), base=4.0,
                   masque=croissant(16, .3, '#'), no_ao=True, **CF)
            p.sym(H, 'cercle_perle', (2.75, 30.5, -r - .25), (3.25, 31.25, -r), ('cristal', c.get('gemme', 'saphir')), base=3.6)
        elif forme == 'bois_cerf':                                     # couronne de feuilles et bois de cerf
            Bc = c.get('bois_cerf', ('corne', 'ivoire'))
            p.cube(H, 'couronne', (-r, 30.25, -r), (r, 31.25, r), c.get('couronne', ('feuilles', 'feuillage')), base=3.0)
            for i, (x, z, rz) in enumerate(((-2.5, -r - .25, 0), (2.5, -r - .25, 0), (0, -r - .25, 0))):
                h = 2.75 if i == 2 else 2.25
                p.cube(H, f'couronne_feuille{i}', (x - 1, 30, z - .25), (x + 1, 30 + h, z), ('plan', c.get('feuille', 'feuillage')), base=3.4,
                       masque=feuille(8, int(h * 4)), no_ao=True, **CF)
            p.cube(H, 'couronne_joyau_lueur' if L else 'couronne_joyau', (-.5, 30.5, -r - .5), (.5, 31.5, -r - .25), L or G, base=4.3)
            bo = dict(base=2.6, anneaux=6)
            p.sym(H, 'bois_base', (3, 31, -.5), (4, 33.5, .5), Bc, **bo, rot=(0, 0, -25), pivot=(3.5, 31, 0))
            p.sym(H, 'bois_tige', (4.25, 33, -.5), (5, 37.5, .25), Bc, **bo, rot=(0, 0, -12.5), pivot=(4.5, 33, 0))
            p.sym(H, 'bois_tige2', (5, 37, -.5), (5.75, 40.5, .25), Bc, **bo, rot=(0, 0, 10), pivot=(5.25, 37, 0))
            p.sym(H, 'bois_andouiller1', (5, 34.5, -.5), (5.75, 37, .25), Bc, **bo, rot=(0, 0, -50), pivot=(5.25, 34.5, 0))
            p.sym(H, 'bois_andouiller2', (5.25, 37.5, -.5), (6, 39.75, .25), Bc, **bo, rot=(0, 0, -55), pivot=(5.5, 37.5, 0))
            p.sym(H, 'bois_andouiller3', (4, 36, -.75), (4.75, 38.25, 0), Bc, **bo, rot=(-25, 0, 0), pivot=(4.5, 36, -.25))
        elif forme == 'diademe_astral':                                # bandeau d'or, etoile lumineuse et ailerons
            p.cube(H, 'diademe', (-r, 29.75, -r), (r, 31, r), G, base=3.4)
            p.cube(H, 'diademe_front', (-1.75, 29.5, -r - .5), (1.75, 33.75, -r), G, base=3.6)
            from kit_panoplie import etoile
            p.embleme('diademe_front', 'north', etoile(13, 4, .32, '5', '6'), pal, 0, 31.625)
            p.cube(H, 'diademe_etoile_lueur' if L else 'diademe_etoile', (-.5, 31.25, -r - .75), (.5, 32, -r - .5), L or G, base=4.4)
            p.sym(H, 'diademe_aileron', (r - .25, 29.5, -1.5), (r, 36.5, 5.5), ('plan', c.get('aileron', 'or')), base=4.0, masque=aile(28, 28), fil=1, no_ao=True,
                  **CR)
            p.sym(H, 'diademe_tempe', (r - .5, 29.5, -2), (r + .25, 31.25, -.5), G, base=3.8)


# ====================================================================== torse (piece plastron)
def torse(p, c):
    p.slot = 'chest'
    K, K2, C, C2, G, L, P = mats(c)
    pal = c['pal']
    F = c.get('F')
    t = c.get('torse', 'lace')
    p.cube(B, 'pourpoint', (-4.5, 12, -2.5), (4.5, 24, 2.5), c.get('tunique', K), base=2.8)
    devant = -2.75
    if t == 'lace':                                   # justaucorps lace sur le devant
        p.cube(B, 'devant', (-4, 12.5, -2.75), (4, 22.75, -2.5), K, base=3.1)
        p.cube(B, 'lacage', (-1, 13, -3), (1, 22.25, -2.75), K2, base=2.2, couture=False)
        p.embleme('lacage', 'north', lacage(8, 37, c.get('lacet', '3')), pal, 0, 17.625)
        p.sym(B, 'devant_couture', (2.75, 12.75, -3), (3, 22.5, -2.75), K2, base=2.8, couture=False)
        devant = -3
    elif t == 'brigandine':                           # cuir double de plaques rivetees
        p.cube(B, 'brigandine', (-4.25, 13, -3), (4.25, 23.25, -2.5), K, base=3.0)
        p.embleme('brigandine', 'north', trous(34, 41, 4, '5', 2), pal, 0, 18.125)
        p.cube(B, 'brigandine_bord', (-4.25, 12.5, -3.25), (4.25, 13.25, -2.75), K2, base=2.6)
        p.cube(B, 'brigandine_dos', (-4.25, 13, 2.5), (4.25, 23, 2.75), K, base=2.8)
        devant = -3.25
    elif t == 'ecailles':                             # lamelles de cuir bouilli
        p.cube(B, 'lamelles', (-4.25, 13, -3), (4.25, 23.25, -2.5), ('ecailles', c.get('ecailles', K[1])), base=3.0, l=3, h=4)
        p.cube(B, 'lamelles_bord', (-4.25, 12.5, -3.25), (4.25, 13.25, -2.75), K2, base=2.6)
        devant = -3.25
    elif t == 'plastron':                             # plastron de cuir moule, arete de metal
        p.cube(B, 'plastron', (-4.25, 15.75, -3), (4.25, 23.5, -2.5), c.get('plastron', K), base=3.2)
        p.cube(B, 'plastron_arete', (-.25, 16, -3.25), (.25, 23.25, -3), G, base=3.8)
        for i in range(3):
            w, y1 = 4 - .25 * i, 15.75 - 1.25 * i
            p.cube(B, f'faude{i}', (-w, y1 - 1.25, -3), (w, y1, -2.5), K if i % 2 else K2, base=3.3 - .2 * i)
        devant = -3.25
    if c.get('emb_torse'):
        e = c['emb_torse']
        w = math.ceil((max(len(r) for r in e) / 4 + .5) * 2) / 2
        h = math.ceil((len(e) / 4 + .5) * 2) / 2
        y = c.get('emb_y', 19.5)
        x = c.get('emb_x', -2.25)
        p.cube(B, 'embleme', (x - w / 2, y - h / 2, devant - .5), (x + w / 2, y + h / 2, devant), c.get('emb_mat', K2), base=3.2)
        p.embleme('embleme', 'north', e, pal, x, y)
    # col
    col = c.get('col', 'collerette')
    if col == 'fourrure':
        p.cube(B, 'col_fourrure', (-5.25, 21.75, -3.5), (5.25, 25, 3.75), ('fourrure', F), base=3.3, y=(21.75, 25))
    elif col == 'collerette':                           # chaperon a bord dentele sur les epaules
        Cc = c.get('collerette', C)
        p.cube(B, 'collerette', (-5, 20.75, -3.25), (5, 24.75, 3.25), Cc, base=3.0, bord=0, motif=False)
        for i, x in enumerate((-4.5, -2.25, 0, 2.25)):
            p.cube(B, f'collerette_dent{i}', (x + .25, 19.5, -3.5), (x + 2, 20.75, -3.25), Cc, base=2.8, bord=0, motif=False)
            p.cube(B, f'collerette_dent_dos{i}', (x + .25, 19.5, 3.25), (x + 2, 20.75, 3.5), Cc, base=2.6, bord=0, motif=False)
        p.cube(B, 'collerette_fermoir', (-1, 23, -3.75), (1, 24.25, -3.25), G, base=3.7)
    elif col == 'echarpe':
        E = c.get('echarpe', C2)
        p.cube(B, 'echarpe', (-4.75, 22.5, -3.25), (4.75, 24.75, 3.25), E, base=3.0, bord=0, motif=False)
        p.cube(B, 'echarpe_pan', (-3.75, 15.5, -3.75), (-1.75, 22.5, -3.5), E, base=2.8, bord=1, motif=False, franges=True)
        p.cube(B, 'echarpe_pan2', (-2.25, 17, -4), (-.5, 22.5, -3.75), E, base=2.6, bord=1, motif=False, franges=True)
        p.cube(B, 'echarpe_noeud', (-3.25, 21.5, -4.25), (-1.25, 23, -3.25), E, base=3.2, bord=0, motif=False)
    elif col == 'montant':                              # haut col de cuir ouvert devant
        p.cube(B, 'col_dos', (-4.75, 22.5, 2.25), (4.75, 27, 3.25), K2, base=3.0)
        p.sym(B, 'col_cote', (3.75, 22.5, -3), (4.75, 26, 2.25), K2, base=3.1)
        p.sym(B, 'col_revers', (1.5, 22.5, -3.25), (3.75, 25, -2.75), K, base=3.3)
        p.cube(B, 'col_liseret', (-5, 27, 2), (5, 27.5, 3.5), G, base=3.6)
    elif col == 'feuilles':                             # mantelet de feuillage
        p.cube(B, 'mantelet_feuilles', (-5.25, 21.25, -3.5), (5.25, 24.75, 3.5), ('feuilles', c.get('feuillage', 'feuillage')), base=3.0)
        for i, x in enumerate((-4, -1.5, 1, 3.5)):
            p.cube(B, f'mantelet_feuille{i}', (x - .25, 18.25, -3.75), (x + 1.75, 21.5, -3.5), ('plan', c.get('feuille', 'feuillage')), base=3.3 + .2 * (i % 2),
                   masque=feuille(8, 13), no_ao=True, **CF)
    # pendants : pattes de loup, collier de crocs
    if c.get('pattes'):
        Fp = ('fourrure', F)
        p.sym(B, 'patte', (2, 15, -3.75), (3.75, 23.5, -3), Fp, base=3.2, y=(15, 23.5))
        p.sym(B, 'patte_griffe', (2.25, 14.25, -3.75), (3.5, 15, -3.25), ('os', 'os'), base=3.8)
    if c.get('crocs'):
        p.cube(B, 'collier', (-2.75, 21.5, devant - .5), (2.75, 22, devant), ('corde', 'corde'), base=2.8)
        for i, x in enumerate((-2, -1, 0, 1, 2)):
            h = 1.5 if i == 2 else 1.0
            p.cube(B, f'croc{i}', (x - .25, 21.5 - h, devant - .5), (x + .25, 21.5, devant - .25), ('os', 'os'), base=3.8)
    if c.get('broche'):
        p.cube(B, 'broche', (2.25, 21.25, devant - .75), (3.75, 22.75, devant - .25), G, base=3.8)
        p.cube(B, 'broche_lueur' if L else 'broche_pierre', (2.5, 21.5, devant - 1), (3.5, 22.5, devant - .75), L or ('cristal', c.get('gemme', 'saphir')), base=4.3)
    # sangle du carquois : de l'epaule droite a la hanche gauche, devant et dans le dos
    baudrier(p, c, K2, G, devant - .5, devant, boucle=True)
    p.cube(B, 'baudrier_dos', (-.5, 11.25, 2.75), (.5, 24.75, 3.25), K2, base=2.4, couture=False, rot=(0, 0, -37.5), pivot=(0, 18, 3))
    if c.get('couteaux'):
        rot = dict(rot=(0, 0, -37.5), pivot=(0, 18, (devant - .5 + devant) / 2))
        for i, y in enumerate((13, 14.25, 15.5)):
            p.cube(B, f'couteau_manche{i}', (-1.5, y, devant - 1), (-.5, y + .5, devant - .5), K, base=2.6, couture=False, **rot)
            p.cube(B, f'couteau_lame{i}', (-.5, y, devant - .75), (1.75, y + .5, devant - .5), ('metal', c.get('lame', 'acier')), base=3.8, **rot)
    if c.get('cape'):
        CC = c.get('cape_C', C)
        p.cube(B, 'cape', (-4.75, c.get('cape_bas', 3), 2.75), (4.75, 23.5, 3.25), CC, base=2.4, bord=2, motif=False, franges=c.get('franges', True))
        p.cube(B, 'cape_col', (-5, 21.75, 2.5), (5, 23.75, 3.5), CC, base=2.8, bord=1, motif=False)
        if c.get('emb_cape'):
            p.embleme('cape', 'south', c['emb_cape'], pal, 0, c.get('emb_cape_y', 9))


# ====================================================================== carquois (piece plastron)
def carquois(p, c):
    p.slot = 'chest'
    K, K2, C, C2, G, L, P = mats(c)
    pal = c['pal']
    Q = c.get('carquois', K)
    z0 = 3.5 if c.get('cape') else 3.25
    z1 = z0 + 2.5
    p.cube(B, 'carquois', (-1.25, 12.5, z0), (1.25, 24, z1), Q, base=2.8, **QV)
    p.cube(B, 'carquois_col', (-1.5, 24, z0 - .25), (1.5, 25, z1 + .25), c.get('carquois_G', G), base=3.4, **QV)
    p.cube(B, 'carquois_fond', (-1.5, 12, z0 - .25), (1.5, 12.75, z1 + .25), c.get('carquois_G', G), base=3.0, **QV)
    for i, y in enumerate((15, 20.75)):
        p.cube(B, f'carquois_sangle{i}', (-1.5, y, z0 - .25), (1.5, y + .75, z1 + .25), K2, base=2.6, couture=False, **QV)
    p.cube(B, 'carquois_panneau', (-1, 16, z1), (1, 20.5, z1 + .25), c.get('carquois_deco', K2), base=3.1, **QV)
    if c.get('emb_carquois'):
        p.embleme('carquois_panneau', 'south', c['emb_carquois'], pal, 0, 18.25)
    pl = c.get('plume', 'plume_blanche')
    zc = (z0 + z1) / 2
    for i, (x, h, dz) in enumerate(((-.5, 30.5, -.5), (.5, 31.5, .25), (0, 29.5, .75))):
        z = zc + dz
        p.cube(B, f'fleche{i}', (x - .25, 24.5, z - .25), (x + .25, h, z + .25), ('bois', 'bois_clair'), base=3.0, **QV)
        n = f'empenne{i}_lueur' if L and c.get('fleches_lueur') else f'empenne{i}'
        p.cube(B, n, (x - .25, h - 3, z - 1), (x + .25, h - .25, z + 1), ('plumes', pl), base=3.2, l=2, h=3, **QV)
        p.cube(B, n + '_x', (x - 1, h - 3, z - .25), (x + 1, h - .25, z + .25), ('plumes', pl), base=3.0, l=2, h=3, **QV)
        p.cube(B, f'encoche{i}', (x - .25, h, z - .25), (x + .25, h + .25, z + .25), c.get('carquois_G', G), base=3.6, **QV)


# ====================================================================== bras (piece plastron)
def bras(p, c):
    p.slot = 'chest'
    K, K2, C, C2, G, L, P = mats(c)
    pal = c['pal']
    F = c.get('F')
    man = c.get('manches', K)
    p.sym(A, 'manche', (4, 16.75, -2.75), (8.5, 24.25, 2.75), man, base=2.8)
    p.sym(A, 'coude', (4, 16.25, -3), (8.75, 17, 3), K2, base=2.8, couture=False)
    if c.get('col', 'collerette') == 'collerette':
        Cc = c.get('collerette', C)
        p.sym(A, 'collerette_epaule', (3.75, 20.75, -3.25), (8.75, 24.5, 3.25), Cc, base=3.0, bord=0, motif=False)
        p.cube('right_arm', 'collerette_epaule_dent', (6, 19.75, -3.25), (8.75, 20.75, 3.25), Cc, base=2.8, bord=0, motif=False)
    # epaule droite : petite coque de cuir
    if c.get('epaule_droite', True):
        p.cube('right_arm', 'epaule', (4, 22, -3), (8.75, 24.75, 3), c.get('epaule_D', K), base=3.2, **RD)
        p.cube('right_arm', 'epaule_bord', (8.5, 21.25, -2.75), (9.25, 22.5, 2.75), K2, base=2.8, **RD)
        p.cube('right_arm', 'epaule_rivet', (9, 23.25, -.25), (9.25, 23.75, .25), G, base=4, **RD)
    # epauliere gauche (bras de l'arc) : lamelles superposees
    ep = c.get('epauliere', 'cuir')
    if ep:
        Ep = {'cuir': K, 'metal': P, 'fourrure': ('fourrure', F), 'feuilles': ('feuilles', c.get('feuillage', 'feuillage'))}[ep]
        Ep2 = K2 if ep in ('cuir', 'fourrure', 'feuilles') else c.get('P2', P)
        kw = dict(y=(20.5, 25.5)) if ep == 'fourrure' else {}
        p.cube('left_arm', 'epauliere', (-9.25, 21.5, -3.5), (-3.5, 25, 3.5), Ep, base=3.3, **kw, **RG)
        p.cube('left_arm', 'epauliere_lame1', (-9.75, 20, -3.25), (-8.5, 22, 3.25), Ep2, base=3.4, **RG)
        p.cube('left_arm', 'epauliere_lame2', (-10, 18.5, -3), (-8.75, 20.25, 3), Ep, base=3.2, **kw, **RG) if ep != 'fourrure' else None
        p.cube('left_arm', 'epauliere_rivet', (-9.5, 23.5, -.5), (-9.25, 24, .5), G, base=4, **RG)
        if ep == 'feuilles':
            for i, z in enumerate((-2.5, 0, 2.5)):
                p.cube('left_arm', f'epauliere_feuille{i}', (-9.75, 18, z - .75), (-9.5, 21.5, z + .75), ('plan', c.get('feuille', 'feuillage')), base=3.4,
                       masque=feuille(6, 14), no_ao=True, **CR, **RG)
        if c.get('emb_epauliere'):
            p.embleme('epauliere', 'west', c['emb_epauliere'], pal, 0, 23.25)
        if L and c.get('epauliere_lueur', True):
            p.cube('left_arm', 'epauliere_lueur', (-9.5, 22, -.75), (-9.25, 23, .75), L, base=4.4, **RG)
        p.cube('left_arm', 'epauliere_sangle', (-8.75, 19.75, -3.25), (-4, 20.25, 3.25), K2, base=2.4, couture=False)
    # bras de l'arc (gauche) : long brassard lace et plaque de garde
    Br = c.get('brassard', K2)
    p.cube('left_arm', 'brassard', (-8.75, 12.25, -3), (-4, 16.25, 3), Br, base=3.0)
    p.cube('left_arm', 'brassard_garde', (-9.25, 12.75, -2.25), (-8.75, 15.75, 2.25), c.get('garde', K), base=3.4)
    p.embleme('brassard_garde', 'west', c.get('emb_garde') or lacage(14, 10, c.get('lacet', '3')), pal, 0, 14.25)
    for i, y in enumerate((12.5, 15.5)):
        p.cube('left_arm', f'brassard_lien{i}', (-9, y, -3.25), (-3.75, y + .5, 3.25), K, base=2.6, couture=False)
    if L and c.get('brassard_lueur'):
        p.cube('left_arm', 'brassard_lueur', (-9.5, 13.75, -.5), (-9.25, 14.75, .5), L, base=4.4)
    p.cube('left_arm', 'gant', (-8.75, 11.75, -3.25), (-3.75, 12.25, 3.25), K, base=2.8, couture=False)
    # bras de tir (droit) : manchette courte et gant a doigtier
    p.cube('right_arm', 'manchette', (4, 12.5, -2.75), (8.5, 16.25, 2.75), Br, base=2.8)
    p.cube('right_arm', 'manchette_lien', (3.75, 14.5, -3), (8.75, 15, 3), K, base=2.6, couture=False)
    p.cube('right_arm', 'gant_tir', (3.75, 11.75, -3), (8.75, 12.5, 3), K, base=3.0, couture=False)
    p.cube('right_arm', 'doigtier', (5, 11.25, -3.25), (7.75, 12, -2.75), K2, base=3.2, couture=False)
    if c.get('manchette_fourrure') and F:
        p.cube('right_arm', 'manchette_fourrure', (3.75, 15.25, -3), (8.75, 16.5, 3), ('fourrure', F), base=3.4, y=(15.25, 16.5))


# ====================================================================== jambes (jambieres et bottes)
def jambes(p, c):
    K, K2, C, C2, G, L, P = mats(c)
    pal = c['pal']
    F = c.get('F')
    p.slot = 'legs'
    p.cube(B, 'ceinture', (-4.75, 11.5, -2.75), (4.75, 13, 2.75), K2, base=2.6)
    p.cube(B, 'boucle', (-1, 11.25, -3.25), (1, 13.25, -2.75), G, base=3.6)
    p.cube(B, 'ardillon', (-.25, 11.75, -3.5), (.25, 12.75, -3.25), G, base=4.0)
    p.cube(B, 'bourse', (1.75, 9.25, -3.5), (3.75, 11.5, -2.75), K, base=2.8)
    p.cube(B, 'bourse_rabat', (1.75, 10.5, -3.75), (3.75, 11.5, -3.5), K2, base=3.0)
    p.cube(B, 'bourse_bouton', (2.5, 10.25, -3.75), (3, 10.75, -3.5), G, base=3.9)
    hanche = c.get('hanche', 'dague')
    if hanche == 'cor':                                  # cor de chasse sur la hanche gauche
        p.cube(B, 'cor', (-5.75, 8.75, -1.75), (-4.75, 10.25, 1.5), ('corne', 'ivoire'), base=2.8, anneaux=3)
        p.cube(B, 'cor_pavillon', (-6, 8.5, 1.5), (-4.5, 10.5, 2.25), G, base=3.4)
        p.cube(B, 'cor_embouchure', (-5.5, 9.25, -2.25), (-5, 9.75, -1.75), G, base=3.8)
        p.cube(B, 'cor_lien', (-5.25, 10.25, -.5), (-5, 11.5, 0), K2, base=2.4, couture=False)
    else:                                                # dague sur la hanche droite
        p.cube(B, 'fourreau', (4.75, 6.5, -.25), (5.5, 11.25, 1), K2, base=2.6, couture=False)
        p.cube(B, 'fourreau_bout', (4.5, 6, -.5), (5.75, 6.75, 1.25), G, base=3.4)
        p.cube(B, 'dague_garde', (4.5, 11.25, -.75), (5.75, 11.75, 1.5), G, base=3.6)
        p.cube(B, 'dague_poignee', (4.75, 11.75, 0), (5.5, 13.25, .75), K, base=2.8, couture=False)
        p.cube(B, 'dague_pommeau', (4.75, 13.25, 0), (5.5, 13.75, .75), G, base=3.9)
    p.cube(B, 'sacoche', (-5.5, 9.5, .75) if hanche == 'cor' else (-5.5, 8.75, -1.25), (-4.5, 11.5, 2.5) if hanche == 'cor' else (-4.5, 11.5, 1.75), K, base=2.6)
    p.cube(B, 'sacoche_rabat', (-5.75, 10.5, 1) if hanche == 'cor' else (-5.75, 10.5, -1), (-5.5, 11.5, 2.25) if hanche == 'cor' else (-5.5, 11.5, 1.5), K2, base=3.0)
    # basques du justaucorps : suivent chaque jambe
    Bq = c.get('basque', K)
    p.sym(J, 'basque', (0, 8.5, -3), (4.75, 12, 3), Bq, base=3.0)
    p.sym(J, 'basque_bord', (-.25, 8.25, -3.25), (5, 8.75, 3.25), K2, base=2.6, couture=False)
    if c.get('emb_basque'):
        p.embleme('basque_g', 'north', c['emb_basque'], pal, 2.375, 10.25)
    p.sym(J, 'chausse', (0, 5.5, -2.5), (4.5, 8.5, 2.5), c.get('chausses', C2), base=2.8, bord=0, motif=False)
    p.sym(J, 'genou', (.5, 5.75, -3.25), (4, 8.25, -2.5), c.get('genou', K2), base=3.2)
    p.sym(J, 'genou_rivet', (2, 6.75, -3.5), (2.5, 7.25, -3.25), G, base=4)
    p.slot = 'feet'
    Bo = c.get('botte', K)
    p.sym(J, 'botte', (0, 1, -2.75), (4.5, 7.25, 2.75), Bo, base=2.8)
    rv = c.get('revers', 'cuir')
    if rv == 'fourrure' and F:
        p.sym(J, 'revers', (-.25, 6.5, -3.25), (4.75, 8.5, 3.25), ('fourrure', F), base=3.4, y=(6.5, 8.5))
    else:
        p.sym(J, 'revers', (-.25, 6.75, -3), (4.75, 8.25, 3), K2, base=3.2)
    if c.get('greve'):
        p.sym(J, 'greve', (.75, 2, -3.25), (3.75, 6.5, -2.75), c['greve'], base=3.4)
        p.sym(J, 'greve_rivet', (2, 5.5, -3.5), (2.5, 6, -3.25), G, base=4)
    else:
        p.sym(J, 'botte_lacage', (1.25, 1.75, -3), (3.25, 6.75, -2.75), K2, base=2.2, couture=False)
        p.embleme('botte_lacage_g', 'north', lacage(8, 20, c.get('lacet', '3'), pas=4), pal, 2.25, 4.25)
    p.sym(J, 'botte_sangle', (-.25, 2.75, -3), (4.75, 3.25, 3), K2, base=2.6, couture=False)
    p.sym(J, 'botte_boucle', (3.75, 2.5, -3.25), (4.5, 3.5, -3), G, base=3.8)
    p.sym(J, 'semelle', (0, 0, -3.25), (4.75, 1, 2.75), c.get('semelle', ('cuir', 'bois_sombre')), base=2.4, couture=False)
    p.sym(J, 'bout', (.75, 0, -3.75), (3.75, 1.75, -3.25), Bo, base=3.0, couture=False)
    p.sym(J, 'talon', (.5, 0, 2.75), (4, 1.25, 3.25), c.get('semelle', ('cuir', 'bois_sombre')), base=2.6, couture=False)
