#!/usr/bin/env python3
"""Style Mage : robes longues et etoffes brodees. Capuche, chapeau pointu, mitre ou diademe ; col montant, mantelet sur les epaules,
manches evasees a revers, pan brode sur le devant, ceinture d'etoffe avec grimoire ou sacoche, jupe de robe portee par les jambes
(fendue au milieu, elle suit la marche), chaussons. Cristaux et orbes flottants, runes et joyaux lumineux aux rangs eleves.
Chaque panoplie choisit ses pieces et ses etoffes (voir panoplies_mage.py)."""
import math

from kit import CF, CR
from kit_panoplie import Panoplie, grille, texte, anneau, superpose

H, B, A, J = 'head', 'body', 'right_arm|left_arm', 'right_leg|left_leg'


def croissant(n, decal=.38, c='5'):
    """Croissant de lune : disque moins un disque decale vers la droite."""
    g = grille(n, n)
    m = (n - 1) / 2
    for y in range(n):
        for x in range(n):
            if math.hypot(x - m, y - m) <= n / 2 - .2 and math.hypot(x - m - n * decal, y - m - n * .08) > n / 2 * .82:
                g[y][x] = c
    return texte(g)


OEIL = ['....#####....', '..##.....##..', '.#...###...#.', '#...#ooo#...#', '.#...###...#.', '..##.....##..', '....#####....']


def oeil(c='5', o='l'):
    return [r.replace('#', c).replace('o', o) for r in OEIL]


def ciel(w, h, graine=5, c='5', d='3'):
    """Semis d'etoiles (croix de 5 texels et points) pour les robes astrales."""
    import random
    r = random.Random(graine)
    g = grille(w, h)
    for _ in range(w * h // 40):
        x, y = r.randrange(1, w - 1), r.randrange(1, h - 1)
        if r.random() < .35:
            for dx, dy in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)):
                g[y + dy][x + dx] = c
        else:
            g[y][x] = d
    return texte(g)


def mage(name, seed, description, c):
    p = Panoplie(name, seed, description)
    tete(p, c)
    torse(p, c)
    bras(p, c)
    jambes(p, c)
    if c.get('extra'):
        c['extra'](p)
    return p


