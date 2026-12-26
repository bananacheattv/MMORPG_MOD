#!/usr/bin/env python3
"""Cosmetiques portes, lot 4 (26/12) : refonte detaillee des plus faibles (masques d'oni, de la peste, lunettes steampunk,
hibou d'epaule, cornes infernales, cape de vampire) et nouveaux cosmetiques (ailes astrales, ailes de l'aurore,
couronne du roi-dragon, renard spectral d'epaule, loup de la lune noire). Modeles originaux. Construits par construire_cosmetiques.py.

Reperes (coordonnees Blockbench, y vers le haut, avant = -z) :
- DOS : origine 4 px sous la nuque, contre la surface du dos ; z > 0 = derriere le joueur.
- COIFFE : y = 0 au sommet du crane, tete de y -8 a 0, x et z de -4 a 4, visage en z = -4.
- VISAGE : origine au centre du visage, surface du visage vers z = +0,5, tete de y -4 a 4 et de z 0,5 a 8,5.
- EPAULES (hibou, renard) : origine sur le dessus de l'epaule, le modele monte en y > 0."""
import math

from animations import sin
from cosmetiques_lot3 import (CY, L_CYAN, L_OR, L_ROSE, L_ROUGE, L_VIOLET, NOIR, OR, ARGENT, cercle, coeur, g, lame, le_long,
                              mettre, plume, poly, projet, seg)
from kit import CF, CR
from kit_armes import plume_masque
from poses import R, P, RP, cycle

CUIVRE = ('metal', 'cuivre')
LAITON = ('metal', 'or')


def anneau_tete(p, bone, name, y0, y1, mat, r=4.5, zc=4.5, e=.5, **o):
    """Sangle carree autour de la tete pour un objet de VISAGE (centre de la tete en z = zc)."""
    p.cube(bone, name + '_ar', (-r, y0, zc + r - e), (r, y1, zc + r), mat, **o)
    p.sym(bone, name + '_cote', (r - e, y0, .25), (r, y1, zc + r - e), mat, **o)


# ====================================================================== VISAGE
def masque_oni():
    p = projet('masque_oni', 1301, "Masque d'oni : laque rouge, sourcils et crocs d'or, yeux de braise, cornes d'ivoire cerclees d'or.")
    M = 'racine'
    LAQ = ('plaque', 'rouge')
    p.cube(M, 'face', (-4.25, -4.25, -.75), (4.25, 3.75, .5), LAQ, base=3.2, bord=1)
    p.cube(M, 'front', (-4, 3.75, -.5), (4, 5, .5), LAQ, base=3.5, bord=1)
    p.cube(M, 'sourcils', (-4.5, 1.5, -1.75), (4.5, 3, -.75), LAQ, base=2.2, bord=1)
    p.cube(M, 'sourcils_or', (-4.5, 3, -1.75), (4.5, 3.5, -.75), OR, base=3.8)
    p.sym(M, 'joue', (2, -2.5, -1.5), (4, .25, -.75), LAQ, base=3.6)
    p.cube(M, 'nez', (-1.25, -1.25, -2), (1.25, 1.5, -.75), LAQ, base=3.4)
    p.cube(M, 'narines', (-1, -1.5, -2), (1, -1.25, -1.25), ('uni', 'nuit'), base=1.2)
    for s, c in ((1, 'g'), (-1, 'd')):
        x = s * 2.25
        p.cube(M, f'oeil_{c}', (x - 1.25, .25, -1), (x + 1.25, 1.5, -.75), ('uni', 'nuit'), base=1.0)
        p.cube(M, f'oeil_{c}_lueur', (x - .5, .5, -1.25), (x + .5, 1.25, -1), ('uni', 'lueur_or'), base=4.4)
    p.cube(M, 'bouche', (-3, -3.75, -1.25), (3, -2.25, -.75), ('uni', 'nuit'), base=1.2)
    p.cube(M, 'levre', (-3.25, -4.25, -1.5), (3.25, -3.75, -.75), OR, base=3.6)
    for k, x in enumerate((-2.25, -.75, .75, 2.25)):
        p.cube(M, f'dent{k}', (x - .25, -3, -1.5), (x + .25, -2.25, -1.25), ('os', 'ivoire'), base=4.0)
    p.sym(M, 'croc', (2.5, -4.5, -1.75), (3, -2.25, -1.25), ('os', 'ivoire'), base=4.2, rot=(0, 0, -10), pivot=(2.75, -2.25, -1.5))
    K = ('corne', 'ivoire')
    p.sym(M, 'corne_a', (1.75, 4.5, -.5), (3.25, 8, 1), K, base=2.8, rot=(-12, 0, -18), pivot=(2.5, 4.5, .25))
    p.sym(M, 'corne_b', (3, 7.25, .25), (4, 10.25, 1.25), K, base=3.2, rot=(-24, 0, -34), pivot=(3.5, 7.5, .75))
    p.sym(M, 'corne_cercle', (1.5, 5, -.75), (3.5, 5.75, 1.25), OR, base=3.8, rot=(-12, 0, -18), pivot=(2.5, 4.5, .25))
    p.sym(M, 'cordon', (4.25, 0, .25), (4.75, .75, 8.75), ('tissu', 'rouge'), base=2.8, bord=0, motif=False)
    p.cube(M, 'cordon_ar', (-4.75, 0, 8.75), (4.75, .75, 9.25), ('tissu', 'rouge'), base=2.8, bord=0, motif=False)
    p.sym(M, 'gland', (4.5, -3.5, 1), (5.25, .25, 1.75), ('tissu', 'rar_legendaire'), base=3.2, bord=0, motif=False)
    return p


