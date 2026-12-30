# -*- coding: utf-8 -*-
"""Style des mobs de la Mine d'Amethyste : la meme pierre que Geodrax (roche sombre en strates, geodes fendues sur une
lueur violette), plus ce que les mineurs ont laisse derriere eux : fer forge noirci, bois d'etai fendu, corde, toile de sac,
lampes a huile. Les mobs sont construits a l'echelle 2 (32 texels par bloc) et rendus a 0,5."""
import math

import entity_kit as ek
from entity_kit import pal, Mat, stamp, cracks, blotches, scratches, rivets

P_ROCHE = pal('#1c1719', '#2b2426', '#3c3335', '#504547', '#685b5b', '#857775', '#a39490')
P_AME = pal('#250b45', '#431a72', '#6a2aa8', '#9150d6', '#ba84f2', '#e8cbff')
P_QUARTZ = pal('#4f4266', '#7d6e9c', '#a99bc8', '#d2c8ea', '#f3eeff')
P_CALCITE = pal('#2c2040', '#56447a', '#8c78b8', '#c4b4e6', '#f6eeff')
P_CREUX = pal('#050308', '#0c0812', '#16101e')
P_FER = pal('#121214', '#1f2023', '#2f3135', '#45484d', '#5f6369', '#82878c', '#aeb2b5')
P_ROUILLE = pal('#2a140c', '#4a2412', '#6e3818', '#8f5122', '#b06d33')
P_BOIS = pal('#1e130b', '#2f1e11', '#432c18', '#5a3d22', '#73512e', '#8f6a40')
P_CORDE = pal('#2e2416', '#4a3b24', '#695536', '#89724b', '#a89064')
P_TOILE = pal('#1f1a14', '#332b21', '#4a3f30', '#625442', '#7b6b55')
P_FLAMME = pal('#5c1f7a', '#8a3ab8', '#b56ae6', '#d8a6ff', '#f4e4ff')


def strata(every=5):
    """Strates de la roche : lignes horizontales sombres irregulieres, eclats de quartz pris dans la pierre."""
    def d(f):
        if not f.side or f.h < every:
            return
        for y0 in range(every - 1, f.h, every):
            for x in range(f.w):
                y = y0 + (1 if (x * 7 + y0) % 11 < 3 else 0)
                f.px(x, y, P_ROCHE[0])
                if (x * 13 + y0 * 3) % 17 == 0:
                    f.px(x, y - 1, P_QUARTZ[2])
    return d


def geode_cracks(n=0.9):
    """Fissures d'ou perce la lueur de l'amethyste."""
    return cracks(P_AME[2:4], n=n, length=(3, 8), glow=True, core=P_AME[4], side_only=True)


def facets(f):
    """Prisme d'amethyste : arete claire a gauche, arete sombre a droite, lueur qui monte de la base vers la pointe."""
    if not f.side:
        for y in range(f.h):
            for x in range(f.w):
                f.px(x, y, P_AME[5] if (x + y) % 3 else P_AME[4], glow=True)
        return
    for y in range(f.h):
        t = y / max(1, f.h - 1)
        for x in range(f.w):
            if x == 0:
                c, g = P_AME[5] if t < 0.5 else P_AME[4], t < 0.6
            elif x == f.w - 1 and f.w > 2:
                c, g = P_AME[1], False
            else:
                k = 4 if t < 0.25 else 3 if t < 0.6 else 2
                if (x + y * 2) % 9 == 0:
                    k = min(5, k + 1)
                c, g = P_AME[k], t < 0.35 or (x + y) % 7 == 0
            f.px(x, y, c, glow=g)


def grain(f):
    """Bois d'etai : fil du bois (lignes verticales sombres irregulieres), noeuds, bout coupe a cernes."""
    if not f.side:
        cx, cy = (f.w - 1) / 2, (f.h - 1) / 2
        for y in range(f.h):
            for x in range(f.w):
                r = math.hypot(x - cx, y - cy)
                if int(r) % 2 == 0:
                    f.px(x, y, P_BOIS[2])
        return
    for x in range(f.w):
        if (x * 5) % 7 == 1:
            for y in range(f.h):
                if (y + x) % 9 != 0:
                    f.px(x, y, P_BOIS[1])
    if f.w * f.h > 30:
        nx, ny = f.rng.randrange(f.w), f.rng.randrange(f.h)
        f.px(nx, ny, P_BOIS[0])
        f.px(nx + 1, ny, P_BOIS[1])