# ====================================================================== tete
def tete(p, c):
    p.slot = 'head'
    C, C2, G, L = c['C'], c['C2'], c['G'], c.get('L')
    pal = c['pal']
    for forme in c['tete']:
        if forme == 'capuche':
            p.cube(H, 'capuche_dos', (-5, 23.5, .5), (5, 33.25, 5.25), C, base=2.8, bord=0, motif=False)
            p.sym(H, 'capuche_cote', (4.5, 23.5, -4.75), (5.25, 33, .5), C, base=2.9, bord=0, motif=False)
            p.cube(H, 'capuche_haut', (-5, 32.5, -4.75), (5, 33.75, .5), C, base=3.1, bord=0, motif=False)
            p.cube(H, 'capuche_bord', (-5.25, 31.75, -5.5), (5.25, 33.25, -4.75), C2, base=3.0, bord=1, motif=False)
            p.sym(H, 'capuche_bord_cote', (4.75, 23.5, -5.5), (5.5, 31.75, -4.75), C2, base=2.9, bord=1, motif=False)
            p.cube(H, 'capuche_ombre', (-4.5, 31, -4.75), (4.5, 31.75, -4.5), ('uni', 'nuit'), base=1.2)
            p.cube(H, 'capuche_pointe', (-2, 29.5, 5.25), (2, 33, 6.5), C, base=2.7, bord=0, motif=False)
            p.cube(H, 'capuche_pointe2', (-1, 27.5, 6.25), (1, 31, 7.25), C, base=2.5, bord=0, motif=False)
            p.cube(H, 'capuche_fermoir', (-1.25, 23.25, -5.75), (1.25, 24, -5.25), G, base=3.6)
            p.sym(H, 'capuche_cordon', (1.5, 23.25, -5.75), (1.75, 24, -5.5), G, base=3.2)
            p.sym(H, 'capuche_cordon_bout', (1.5, 21.75, -5.75), (1.75, 23.25, -5.5), c.get('C2'), base=3.0, bord=0, motif=False)
        elif forme == 'chapeau':
            p.cube(H, 'chapeau_bord', (-7.25, 31, -7.25), (7.25, 31.75, 7.25), C, base=2.9, bord=1, motif=False)
            p.cube(H, 'chapeau_bande', (-4.75, 31.75, -4.75), (4.75, 33, 4.75), C2, base=2.8, bord=0, motif=False)
            p.cube(H, 'chapeau_boucle', (-1, 31.5, -5), (1, 33.25, -4.75), G, base=3.6)
            if L:
                p.cube(H, 'chapeau_lueur', (-.5, 32, -5.25), (.5, 32.75, -5), L, base=4.4)
            p.cube(H, 'chapeau_cone1', (-4.25, 33, -4.25), (4.25, 35.25, 4.25), C, base=3.0, bord=0, motif=False)
            p.cube(H, 'chapeau_cone2', (-3.25, 35.25, -3), (3.25, 37.25, 3.5), C, base=3.1, bord=0, motif=False)
            p.cube(H, 'chapeau_cone3', (-2.25, 37.25, -1.75), (2.25, 39, 2.75), C, base=3.2, bord=0, motif=False)
            p.cube(H, 'chapeau_cone4', (-1.5, 38.75, -.5), (1.5, 40.5, 2.5), C, base=3.3, bord=0, motif=False, rot=(22.5, 0, 0), pivot=(0, 38.75, 1))
            p.cube(H, 'chapeau_pointe', (-.75, 40, 1.25), (.75, 41.25, 3.75), C, base=3.4, bord=0, motif=False, rot=(45, 0, 0), pivot=(0, 40, 1.75))
            if c.get('emb_chapeau'):
                p.embleme('chapeau_cone1', 'north', c['emb_chapeau'], pal, 0, 34.125)
        elif forme == 'cercle':
            p.cube(H, 'cercle', (-4.75, 29.5, -4.75), (4.75, 30.25, 4.75), G, base=3.4)
            p.cube(H, 'cercle_joyau', (-.75, 29.25, -5.25), (.75, 30.75, -4.75), G, base=3.8)
            p.cube(H, 'cercle_lueur' if L else 'cercle_pierre', (-.5, 29.5, -5.5), (.5, 30.5, -5.25), L or ('cristal', c.get('gemme', 'saphir')), base=4.3)
        elif forme == 'mitre':
            p.cube(H, 'mitre_bande', (-4.75, 30.75, -4.75), (4.75, 32.75, 4.75), G, base=3.3)
            p.cube(H, 'mitre_coiffe', (-3, 32.75, -4.5), (3, 36, 4.5), C, base=3.0, bord=0, motif=False)
            for i, (w, y0, y1) in enumerate(((3.5, 32.75, 35.5), (2.5, 35.5, 37), (1.25, 37, 38.25), (.5, 38.25, 39))):
                p.cube(H, f'mitre_avant{i}', (-w, y0, -5), (w, y1, -4.5), C2, base=3.2 + .2 * i, bord=1 if i < 2 else 0, motif=False)
                p.cube(H, f'mitre_arriere{i}', (-w, y0, 4.5), (w, y1 - .5, 5), C2, base=3.0, bord=1 if i < 2 else 0, motif=False)
            p.cube(H, 'mitre_joyau', (-.75, 33.75, -5.25), (.75, 35.25, -5), G, base=3.8)
            if L:
                p.cube(H, 'mitre_lueur', (-.5, 34, -5.5), (.5, 35, -5.25), L, base=4.4)
            if c.get('emb_mitre'):
                p.embleme('mitre_avant0', 'north', c['emb_mitre'], pal, 0, 34.5)
        elif forme == 'masque':
            p.cube(H, 'masque', (-4.75, 23.5, -5.25), (4.75, 26.25, -4.75), c.get('P', G), base=3.4, filet=False)
            p.cube(H, 'masque_arete', (-.5, 24, -5.5), (.5, 27, -5), G, base=3.8)
            p.sym(H, 'masque_sangle', (4.75, 25, -4.75), (5.25, 25.75, .5), c.get('K', ('cuir', 'cuir')), base=2.6)
        elif forme == 'couronne_cristaux':
            p.cube(H, 'couronne', (-4.75, 30.25, -4.75), (4.75, 31.25, 4.75), G, base=3.4)
            cr = c.get('cristal', 'amethyste')
            pts = [(0, -4.75, 4.5, (-15, 0, 0)), (-3, -4.5, 3, (-15, 0, 15)), (3, -4.5, 3, (-15, 0, -15)), (-4.5, 0, 3.5, (0, 0, 20)), (4.5, 0, 3.5, (0, 0, -20)),
                   (-2.75, 4.5, 2.5, (15, 0, 15)), (2.75, 4.5, 2.5, (15, 0, -15))]
            for i, (x, z, h, rot) in enumerate(pts):
                n = f'cristal{i}_lueur' if L else f'cristal{i}'
                p.cube(H, n, (x - .5, 30.75, z - .5), (x + .5, 30.75 + h, z + .5), ('cristal', cr), base=2.6, rot=rot, pivot=(x, 30.75, z))
        elif forme == 'croissant':
            p.cube(H, 'croissant_lueur', (-5.5, 29, 5.75), (5.5, 40, 6.25), ('plan', c.get('lune', 'lueur_bleue')), base=4.0, masque=croissant(44, .3, '#'),
                   no_ao=True, **CF)
        elif forme == 'aureole':
            m = superpose(anneau(64, 64, 1, .9), anneau(64, 64, .78, .73))
            p.cube(H, 'aureole_lueur', (-8, 25, 6.25), (8, 41, 6.75), ('plan', c.get('aureole', 'lueur_or')), base=3.8, masque=m, no_ao=True, **CF)
            for i in range(8):
                a = i * math.pi / 4
                x, y = round(math.sin(a) * 7.6 * 4) / 4, round((33 + math.cos(a) * 7.6) * 4) / 4
                p.cube(H, f'aureole_joyau{i}_lueur', (x - .5, y - .5, 6), (x + .5, y + .5, 7), L or G, base=4.2)


