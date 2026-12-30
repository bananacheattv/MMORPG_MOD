# -*- coding: utf-8 -*-
"""Style des mobs de la Crypte Gobeline : un vieux tertre royal moussu (pierre grise verdie, mousse epaisse, lierre,
champignons, spores qui luisent vert pale) que les gobelins ont envahi de leur bazar : planches d'epicea, toiles rouges
et vertes rapiecees, cordes, ferraille rouillee, bougies de cire verdatre, os et cranes. Les mobs sont construits a
l'echelle 2 (32 texels par bloc) et rendus a 0,5."""
import math

import entity_kit as ek
from entity_kit import pal, Mat, stamp, cracks, blotches, scratches, rivets, tatter

P_PIERRE = pal('#292a27', '#393b36', '#4c4e47', '#62645b', '#7b7d72', '#96988b', '#b3b4a5')
P_MOUSSE = pal('#16260e', '#223a14', '#30521b', '#416c24', '#57882e', '#73a63b', '#97c454')
P_SPORE = pal('#3d6b1e', '#6aa83a', '#9be36a', '#c8ff9a', '#efffd8')
P_BOIS = pal('#22170d', '#33230f', '#463117', '#5c4120', '#74532b', '#8e6838')
P_ROUGE = pal('#2a0d0b', '#451412', '#621d17', '#82291f', '#a33a2a', '#c45538')
P_VERT = pal('#14200f', '#1f3216', '#2c461d', '#3b5d25', '#4d742f')
P_OS = pal('#4f4838', '#6e6450', '#8f8468', '#b0a585', '#d1c7a6', '#ebe3c6')
P_CIRE = pal('#5a5236', '#7a6f4a', '#a0956a', '#c6bb8c', '#e2d9ad', '#f6f0d2')
P_FER = pal('#141312', '#221f1c', '#33302b', '#4a4640', '#655f56', '#857d70')
P_ROUILLE = pal('#2a140c', '#4a2412', '#6e3818', '#8f5122', '#b06d33')
P_CHAIR = pal('#2a2a1e', '#3e3f2b', '#56583b', '#6f744c', '#8a915f', '#a8af76')        # goule : chair verdatre
P_CREUX = pal('#050605', '#0b0d0a', '#141812')
P_FLAMME = pal('#6e3a0c', '#b8661a', '#e89a32', '#ffc864', '#fff0b4')

C = {'K': (5, 6, 4), 'k': P_CREUX[1], 'G': P_SPORE[3], 'g': P_SPORE[2], 'v': P_SPORE[1], 'm': P_MOUSSE[4], 'M': P_MOUSSE[2],
     'o': P_OS[4], 'O': P_OS[2], 'r': P_ROUGE[4], 'R': P_ROUGE[2], 'w': P_CIRE[5], 'W': P_CIRE[3], 'f': P_FLAMME[4], 'F': P_FLAMME[2],
     'p': P_PIERRE[5], 'P': P_PIERRE[1], 'b': P_BOIS[1], 'i': P_FER[5], 'I': P_FER[2]}
GLOW = 'GgfF'


def moss(cover=0.55, drip=3):
    """Mousse : epaisse sur le dessus (taches lisses), coulures qui descendent du haut des flancs, quelques brins clairs."""
    def d(f):
        r = f.rng
        if f.name == 'up':
            nz = ek.value_noise(f.w, f.h, 2.5, r)
            for y in range(f.h):
                for x in range(f.w):
                    v = nz[y, x]
                    if v > 1.0 - 2.0 * cover:
                        k = 5 if v > 0.75 else 4 if v > 0.35 else 3 if v > 0.0 else 2
                        f.px(x, y, P_MOUSSE[k])
                        if r.random() < 0.03:
                            f.px(x, y, P_MOUSSE[6])
            return
        if f.name == 'down' or not drip:
            return
        for x in range(f.w):
            if r.random() < cover:
                n = r.randint(1, drip + (1 if r.random() < 0.3 else 0))
                for y in range(min(n, f.h)):
                    f.px(x, y, P_MOUSSE[4 if y == 0 else 3 if y < n - 1 else 2])
    return d