def iron_edge(f):
    """Fer forge : tranchant / arete clair en haut, bord bas sombre, coups de marteau."""
    if not f.side:
        return
    for x in range(f.w):
        f.px(x, 0, P_FER[6])
        if f.h > 2:
            f.px(x, f.h - 1, P_FER[1])
    for _ in range(max(1, f.w * f.h // 18)):
        x, y = f.rng.randrange(f.w), f.rng.randrange(max(1, f.h))
        f.px(x, y, P_FER[2])


def rope(f):
    """Corde : torons en diagonale."""
    if not f.side:
        return
    for y in range(f.h):
        for x in range(f.w):
            if (x + y) % 3 == 0:
                f.px(x, y, P_CORDE[1])
            elif (x + y) % 3 == 1:
                f.px(x, y, P_CORDE[3])


def sack(f):
    """Toile de sac : trame, coutures, taches."""
    for y in range(f.h):
        for x in range(f.w):
            if (x % 2 == 0) ^ (y % 2 == 0) and (x * 3 + y) % 5 == 0:
                f.px(x, y, P_TOILE[1])
    if f.side and f.h > 3:
        for x in range(0, f.w, 2):
            f.px(x, 1, P_CORDE[2])


def glow_tip(f):
    """Pointe de cristal : sommet blanc-mauve lumineux."""
    if f.name in ('up', 'down'):
        for x in range(f.w):
            for y in range(f.h):
                f.px(x, y, P_AME[5], glow=True)
    elif f.side:
        for y in range(min(2, f.h)):
            for x in range(f.w):
                f.px(x, y, P_AME[5] if y == 0 else P_AME[4], glow=True)


def lamp_glass(f):
    """Verre de lampe : flamme d'amethyste au coeur (les mineurs brulaient de la poudre de geode), montants de fer."""
    cx = (f.w - 1) / 2
    for y in range(f.h):
        for x in range(f.w):
            if f.side and (x == 0 or x == f.w - 1):
                f.px(x, y, P_FER[2])
                continue
            d = abs(x - cx) / max(1.0, cx) + abs(y - f.h * 0.55) / max(1.0, f.h * 0.6)
            c = P_FLAMME[4] if d < 0.45 else P_FLAMME[3] if d < 0.8 else P_FLAMME[2] if d < 1.15 else P_FLAMME[1]
            f.px(x, y, c, glow=True)


ROCHE = Mat(P_ROCHE, level=0.5, noise=0.32, scale=2.5, grad=0.25, up=0.2, down=-0.35, rim=0.16, speck=0.05, decos=[strata(6)])
ROCHE_FENDUE = Mat(P_ROCHE, level=0.48, noise=0.32, scale=2.5, grad=0.25, up=0.2, down=-0.35, rim=0.16, speck=0.05,
                   decos=[strata(6), geode_cracks(0.8)])
ROCHE_SOMBRE = Mat(P_ROCHE, level=0.3, noise=0.28, scale=2.0, grad=0.2, down=-0.3, rim=0.12, speck=0.04)
ROCHE_CLAIRE = Mat(P_ROCHE, level=0.66, noise=0.3, scale=2.0, grad=0.2, up=0.15, rim=0.1, speck=0.05)
AME = Mat(P_AME, level=0.55, noise=0.25, scale=1.5, grad=0.4, up=0.3, rim=0.2, decos=[facets])
AME_SOMBRE = Mat(P_AME, level=0.35, noise=0.25, scale=1.5, grad=0.35, up=0.3, rim=0.2)
QUARTZ = Mat(P_QUARTZ, level=0.6, noise=0.2, scale=1.5, grad=0.35, up=0.25, rim=0.2)
CALCITE = Mat(P_CALCITE, level=0.55, noise=0.3, scale=1.5, grad=0.3, up=0.2, rim=0.15)
CREUX = Mat(P_CREUX, level=0.5, noise=0.2, grad=0.0, up=0.0, down=0.0)
FER = Mat(P_FER, level=0.5, noise=0.22, scale=2, grad=0.35, up=0.25, rim=0.22, speck=0.05, decos=[iron_edge])
FER_SOMBRE = Mat(P_FER, level=0.3, noise=0.22, scale=2, grad=0.3, rim=0.18, speck=0.04,
                 decos=[blotches(1.2, P_ROUILLE[1:4], rad=(0.8, 1.6), sides_only=True)])
ROUILLE = Mat(P_ROUILLE, level=0.5, noise=0.35, scale=1.5, grad=0.3, speck=0.08)
BOIS = Mat(P_BOIS, level=0.55, noise=0.25, scale=(1, 4), grad=0.3, up=0.15, rim=0.15, decos=[grain])
BOIS_SOMBRE = Mat(P_BOIS, level=0.35, noise=0.25, scale=(1, 4), grad=0.25, rim=0.12, decos=[grain])
CORDE = Mat(P_CORDE, level=0.55, noise=0.2, scale=1, grad=0.2, decos=[rope])
TOILE = Mat(P_TOILE, level=0.55, noise=0.3, scale=2, grad=0.3, up=0.1, rim=0.1, decos=[sack])
FLAMME = Mat(P_FLAMME, level=0.7, noise=0.2, scale=1, grad=0.3, glow=True, decos=[lamp_glass])

C = {'K': (6, 4, 9), 'k': P_CREUX[1], 'A': P_AME[5], 'a': P_AME[4], 'm': P_AME[3], 'M': P_AME[2], 'q': P_QUARTZ[4], 'Q': P_QUARTZ[2],
     'r': P_ROCHE[4], 'R': P_ROCHE[1], 'f': P_FER[5], 'F': P_FER[2], 'w': P_FLAMME[4], 'W': P_FLAMME[3], 'b': P_BOIS[1]}
GLOW = 'AamwW'


# ------------------------------------------------------------------------------------------------ Cristalope

def tergite(f):
    """Plaque de carapace en cristal de calcite : facettes en long (aretes claires), bord avant ombre, eclats lumineux, et
    au bord arriere une ligne d'amethyste qui luit (la lumiere de la geode passe entre les plaques)."""
    if f.name == 'up':
        for y in range(f.h):
            for x in range(f.w):
                if x % 4 == 1:
                    f.px(x, y, P_CALCITE[4] if (x + y) % 5 else P_CALCITE[3])
                elif x % 4 == 3:
                    f.px(x, y, P_CALCITE[1])
        for x in range(f.w):
            f.px(x, f.h - 1, P_CALCITE[1])
            if (x * 7) % 5 < 2:
                f.px(x, 0, P_AME[4], glow=True)
    elif f.side and f.h >= 2:
        for x in range(f.w):
            f.px(x, 0, P_CALCITE[3])
            f.px(x, f.h - 1, P_CALCITE[0])
    if f.w * f.h > 12:
        for _ in range(max(1, f.w * f.h // 40)):
            f.px(f.rng.randrange(f.w), f.rng.randrange(f.h), P_CALCITE[4], glow=f.rng.random() < 0.4)


def seam(f):
    """Liseré lumineux : la geode luit sous les plaques."""
    for y in range(f.h):
        for x in range(f.w):
            f.px(x, y, P_AME[4] if (x + y) % 3 else P_AME[5], glow=True)


def chitin_joint(f):
    """Articulation des pattes : anneaux sombres."""
    if not f.side:
        return
    for y in range(0, f.h, 3):
        for x in range(f.w):
            f.px(x, y, P_QUARTZ[0])


CARAPACE = Mat(P_CALCITE, level=0.52, noise=0.25, scale=2.0, grad=0.3, up=0.12, rim=0.1, speck=0.03, decos=[tergite])
CARAPACE_SOMBRE = Mat(P_CALCITE, level=0.34, noise=0.25, scale=2.0, grad=0.3, up=0.1, rim=0.08, speck=0.03, decos=[tergite])
PLEURE = Mat(P_ROCHE, level=0.42, noise=0.3, scale=2.0, grad=0.3, up=0.15, down=-0.4, rim=0.14, speck=0.04, decos=[geode_cracks(0.5)])
VENTRE = Mat(P_ROCHE, level=0.22, noise=0.25, scale=2.0, grad=0.1, up=0.0, down=-0.1, rim=0.08)
LISERE = Mat(P_AME, level=0.8, noise=0.1, glow=True, decos=[seam])
PATTE = Mat(P_QUARTZ, level=0.42, noise=0.2, scale=1.0, grad=0.35, up=0.2, rim=0.12, decos=[chitin_joint])
PATTE_BOUT = Mat(P_QUARTZ, level=0.7, noise=0.15, scale=1.0, grad=0.3, up=0.2, rim=0.1)
OEIL = Mat(P_CREUX, level=0.5, noise=0.1, grad=0.0, up=0.0, down=0.0,
           decos=[stamp(['A.', '..'], C, glow=GLOW, ax='l', ay='t')])


# ------------------------------------------------------------------------------------------------ Drusier

def eyes8(f):
    """Huit yeux d'araignee : deux gros au centre, six petits en arc, tous luisants."""
    if f.name != 'north':
        return
    cx = f.w // 2
    pts = [(cx - 2, 2, 2), (cx + 1, 2, 2), (cx - 4, 1, 1), (cx + 4, 1, 1), (cx - 5, 3, 1), (cx + 5, 3, 1), (cx - 3, 0, 1), (cx + 3, 0, 1)]
    for x, y, s in pts:
        for dx in range(s):
            for dy in range(s):
                f.px(x + dx, y + dy, P_AME[5] if (dx + dy) == 0 else P_AME[4], glow=True)


def geode_inside(f):
    """Fond de geode : cristaux serres vus d'en haut, lueur qui monte du centre."""
    cx, cy = (f.w - 1) / 2, (f.h - 1) / 2
    for y in range(f.h):
        for x in range(f.w):
            d = math.hypot((x - cx) / max(1, cx), (y - cy) / max(1, cy))
            k = 5 if d < 0.25 else 4 if d < 0.5 else 3 if d < 0.8 else 2
            if (x * 3 + y * 5) % 7 == 0:
                k = max(1, k - 2)
            f.px(x, y, P_AME[k], glow=k >= 3)


def geode_rim(f):
    """Tranche de la coque : bande de calcite claire puis quartz, comme une geode sciee."""
    if not f.side:
        return
    for x in range(f.w):
        f.px(x, 0, P_CALCITE[4], glow=True)
        if f.h > 1:
            f.px(x, 1, P_QUARTZ[3])


COQUE = Mat(P_ROCHE, level=0.45, noise=0.36, scale=2.0, grad=0.25, up=0.2, down=-0.35, rim=0.14, speck=0.07, decos=[geode_cracks(0.7)])
COQUE_BORD = Mat(P_ROCHE, level=0.45, noise=0.36, scale=2.0, grad=0.25, up=0.2, down=-0.35, rim=0.14, speck=0.07, decos=[geode_rim])
GEODE = Mat(P_AME, level=0.6, noise=0.2, glow=True, decos=[geode_inside])
TETE_ARAIGNEE = Mat(P_ROCHE, level=0.32, noise=0.28, scale=2.0, grad=0.2, down=-0.3, rim=0.12, speck=0.04, decos=[eyes8])
PATTE_ROCHE = Mat(P_ROCHE, level=0.4, noise=0.3, scale=1.5, grad=0.3, up=0.2, rim=0.12, speck=0.04, decos=[strata(4)])


# ------------------------------------------------------------------------------------------------ Lanterneux

def pane(f):
    """Vitre de lanterne : la flamme d'amethyste au centre (qui eclaire le verre), croisillon de fer, coins sombres."""
    lamp_glass(f)
    if not f.side or f.w < 6:
        return
    cx, cy = f.w // 2, f.h // 2
    for y in range(f.h):
        f.px(cx, y, P_FER[2])
    for x in range(f.w):
        f.px(x, cy - 3, P_FER[2])
    for x, y in ((0, 0), (f.w - 1, 0), (0, f.h - 1), (f.w - 1, f.h - 1)):
        f.px(x, y, P_FER[1])


def ghost_face(rows):
    """Visage du spectre : tout est transparent sauf le motif (yeux, bouche) qui luit."""
    def d(f):
        for y in range(f.h):
            for x in range(f.w):
                f.clear(x, y)
        if f.name != 'north':
            return
        x0, y0 = (f.w - len(rows[0])) // 2, (f.h - len(rows)) // 2
        for j, row in enumerate(rows):
            for i, ch in enumerate(row):
                if ch in C:
                    f.px(x0 + i, y0 + j, C[ch], glow=ch in GLOW)
    return d


def wisp(f):
    """Ectoplasme : volutes plus claires qui montent, bords dechiquetes (trous transparents), points lumineux."""
    for y in range(f.h):
        for x in range(f.w):
            if (x * 7 + y * 3) % 11 == 0:
                f.px(x, y, P_FLAMME[4], glow=True)
            elif (x + y * 2) % 5 == 0:
                f.px(x, y, P_FLAMME[3], glow=True)
    if f.side and f.h >= 3:
        for x in range(f.w):
            if f.rng.random() < 0.3:
                f.clear(x, f.h - 1)


VITRE = Mat(P_FLAMME, level=0.7, noise=0.15, scale=1, grad=0.3, glow=True, decos=[pane])
ECTO = Mat(P_FLAMME, level=0.45, noise=0.35, scale=1.5, grad=0.35, up=0.2, rim=0.1, decos=[wisp])


# ------------------------------------------------------------------------------------------------ Chauvelame

P_FOURRURE = pal('#120e17', '#1d1724', '#2a2134', '#3a2e48', '#4d3e5e', '#655279', '#80709a')
P_MEMBRANE = pal('#140a17', '#211025', '#311834', '#432246', '#572e5a', '#6e3d70')


def fur(f):
    """Fourrure : courtes meches sombres et claires dans le sens du poil (vers l'arriere et le bas), pointes d'amethyste."""
    for y in range(f.h):
        for x in range(f.w):
            r = f.rng.random()
            if r < 0.12:
                f.px(x, y, P_FOURRURE[1])
                f.px(x, y + 1, P_FOURRURE[1])
            elif r < 0.2:
                f.px(x, y, P_FOURRURE[5])
            elif r < 0.215:
                f.px(x, y, P_AME[3])


def membrane(shape):
    """Membrane d'aile (plaque d'un texel d'epaisseur) : tout texel hors du contour shape(|x|, z) est transparent (bord
    festonne entre les doigts) ; nervures plus claires qui partent du poignet, bord de fuite plus sombre, quelques
    grains d'amethyste pris dans la peau qui luisent. Les tranches sont transparentes."""
    def d(f):
        if f.side:
            for y in range(f.h):
                for x in range(f.w):
                    f.clear(x, y)
            return
        for j in range(f.h):
            for i in range(f.w):
                x, _, z = f.world(i, f.h - 1 - j if f.name == 'up' else j)   # Face.world inverse les lignes de 'up'
                ax = abs(x)
                inside, edge = shape(ax, z)
                if not inside:
                    f.clear(i, j)
                    continue
                if edge < 1.0:
                    f.px(i, j, P_MEMBRANE[0])
                elif edge < 2.0:
                    f.px(i, j, P_MEMBRANE[1])
                ang = math.atan2(z + 2.0, ax - 22.0)
                if ax > 22 and abs((ang * 6.0) % 1.0 - 0.5) < 0.06:
                    f.px(i, j, P_MEMBRANE[5])
                elif ax <= 22 and abs(((z + 2.0) * 0.45) % 1.0 - 0.5) < 0.05 and edge > 1.5:
                    f.px(i, j, P_MEMBRANE[4])
                if f.rng.random() < 0.012 and edge > 1.5:
                    f.px(i, j, P_AME[4], glow=True)
    return d


def ear_inside(f):
    """Oreille : pavillon interieur luisant (degrade d'amethyste du bas vers la pointe), bord de fourrure."""
    if f.name not in ('north', 'south'):
        return
    for y in range(f.h):
        for x in range(f.w):
            if 0 < x < f.w - 1 and y > 0:
                k = 5 if y < f.h * 0.3 else 4 if y < f.h * 0.65 else 3
                f.px(x, y, P_AME[k] if f.name == 'north' else P_FOURRURE[3], glow=f.name == 'north')


FOURRURE = Mat(P_FOURRURE, level=0.45, noise=0.28, scale=(1.5, 2.5), grad=0.3, up=0.15, down=-0.3, rim=0.12, decos=[fur])
FOURRURE_CLAIRE = Mat(P_FOURRURE, level=0.68, noise=0.3, scale=(1.5, 2.5), grad=0.25, up=0.15, down=-0.2, rim=0.1, decos=[fur])
PEAU = Mat(P_MEMBRANE, level=0.55, noise=0.2, scale=1.5, grad=0.3, up=0.2, rim=0.12)
OREILLE = Mat(P_FOURRURE, level=0.45, noise=0.2, scale=1.5, grad=0.2, rim=0.1, decos=[ear_inside])
CROC = Mat(P_QUARTZ, level=0.8, noise=0.1, grad=0.3, up=0.2)
TETE_CHAUVE = Mat(P_FOURRURE, level=0.45, noise=0.25, scale=(1.5, 2.0), grad=0.3, up=0.15, down=-0.3, rim=0.12, decos=[fur])
