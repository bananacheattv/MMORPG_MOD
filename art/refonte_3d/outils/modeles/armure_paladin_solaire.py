#!/usr/bin/env python3
"""Apparence d'armure armure_paladin_solaire (cosmetique, categorie Armures), version detaillee (05/12) :
plaques ciselees (liseret d'or, filet grave, rivets), spallieres a quatre lames et ailerons, heaume a visiere, cimier d'or et panache,
plastron au soleil rayonnant, faudes et tassettes en deux rangs, cubitieres et genouilleres a ailette, solerets articules, cape brodee.
Squelette et conventions : voir kit_armure_skin (os du joueur, +x = cote droit du joueur, heaume a 1 unite de la peau)."""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from aeloria3d import Project
from kit import CR
from kit_armure_skin import PAL, squelette
from materiaux import stamp

O = ('plaque_ornee', 'orchidee')          # plaques principales orchidee, liseret d'or
S = ('plaque_ornee', 'argent')            # plaques d'argent, liseret d'or
G = ('metal', 'or')                       # garnitures d'or massif
L = ('uni', 'lueur_or')                   # joyaux lumineux (cubes nommes *lueur*)
TISSU = ('tissu', 'orchidee')
CUIR = ('cuir', 'cuir')


def soleil(n, coeur, rayons=12):
    """Soleil rayonnant n x n texels : disque clair cercle d'or sombre, rayons longs et courts alternes."""
    c = (n - 1) / 2
    rows = []
    for y in range(n):
        r = ''
        for x in range(n):
            dx, dy = x - c, y - c
            d = math.hypot(dx, dy)
            a = (math.atan2(dy, dx) / (2 * math.pi) * rayons) % 1
            k = int(math.atan2(dy, dx) / (2 * math.pi) * rayons + rayons) % 2
            fin = (n / 2 - .3) if k == 0 else (n / 2 - .3) * .78
            larg = .5 * max(0, 1 - (d - coeur) / max(.1, fin - coeur))
            if d <= coeur - 1:
                r += 'Y' if d < coeur * .45 else 'b'
            elif d <= coeur:
                r += 'a'
            elif d <= coeur + .9:
                r += 'o'
            elif d <= fin and abs(a - .5) > .5 - larg:
                r += 'b' if abs(a - .5) > .5 - larg * .45 else 'a'
            else:
                r += '.'
        rows.append(r)
    return rows


def spirale(n, tours=1.6, car='a'):
    """Rinceau : spirale d'Archimede qui s'ouvre vers le bas-droite, terminee par une vrille."""
    g = [['.'] * n for _ in range(n)]
    c = (n - 1) / 2
    steps = 400
    for i in range(steps):
        t = i / steps * tours * 2 * math.pi
        r = .4 + (c - .4) * t / (tours * 2 * math.pi)
        x, y = c + r * math.cos(t), c + r * math.sin(t)
        xi, yi = int(round(x)), int(round(y))
        if 0 <= xi < n and 0 <= yi < n:
            g[yi][xi] = car
    g[int(round(c))][int(round(c))] = 'b'
    return [''.join(r) for r in g]


def miroir(rows):
    return [r[::-1] for r in rows]


def visiere():
    """Visiere 36 x 24 texels : fentes des yeux (rangs 9-10), aerations en chevrons, arete centrale."""
    W, H = 36, 24
    g = [['.'] * W for _ in range(H)]
    for y in (9, 10):
        for x in list(range(5, 15)) + list(range(21, 31)):
            g[y][x] = 'n'
    for x in list(range(4, 16)) + list(range(20, 32)):
        g[8][x] = 's'
        g[11][x] = 'w'
    for i, y in enumerate(range(14, 22, 2)):
        for x in range(8 + i, 16, 2):
            g[y][x] = 'n'
            g[y + 1][x] = 's'
        for x in range(20, 28 - i, 2):
            g[y][x + 1] = 'n'
            g[y + 1][x + 1] = 's'
    for y in range(H):
        g[y][17] = 'S'
        g[y][18] = 's'
    return [''.join(r) for r in g]


PANACHE = ['......#########.', '....############', '..##############', '.#############..', '##########......', '#########.......',
           '########........', '#######.........', '#######.........', '######..........', '######..........', '#####...........',
           '#####...........', '####............', '####............', '###.............', '###.............', '##..............',
           '##..............', '#...............']