def masque_docteur_peste():
    p = projet('masque_docteur_peste', 1307, 'Masque du docteur de la peste : cuir sombre cousu, long bec courbe, verres ambres cercles de laiton, rivets.')
    M = 'racine'
    C = ('cuir', 'cuir_noir')
    p.cube(M, 'face', (-4.5, -4.25, -.5), (4.5, 4.5, .5), C, base=3.0)
    p.cube(M, 'front', (-4.25, 3.5, -1), (4.25, 4.75, -.5), C, base=3.4)
    p.bone('bec', (0, -1, -1), M)
    B = 'bec'
    for k, (w, h, z0, z1, y0) in enumerate(((3, 3.5, -4, -.5, -2.75), (2.5, 2.75, -7, -4, -3.25), (1.5, 2, -9.5, -7, -3.75), (1, 1.25, -11, -9.5, -4.25))):
        p.cube(B, f'bec{k}', (-w / 2, y0, z0), (w / 2, y0 + h, z1), C, base=3.2 - .2 * k)
        p.cube(B, f'couture{k}', (-.25, y0 + h, z0), (.25, y0 + h + .25, z1), ('cuir', 'cuir'), base=2.4, couture=False)
    for k, (x, y, z) in enumerate(((1.75, -.5, -2.5), (1.25, -1.25, -5.5), (.75, -2, -8))):
        p.sym(B, f'rivet{k}', (x - .25, y, z - .25), (x + .25, y + .5, z + .25), LAITON, base=4.0)
    p.cube(B, 'bec_bout', (-.5, -4.5, -11.5), (.5, -3.5, -10.75), ('metal', 'fer_noir'), base=3.4)
    for s, c in ((1, 'g'), (-1, 'd')):
        x = s * 2.25
        p.cube(M, f'lunette_{c}_cercle', (x - 1.5, .5, -1.5), (x + 1.5, 3.5, -.5), LAITON, base=3.6)
        p.cube(M, f'lunette_{c}_verre', (x - 1, 1, -1.75), (x + 1, 3, -1.25), ('uni', 'ambre'), base=4.2)
        p.cube(M, f'lunette_{c}_reflet', (x - .5, 2.25, -2), (x, 2.75, -1.75), ('uni', 'lueur_or'), base=5.0)
    anneau_tete(p, M, 'sangle', 1.5, 2.5, ('cuir', 'cuir'), base=2.6, couture=False)
    anneau_tete(p, M, 'sangle_bas', -2.75, -2, ('cuir', 'cuir'), base=2.4, couture=False)
    p.sym(M, 'boucle', (4.5, 1.25, 2.5), (4.75, 2.75, 3.75), LAITON, base=3.8)
    cycle(p, 'idle', 4.0, {B: R(4.0, x=sin(1.2, 1, 0))})
    return p


