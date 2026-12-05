#!/usr/bin/env python3
"""Apparences d'armure (cosmetiques) : panoplie complete posee sur le squelette du joueur (os head/hat, body, right_arm, left_arm, right_leg, left_leg).

Repere Blockbench du joueur debout : sol y = 0, face vers -z ; le bras droit du joueur est du cote +x (le jeu inverse x).
Pivots identiques au HumanoidModel vanilla, pour que le jeu y recopie la pose du joueur (marche, accroupi, attaque) :
tete et corps (0, 24, 0), bras (+-5, 22, 0), jambes (+-1.9, 12, 0). Export runtime avec une racine a y = 24 (kind 'armor_skins').
Le casque est 1 unite au-dessus de la peau (le calque chapeau du skin est a 0,5), le reste a 0,5 ou plus."""
from aeloria3d import Project
from kit import CF, CR
from materiaux import stamp

PAL = {'k': '#120b08', 'o': '#ad781d', 'a': '#dca534', 'b': '#ffdf6e', 'w': '#fff6d8', 'g': '#f6d566', 'R': '#e0342a', 'Y': '#ffe16a', 'r': '#7a1616',
       'B': '#58c8f0', 'C': '#d8f6ff', 'D': '#2550c8', 'M': '#d048a8', 'm': '#7a1a5e', 'P': '#ffc0ea', 'S': '#e2e7ec', 's': '#68707f', 'n': '#0e0b10'}

def x2(rows):
    """Motif agrandi deux fois (densite 4 : un caractere = 2 texels)."""
    return [''.join(c * 2 for c in r) for r in rows for _ in (0, 1)]


SOLEIL = ['....a....',
          '.a..a..a.',
          '..aaaaa..',
          '..abYba..',
          'aaabYbaaa',
          '..abYba..',
          '..aaaaa..',
          '.a..a..a.',
          '....a....']


def squelette(p):
    p.bone('head', (0, 24, 0))
    p.bone('hat', (0, 24, 0), 'head')
    p.bone('body', (0, 24, 0))
    p.bone('right_arm', (5, 22, 0))
    p.bone('left_arm', (-5, 22, 0))
    p.bone('right_leg', (1.9, 12, 0))
    p.bone('left_leg', (-1.9, 12, 0))


