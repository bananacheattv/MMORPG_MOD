# -*- coding: utf-8 -*-
"""Style des mobs de la Grotte Mycelienne : une foret de champignons geants que rien n'a jamais fauchee, sous une voute
noire. Chair de champignon fibreuse beige, chapeaux bleu-vert sombre constelles de taches qui luisent jaune-vert, lamelles
violettes lumineuses, mycelium blanc qui court partout, amadou rouille en consoles sur les vieux troncs, racines noires.
Echelle 2 (32 texels par bloc), rendus a ~0,55."""
import math

import entity_kit as ek
from entity_kit import pal, Mat, stamp, tatter, blotches, cracks, only

P_PIED = pal('#231d1a', '#3e342c', '#5e5042', '#827260', '#a8987e', '#cbbea2', '#e8dfc8')         # chair fibreuse
P_CHAPEAU = pal('#080e18', '#0f1d2e', '#152d44', '#1a4458', '#1f5e6a', '#2a7c80', '#45a49a', '#7ccfb8')
P_LAMELLE = pal('#14081f', '#271138', '#3e1b58', '#5a287c', '#7c3aa4', '#a85fd0', '#d49af0')
P_BIOLUM = pal('#132e0c', '#255a14', '#3f8a1e', '#6abb2c', '#a2e44e', '#dcff9a')
P_RACINE = pal('#0e0906', '#1b120b', '#2a1d12', '#3c2a1a', '#503a24', '#684d30')
P_MYCELIUM = pal('#38323a', '#5a5262', '#82788c', '#aaa2b4', '#d4cede', '#f2eef6')
P_AMADOU = pal('#1c0d06', '#34170a', '#52250f', '#723816', '#93501f', '#b26c30', '#cf9050')       # console d'amadou
P_PORES = pal('#6e5e48', '#8f7d62', '#b09e80', '#cdbf9f', '#e6dcc0')                              # dessous creme
P_VOLVE = pal('#4a4035', '#6d6252', '#958a76', '#bdb39d', '#ddd5c0', '#f2ecdc')                   # membrane creme
P_CREUX = pal('#050308', '#0b0710', '#140d1a')

C = {'k': P_CREUX[1], 'K': (3, 2, 5), 'G': P_BIOLUM[5], 'g': P_BIOLUM[4], 'v': P_BIOLUM[3], 'L': P_LAMELLE[6], 'l': P_LAMELLE[5],
     'p': P_PIED[1], 'P': P_PIED[3], 'w': P_MYCELIUM[4], 'W': P_MYCELIUM[3], 'a': P_AMADOU[5], 'A': P_AMADOU[2], 'r': P_RACINE[2]}
GLOW = 'GgvLl'


def spots(n=1.0, big=True, sides=True):
    """Taches bioluminescentes : disques jaune-vert au coeur clair, plus serres sur le dessus."""
    def d(f):
        if f.name == 'down' or (f.side and not sides):
            return
        r = f.rng
        k = 1.0 if f.name == 'up' else 0.55
        for _ in range(max(1, int(k * n * f.w * f.h / (70.0 if big else 40.0) + 0.5))):
            cx, cy = r.randrange(f.w), r.randrange(f.h)
            rr = r.choice((1, 1, 2) if big else (0, 1))
            for y in range(cy - rr, cy + rr + 1):
                for x in range(cx - rr, cx + rr + 1):
                    q = math.hypot(x - cx, y - cy)
                    if q <= rr + 0.25:
                        f.px(x, y, P_BIOLUM[5] if q < 0.6 else P_BIOLUM[4] if q < rr else P_BIOLUM[3], glow=True)
    return d


def bord_chapeau(f):
    """Bord du chapeau (flancs) : liseré clair enroule en haut, marge striee qui s'assombrit vers le dessous."""
    if not f.side:
        return
    for x in range(f.w):
        f.px(x, 0, P_CHAPEAU[6] if (x * 5) % 7 else P_CHAPEAU[7])
        if f.h > 2 and (x * 3) % 4 == 0:
            for y in range(1, f.h):
                f.px(x, y, P_CHAPEAU[2])
        f.px(x, f.h - 1, P_LAMELLE[3] if x % 2 else P_LAMELLE[4], glow=x % 2 == 0)