def lunettes_steampunk():
    p = projet('lunettes_steampunk', 1311, 'Lunettes steampunk : deux oculaires de laiton a verres cyan lumineux, rivets, engrenage tournant, monocle releve, sangle de cuir.')
    M = 'racine'
    for s, c in ((1, 'g'), (-1, 'd')):
        x = s * 2.25
        p.cube(M, f'oculaire_{c}', (x - 1.75, -.25, -2.5), (x + 1.75, 3.25, -.25), LAITON, base=3.4)
        p.cube(M, f'oculaire_{c}_bague', (x - 2, -.5, -2.75), (x + 2, 3.5, -2.25), CUIVRE, base=3.6)
        p.cube(M, f'verre_{c}', (x - 1.25, .25, -3), (x + 1.25, 2.75, -2.75), ('uni', 'lueur_cyan'), base=3.6)
        p.cube(M, f'reflet_{c}', (x - .75, 1.75, -3.25), (x - .25, 2.5, -3), ('uni', 'lueur_cyan'), base=5.2)
        for k, (dx, dy) in enumerate(((-1.5, -.25), (1.25, -.25), (-1.5, 2.75), (1.25, 2.75))):
            p.cube(M, f'rivet_{c}{k}', (x + dx, dy, -3), (x + dx + .25, dy + .25, -2.75), ('metal', 'fer'), base=4.2)
    p.cube(M, 'pont', (-.5, 1.25, -1.75), (.5, 2, -.5), CUIVRE, base=3.4)
    anneau_tete(p, M, 'sangle', .75, 2.25, ('cuir', 'cuir'), base=2.8, couture=True)
    p.bone('engrenage', (5, 1.5, 1.5), M)
    p.cube('engrenage', 'engrenage_roue', (4.75, -.25, -.25), (5.25, 3.25, 3.25), ('plan', 'cuivre'), base=3.6,
           masque=['..##..##..', '.########.', '##########', '###....###', '.##....##.', '.##....##.', '###....###', '##########', '.########.', '..##..##..'], **CR)
    p.cube('engrenage', 'engrenage_axe', (4.5, 1.25, 1.25), (5.5, 1.75, 1.75), LAITON, base=4.0)
    p.bone('monocle', (-4.5, 3.25, -1), M, rot=(-70, 0, 0))
    p.cube('monocle', 'monocle_bras', (-4.75, 3, -1.25), (-4.25, 3.5, .5), LAITON, base=3.6)
    p.cube('monocle', 'monocle_cercle', (-5.75, 3, -3.5), (-3.25, 3.25, -1), LAITON, base=3.8)
    p.cube('monocle', 'monocle_verre', (-5.25, 3.25, -3), (-3.75, 3.5, -1.5), ('uni', 'lueur_rouge'), base=3.8)
    cycle(p, 'idle', 4.0, {'engrenage': R(4.0, x=lambda u: -360 * u, n=16)})
    return p


def loup_lune_noire():
    p = projet('loup_lune_noire', 1313, 'Loup de la lune noire : masque de bal de velours noir, filigrane d\'argent en croissants, gemme bleue lumineuse, plumes de nuit.')
    M = 'racine'
    V = ('tissu', 'nuit')
    p.cube(M, 'bandeau', (-4.5, .25, -1), (4.5, 3, .25), V, base=2.6, bord=0, motif=False)
    p.sym(M, 'aile_masque', (3.5, .5, -1), (5.5, 4, -.25), V, base=2.8, bord=0, motif=False, rot=(0, 0, -20), pivot=(4.5, 2, -.5))
    for s, c in ((1, 'g'), (-1, 'd')):
        x = s * 2.25
        p.cube(M, f'oeil_{c}', (x - 1.25, 1, -1.25), (x + 1.25, 2.25, -1), ('uni', 'nuit'), base=.6)
        p.cube(M, f'filigrane_{c}', (x - 1.75, 2.5, -1.5), (x + 1.75, 3, -1.25), ARGENT, base=4.0)
        p.cube(M, f'filigrane_bas_{c}', (x - 1.25, .5, -1.5), (x + 1.25, .75, -1.25), ARGENT, base=3.8)
    p.cube(M, 'gemme_lueur', (-.5, 2.75, -1.75), (.5, 3.75, -1.5), ('uni', 'lueur_bleue'), base=4.2, rot=(0, 0, 45), pivot=(0, 3.25, -1.5))
    p.cube(M, 'gemme_monture', (-.75, 2.5, -1.5), (.75, 4, -1.25), ARGENT, base=3.6, rot=(0, 0, 45), pivot=(0, 3.25, -1.25))
    for k, (L, a, rampe) in enumerate(((7, 70, 'plume_nuit'), (6, 52, 'amethyste'), (5, 88, 'plume_nuit'))):
        b = (5 + L * math.cos(math.radians(a)), 3 + L * math.sin(math.radians(a)))
        plume(p, M, f'plume{k}', (4.75, 2.75), b, 1.75, rampe, z=-.5 + .5 * k, base=3.6)
    anneau_tete(p, M, 'ruban', 1.25, 2, ('tissu', 'nuit'), base=2.4, bord=0, motif=False)
    return p