def stone_cracks(f):
    """Fissures seches de la pierre (pas de lueur), avec un liseré clair sur une levre."""
    if f.w * f.h < 12:
        return
    r = f.rng
    for _ in range(max(1, f.w * f.h // 110)):
        x, y = r.randrange(f.w), r.randrange(f.h)
        for _ in range(r.randint(3, 7)):
            f.px(x, y, P_PIERRE[0])
            f.px(x + 1, y, P_PIERRE[4])
            x += r.choice((-1, 0, 1))
            y += 1
            if not f.ok(x, y):
                break


def lichen(f):
    """Lichen pale en petites rosaces sur la pierre."""
    r = f.rng
    for _ in range(int(f.w * f.h / 90)):
        x, y = r.randrange(f.w), r.randrange(f.h)
        f.px(x, y, P_SPORE[0])
        if r.random() < 0.5:
            f.px(x + 1, y, P_MOUSSE[5])


def carved_band(f):
    """Bande sculptee (frise funeraire) : chevrons en creux, aretes claires."""
    if not f.side or f.h < 3:
        return
    for x in range(f.w):
        y = 1 + (x % 4 in (1, 3))
        f.px(x, y, P_PIERRE[0])
        f.px(x, y - 1, P_PIERRE[5])


def spore_glow(f):
    """Chapeaux de champignons et pustules qui luisent : points verts pales."""
    r = f.rng
    for _ in range(max(1, f.w * f.h // 10)):
        f.px(r.randrange(f.w), r.randrange(f.h), P_SPORE[3], glow=True)


def rag(f):
    """Toile rapiecee : trame, pieces cousues d'une autre couleur, bord dechire (trous transparents en bas)."""
    r = f.rng
    for y in range(0, f.h, 3):
        for x in range(f.w):
            if r.random() < 0.5:
                f.px(x, y, P_ROUGE[2])
    if f.w >= 4 and f.h >= 4:
        px, py = r.randrange(f.w - 2), r.randrange(f.h - 2)
        for y in range(py, py + 3):
            for x in range(px, px + 3):
                f.px(x, y, P_VERT[3] if (x + y) % 2 else P_VERT[2])
        for x in range(px, px + 3):
            f.px(x, py, P_OS[3])
    if f.side and f.h >= 3:
        for x in range(f.w):
            if r.random() < 0.35:
                f.clear(x, f.h - 1)
                if r.random() < 0.4:
                    f.clear(x, f.h - 2)


def wood_grain(f):
    """Planche d'epicea : veines sombres, noeuds, clous."""
    r = f.rng
    for x in range(f.w):
        if x % 3 == 0:
            for y in range(f.h):
                if r.random() < 0.6:
                    f.px(x, y, P_BOIS[1])
    if f.w * f.h > 20:
        f.px(r.randrange(f.w), r.randrange(f.h), P_BOIS[0])
        f.px(r.randrange(f.w), r.randrange(f.h), P_FER[4])


PIERRE = Mat(P_PIERRE, level=0.52, noise=0.18, scale=3.5, grad=0.25, up=0.2, down=-0.35, rim=0.18, speck=0.015, decos=[stone_cracks, lichen, moss(0.3, 2)])
PIERRE_CLAIRE = Mat(P_PIERRE, level=0.68, noise=0.16, scale=3.0, grad=0.2, up=0.15, rim=0.16, speck=0.015, decos=[stone_cracks, moss(0.22, 2)])
PIERRE_SOMBRE = Mat(P_PIERRE, level=0.34, noise=0.16, scale=3.0, grad=0.2, down=-0.3, rim=0.14, speck=0.015, decos=[stone_cracks, moss(0.25, 1)])
PIERRE_NUE = Mat(P_PIERRE, level=0.52, noise=0.18, scale=3.5, grad=0.25, up=0.2, down=-0.35, rim=0.18, speck=0.015, decos=[stone_cracks, lichen])
FRISE = Mat(P_PIERRE, level=0.6, noise=0.2, scale=1.5, grad=0.2, up=0.15, rim=0.1, decos=[carved_band, moss(0.4, 1)])
MOUSSE = Mat(P_MOUSSE, level=0.5, noise=0.4, scale=1.5, grad=0.3, up=0.2, down=-0.3, rim=0.08, speck=0.06)
CHAMPI = Mat(P_ROUGE, level=0.6, noise=0.2, scale=1.0, grad=0.3, up=0.2, decos=[stamp(['o.o', '.o.'], C, ay='t')])
CHAMPI_PIED = Mat(P_OS, level=0.6, noise=0.15, scale=1.0, grad=0.2)
SPORE = Mat(P_SPORE, level=0.6, noise=0.25, scale=1.0, grad=0.3, glow=True, decos=[spore_glow])
BOIS = Mat(P_BOIS, level=0.55, noise=0.25, scale=(1, 4), grad=0.3, up=0.15, rim=0.15, decos=[wood_grain])
TOILE_ROUGE = Mat(P_ROUGE, level=0.5, noise=0.3, scale=2, grad=0.3, up=0.1, rim=0.1, decos=[rag])
OS = Mat(P_OS, level=0.6, noise=0.2, scale=1.5, grad=0.3, up=0.2, rim=0.12, speck=0.03)
FER = Mat(P_FER, level=0.5, noise=0.22, scale=2, grad=0.35, up=0.25, rim=0.22, speck=0.05, decos=[blotches(3, [P_ROUILLE[2], P_ROUILLE[3]], (1, 1))])
ROUILLE = Mat(P_ROUILLE, level=0.5, noise=0.35, scale=1.5, grad=0.3, speck=0.08)
CREUX = Mat(P_CREUX, level=0.5, noise=0.2, grad=0.0, up=0.0, down=0.0)

# ------------------------------------------------------------------------------------------------ Ratelier (rat des cryptes)
P_POIL = pal('#17120e', '#241c16', '#33291f', '#45382a', '#5a4936', '#715d45', '#8b7457')
P_PEAU_RAT = pal('#3a2526', '#563536', '#734748', '#8e5c5a', '#a8736d', '#c08c82')
P_DENT = pal('#5c4a1c', '#8a7128', '#b39639', '#d4b955', '#ecd889')
P_OEIL_RAT = pal('#3a0606', '#7a0f0b', '#c22a14', '#ff6a2a', '#ffc070')


def poil(f):
    """Poil de rat : meches sombres en V dans le sens du poil (vers l'arriere), touffes claires, gale (plaques nues)."""
    r = f.rng
    for y in range(f.h):
        for x in range(f.w):
            v = r.random()
            if v < 0.07:
                f.px(x, y, P_POIL[1])
                f.px(x, y + 1, P_POIL[1])
            elif v < 0.12:
                f.px(x, y, P_POIL[5])
            elif v < 0.13:
                f.px(x, y, P_POIL[6])
    if f.side and f.w * f.h > 40 and r.random() < 0.6:            # plaque de gale : peau nue rosee, bord de croute
        cx, cy = r.randrange(f.w), r.randrange(f.h)
        for y in range(cy - 2, cy + 2):
            for x in range(cx - 2, cx + 3):
                if (x - cx) ** 2 + (y - cy) ** 2 * 1.6 <= 5:
                    f.px(x, y, P_PEAU_RAT[2] if (x + y) % 3 else P_PEAU_RAT[1])


def scar(f):
    """Cicatrice : estafilade rose en diagonale, points de couture."""
    if not f.side or f.w < 6 or f.h < 4:
        return
    r = f.rng
    x0, y0 = r.randrange(f.w // 2), r.randrange(f.h // 2)
    for k in range(min(f.w, f.h) + 2):
        f.px(x0 + k, y0 + k // 2, P_PEAU_RAT[4])
        if k % 2 == 0:
            f.px(x0 + k, y0 + k // 2 - 1, P_PEAU_RAT[1])


def rings(f):
    """Queue : anneaux d'ecailles roses, un sur deux plus sombre."""
    for y in range(f.h):
        for x in range(f.w):
            if (x + y * 0) % 2 == 0 and f.name in ('up', 'down'):
                f.px(x, y, P_PEAU_RAT[1])
    if f.side:
        for x in range(f.w):
            if x % 2 == 0:
                for y in range(f.h):
                    f.px(x, y, P_PEAU_RAT[2])


POIL = Mat(P_POIL, level=0.48, noise=0.22, scale=(2.0, 4.0), grad=0.32, up=0.16, down=-0.3, rim=0.1, decos=[poil])
POIL_DOS = Mat(P_POIL, level=0.4, noise=0.22, scale=(2.0, 4.0), grad=0.3, up=0.1, down=-0.3, rim=0.1, decos=[poil, scar])
POIL_CLAIR = Mat(P_POIL, level=0.62, noise=0.25, scale=(1.5, 2.5), grad=0.3, up=0.15, down=-0.2, rim=0.08, decos=[poil])
PEAU_RAT = Mat(P_PEAU_RAT, level=0.55, noise=0.2, scale=1.5, grad=0.3, up=0.2, rim=0.1, speck=0.04)
QUEUE = Mat(P_PEAU_RAT, level=0.5, noise=0.15, scale=1.0, grad=0.25, up=0.15, decos=[rings])
DENT = Mat(P_DENT, level=0.65, noise=0.15, scale=1.0, grad=0.35, up=0.2)
GRIFFE = Mat(P_OS, level=0.35, noise=0.1, grad=0.3)
CUIR = Mat(P_BOIS, level=0.42, noise=0.25, scale=(1, 3), grad=0.3, up=0.15, rim=0.18, decos=[scratches(2, P_BOIS[0])])

# ------------------------------------------------------------------------------------------------ Chandeleur (goule de cire)
P_CIRE_V = pal('#2e3320', '#474d30', '#626a43', '#7f8857', '#9ea56e', '#bcc189', '#d8dbaa')        # cire verdatre des cierges gobelins
P_MECHE = pal('#0a0807', '#1a1410', '#2b221a')


def drips_of(P):
    """Cire fondue : coulures qui descendent du bord haut des flancs (plus claires au bout, une goutte), dessus lisse et
    luisant ; quelques trous sombres ou la cire s'est creusee."""
    def drips(f):
        r = f.rng
        if f.name == 'up':
            for _ in range(max(1, f.w * f.h // 10)):
                f.px(r.randrange(f.w), r.randrange(f.h), P[-1])
            return
        if not f.side:
            return
        for x in range(f.w):
            if r.random() < 0.45:
                n = r.randint(1, max(2, f.h * 2 // 3))
                for y in range(min(n, f.h)):
                    f.px(x, y, P[-2 if y < n - 1 else -1])
                if n < f.h and r.random() < 0.5:
                    f.px(x, n, P[-3])
            elif r.random() < 0.035 and f.h > 2:
                y = r.randrange(1, f.h)
                f.px(x, y, P_CREUX[2])
                if y + 1 < f.h:
                    f.px(x, y + 1, P[1])
    return drips


drips = drips_of(P_CIRE_V)


def flame_core(f):
    """Flamme de bougie : coeur blanc-jaune, bord orange, pointe claire."""
    for y in range(f.h):
        for x in range(f.w):
            k = 4 if (0 < x < f.w - 1 and y > f.h // 3) or f.w <= 1 else 3 if y > 0 else 2
            f.px(x, y, P_FLAMME[k], glow=True)


CIRE = Mat(P_CIRE, level=0.5, noise=0.2, scale=2.0, grad=0.35, up=0.25, down=-0.35, rim=0.1, decos=[drips_of(P_CIRE)])        # cire ivoire
CIRE_SOMBRE = Mat(P_CIRE_V, level=0.42, noise=0.22, scale=2.0, grad=0.35, up=0.2, down=-0.35, rim=0.1, decos=[drips])  # cire verdie
CIERGE = Mat(P_CIRE_V, level=0.72, noise=0.1, scale=1.5, grad=0.35, up=0.15, rim=0.08, decos=[drips])                 # cierge gobelin
CIERGE_IVOIRE = Mat(P_CIRE, level=0.74, noise=0.1, scale=1.5, grad=0.35, up=0.15, rim=0.08, decos=[drips_of(P_CIRE)])
MECHE = Mat(P_MECHE, level=0.5, noise=0.1, grad=0.2)
FLAMME = Mat(P_FLAMME, level=0.7, noise=0.1, grad=0.2, glow=True, decos=[flame_core])


# ------------------------------------------------------------------------------------------------ Malletier (malle mimique)
P_OR = pal('#4a3008', '#7a5210', '#a8771a', '#d4a12a', '#f0c94a', '#fff0a0')
P_LANGUE = pal('#3a0e14', '#5e1820', '#86262e', '#a8393e', '#c95556', '#e47c78')
P_OEIL_M = pal('#5a3a00', '#c08a10', '#ffd040', '#fff4b0')
C.update({'Y': P_OEIL_M[3], 'y': P_OEIL_M[2], 'n': (8, 6, 4), 'E': (255, 106, 42), 'e': (194, 42, 20)})


def planks(f):
    """Planches de la malle : joints horizontaux sombres tous les 4 px, clous aux bouts, noeuds du bois."""
    r = f.rng
    if not f.side and f.name != 'up':
        return
    for y in range(3, f.h, 4):
        for x in range(f.w):
            f.px(x, y, P_BOIS[0])
        if f.w > 4:
            f.px(1, y - 1, P_FER[4])
            f.px(f.w - 2, y - 1, P_FER[4])
    for _ in range(max(1, f.w * f.h // 60)):
        x, y = r.randrange(f.w), r.randrange(f.h)
        f.px(x, y, P_BOIS[1])


def coins(f):
    """Tas de pieces : disques brillants serres, reflets blancs, quelques trous sombres."""
    r = f.rng
    for _ in range(f.w * f.h // 3):
        x, y = r.randrange(f.w), r.randrange(f.h)
        f.px(x, y, P_OR[r.choice((3, 4, 4, 5))])
    for _ in range(max(1, f.w * f.h // 14)):
        f.px(r.randrange(f.w), r.randrange(f.h), P_OR[1])


def wet(f):
    """Chair mouillee : reflets clairs en petits traits, papilles plus sombres."""
    r = f.rng
    for _ in range(max(1, f.w * f.h // 6)):
        f.px(r.randrange(f.w), r.randrange(f.h), P_LANGUE[r.choice((1, 5))])


BOIS_MALLE = Mat(P_BOIS, level=0.58, noise=0.22, scale=(1, 5), grad=0.3, up=0.15, rim=0.18, decos=[wood_grain, planks])
OR = Mat(P_OR, level=0.62, noise=0.3, scale=1.0, grad=0.2, up=0.25, rim=0.05, decos=[coins])
LANGUE = Mat(P_LANGUE, level=0.55, noise=0.2, scale=1.5, grad=0.3, up=0.2, rim=0.1, decos=[wet])
GENCIVE = Mat(P_LANGUE, level=0.35, noise=0.25, scale=1.5, grad=0.25, decos=[wet])
OEIL_M = Mat(P_CIRE, level=0.78, noise=0.08, grad=0.25, up=0.1, rim=0.12)
DENT_M = Mat(P_OS, level=0.78, noise=0.12, scale=1.0, grad=0.4, up=0.2)


# ------------------------------------------------------------------------------------------------ Fossoyeur (goule a pelle)
P_TERRE = pal('#1e150d', '#2e2015', '#42301f', '#58412b', '#6f5538', '#8a6c49')
P_LIN = pal('#2f2b22', '#46402f', '#5f5741', '#7a7055', '#968a6a', '#b0a482')
P_FEUTRE = pal('#141110', '#1f1a17', '#2c2520', '#3b322a', '#4d4136')
C.update({'h': P_CHAIR[5], 'H': P_CHAIR[1], 'x': (196, 255, 170), 'X': (110, 200, 90)})


def veins(f):
    """Chair de goule : veines sombres qui serpentent, taches de terre, ongles de crasse."""
    r = f.rng
    if not f.side or f.w < 3:
        return
    for _ in range(max(1, f.w // 4)):
        x, y = r.randrange(f.w), 0
        while y < f.h:
            f.px(x, y, P_CHAIR[1])
            y += 1
            if r.random() < 0.4:
                x = max(0, min(f.w - 1, x + r.choice((-1, 1))))
    for _ in range(max(1, f.w * f.h // 18)):
        f.px(r.randrange(f.w), r.randrange(f.h), P_TERRE[3])


def dirt_hem(f):
    """Bas crotte : la terre remonte du bas des faces laterales."""
    if not f.side:
        return
    r = f.rng
    for x in range(f.w):
        n = r.randint(0, max(1, f.h // 3))
        for y in range(f.h - n, f.h):
            f.px(x, y, P_TERRE[r.choice((2, 3))])


CHAIR = Mat(P_CHAIR, level=0.55, noise=0.22, scale=2.0, grad=0.3, up=0.2, down=-0.3, rim=0.12, decos=[veins])
CHAIR_SOMBRE = Mat(P_CHAIR, level=0.38, noise=0.22, scale=2.0, grad=0.3, up=0.15, down=-0.3, rim=0.1, decos=[veins, dirt_hem])
LIN = Mat(P_LIN, level=0.5, noise=0.3, scale=2.0, grad=0.3, up=0.15, rim=0.1, decos=[tatter(2, 3, 0.04), dirt_hem])
TABLIER = Mat(P_BOIS, level=0.4, noise=0.25, scale=(1, 3), grad=0.3, up=0.15, rim=0.15, decos=[scratches(3, P_BOIS[0]), dirt_hem, tatter(2, 5)])
FEUTRE = Mat(P_FEUTRE, level=0.5, noise=0.25, scale=2.5, grad=0.3, up=0.2, rim=0.15, speck=0.04)
TERRE = Mat(P_TERRE, level=0.5, noise=0.35, scale=1.5, grad=0.2, up=0.2, speck=0.1)
MANCHE = Mat(P_BOIS, level=0.62, noise=0.2, scale=(1, 6), grad=0.25, up=0.15, rim=0.2, decos=[scratches(2, P_BOIS[1])])