def armure(name, seed, M, T, G, L, style, description, cloth=None, emblem=None, visage=None):
    """M plaques principales, T garnitures, G joyaux lumineux (cubes 'lueur'), L plaques secondaires ; style : 'paladin', 'braise' ou 'givre'."""
    p = Project(name, density=4, kind='armor_skins', seed=seed, description=description)
    p.meta['y_corps'] = (0, 33)
    squelette(p)
    paladin, braise, givre = style == 'paladin', style == 'braise', style == 'givre'
    # ------------------------------------------------------------------ casque
    p.cube('head', 'heaume', (-5, 23.5, -5), (5, 33, 5), M, base=3.2)
    p.cube('head', 'visiere', (-4.5, 23.75, -5.5), (4.5, 30, -5), L, base=3.4)
    p.decal('visiere', 'north', stamp(x2(visage or ['kkkkkkkkkkkkkkkkkk', 'k................k', 'k.kkkkkk..kkkkkk.k', 'k.kkkkkk..kkkkkk.k', 'k................k',
                                                 '..k.k.k.k.k.k.k.k.', '...k.k.k..k.k.k...']), PAL, 4.5, 29.5))
    p.cube('head', 'fente_lueur_g', (.75, 27.25, -5.75), (3.25, 27.75, -5.5), G, base=4.2)
    p.cube('head', 'fente_lueur_d', (-3.25, 27.25, -5.75), (-.75, 27.75, -5.5), G, base=4.2)
    p.cube('head', 'bandeau', (-5.25, 30, -5.25), (5.25, 31, 5.25), T, ton=.3)
    p.cube('head', 'nasal', (-.5, 25, -6), (.5, 31, -5.5), T, ton=.5)
    p.cube('head', 'front_joyau_lueur', (-.75, 30.25, -5.75), (.75, 31.75, -5.25), G, base=4.4)
    p.sym('head', 'joue', (5, 23.5, -4.5), (5.5, 29.5, 1), L, base=3.2)
    p.cube('head', 'couvre_nuque', (-5, 23, 5), (5, 27.5, 5.5), L, base=3)
    if paladin:
        p.cube('head', 'cimier', (-.5, 33, -5.5), (.5, 38, 5), ('plan', 'or'), base=3.8,
               masque=['.....####################...........', '...########################.........', '..############################......', '.##################################..',
                       '####################################', '####################################', '####################################', '####################################',
                       '####################################', '####################################'][::-1][::-1], **CR)
        for i, (z, a, h) in enumerate(((-3.5, -22.5, 33), (-.5, 0, 35), (2.5, 22.5, 33))):
            p.sym('head', f'aile_heaume{i}', (5.5, 29, z), (6, h, z + 2), T, ton=.4 - i * .2, rot=(a, 0, 0), pivot=(5.75, 29, z + 1))
    elif braise:
        p.sym('head', 'corne', (4, 30, -2), (5.5, 36, 0), ('corne', 'obsidienne'), base=3, rot=(-22.5, 0, 0), pivot=(4.75, 30, -1))
        p.sym('head', 'corne_bout', (4.25, 35, 1.5), (5.25, 38.5, 2.5), ('corne', 'or_corne'), base=2.8, rot=(-45, 0, 0), pivot=(4.75, 35, 2))
        p.cube('head', 'crete', (-.5, 33, -4.5), (.5, 36, 4.5), ('pics', 'or_corne'), base=2.6, pas=6, dent=6, **CR)
    else:
        for i, (x, h) in enumerate(((0, 6), (2.5, 4.5), (-2.5, 4.5))):
            p.cube('head', f'eclat{i}', (x - .75, 32.5, -2.75), (x + .75, 32.5 + h, -1.25), ('glace', 'glace'), rot=(-22.5, 0, 0), pivot=(x, 32.5, -2))
        p.sym('head', 'aile_givre', (5.5, 28, -1), (6, 34, 4), ('plan', 'givre_bleu'), base=4, masque=['......####', '....######', '..########', '##########', '########..', '######....'], **CR)
    # ------------------------------------------------------------------ torse
    p.cube('body', 'cuirasse', (-4.5, 12, -2.5), (4.5, 24, 2.5), M, base=3)
    p.cube('body', 'plastron', (-4, 15, -3), (4, 23.5, -2.5), L, base=3.4)
    p.decal('plastron', 'north', stamp(x2(emblem or SOLEIL), PAL, 2.25, 22))
    p.cube('body', 'plastron_joyau_lueur', (-.75, 19, -3.25), (.75, 20.5, -3), G, base=4.4)
    p.cube('body', 'gorgerin', (-4.75, 22.5, -3.25), (4.75, 24.5, 3.25), T, ton=.2)
    p.cube('body', 'dossiere', (-4, 14, 2.5), (4, 23.5, 3), L, base=3)
    p.cube('body', 'ceinture', (-4.75, 11.75, -2.75), (4.75, 13.5, 2.75), T, ton=.1)
    p.cube('body', 'boucle', (-1, 11.75, -3.5), (1, 13.75, -2.75), T, ton=.6)
    for s, n in ((1, 'g'), (-1, 'd')):
        x0, x1 = sorted((s * .5, s * 4.25))
        p.cube('body', f'tassette_{n}', (x0, 7.5, -3.25), (x1, 12, -2.75), L, base=3.2, rot=(0, 0, s * 22.5 if braise else 0), pivot=(s * 2.25, 12, -3))
        p.cube('body', f'tassette_bord_{n}', (x0, 7, -3.5), (x1, 7.5, -2.75), T, ton=.3, rot=(0, 0, s * 22.5 if braise else 0), pivot=(s * 2.25, 12, -3))
    if cloth:
        p.cube('body', 'tabard', (-1.25, 5, -3.75), (1.25, 11.5, -3.25), ('tissu', cloth), bord=1, motif=False)
        p.cube('body', 'cape', (-4, 4, 3), (4, 23.5, 3.5), ('tissu', cloth), bord=2, motif=True)
    # ------------------------------------------------------------------ bras (right_arm = cote +x)
    A = 'right_arm|left_arm'
    p.sym(A, 'brassard', (4, 15, -2.75), (8.5, 22, 2.75), M, base=3)
    p.sym(A, 'gantelet', (4.25, 12, -3), (8.75, 15, 3), L, base=3.2)
    p.sym(A, 'gantelet_bord', (4.25, 15, -3.25), (9, 15.75, 3.25), T, ton=.3)
    p.sym(A, 'spalliere', (3.5, 21.5, -3.25), (9.25, 25, 3.25), M, base=3.4, rot=(0, 0, -22.5), pivot=(5, 22, 0))
    p.sym(A, 'spalliere_haut', (5, 24, -3.5), (9.5, 26, 3.5), L, base=3.5, rot=(0, 0, -22.5), pivot=(5, 22, 0))
    p.sym(A, 'spalliere_bord', (8.75, 20.5, -3.5), (9.75, 25, 3.5), T, ton=.4, rot=(0, 0, -22.5), pivot=(5, 22, 0))
    p.sym(A, 'coude', (4.25, 15.75, 2.75), (8.25, 17.5, 3.25), T, ton=.2)
    if paladin:
        for i, z in enumerate((-2.25, -.25, 1.75)):
            p.sym(A, f'aileron{i}', (7.5, 25, z), (8, 29 - i * .75, z + 1), T, ton=.5, rot=(0, 0, -22.5), pivot=(7.75, 25, z + .5))
    elif braise:
        for i, z in enumerate((-2, 1)):
            p.sym(A, f'pic{i}', (7, 25, z - .5), (8, 29, z + .5), ('corne', 'or_corne'), base=2.8, rot=(0, 0, -45), pivot=(7.5, 25, z))
    else:
        p.sym(A, 'eclat_epaule', (6.5, 25, -1), (8, 29.5, .5), ('glace', 'glace'), rot=(0, 0, -22.5), pivot=(7.25, 25, -.25))
    # ------------------------------------------------------------------ jambes (right_leg = cote +x)
    J = 'right_leg|left_leg'
    p.sym(J, 'cuissot', (0, 6.5, -2.5), (4.5, 12, 2.5), M, base=3)
    p.sym(J, 'genouillere', (.25, 5, -3.25), (4.25, 8, -2.5), L, base=3.6)
    p.sym(J, 'genouillere_joyau_lueur', (1.75, 6, -3.5), (2.75, 7, -3.25), G, base=4.2)
    p.sym(J, 'greve', (0, 1.5, -2.5), (4.5, 6.5, 2.5), M, base=3.2)
    p.sym(J, 'greve_bord', (0, 6.25, -2.75), (4.75, 6.75, 2.75), T, ton=.3)
    p.sym(J, 'soleret', (0, 0, -3.5), (4.5, 1.5, 2.5), L, base=3)
    p.sym(J, 'soleret_pointe', (.75, 0, -4.5), (3.75, 1.25, -3.5), T, ton=.2)
    return p