# ====================================================================== COIFFE
def cornes_infernales():
    p = projet('cornes_infernales', 1317, 'Cornes infernales : deux grandes cornes de basalte fendu de lave, anneaux d\'or, pointes incandescentes, braise flottante.')
    M = 'racine'
    B = ('lave', 'basalte')
    BK = dict(base=1.5, large=.06)
    for s, c in ((1, 'g'), (-1, 'd')):
        bn = f'corne_{c}'
        p.bone(bn, (s * 3.5, -2.5, -1), M)
        n = 9
        for k in range(n):
            t = k / (n - 1)
            x = s * (3.5 + 4 * math.sin(t * math.pi * .5))
            y = -3.25 + 10 * t
            z = -1 + 6.5 * t * t
            w = 2.5 - 1.75 * t
            fr = (g(x - w / 2), g(y), g(z - w / 2))
            to = (g(x + w / 2), g(y + 1.75), g(z + w / 2))
            if k == n - 1:
                p.cube(bn, f'pointe_{c}', fr, to, ('uni', 'flamme'), base=4.6)
            else:
                p.cube(bn, f'corne_{c}{k}', fr, to, B, **BK)
            if k in (1, 4):
                p.cube(bn, f'anneau_{c}{k}', (fr[0] - .25, fr[1] + .5, fr[2] - .25), (to[0] + .25, fr[1] + 1.25, to[2] + .25), OR, base=3.8)
    p.bone('braise', (0, 3, 0), M)
    p.cube('braise', 'braise_coeur', (-.75, 2.25, -.75), (.75, 3.75, .75), ('uni', 'flamme'), base=4.6, rot=(45, 45, 0), pivot=(0, 3, 0))
    p.cube('braise', 'braise_halo', (-1, 2, -1), (1, 4, 1), ('lave', 'braise'), base=2.6, large=.2, rot=(0, 45, 45), pivot=(0, 3, 0))
    cycle(p, 'idle', 3.0, {'braise': RP(3.0, dict(y=lambda u: 360 * u), dict(y=sin(.6, 1, 0)))})
    return p