# ====================================================================== torse (piece plastron)
def torse(p, c):
    p.slot = 'chest'
    C, C2, G, L, K = c['C'], c['C2'], c['G'], c.get('L'), c.get('K', ('cuir', 'cuir'))
    pal = c['pal']
    p.cube(B, 'robe', (-4.5, 12, -2.5), (4.5, 24, 2.5), C, base=3.0, bord=1, motif=True)
    p.cube(B, 'pan', (-2, 12, -2.75), (2, 23.5, -2.5), C2, base=3.0, bord=1, motif=False)
    if c.get('emb_pan'):
        p.embleme('pan', 'north', c['emb_pan'], pal, 0, c.get('emb_pan_y', 17.5))
    if c.get('plastron'):
        P = c['P']
        p.cube(B, 'plastron', (-4.25, 16, -3), (4.25, 23.5, -2.75), P, base=3.4)
        p.cube(B, 'plastron_arete', (-.25, 16.25, -3.25), (.25, 23.25, -3), G, base=3.8)
        if L:
            p.cube(B, 'plastron_runes_lueur', (-3.5, 17, -3.25), (-1, 22.5, -3), ('uni', c.get('lueur_runes', 'lueur_rouge')), base=.8)
            p.cube(B, 'plastron_runes2_lueur', (1, 17, -3.25), (3.5, 22.5, -3), ('uni', c.get('lueur_runes', 'lueur_rouge')), base=.8)
            from kit_panoplie import runes
            p.embleme('plastron_runes_lueur', 'north', runes(10, 22, 'L', 3), pal, -2.25, 19.75)
            p.embleme('plastron_runes2_lueur', 'north', runes(10, 22, 'L', 6), pal, 2.25, 19.75)
    p.sym(B, 'revers', (2, 12.25, -3), (2.5, 21, -2.75), G, base=3.5)
    p.sym(B, 'revers_bas', (1.75, 12, -3.25), (2.75, 12.5, -2.75), G, base=3.8)
    frise = [''.join('5' if (x + y) % 4 == 0 or (x - y) % 4 == 0 else '.' for x in range(16)) for y in range(3)]
    if not c.get('cape'):
        p.embleme('robe', 'south', frise, pal, 0, 13)
    col = c.get('col', 'rond')
    if col == 'montant':
        p.cube(B, 'col_dos', (-5, 23, 2.25), (5, 29, 3), C2, base=3.0, bord=1, motif=False)
        p.sym(B, 'col_cote', (4.5, 23, -2.75), (5.25, 27.5, 2.25), C2, base=2.9, bord=1, motif=False)
        p.cube(B, 'col_liseret', (-5.25, 29, 2), (5.25, 29.5, 3.25), G, base=3.6)
    else:
        p.cube(B, 'col', (-4.25, 23.5, -2.75), (4.25, 24.5, 2.75), C2, base=3.2, bord=0, motif=False)
    if c.get('mantelet', True):
        p.cube(B, 'mantelet', (-4.75, 20.5, -3), (4.75, 24.25, 3), C2, base=3.1, bord=1, motif=False)
        if c.get('emb_mantelet'):
            p.embleme('mantelet', 'north', c['emb_mantelet'], pal, 0, 22.375)
        for i, x in enumerate((-3.75, -1.25, 1.25)):
            p.cube(B, f'mantelet_dent{i}', (x, 19.75, -3.25), (x + 2.5, 20.5, -2.75), C2, base=2.8, bord=0, motif=False)
            p.cube(B, f'mantelet_gland{i}', (x + 1, 19.25, -3.25), (x + 1.5, 19.75, -3), G, base=3.8)
        p.sym(B, 'fibule', (2.5, 21.75, -3.5), (3.75, 23, -3), G, base=3.7)
        p.sym(B, 'fibule_pierre', (2.75, 22, -3.75), (3.5, 22.75, -3.5), L or ('cristal', c.get('gemme', 'saphir')), base=4.2)
    if c.get('amulette', True):
        p.cube(B, 'amulette_chaine', (-2.5, 22.25, -3.5), (2.5, 22.75, -3), G, base=3.4)
        p.cube(B, 'amulette', (-1, 19.25, -3.5), (1, 21.75, -3), G, base=3.6)
        p.cube(B, 'amulette_lueur' if L else 'amulette_pierre', (-.5, 19.75, -3.75), (.5, 21, -3.5), L or ('cristal', c.get('gemme', 'saphir')), base=4.3)
    if c.get('cape'):
        CC = c.get('cape_C', C2)
        p.cube(B, 'cape', (-4.5, 2, 3), (4.5, 23, 3.5), CC, base=2.4, bord=2, motif=True)
        if c.get('emb_cape'):
            p.embleme('cape', 'south', c['emb_cape'], pal, 0, c.get('emb_cape_y', 14))
    else:
        p.cube(B, 'dos_pan', (-2, 13, 2.5), (2, 22.5, 2.75), C2, base=2.8, bord=1, motif=False)
    fl = c.get('flottants')
    if fl:
        mat = ('cristal', c.get('cristal', 'amethyste')) if fl == 'cristaux' else (L or G)
        for i, (x, y) in enumerate(((7.75, 27.5), (-7.75, 27.5))):
            n = f'flottant{i}_lueur' if L else f'flottant{i}'
            if fl == 'cristaux':
                p.cube(B, n, (x - .75, y - 1.5, -.75), (x + .75, y + 1.5, .75), mat, base=2.8, rot=(0, 45, 0), pivot=(x, y, 0))
            else:
                p.cube(B, n, (x - .75, y - .75, -.75), (x + .75, y + .75, .75), mat, base=4.2)
                p.cube(B, f'flottant_anneau{i}', (x - 1.25, y - .25, -1.25), (x + 1.25, y + .25, 1.25), G, base=3.6)