def aile(w, h, pennes=((12, 1.0), (32, .95), (52, .86), (72, .74))):
    """Masque d'aile vu de cote (colonne 0 = arriere) : eventail de pennes en amande partant du bas-avant, pointes vers le haut-arriere."""
    g = [['.'] * w for _ in range(h)]
    bx, by = w - 1.5, h - 1.5
    L = math.hypot(w, h) * .92
    for ang, k in pennes:
        a = math.radians(ang)
        dx, dy = -math.cos(a), -math.sin(a)
        ln = L * k
        for y in range(h):
            for x in range(w):
                px, py = x + .5 - bx, y + .5 - by
                t = px * dx + py * dy
                if 0 <= t <= ln:
                    d = abs(px * dy - py * dx)
                    if d <= .6 + 2.1 * math.sin(math.pi * min(1, t / ln * 1.05)) ** .7:
                        g[y][x] = '#'
    return [''.join(r) for r in g]


CIMIER = ['.........###########........', '......################......', '....####################....', '..########################..',
          '.##########################.', '############################', '############################', '############################']


def build():
    p = Project('armure_paladin_solaire', density=4, kind='armor_skins', seed=701,
                description='Armure du Paladin solaire : plaques orchidee et argent ciselees d\'or, heaume a cimier et panache, soleil rayonnant.')
    p.meta['y_corps'] = (0, 33)
    squelette(p)
    H, B, A, J = 'head', 'body', 'right_arm|left_arm', 'right_leg|left_leg'

    # ================================================================== heaume
    p.cube(H, 'heaume', (-5, 23.5, -5), (5, 33, 5), O, base=3.2)
    p.cube(H, 'calotte', (-4.5, 33, -4.5), (4.5, 33.75, 4.5), O, base=3.6)
    p.cube(H, 'calotte_haut', (-3.5, 33.75, -3.5), (3.5, 34.25, 3.5), G, base=3.4)
    p.cube(H, 'visiere', (-4.5, 24, -5.5), (4.5, 30, -5), S, base=3.8, filet=False, rivets=False)
    p.decal('visiere', 'north', stamp(visiere(), PAL, 4.5, 30))
    p.sym(H, 'fente_lueur', (.75, 27.25, -5.75), (3.25, 27.75, -5.5), L, base=4.3)
    p.cube(H, 'sourcil', (-4.75, 29.75, -5.75), (4.75, 30.5, -5.25), G, base=3.6)
    p.cube(H, 'nasal', (-.5, 24.5, -6), (.5, 29.75, -5.5), G, base=3.8)
    p.cube(H, 'bandeau', (-5.25, 30.5, -5.25), (5.25, 31.25, 5.25), G, base=3.2)
    p.cube(H, 'fronteau', (-1.75, 30.5, -5.5), (1.75, 32.75, -5.25), G, base=3.0)
    p.decal('fronteau', 'north', stamp(soleil(9, 2.2, 8), PAL, 1.125, 32.75))
    p.cube(H, 'fronteau_lueur', (-.5, 31.25, -5.75), (.5, 32, -5.5), L, base=4.4)
    p.cube(H, 'bordure_basse', (-5.25, 23.25, -5.25), (5.25, 23.75, 4.75), G, base=3.0)
    p.sym(H, 'joue', (5, 24, -4.75), (5.5, 29.75, 1), S, base=3.6)
    for i, (y, z) in enumerate(((28.25, -4.25), (24.75, -4.25), (28.25, 0), (24.75, 0))):
        p.sym(H, f'rivet_joue{i}', (5.5, y, z), (5.75, y + .5, z + .5), G, base=4)
    p.cube(H, 'nuque_lame1', (-5, 24.5, 5), (5, 27.5, 5.5), S, base=3.4)
    p.cube(H, 'nuque_lame2', (-5.25, 23, 5.25), (5.25, 24.75, 5.75), O, base=3.0)
    p.cube(H, 'cimier', (-.25, 33.75, -5.25), (.25, 39.25, 2), ('plan', 'or'), base=3.8, masque=CIMIER, **CR)
    p.cube(H, 'cimier_socle', (-.75, 34.25, -4.5), (.75, 34.75, 2), G, base=3.2)
    # ailes du heaume : plan d'argent decoupe en pennes, balaye vers l'arriere, liseret d'or a la base
    p.sym(H, 'aile', (5.5, 27.5, -2.5), (6, 36.5, 6.5), ('plan', 'argent'), base=4.4, masque=aile(36, 36), fil=1, **CR)
    p.sym(H, 'aile_base', (5.5, 27.5, -2.75), (6.25, 29.25, 1), G, base=3.6)
    # ================================================================== torse
    p.cube(B, 'cuirasse', (-4.5, 12, -2.5), (4.5, 24, 2.5), O, base=2.8, filet=False)
    p.cube(B, 'plastron', (-4.25, 17, -3), (4.25, 23.75, -2.5), O, base=3.4)
    for y in (22.25, 19.75):                                    # deux rinceaux de chaque cote du medaillon
        p.decal('plastron', 'north', stamp(spirale(7), PAL, 4, y))
        p.decal('plastron', 'north', stamp(miroir(spirale(7)), PAL, -2.25, y))
    p.cube(B, 'medaillon', (-2, 18, -3.5), (2, 22, -3), ('metal', 'argent'), base=4.0, reflet=False)
    p.decal('medaillon', 'north', stamp(soleil(16, 4.2), PAL, 2, 22))
    p.cube(B, 'medaillon_lueur', (-.75, 19.25, -3.75), (.75, 20.75, -3.5), L, base=4.4)
    p.cube(B, 'rayon_haut', (-.5, 22, -3.5), (.5, 22.75, -3), G, base=3.8)
    p.cube(B, 'rayon_bas', (-.5, 17.25, -3.5), (.5, 18, -3), G, base=3.6)
    for i in range(3):
        w, y1 = 3.75 - .25 * i, 17 - 1.25 * i
        p.cube(B, f'faude{i}', (-w, y1 - 1.25, -3), (w, y1, -2.5), S, base=3.6 - .2 * i)
    p.cube(B, 'gorgerin', (-4.75, 22.75, -3.25), (4.75, 24.5, 3.25), S, base=3.7)
    p.cube(B, 'gorgerin_col', (-4.25, 24.5, -2.75), (4.25, 25, 2.75), G, base=3.2)
    p.sym(B, 'agrafe', (3, 22, -3.5), (4.25, 23.25, -3), G, base=3.6)
    p.sym(B, 'agrafe_lueur', (3.25, 22.25, -3.75), (4, 23, -3.5), L, base=4.3)
    p.cube(B, 'dossiere', (-4.25, 14, 2.5), (4.25, 23.5, 3), S, base=3.3)
    p.cube(B, 'cape', (-4.5, 3, 3), (4.5, 23.5, 3.5), TISSU, base=2.1, bord=2, motif=True)
    p.decal('cape', 'south', stamp(soleil(20, 4.5), PAL, -2.5, 19))
    p.cube(B, 'cape_col', (-5, 21.5, 2.75), (5, 23.25, 3.75), TISSU, base=2.6, bord=1, motif=False)
    p.cube(B, 'ceinture', (-4.75, 11.75, -2.75), (4.75, 13.25, 2.75), CUIR, base=2.4)
    for i, x in enumerate((2.25, 3.5)):
        p.sym(B, f'clou{i}', (x, 12.25, -3), (x + .5, 12.75, -2.75), G, base=4)
    p.cube(B, 'boucle', (-1.25, 11.5, -3.5), (1.25, 13.5, -2.75), G, base=3.4)
    p.cube(B, 'boucle_lueur', (-.5, 12.25, -3.75), (.5, 13, -3.5), L, base=4.4)
    p.cube(B, 'tabard', (-1.75, 3.5, -3.5), (1.75, 11.5, -3), TISSU, base=2.3, bord=1, motif=False)
    p.decal('tabard', 'north', stamp(soleil(9, 2.2, 8), PAL, 1.125, 10.5))
    p.sym(B, 'tassette_haut', (2, 9.5, -3.25), (4.5, 12, -2.75), O, base=3.3)
    p.sym(B, 'tassette_bas', (2.25, 7.25, -3.5), (4.75, 9.75, -3), S, base=3.6)
    p.sym(B, 'tassette_hanche', (4.5, 8.5, -2.5), (5, 12, 2.5), O, base=3.0)

    # ================================================================== bras (right_arm = cote +x, pivot (5, 22, 0))
    p.sym(A, 'arriere_bras', (4, 17.5, -2.75), (8.5, 21.75, 2.75), O, base=3.2)
    p.sym(A, 'cubitiere', (4.25, 15.75, -3), (8.75, 17.5, 3), S, base=3.7)
    p.sym(A, 'cubitiere_ailette', (5, 15.25, 3), (7.75, 18, 3.5), G, base=3.5)
    p.sym(A, 'cubitiere_lueur', (5.75, 16.25, 3.5), (7, 17.25, 3.75), L, base=4.3)
    p.sym(A, 'avant_bras', (4.25, 13.25, -2.75), (8.5, 15.75, 2.75), O, base=3.3)
    p.sym(A, 'gantelet', (4, 12, -3), (8.75, 13.25, 3), S, base=3.5)
    p.sym(A, 'gantelet_revers', (3.75, 13.25, -3.25), (9, 13.75, 3.25), G, base=3.4)
    R = dict(rot=(0, 0, -22.5), pivot=(5, 22, 0))
    p.sym(A, 'spalliere', (3.5, 21.25, -3.5), (9.5, 25.25, 3.5), O, base=3.4, **R)
    p.sym(A, 'spalliere_haut', (4.5, 25.25, -3), (9, 26.25, 3), S, base=3.8, **R)
    p.sym(A, 'spalliere_crete', (6, 26.25, -2.5), (7, 27, 2.5), G, base=3.6, **R)
    p.sym(A, 'spalliere_lame1', (8.5, 19.75, -3.25), (10, 21.5, 3.25), S, base=3.7, **R)
    p.sym(A, 'spalliere_lame2', (8.75, 18.25, -3), (10.25, 20, 3), O, base=3.3, **R)
    p.sym(A, 'spalliere_lame3', (9, 17, -2.75), (10.5, 18.5, 2.75), S, base=3.5, **R)
    p.sym(A, 'spalliere_chaton', (9.5, 22.5, -1.25), (9.75, 24.5, 1.25), G, base=3.4, **R)
    p.sym(A, 'spalliere_lueur', (9.75, 22.75, -.75), (10, 24.25, .75), L, base=4.4, **R)
    p.sym(A, 'spalliere_aile', (6.75, 25.75, -2.5), (7.25, 31.25, 4.5), ('plan', 'argent'), base=4.2, masque=aile(28, 22), fil=1, rot=(0, 0, -22.5), pivot=(5, 22, 0), **CR)

    # ================================================================== jambes (right_leg = cote +x, pivot (1.9, 12, 0))
    p.sym(J, 'cuissard', (0, 7.75, -2.5), (4.5, 12, 2.5), O, base=3.1)
    p.sym(J, 'cuissard_plaque', (.75, 8.25, -3), (3.75, 11.5, -2.5), S, base=3.6)
    p.sym(J, 'genouillere', (.25, 5.5, -3.25), (4.25, 8, -2.5), S, base=3.8)
    p.sym(J, 'genouillere_lueur', (1.75, 6.25, -3.5), (2.75, 7.25, -3.25), L, base=4.3)
    p.sym(J, 'genouillere_ailette', (4.5, 5.75, -2.5), (4.75, 8.25, -.5), G, base=3.6)
    p.sym(J, 'greve', (0, 1.75, -2.5), (4.5, 7.75, 2.5), O, base=3.2)
    p.sym(J, 'greve_plaque', (.75, 2.25, -3), (3.75, 5.5, -2.5), S, base=3.6)
    p.sym(J, 'cheville', (.25, 1.5, -2.75), (4.75, 2, 2.75), G, base=3.1)
    p.sym(J, 'soleret', (0, 0, -3.5), (4.75, 1.5, 2.75), S, base=3.5)
    p.sym(J, 'soleret_lame', (.25, 0, -4.25), (4.25, 1.25, -3.5), G, base=3.4)
    p.sym(J, 'soleret_pointe', (1, 0, -5), (3.5, 1, -4.25), S, base=3.8)
    return p