def couronne_roi_dragon():
    p = projet('couronne_roi_dragon', 1319, 'Couronne du roi-dragon : cercle d\'or ciselé, tete de dragon aux yeux de rubis sur le front, ailes d\'or deployees, pointes et gemmes.')
    C = 'racine'
    OC = ('plaque_ornee', 'or')
    cercle(p, C, 'cercle', 4.75, -2.5, -.75, OC, base=3.4, e=.75)
    cercle(p, C, 'filet', 5, -2.75, -2.25, OR, base=3.9, e=.5)
    for k, (x, z) in enumerate(((-3, -5), (3, -5), (-5, -2), (5, -2), (-5, 2), (5, 2), (0, 5))):
        h = 2 if k > 1 else 2.5
        p.cube(C, f'pointe{k}', (g(x) - .5, -.75, g(z) - .5), (g(x) + .5, -.75 + h, g(z) + .5), OR, base=3.8, rot=(0, 45, 0), pivot=(g(x), 0, g(z)))
        p.cube(C, f'pointe{k}_gemme', (g(x) - .25, -.75 + h, g(z) - .25), (g(x) + .25, -.25 + h, g(z) + .25), ('uni', 'lueur_rouge'), base=4.0)
    # tete de dragon sur le front
    p.cube(C, 'dragon_crane', (-1.5, -2.25, -6.25), (1.5, .5, -4.75), OC, base=3.6)
    p.cube(C, 'dragon_museau', (-1, -2, -7.75), (1, -.25, -6.25), OR, base=3.8)
    p.cube(C, 'dragon_machoire', (-.75, -2.75, -7.5), (.75, -2, -5.5), OR, base=3.2)
    p.sym(C, 'dragon_oeil', (1.5, -1, -6), (1.75, -.5, -5.5), ('uni', 'lueur_rouge'), base=4.4)
    p.sym(C, 'dragon_corne', (.75, .25, -5.75), (1.25, 2.5, -5.25), ('corne', 'or_corne'), base=3.4, rot=(30, 0, -15), pivot=(1, .25, -5.5))
    for s, c in ((1, 'g'), (-1, 'd')):
        for k, (L, a) in enumerate(((6, 50), (5, 30), (4, 12))):
            b = (s * (5 + L * math.cos(math.radians(a))), -1.5 + L * math.sin(math.radians(a)))
            lame(p, C, f'aile_{c}{k}', (s * 5, -1.5 + .25 * k), b, 1.5, 'or', z=-1 + 1.25 * k, base=3.7 - .2 * k, biais=s)
    return p


# ====================================================================== DOS
def cape_vampire():
    p = projet('cape_vampire', 1323, 'Cape de vampire : drap noir a reflets, doublure pourpre brodee, haut col evase, ourlet en ailes de chauve-souris, agrafe d\'or a rubis.')
    p.bone('cape', (0, 3.5, .75), 'racine')
    C = 'cape'
    EXT = ('peau_tissu', 'nuit')
    DOU = ('tissu', 'rouge')
    p.cube(C, 'drap', (-6.5, -16, 1.25), (6.5, 4, 2), EXT, base=2.6, pli=8)
    p.cube(C, 'doublure', (-6, -15.5, .75), (6, 3.5, 1.25), DOU, base=2.6, bord=1, motif=True)
    W = 13 * 4
    ourlet = []
    for r in range(12):
        ourlet.append(''.join('#' if r < 12 - (6 * abs(math.sin(math.pi * (c % 13) / 13)) + (6 if c % 13 in (0, 12) else 0)) else '.' for c in range(W)))
    p.cube(C, 'ourlet', (-6.5, -19, 1.5), (6.5, -16, 1.75), ('plan', 'nuit'), base=2.6, masque=ourlet, no_ao=True, **CF)
    p.sym(C, 'pan', (6.5, -14, .75), (7.25, 3.5, 2), EXT, base=2.4, pli=8)
    # haut col evase, doublure visible
    p.bone('col', (0, 4, 1), C, rot=(-14, 0, 0))
    p.cube('col', 'col_dos', (-5.5, 4, 1.25), (5.5, 10.5, 2), EXT, base=2.8, pli=6)
    p.cube('col', 'col_doublure', (-5, 4.5, .75), (5, 10, 1.25), DOU, base=3.0, bord=0, motif=True)
    p.sym('col', 'col_aile', (5, 4, -.75), (6, 10, 2), EXT, base=2.6, pli=6, rot=(0, -25, 0), pivot=(5.5, 4, 1.5))
    p.sym('col', 'col_pointe', (5.25, 9.5, -.5), (6, 11.5, .5), EXT, base=2.8, pli=6, rot=(0, -25, 15), pivot=(5.5, 9.5, 0))
    # agrafe d'or et chaine sur les epaules
    p.sym(C, 'agrafe', (4.5, 2.5, -1), (6, 4, .75), OR, base=3.8)
    p.sym(C, 'agrafe_rubis', (5, 2.75, -1.25), (5.75, 3.5, -1), ('uni', 'lueur_rouge'), base=4.2)
    cycle(p, 'idle', 3.6, {C: R(3.6, x=sin(3, 1, 0, bias=4)), 'col': R(3.6, x=sin(1, 1, .2))})
    return p