# ====================================================================== bras (piece plastron)
def bras(p, c):
    p.slot = 'chest'
    C, C2, G, L, K = c['C'], c['C2'], c['G'], c.get('L'), c.get('K', ('cuir', 'cuir'))
    pal = c['pal']
    p.sym(A, 'manche_haut', (4, 16.75, -2.75), (8.5, 24.25, 2.75), C, base=3.0, bord=0, motif=True)
    if c.get('mantelet', True):
        p.sym(A, 'epaulette', (3.75, 20.75, -3), (8.75, 24.5, 3), C2, base=3.1, bord=1, motif=False)
        p.sym(A, 'epaulette_frange', (8.75, 20.25, -3), (9, 23.75, 3), G, base=3.4)
    if c.get('epaulieres'):
        P = c['P']
        R = dict(rot=(0, 0, -22.5), pivot=(5, 22, 0))
        p.sym(A, 'epauliere', (3.5, 21.75, -3.25), (9.25, 25, 3.25), P, base=3.4, **R)
        p.sym(A, 'epauliere_lame', (8.5, 20.25, -3), (9.75, 22, 3), P, base=3.6, **R)
        if L:
            p.sym(A, 'epauliere_lueur', (9.25, 23, -.5), (9.5, 24, .5), L, base=4.4, **R)
    if c.get('brassards'):
        P = c['P']
        p.sym(A, 'avant_bras', (4.25, 12.75, -2.75), (8.5, 16.75, 2.75), C, base=2.8, bord=0, motif=False)
        p.sym(A, 'brassard', (4, 12.75, -3), (8.75, 16.25, 3), P, base=3.4)
        p.sym(A, 'gant', (4, 12, -3.25), (8.75, 12.75, 3.25), K, base=2.6)
        if L:
            p.sym(A, 'brassard_lueur', (8.75, 13.5, -1.5), (9, 15.5, 1.5), ('uni', c.get('lueur_runes', 'lueur_rouge')), base=.8)
            from kit_panoplie import runes
            p.embleme('brassard_lueur_g', 'east', runes(12, 8, 'L', 4), pal, 0, 14.5)
    else:
        p.sym(A, 'manche_pendante', (4.75, 9.5, 3.25), (7.75, 13.5, 4), C2, base=2.6, bord=1, motif=False)
        p.sym(A, 'manche_coude', (3.75, 16.5, -3), (8.75, 17.25, 3), G, base=3.4)
        p.sym(A, 'manche_bas', (3.75, 12.5, -3.25), (9, 16.5, 3.25), C, base=3.1, bord=1, motif=False)
        p.sym(A, 'manche_revers', (3.5, 11.75, -3.5), (9.25, 13, 3.5), C2, base=3.2, bord=1, motif=False)
        p.sym(A, 'manche_liseret', (3.5, 13, -3.5), (9.25, 13.25, 3.5), G, base=3.6)
        if c.get('emb_manche'):
            p.embleme('manche_bas_g', 'east', c['emb_manche'], pal, 0, 14.75)


