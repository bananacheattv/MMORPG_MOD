#!/usr/bin/env python3
"""Parasols a poser au sol (decors, 06/12) : modele original inspire du theme d'un pack fourni par l'utilisateur.
Socle de bois leste, mat de bois bague de laiton, toile a quatre pans alternes (couleur et blanc), lambrequin festonne,
baleines d'argent. Kind props : pieds a y = 0, centre du bloc pose en x = z = 0. Construit par construire_cosmetiques.py."""
import math

from aeloria3d import Project

COULEURS = {'rouge': 'rouge', 'rose': 'rose_chaos', 'cyan': 'turquoise', 'jaune': 'or'}
BLANC = 'creme'
CY = dict(hide={'north', 'south', 'east', 'west'}, no_shadow=True)


def g(v):
    return round(v * 2) / 2


def feston(w, h):
    """Bande dont le bas est decoupe en arrondis (rangee 0 = haut)."""
    rows = []
    for r in range(h):
        row = ''
        for c in range(w):
            ph = (c % 8 + .5) / 8
            lim = h - 1 - 2.2 * (1 - math.sin(math.pi * ph))
            row += '#' if r <= lim else '.'
        rows.append(row)
    return rows


def parasol(couleur):
    rampe = COULEURS[couleur]
    p = Project(f'deco_parasol_{couleur}', density=2, kind='props', seed=1401 + len(couleur),
                description=f'Parasol {couleur} Aeloria : toile a pans alternes, lambrequin festonne, mat de bois.')
    p.bone('root', (0, 0, 0))
    R = 'root'
    BOIS = ('bois', 'bois')
    LAITON = ('metal', 'or')
    # socle leste et mat
    p.cube(R, 'socle', (-4, 0, -4), (4, 1.5, 4), ('bois', 'bois_sombre'), base=2.6)
    p.cube(R, 'socle_haut', (-2.5, 1.5, -2.5), (2.5, 3, 2.5), ('bois', 'bois_sombre'), base=3.0)
    p.cube(R, 'socle_cerclage', (-4.5, .5, -4.5), (4.5, 1, 4.5), LAITON, base=3.4)
    p.cube(R, 'manche', (-1.5, 3, -1.5), (1.5, 44, 1.5), BOIS, base=3.1)
    p.cube(R, 'bague_bas', (-2, 12, -2), (2, 13, 2), LAITON, base=3.6)
    p.cube(R, 'bague_noix', (-2, 33, -2), (2, 35, 2), LAITON, base=3.6)
    # toile : quatre pans triangulaires inclines, couleurs alternees
    r, pente = 22, 22
    h = r * math.tan(math.radians(pente))
    yt = g(36 + h)                       # sommet de la toile
    n = int(2 * r * 2)
    tri = [''.join('#' if abs(c + .5 - n / 2) <= rr + 1 else '.' for c in range(n)) for rr in range(n // 2)]
    for j in range(4):
        os_ = f'pan{j}'
        p.bone(os_, (0, yt, 0), R, rot=(0, 90 * j, 0))
        claire = j % 2 == 1
        p.cube(os_, f'toile{j}', (-r, yt - .5, 0), (r, yt, r), ('plan', BLANC if claire else rampe), base=3.6 if claire else 3.2,
               masque=tri, no_ao=True, rot=(pente, 0, 0), pivot=(0, yt, 0), **CY)
        # lambrequin festonne sous le bord du pan (vertical, face vers l'exterieur)
        ye = g(yt - h)
        p.cube(os_, f'lambrequin{j}', (-r, ye - 3, r - .5), (r, ye, r), ('plan', rampe if claire else BLANC), base=3.4,
               masque=feston(n, 6), no_ao=True, hide={'east', 'west', 'up', 'down'}, no_shadow=True)
        os_b = f'baleine_os{j}'
        p.bone(os_b, (0, yt, 0), R, rot=(0, 45 + 90 * j, 0))
        pb = math.degrees(math.atan(math.tan(math.radians(pente)) / math.sqrt(2)))
        L = r * math.sqrt(2)
        p.cube(os_b, f'baleine{j}', (-.5, yt - 1, 0), (.5, yt - .5, g(L)), ('metal', 'argent'), base=3.8, rot=(pb, 0, 0), pivot=(0, yt, 0))
        p.cube(os_b, f'embout{j}', (-.5, yt - 1.5, g(L)), (.5, yt - .5, g(L) + 1), LAITON, base=3.9, rot=(pb, 0, 0), pivot=(0, yt, 0))
        # entretoise du mat a la baleine
        p.cube(os_b, f'entretoise{j}', (-.5, 34, 0), (.5, 35, 9), ('metal', 'argent'), base=3.6, rot=(-22, 0, 0), pivot=(0, 34.5, 0))
    p.cube(R, 'faite', (-1.5, yt - .5, -1.5), (1.5, yt + 2, 1.5), LAITON, base=3.8)
    p.cube(R, 'faite_bouton', (-.5, yt + 2, -.5), (.5, yt + 3, .5), LAITON, base=4.0)
    return p


TOUS = {f'deco_parasol_{c}': (lambda c=c: parasol(c)) for c in COULEURS}