def ailes_astrales():
    p = projet('ailes_astrales', 1329, 'Ailes astrales : bras d\'or, voiles de nebuleuse violette et bleue semes d\'etoiles, etoile lumineuse au centre.')
    p.bone('aile_g', (2, 1, 1.5), 'racine')
    p.bone('aile_d', (-2, 1, 1.5), 'racine')
    A = 'aile_g|aile_d'
    p.cube('racine', 'noyau', (-2, -3, 0), (2, 3, 1.5), ('plaque_ornee', 'or'), base=3.4)
    p.cube('racine', 'etoile_lueur', (-1.25, -1.25, 1.5), (1.25, 1.25, 2.25), ('uni', 'lueur_or'), base=4.6, rot=(0, 0, 45), pivot=(0, 0, 1.75))
    bras = [(1.5, .5), (7, 5), (13, 9), (18, 11.5)]
    for k, (a, b) in enumerate(zip(bras, bras[1:])):
        seg(p, A, f'bras{k}', a, b, 1.5 - .25 * k, 1, OR, z=1.5, base=3.6 + .1 * k)
    for k, pt in enumerate(bras[1:]):
        mettre(p, A, f'joyau{k}_lueur', (g(pt[0]) - .5, g(pt[1]) - .5, 2), (g(pt[0]) + .5, g(pt[1]) + .5, 2.5), L_CYAN if k % 2 else L_VIOLET, base=4.3, rot=(0, 0, 45), pivot=(g(pt[0]), g(pt[1]), 2.25))
    # voiles de nebuleuse : trois pans decoupes en pointes etoilees
    poly(p, A, 'voile_haut', [(2, 1), (7, 5), (13, 9), (18, 11.5), (16, 6), (17.5, 1.5), (12.5, 1.5), (13, -3), (8, -1.5), (6, -5), (3, -2)], 'nuit_violet', z=1.25, base=4.2)
    poly(p, A, 'voile_bas', [(3, -2), (6, -5), (8, -1.5), (9.5, -8), (5.5, -10.5), (4, -6)], 'vide', z=1, base=4.0)
    poly(p, A, 'voile_coeur', [(4, 1), (8, 4), (12, 6), (11, 2.5), (7.5, .5), (5.5, -2)], 'saphir', z=1.5, base=3.4)
    for k, (x, y, s) in enumerate(((10, 3.5, 1), (14.5, 5, .5), (6.5, -4, .5), (8, -7.5, 1), (12, -.5, .5), (16, 8.5, .5), (5, 2, .5))):
        mettre(p, A, f'etoile{k}', (g(x) - s / 2, g(y) - s / 2, 1.75), (g(x) + s / 2, g(y) + s / 2, 2), ('uni', 'lueur_cyan' if k % 3 else 'lueur_or'), base=4.6, rot=(0, 0, 45), pivot=(g(x), g(y), 1.85))
    cycle(p, 'idle', 3.0, {'aile_g': R(3.0, y=sin(8, 1, 0), z=sin(3, 1, .25)), 'aile_d': R(3.0, y=sin(-8, 1, 0), z=sin(-3, 1, .25))})
    return p