def lamelles(f):
    """Dessous du chapeau : lamelles rayonnantes violettes lumineuses autour du pied, sombres entre elles."""
    if f.name != 'down':
        return
    cx, cy = (f.w - 1) / 2, (f.h - 1) / 2
    for y in range(f.h):
        for x in range(f.w):
            a = math.atan2(y - cy, x - cx)
            q = math.hypot((x - cx) / max(1, cx), (y - cy) / max(1, cy))
            g = (int((a + math.pi) * 16 / math.pi) % 2) == 0
            if q < 0.3:
                f.px(x, y, P_PIED[2])
            elif g:
                f.px(x, y, P_LAMELLE[6] if q < 0.55 else P_LAMELLE[5] if q < 0.82 else P_LAMELLE[4], glow=True)
            else:
                f.px(x, y, P_LAMELLE[2] if q < 0.8 else P_LAMELLE[1])


def fibres(f):
    """Chair fibreuse : fibres verticales coherentes (une teinte par fibre), fines craquelures ou luit le mycelium."""
    if not f.side:
        return
    r = f.rng
    x = 0
    while x < f.w:
        w = r.choice((1, 2, 2, 3))
        k = r.choice((-1, 0, 0, 1))
        if k:
            for xx in range(x, min(f.w, x + w)):
                for y in range(f.h):
                    if r.random() < 0.85:
                        c = f.get(xx, y)
                        idx = min(range(len(P_PIED)), key=lambda i: sum(abs(c[j] - P_PIED[i][j]) for j in range(3)))
                        f.px(xx, y, P_PIED[max(0, min(len(P_PIED) - 1, idx + k))])
        if x + w < f.w and r.random() < 0.3:
            for y in range(f.h):
                if r.random() < 0.6:
                    f.px(x + w, y, P_PIED[2])
        x += w + 1
    for _ in range(max(0, f.w * f.h // 90)):                     # fentes de chair : lueur de mycelium au fond
        cx, cy = r.randrange(f.w), r.randrange(f.h)
        for j in range(r.randint(2, 4)):
            f.px(cx, cy + j, P_BIOLUM[3] if j % 2 else P_BIOLUM[2], glow=True)


def veines(n=0.9, colors=None):
    """Filaments de mycelium luisants qui courent sur la chair (verticaux, ramifies)."""
    cols = colors or (P_BIOLUM[3], P_BIOLUM[4])

    def d(f):
        if not f.side:
            return
        r = f.rng
        for _ in range(max(0, int(n * f.w / 7.0 + 0.4))):
            x = r.randrange(f.w)
            y0 = r.randrange(max(1, f.h // 3))
            for y in range(y0, min(f.h, y0 + r.randint(max(1, f.h // 2), f.h))):
                f.px(x, y, cols[1] if r.random() < 0.25 else cols[0], glow=True)
                if r.random() < 0.18:
                    x = max(0, min(f.w - 1, x + r.choice((-1, 1))))
    return d


def mycelium(n=1.0):
    """Reseau de mycelium blanc mat (non lumineux) : fils fins qui serpentent sur les faces."""
    def d(f):
        r = f.rng
        for _ in range(max(1, int(n * (f.w + f.h) / 10.0))):
            x, y = r.randrange(f.w), r.randrange(f.h)
            for _ in range(r.randint(3, 9)):
                f.px(x, y, P_MYCELIUM[4] if r.random() < 0.6 else P_MYCELIUM[3])
                x = max(0, min(f.w - 1, x + r.choice((-1, 0, 1))))
                y = max(0, min(f.h - 1, y + r.choice((-1, 1, 1))))
    return d


def bandes_amadou(f):
    """Console d'amadou : bandes de croissance horizontales (flancs), arcs concentriques (dessus), pores cremes (dessous)."""
    r = f.rng
    if f.name == 'down':
        for y in range(f.h):
            for x in range(f.w):
                f.px(x, y, P_PORES[2 + ((x * 7 + y * 3) % 5 == 0) - ((x + y * 5) % 9 == 0)])
        return
    if f.name == 'up':
        cx, cy = (f.w - 1) / 2, -1.5
        for y in range(f.h):
            for x in range(f.w):
                q = math.hypot((x - cx) / max(1, f.w / 2), (y - cy) / max(1, f.h + 1))
                b = int(q * 5.5)
                f.px(x, y, P_AMADOU[[5, 4, 3, 4, 2, 3, 2][min(6, b)]])
        return
    for y in range(f.h):
        k = [5, 4, 3, 4, 2, 3][min(5, int(y * 6 / max(1, f.h)))]
        for x in range(f.w):
            c = P_AMADOU[k + (1 if r.random() < 0.12 else 0) - (1 if r.random() < 0.12 else 0)]
            f.px(x, y, c)
    for x in range(f.w):
        f.px(x, f.h - 1, P_PORES[3])
        f.px(x, 0, P_AMADOU[6])


def ecailles_chapeau(f):
    """Chapeau vu de dessus : petites ecailles sombres en arcs (marbrure du revetement)."""
    if f.name != 'up':
        return
    r = f.rng
    for _ in range(f.w * f.h // 22):
        x, y = r.randrange(f.w), r.randrange(f.h)
        f.px(x, y, P_CHAPEAU[2])
        f.px(x + 1, y, P_CHAPEAU[3])


def volve(f):
    """Volve : membrane pale dechiree, plis verticaux irreguliers, bord haut clair, bas ronge et terreux."""
    if not f.side:
        return
    r = f.rng
    x = 0
    while x < f.w:
        for y in range(f.h):
            f.px(x, y, P_VOLVE[1] if y > f.h // 3 else P_VOLVE[2])
        x += r.choice((2, 3, 3, 4))
    for x in range(f.w):
        f.px(x, 0, P_VOLVE[5] if x % 2 else P_VOLVE[4])


def terreux(f):
    """Terre collee au bas des faces laterales."""
    if not f.side:
        return
    r = f.rng
    for x in range(f.w):
        h = r.randint(1, max(1, f.h // 3))
        for y in range(f.h - h, f.h):
            f.px(x, y, P_RACINE[r.choice((1, 2, 3))])


PIED = Mat(P_PIED, level=0.66, noise=0.1, scale=(2, 5), grad=0.3, up=0.15, down=-0.25, rim=0.1, decos=[fibres, veines(0.12, (P_BIOLUM[2], P_BIOLUM[3]))])
PIED_SOMBRE = Mat(P_PIED, level=0.5, noise=0.12, scale=(2, 5), grad=0.3, up=0.1, down=-0.3, rim=0.12, decos=[fibres, veines(0.2, (P_BIOLUM[2], P_BIOLUM[3]))])
PIED_TERRE = Mat(P_PIED, level=0.42, noise=0.14, scale=(1, 3), grad=0.35, up=0.1, down=-0.3, rim=0.12, decos=[fibres, terreux])
CHAPEAU = Mat(P_CHAPEAU, level=0.5, noise=0.22, scale=3, grad=0.25, up=0.2, down=-0.3, rim=0.0, decos=[ecailles_chapeau, spots(0.35, sides=False), bord_chapeau, lamelles])
CHAPEAU_DOME = Mat(P_CHAPEAU, level=0.56, noise=0.22, scale=3, grad=0.2, up=0.22, down=-0.3, rim=0.0, decos=[ecailles_chapeau, spots(0.22, sides=False)])
CHAPEAU_PETIT = Mat(P_CHAPEAU, level=0.6, noise=0.18, scale=1.5, grad=0.3, up=0.25, rim=0.15, decos=[spots(1.6, big=False), lamelles])
LAMELLE = Mat(P_LAMELLE, level=0.5, noise=0.12, grad=0.0, decos=[lamelles])
BIOLUM = Mat(P_BIOLUM, level=0.65, noise=0.2, scale=1, grad=0.3, glow=True)
RACINE = Mat(P_RACINE, level=0.5, noise=0.3, scale=(1, 3), grad=0.25, up=0.15, rim=0.18, decos=[veines(0.3, (P_BIOLUM[2], P_BIOLUM[3]))])
MYCELIUM = Mat(P_MYCELIUM, level=0.55, noise=0.25, scale=(1, 2), grad=0.25, up=0.15, rim=0.1, decos=[mycelium(0.6)])
FILAMENT = Mat(P_MYCELIUM, level=0.62, noise=0.2, scale=(1, 2), grad=0.4, rim=0.0)
AMADOU = Mat(P_AMADOU, level=0.55, noise=0.15, scale=2, grad=0.0, up=0.0, down=0.0, rim=0.0, decos=[bandes_amadou])
VOLVE = Mat(P_VOLVE, level=0.55, noise=0.18, scale=(1, 3), grad=0.45, up=0.2, rim=0.1, decos=[volve, tatter(3, 11, 0.05)])
CREUX = Mat(P_CREUX, level=0.5, noise=0.2, grad=0.0, up=0.0, down=0.0)


# ================================================================================================ Truffard (sanglier truffier)
P_POIL = pal('#140e0b', '#211712', '#30221a', '#433024', '#57412f', '#6d543d', '#86694c')            # soies brun-noir
P_GROIN = pal('#3a2326', '#563539', '#74494b', '#93605e', '#b07c74', '#c99b8e')                     # groin rose-gris terreux
P_TRUFFE = pal('#0c0908', '#1d1714', '#2f2622', '#433733', '#5d4d47', '#7a6862')                    # truffe noire verruqueuse
P_DEFENSE = pal('#5a4a36', '#7f6c52', '#a39074', '#c4b394', '#ded1b4', '#f1e9d4')                   # ivoire jauni
P_SOIE = pal('#4c5f66', '#6d858b', '#93abae', '#b9cfcf', '#dcebe8', '#f4fbf8')                      # soies de mycelium


def poil(f):
    """Pelage de sanglier : traits de soies courts et obliques (clairs et sombres), plus denses vers le dos."""
    r = f.rng
    if f.name == 'down':
        return
    n = max(1, f.w * f.h // 9)
    for _ in range(n):
        x, y = r.randrange(f.w), r.randrange(f.h)
        c = P_POIL[r.choice((1, 2, 2, 4, 5))]
        L = r.randint(2, 3)
        for k in range(L):
            f.px(x + (k if f.side and r.random() < 0.3 else 0), y + k if f.side else y, c)


def mousse_poil(n=1.0):
    """Plaques de mycelium et de mousse prises dans le pelage (taches pales, quelques fils qui luisent)."""
    def d(f):
        r = f.rng
        for _ in range(max(0, int(n * f.w * f.h / 120.0 + r.random()))):
            cx, cy, rr = r.randrange(f.w), r.randrange(f.h), r.choice((1, 2, 2, 3))
            for y in range(cy - rr, cy + rr + 1):
                for x in range(cx - rr, cx + rr + 1):
                    if math.hypot(x - cx, y - cy) <= rr + 0.3 and r.random() < 0.8:
                        f.px(x, y, P_MYCELIUM[r.choice((2, 3, 3, 4))])
            if r.random() < 0.5:
                f.px(cx, cy, P_BIOLUM[4], glow=True)
    return d


def verrues(f):
    """Truffe : surface verruqueuse, petits polygones sombres cernes de clair (comme la peridie d'une truffe noire)."""
    r = f.rng
    for y in range(0, f.h, 2):
        for x in range((y // 2) % 2, f.w, 2):
            f.px(x, y, P_TRUFFE[r.choice((3, 4, 4))])
            if r.random() < 0.25:
                f.px(x, y, P_TRUFFE[5])
            if x + 1 < f.w:
                f.px(x + 1, y, P_TRUFFE[1])


def groin(f):
    """Bout du groin : disque rose aux deux narines sombres (face avant)."""
    if f.name != 'north':
        return
    cx = (f.w - 1) / 2
    for y in range(f.h):
        for x in range(f.w):
            if math.hypot((x - cx) / (f.w / 2), (y - (f.h - 1) / 2) / (f.h / 2)) > 1.0:
                f.px(x, y, P_GROIN[1])
    for dx in (-1.5, 1.5):
        for yy in (f.h // 2 - 1, f.h // 2):
            f.px(int(cx + dx + 0.5), yy, P_GROIN[0])


POIL = Mat(P_POIL, level=0.52, noise=0.18, scale=3, grad=0.35, up=0.2, down=-0.35, rim=0.1, decos=[poil, mousse_poil(0.3)])
POIL_SOMBRE = Mat(P_POIL, level=0.38, noise=0.2, scale=3, grad=0.3, up=0.15, down=-0.35, rim=0.1, decos=[poil])
GROIN = Mat(P_GROIN, level=0.55, noise=0.15, scale=1.5, grad=0.3, up=0.2, rim=0.12, speck=0.05, decos=[groin])
TRUFFE = Mat(P_TRUFFE, level=0.4, noise=0.25, scale=1.0, grad=0.4, up=0.3, rim=0.25, decos=[verrues])
DEFENSE = Mat(P_DEFENSE, level=0.6, noise=0.15, scale=(1, 2), grad=0.45, up=0.25, rim=0.12)
SOIE = Mat(P_SOIE, level=0.55, noise=0.15, scale=(1, 2), grad=0.6, up=0.3, rim=0.0, decos=[only(('up',), lambda f: [f.px(x, y, P_BIOLUM[4], glow=True) for y in range(f.h) for x in range(f.w)])])
SABOT = Mat(P_TRUFFE, level=0.45, noise=0.15, scale=1.0, grad=0.3, up=0.2, rim=0.15)


# ---------------------------------------------------------------------------------------------- Sporelin (vesse-de-loup)
P_PERIDIE = pal('#4d4335', '#73664f', '#9a8b6d', '#bfb08e', '#dcd0ae', '#eee6cc', '#faf6e6')       # peau creme de la vesse
P_PERIDIE_MUR = pal('#2c2117', '#473624', '#634b31', '#82653f', '#a0814f', '#bc9d66')       # sommet brunissant (mur)
P_GLEBE = pal('#1a1f0a', '#2f3812', '#4a581c', '#6b7d27', '#93a835', '#c4d95a')                    # chair a spores olive


def perles(n=1.0, mur=False):
    """Peridie perlee : petits aiguillons coniques (point clair, ombre dessous), plus gros et bruns vers le sommet."""
    def d(f):
        r = f.rng
        if f.name == 'down':
            return
        pal_ = P_PERIDIE_MUR if mur else P_PERIDIE
        for _ in range(max(1, int(n * f.w * f.h / 14.0))):
            x, y = r.randrange(f.w), r.randrange(f.h)
            f.px(x, y, pal_[r.choice((4, 5, 5))])
            if f.side and y + 1 < f.h:
                f.px(x, y + 1, pal_[1])
            elif not f.side and x + 1 < f.w:
                f.px(x + 1, y, pal_[1])
        for _ in range(max(0, int(n * f.w * f.h / 60.0 + r.random()))):            # gros aiguillons bruns, cernes de clair
            x, y = r.randrange(f.w), r.randrange(f.h)
            f.px(x, y, P_PERIDIE_MUR[2])
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                if r.random() < 0.6:
                    f.px(x + dx, y + dy, P_PERIDIE[5])
    return d


def craquelures(f):
    """Fines craquelures sombres sur la peau qui seche (quelques fissures qui luisent faiblement de la glebe)."""
    r = f.rng
    if f.name == 'down' or f.w * f.h < 20:
        return
    for _ in range(max(0, f.w * f.h // 200)):
        x, y = r.randrange(f.w), r.randrange(f.h)
        for _ in range(r.randint(3, 6)):
            f.px(x, y, P_PERIDIE[1])
            x += r.choice((-1, 0, 1))
            y += r.choice((0, 1)) if f.side else r.choice((-1, 1))
        if r.random() < 0.35:
            f.px(x, y, P_GLEBE[4], glow=True)


def ostiole(f):
    """Pore du sommet : bouche ronde dechiquetee, la glebe luisante au fond."""
    if f.name != 'up':
        return
    cx, cy = (f.w - 1) / 2, (f.h - 1) / 2
    for y in range(f.h):
        for x in range(f.w):
            q = math.hypot(x - cx, y - cy)
            if q < 1.2:
                f.px(x, y, P_GLEBE[5], glow=True)
            elif q < 2.0:
                f.px(x, y, P_GLEBE[3], glow=True)
            elif q < 2.9:
                f.px(x, y, P_PERIDIE_MUR[0])


PERIDIE = Mat(P_PERIDIE, level=0.64, noise=0.07, scale=3, grad=0.12, up=0.12, down=-0.3, rim=0.04, decos=[perles(0.5), craquelures])
PERIDIE_HAUT = Mat(P_PERIDIE, level=0.56, noise=0.08, scale=3, grad=0.1, up=0.15, down=-0.3, rim=0.04, decos=[perles(0.8, mur=True), craquelures])
PERIDIE_BAS = Mat(P_PERIDIE, level=0.5, noise=0.08, scale=(1, 3), grad=0.4, up=0.1, down=-0.4, rim=0.1, decos=[fibres, perles(0.25)])
OSTIOLE = Mat(P_PERIDIE_MUR, level=0.5, noise=0.15, scale=1, grad=0.0, up=0.1, decos=[ostiole, perles(0.6, mur=True)])
GLEBE = Mat(P_GLEBE, level=0.6, noise=0.3, scale=1, grad=0.2, glow=True)


# ---------------------------------------------------------------------------------------------- Filandre (araignee de mycelium)
P_FIL = pal('#2a2430', '#433b4c', '#655b70', '#8a8096', '#b0a8ba', '#d6d0de', '#f0ecf4')            # mycelium tisse, lilas pale
P_CHITINE = pal('#120e16', '#1f1926', '#2f2738', '#41384c', '#564c62', '#6d6279')                  # articulations, dessous


def soies_araignee(f):
    """Fines soies claires plantees de travers sur les pattes et le corps (texture duveteuse)."""
    r = f.rng
    if f.name == 'down':
        return
    for _ in range(max(1, f.w * f.h // 6)):
        x, y = r.randrange(f.w), r.randrange(f.h)
        f.px(x, y, P_FIL[r.choice((4, 5, 5, 6))])
        if f.side and y + 1 < f.h and r.random() < 0.5:
            f.px(x, y + 1, P_FIL[2])


def bandes_pattes(f):
    """Anneaux sombres aux articulations (bas de chaque segment)."""
    if not f.side:
        return
    for y in range(max(0, f.h - 2), f.h):
        for x in range(f.w):
            f.px(x, y, P_CHITINE[3])


def yeux_araignee(f):
    """Grappe de huit yeux verts luisants sur la face avant de la tete (deux gros, six petits)."""
    if f.name != 'north':
        return
    cx = f.w // 2
    for (dx, dy, big) in ((-2, 1, True), (1, 1, True), (-3, 0, False), (3, 0, False), (-1, 0, False), (0, 0, False), (-4, 2, False), (4, 2, False)):
        x, y = cx + dx, dy + 1
        f.px(x, y, P_BIOLUM[5], glow=True)
        if big:
            f.px(x + 1, y, P_BIOLUM[4], glow=True)
            f.px(x, y + 1, P_BIOLUM[4], glow=True)
            f.px(x + 1, y + 1, P_BIOLUM[3], glow=True)


def chevrons(f):
    """Dos de l'abdomen : chevrons sombres cernes de vert pale (le dessin d'une epeire), le long de l'axe avant-arriere."""
    if f.name != 'up' or f.w < 6:
        return
    cx = (f.w - 1) / 2
    for y0 in range(1, f.h - 1, 3):
        for x in range(f.w):
            dy = int(abs(x - cx) * 0.6)
            y = y0 + dy
            if 0 <= y < f.h and abs(x - cx) < f.w * 0.42:
                f.px(x, y, P_CHITINE[3])
                if y - 1 >= 0:
                    f.px(x, y - 1, P_BIOLUM[3] if abs(x - cx) < 1.5 else P_FIL[5], glow=abs(x - cx) < 1.5)


FIL = Mat(P_FIL, level=0.55, noise=0.15, scale=(1, 2), grad=0.25, up=0.2, down=-0.35, rim=0.08, decos=[soies_araignee, mycelium(0.5)])
FIL_PATTE = Mat(P_FIL, level=0.6, noise=0.12, scale=(1, 2), grad=0.35, up=0.2, down=-0.3, rim=0.0, decos=[soies_araignee, bandes_pattes])
ABDOMEN = Mat(P_FIL, level=0.55, noise=0.2, scale=2, grad=0.25, up=0.2, down=-0.35, rim=0.06, decos=[mycelium(1.4), veines(0.55), chevrons, soies_araignee])
CHITINE = Mat(P_CHITINE, level=0.5, noise=0.15, scale=1, grad=0.3, up=0.2, rim=0.1)
TETE_ARAIGNEE = Mat(P_FIL, level=0.45, noise=0.12, scale=1, grad=0.2, up=0.2, down=-0.3, rim=0.08, decos=[soies_araignee, yeux_araignee])
CROC = Mat(P_LAMELLE, level=0.55, noise=0.1, scale=1, grad=0.6, glow=False)


# ---------------------------------------------------------------------------------------------- Morillon (chaman morille)
P_MORILLE = pal('#1a0f08', '#2e1c10', '#4a2f1a', '#6b4626', '#8c6236', '#ad8150', '#cba06e', '#e2c08e')   # aretes ocre, alveoles brunes
P_ROBE = pal('#141009', '#231b11', '#352a1b', '#4a3b27', '#5f4c33', '#776141')                          # ecorce et mousse sechee
P_MOUSSE = pal('#14200c', '#22351a', '#344f25', '#486a30', '#5e863d')


def alveoles(f):
    """Chapeau de morille : alveoles allongees et irregulieres (fond tres sombre), aretes ocre plus claires, verticales dominantes."""
    r = f.rng
    for y in range(f.h):
        for x in range(f.w):
            f.px(x, y, P_MORILLE[r.choice((0, 1, 1, 2))])
    if f.name in ('up', 'down'):
        for _ in range(f.w * f.h // 5):
            f.px(r.randrange(f.w), r.randrange(f.h), P_MORILLE[r.choice((4, 5, 6))])
        return
    x = r.randrange(3)
    while x < f.w:
        for y in range(f.h):
            f.px(x, y, P_MORILLE[r.choice((5, 6, 6, 7))])
        y = r.randrange(2)
        while y < f.h:
            for xx in range(x + 1, min(f.w, x + 3)):
                f.px(xx, y, P_MORILLE[r.choice((4, 5, 6))])
            y += r.choice((2, 3, 3))
        x += r.choice((3, 3, 4))


def robe_mousse(f):
    """Robe d'ecorce : fibres verticales, plaques de mousse, ourlet effiloche."""
    r = f.rng
    if f.name == 'down':
        return
    for _ in range(max(1, f.w * f.h // 12)):
        x, y = r.randrange(f.w), r.randrange(f.h)
        for k in range(r.randint(2, 4)):
            f.px(x, y + k if f.side else y, P_ROBE[r.choice((1, 2, 4))])
    for _ in range(max(0, int(f.w * f.h / 90.0 + r.random()))):
        cx, cy, rr = r.randrange(f.w), r.randrange(f.h), r.choice((1, 2, 2))
        for y in range(cy - rr, cy + rr + 1):
            for x in range(cx - rr, cx + rr + 1):
                if math.hypot(x - cx, y - cy) <= rr + 0.3 and r.random() < 0.85:
                    f.px(x, y, P_MOUSSE[r.choice((1, 2, 3, 3, 4))])


def visage_creux(f):
    """Sous le chapeau : visage d'ombre, deux yeux verts qui luisent, barbe de mycelium."""
    if f.name != 'north':
        return
    for y in range(f.h):
        for x in range(f.w):
            f.px(x, y, P_CREUX[1] if y < f.h - 1 else P_CREUX[2])
    cx = f.w // 2
    for dx in (-2, 1):
        f.px(cx + dx, 1, P_BIOLUM[5], glow=True)
        f.px(cx + dx + 1, 1, P_BIOLUM[4], glow=True)
        f.px(cx + dx, 2, P_BIOLUM[3], glow=True)


MORILLE = Mat(P_MORILLE, level=0.55, noise=0.1, scale=1, grad=0.2, up=0.15, down=-0.4, rim=0.05, decos=[alveoles])
ROBE = Mat(P_ROBE, level=0.55, noise=0.15, scale=(1, 3), grad=0.3, up=0.15, down=-0.35, rim=0.1, decos=[robe_mousse, tatter(3, 7, 0.05)])
ROBE_HAUT = Mat(P_ROBE, level=0.6, noise=0.15, scale=(1, 3), grad=0.25, up=0.2, down=-0.3, rim=0.1, decos=[robe_mousse])
MOUSSE = Mat(P_MOUSSE, level=0.6, noise=0.3, scale=1, grad=0.2, up=0.25, rim=0.1)
VISAGE = Mat(P_CREUX, level=0.5, noise=0.1, grad=0.0, decos=[visage_creux])
BOIS_RACINE = Mat(P_RACINE, level=0.6, noise=0.25, scale=(1, 3), grad=0.3, up=0.2, rim=0.15, decos=[veines(0.25, (P_BIOLUM[2], P_BIOLUM[3]))])
BARBE_MAT = Mat(P_MYCELIUM, level=0.42, noise=0.25, scale=(1, 2), grad=0.5, rim=0.0)