# ====================================================================== jambes (jambieres et chaussons)
def jambes(p, c):
    C, C2, G, L, K = c['C'], c['C2'], c['G'], c.get('L'), c.get('K', ('cuir', 'cuir'))
    pal = c['pal']
    p.slot = 'legs'
    ce = c.get('ceinture', 'etoffe')
    if ce == 'corde':
        p.cube(B, 'ceinture', (-4.75, 12, -2.75), (4.75, 13, 2.75), ('corde', 'corde'), base=2.8)
        p.cube(B, 'noeud', (-3.75, 11.25, -3.25), (-2.5, 12.75, -2.75), ('corde', 'corde'), base=3)
        p.cube(B, 'corde_bout', (-3.5, 8, -3.25), (-3, 11.25, -3), ('corde', 'corde'), base=2.8)
        p.cube(B, 'corde_bout2', (-2.75, 8.75, -3.25), (-2.25, 11.25, -3), ('corde', 'corde'), base=2.6)
    else:
        Ce = C2 if ce == 'etoffe' else K
        p.cube(B, 'ceinture', (-4.75, 11.5, -2.75), (4.75, 13.25, 2.75), Ce, base=2.8, bord=1, motif=False)
        p.cube(B, 'boucle', (-1.25, 11.25, -3.25), (1.25, 13.5, -2.75), G, base=3.5)
        p.cube(B, 'boucle_lueur' if L else 'boucle_pierre', (-.5, 12, -3.5), (.5, 13, -3.25), L or ('cristal', c.get('gemme', 'saphir')), base=4.3)
        p.cube(B, 'ceinture_pan', (-4.25, 6.5, -3.25), (-3, 11.5, -3), Ce, base=2.6, bord=1, motif=False, franges=True)
        p.cube(B, 'ceinture_pan2', (-3, 7.5, -3.25), (-2, 11.5, -3), Ce, base=2.4, bord=1, motif=False, franges=True)
    acc = c.get('hanche', 'grimoire')
    if acc == 'grimoire':
        p.cube(B, 'grimoire', (4.5, 8.25, -1.75), (5.75, 12, 1.75), ('cuir', c.get('reliure', 'cuir')), base=2.6)
        p.cube(B, 'grimoire_fermoir', (5.75, 9.5, -.5), (6, 10.75, .5), G, base=3.8)
        p.cube(B, 'grimoire_coin', (5.75, 11.25, 1), (6, 12, 1.75), G, base=3.6)
        p.cube(B, 'grimoire_chaine', (4.75, 12, -.25), (5.25, 13, .25), G, base=3.4)
    elif acc == 'sacoche':
        p.cube(B, 'sacoche', (4.5, 8.5, -1.5), (5.75, 11.5, 1.5), K, base=2.6)
        p.cube(B, 'sacoche_rabat', (5.75, 10, -1.5), (6, 11.5, 1.5), K, base=3)
        p.cube(B, 'sacoche_bouton', (6, 10, -.25), (6.25, 10.5, .25), G, base=3.8)
    elif acc == 'fioles':
        for i, z in enumerate((-1.25, .25)):
            p.cube(B, f'fiole{i}', (4.75, 9.5, z), (5.75, 11.5, z + 1), ('cristal', c.get('gemme', 'saphir')), base=3)
            p.cube(B, f'fiole_bouchon{i}', (5, 11.5, z + .25), (5.5, 12, z + .75), ('bois', 'bois'), base=3)
    # jupe de robe portee par les jambes : fendue au milieu, elle suit chaque jambe
    p.sym(J, 'jupe', (0, 2.25, -3), (4.75, 12, 3), C, base=3.0, bord=0, motif=True)
    p.sym(J, 'ourlet', (-.25, 1.75, -3.25), (5, 2.75, 3.25), C2, base=3.0, bord=0, motif=False)
    p.sym(J, 'ourlet_liseret', (-.25, 2.75, -3.25), (5, 3, 3.25), G, base=3.6)
    p.sym(J, 'fente_liseret', (0, 3, -3.25), (.5, 11.75, -3), G, base=3.5)
    p.sym(J, 'cote_liseret', (4.75, 3, -1), (5, 11.75, 1), G, base=3.4)
    zig = [''.join('5' if abs((x % 6) - 3) == y else '.' for x in range(20)) for y in range(4)]
    p.embleme('ourlet_g', 'north', zig, pal, 2.375, 2.25)
    p.cube(B, 'bourse', (2.25, 9.5, -3.5), (3.75, 11.5, -2.75), K, base=2.6)
    p.cube(B, 'bourse_rabat', (2.25, 10.75, -3.75), (3.75, 11.5, -3.5), K, base=3.2)
    p.cube(B, 'bourse_bouton', (2.75, 10.5, -3.75), (3.25, 11, -3.5), G, base=3.8)
    p.cube(B, 'etui', (-5.5, 7, .75), (-4.5, 12.75, 1.75), K, base=2.4)
    p.cube(B, 'etui_bouchon', (-5.75, 12.75, .5), (-4.25, 13.5, 2), G, base=3.6)
    p.cube(B, 'etui_fond', (-5.75, 6.5, .5), (-4.25, 7, 2), G, base=3.4)
    if c.get('emb_jupe'):
        p.embleme('jupe_g', 'north', c['emb_jupe'], pal, 2.375, c.get('emb_jupe_y', 6.5))
    if c.get('pan_bas', True):
        p.cube(B, 'pan_bas', (-1.75, 2.5, -3.5), (1.75, 11.5, -3.25), C2, base=2.9, bord=1, motif=False)
        if c.get('emb_pan_bas'):
            p.embleme('pan_bas', 'north', c['emb_pan_bas'], pal, 0, 7)
    p.slot = 'feet'
    S = c.get('chausson', K)
    p.sym(J, 'chausson', (0, 0, -3.25), (4.5, 2.25, 2.75), S, base=2.8)
    p.sym(J, 'chausson_bout', (1, 0, -4.25), (3.5, 1.5, -3.25), S, base=3)
    if c.get('pointe_relevee'):
        p.sym(J, 'chausson_pointe', (1.5, 1, -5), (3, 2, -4.25), S, base=3.2)
    p.sym(J, 'chausson_bande', (-.25, 1.75, -3.5), (4.75, 2.25, 3), G, base=3.4)