def ailes_aurore():
    p = projet('ailes_aurore', 1331, 'Ailes de l\'aurore : quatre ailes de papillon translucides, du rose au corail et a l\'or, nervures sombres, ocelles lumineux.')
    p.bone('aile_g', (1.5, 0, 1.5), 'racine')
    p.bone('aile_d', (-1.5, 0, 1.5), 'racine')
    A = 'aile_g|aile_d'
    p.cube('racine', 'corps', (-1, -4, .5), (1, 3, 2), ('segments', 'chitine_sombre'), base=3.2, pas=4, axe='y')
    p.cube('racine', 'corps_lueur', (-.5, -1, 2), (.5, 1, 2.25), L_ROSE, base=4.4)
    HAUT = ['....######', '..########', '.#########', '##########', '##########', '#########.', '########..', '######....', '####......']
    BAS = ['#######...', '########..', '########..', '#######...', '######....', '#####.....', '###.......']
    # plan de face (x-y) : masque lu du haut vers le bas, attache a gauche
    mettre(p, A, 'aile_haute', (1.5, -.5, 1.75), (13.5, 10, 2), ('aile_insecte', 'lueur_rose'), base=3.0, masque=HAUT, alpha=215, n=5, no_ao=True,
           rot=(0, 0, 8), pivot=(1.5, 0, 1.75), hide={'east', 'west', 'up', 'down'}, no_shadow=True)
    mettre(p, A, 'aile_basse', (1.5, -9.5, 1.5), (10, -.5, 1.75), ('aile_insecte', 'flamme'), base=3.4, masque=BAS, alpha=215, n=4, no_ao=True,
           rot=(0, 0, -10), pivot=(1.5, 0, 1.5), hide={'east', 'west', 'up', 'down'}, no_shadow=True)
    mettre(p, A, 'ocelle_haut', (8, 5, 2), (9.5, 6.5, 2.25), L_OR, base=4.4, rot=(0, 0, 8), pivot=(1.5, 0, 1.75))
    mettre(p, A, 'ocelle_bas', (5.5, -5, 1.75), (6.75, -3.75, 2), ('uni', 'lueur_violette'), base=4.2, rot=(0, 0, -10), pivot=(1.5, 0, 1.5))
    for s, c in ((1, 'g'), (-1, 'd')):
        seg(p, 'racine', f'antenne_{c}', (s * .5, 3), (s * 2.5, 7), .25, .25, ('metal', 'fer_noir'), z=1.25, base=3.0)
        mettre(p, 'racine', f'antenne_{c}_bout', (g(s * 2.5) - .25, 6.75, 1), (g(s * 2.5) + .25, 7.25, 1.5), L_ROSE, base=4.4)
    cycle(p, 'idle', 1.6, {'aile_g': R(1.6, y=sin(18, 1, 0, bias=-6)), 'aile_d': R(1.6, y=sin(-18, 1, 0, bias=6))})
    return p


# ====================================================================== EPAULES
def hibou_epaule():
    p = projet('hibou_epaule', 1337, "Hibou d'epaule : plumage fauve en rangs, disque facial creme, grands yeux d'ambre, aigrettes, serres sur l'epaule ; tourne la tete.")
    M = 'racine'
    PF = ('plumes', 'plume_fauve')
    p.cube(M, 'serres', (-1.5, 0, -1.5), (1.5, .75, .5), ('uni', 'bec'), base=2.8)
    p.cube(M, 'corps', (-2.25, .75, -1.75), (2.25, 6, 2), PF, base=3.2, l=6, h=4)
    p.cube(M, 'ventre', (-1.75, 1.25, -2), (1.75, 5.5, -1.75), ('plumes', 'creme'), base=3.6, l=4, h=3)
    p.sym(M, 'aile', (2.25, 1.25, -1.5), (2.75, 5.75, 2.25), ('plumes', 'plume_fauve'), base=2.6, l=6, h=4)
    p.cube(M, 'queue', (-1.25, .25, 2), (1.25, 2.5, 3), ('plumes', 'plume_fauve'), base=2.4, l=4, h=4, rot=(-20, 0, 0), pivot=(0, 2.5, 2))
    p.bone('tete', (0, 6, 0), M)
    T = 'tete'
    p.cube(T, 'crane', (-2.5, 6, -2.25), (2.5, 10, 2.25), PF, base=3.4, l=6, h=4)
    p.cube(T, 'disque', (-2.25, 6.5, -2.5), (2.25, 9.5, -2.25), ('plan', 'creme'), base=4.0,
           masque=['.########.', '##########', '##########', '##########', '##########', '.########.', '..######..'], no_ao=True, **CF)
    for s, c in ((1, 'g'), (-1, 'd')):
        x = s * 1.0
        p.cube(T, f'oeil_{c}', (x - .75, 7.75, -2.75), (x + .75, 9.25, -2.5), ('uni', 'lueur_or'), base=4.0)
        p.cube(T, f'pupille_{c}', (x - .25, 8.25, -3), (x + .25, 8.75, -2.75), ('uni', 'nuit'), base=.8)
        p.cube(T, f'aigrette_{c}', (s * 1.5 - .5, 10, -1), (s * 1.5 + .5, 11.75, 0), PF, base=3.0, l=4, h=4, rot=(0, 0, -s * 20), pivot=(s * 1.5, 10, -.5))
    p.cube(T, 'bec', (-.5, 6.75, -3), (.5, 7.75, -2.5), ('uni', 'bec'), base=3.0)
    cycle(p, 'idle', 6.0, {T: R(6.0, y=lambda u: 70 * math.sin(2 * math.pi * u) if u < .5 else 25 * math.sin(4 * math.pi * u), z=sin(4, 2, .1)), M: P(6.0, y=sin(.15, 2, 0))})
    return p


def renard_spectral_epaule():
    p = projet('renard_spectral_epaule', 1341, 'Renard spectral d\'epaule : petit renard d\'ivoire couche, masque bleu, yeux lumineux, trois queues de lumiere qui ondulent.')
    M = 'racine'
    F = ('fourrure', 'creme')
    FK = dict(base=3.8, taches=.3, traits=.3)
    p.cube(M, 'corps', (-1.75, 0, -2.5), (1.75, 3, 2.5), F, **FK)
    p.cube(M, 'pattes', (-1.5, 0, -3.5), (1.5, .75, -2.5), F, ton=.3, **FK)
    p.bone('tete', (0, 2.5, -2.5), M)
    T = 'tete'
    p.cube(T, 'crane', (-1.75, 1.5, -5.5), (1.75, 4.5, -2.25), F, ton=.4, **FK)
    p.cube(T, 'museau', (-.75, 1.75, -7), (.75, 3, -5.5), F, ton=.6, **FK)
    p.cube(T, 'truffe', (-.25, 2.5, -7.25), (.25, 3, -7), ('uni', 'nuit'), base=1.0)
    p.cube(T, 'marque_lueur', (-.5, 4, -5.75), (.5, 4.5, -4.5), ('uni', 'lueur_cyan'), base=4.2)
    p.sym(T, 'oeil', (.5, 3, -5.75), (1.25, 3.5, -5.5), ('uni', 'lueur_cyan'), base=4.8)
    p.sym(T, 'oreille', (.75, 4.5, -4), (1.75, 6.5, -3.25), F, ton=.2, rot=(0, 0, -15), pivot=(1.25, 4.5, -3.6), **FK)
    p.sym(T, 'oreille_lueur', (1, 4.75, -4.25), (1.5, 6, -4), ('uni', 'lueur_cyan'), base=3.6, rot=(0, 0, -15), pivot=(1.25, 4.5, -3.6))
    pistes = {T: R(5.0, y=sin(18, 1, 0), x=sin(4, 2, .2))}
    for k, (az, couleur) in enumerate(((-30, 'lueur_cyan'), (0, 'lueur_violette'), (30, 'lueur_cyan'))):
        bn = f'queue{k}'
        p.bone(bn, (0, 2, 2.5), M, rot=(20, az, 0))
        p.cube(bn, f'queue{k}_base', (-.75, 1.25, 2.5), (.75, 2.75, 6), F, ton=.5, **FK)
        p.cube(bn, f'queue{k}_lueur', (-1, 1, 6), (1, 3, 9), ('uni', couleur), base=3.4)
        p.cube(bn, f'queue{k}_bout', (-.5, 1.5, 9), (.5, 2.5, 10.5), ('uni', couleur), base=4.6)
        pistes[bn] = R(5.0, y=sin(10, 1, .15 * k), x=sin(6, 1, .3 + .1 * k))
    cycle(p, 'idle', 5.0, pistes)
    return p


TOUS = {
    'masque_oni': masque_oni, 'masque_docteur_peste': masque_docteur_peste, 'lunettes_steampunk': lunettes_steampunk, 'loup_lune_noire': loup_lune_noire,
    'cornes_infernales': cornes_infernales, 'couronne_roi_dragon': couronne_roi_dragon,
    'cape_vampire': cape_vampire, 'ailes_astrales': ailes_astrales, 'ailes_aurore': ailes_aurore,
    'hibou_epaule': hibou_epaule, 'renard_spectral_epaule': renard_spectral_epaule,
}
