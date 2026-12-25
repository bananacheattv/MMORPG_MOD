# -*- coding: utf-8 -*-
"""Style commun de la famille des gobelins : peau vert olive tachetee, cuir cousu, fer rouille cabosse, os et crocs,
peintures de guerre rouges, yeux jaunes lumineux. Chaque gobelin a en plus une couleur d'effet propre (lumineuse)
qui signe ses attaques. Tous sont construits a l'echelle 2 (32 texels par bloc) ; le rendu choisit la taille finale."""
import entity_kit as ek
from entity_kit import pal, Mat, stamp, rivets, border, scratches, blotches

P_PEAU = pal('#2c3d17', '#3a5020', '#4a6428', '#5b7831', '#6e8c3b', '#86a64a')
P_PEAU_PALE = pal('#5b6a2c', '#718237', '#889a45', '#a1b257')
P_CUIR = pal('#24160d', '#331f12', '#462c19', '#5a3a22', '#70492b', '#875a35')
P_FER = pal('#26272b', '#35373c', '#46494f', '#595d64', '#71757d', '#8f939b')
P_OS = pal('#7d725a', '#a09479', '#c2b796', '#e0d8bc', '#f2ecd6')
P_TISSU = pal('#3a1512', '#521d17', '#6b271d', '#843325', '#9c4430')
P_BOIS = pal('#2a1a0e', '#3c2614', '#51341c', '#674426', '#7e5631')
P_YEUX = pal('#8a5a06', '#c98c10', '#f2c42a', '#fff08a')
ROUILLE = [(104, 58, 30), (128, 74, 38), (86, 48, 28)]
ROUGE_GUERRE = (150, 28, 24)
K = (16, 13, 11)

PEAU = Mat(P_PEAU, level=0.52, noise=0.34, scale=2.5, grad=0.22, rim=0.1,
           decos=[blotches(1.0, [P_PEAU[1], P_PEAU[4]], (0.5, 1.1))])
PEAU_SOMBRE = Mat(P_PEAU, level=0.34, noise=0.25, scale=2.5, grad=0.2)
CUIR = Mat(P_CUIR, level=0.5, noise=0.3, scale=(4, 1.5), grad=0.15, rim=0.15, decos=[scratches(1, P_CUIR[5])])
CUIR_SOMBRE = Mat(P_CUIR, level=0.32, noise=0.25, scale=(3, 1.5), grad=0.1)
FER = Mat(P_FER, level=0.5, noise=0.25, scale=3, rim=0.22,
          decos=[scratches(2, P_FER[5]), blotches(1.0, ROUILLE, (0.5, 1.4), sides_only=True)])
FER_ROUILLE = Mat(P_FER, level=0.42, noise=0.3, scale=2.5, rim=0.18,
                  decos=[scratches(1, P_FER[4]), blotches(2.0, ROUILLE, (0.6, 1.6))])
OS = Mat(P_OS, level=0.6, noise=0.22, scale=2, grad=0.35, up=0.2)
TISSU = Mat(P_TISSU, level=0.5, noise=0.3, scale=(1.5, 3), grad=0.15)
BOIS = Mat(P_BOIS, level=0.52, noise=0.35, scale=(1, 4), grad=0.12, rim=0.1)


def glow_mat(palette, level=0.6):
    """Matiere lumineuse (couleur d'effet du gobelin)."""
    return Mat(palette, level=level, noise=0.3, scale=1.5, grad=0.35, up=0.3, rim=0.15, glow=True)


def face(war=ROUGE_GUERRE, eye=P_YEUX):
    """Visage : arcades sombres, yeux jaunes lumineux en amande, peinture de guerre sous les yeux, narines."""
    return stamp([
        '............',
        '.dd......dd.',
        '..ddd..ddd..',
        '.YYyK..KyYY.',
        '..yy....yy..',
        '.r.r....r.r.',
        '.r.r....r.r.',
    ], {'d': P_PEAU[0], 'Y': eye[3], 'y': eye[2], 'K': K, 'r': war}, glow='Yy', ay='t', dy=2)


def mouth_teeth(f):
    """Machoire : levre sombre, rangee de dents pointues jaunies."""
    if f.name != 'north':
        return
    for x in range(f.w):
        f.px(x, 0, K)
        if 0 < x < f.w - 1 and x % 2 == 1:
            f.px(x, 1, P_OS[2])
    if f.h > 2:
        for x in range(1, f.w - 1, 3):
            f.px(x, 2, P_PEAU[1])


def ear_inner(f):
    if f.name in ('north', 'south') and f.h >= 3:
        for y in range(1, f.h - 1):
            for x in range(f.w):
                f.px(x, y, (170, 106, 86) if y < f.h - 2 else (138, 82, 70))


def stitches(f):
    """Coutures en croix sur le cuir."""
    if not f.side:
        return
    y = f.h // 2
    for x in range(1, f.w - 1, 3):
        f.px(x, y - 1, P_CUIR[5])
        f.px(x + 1, y, P_CUIR[5])
        f.px(x, y + 1, P_CUIR[5])


def wraps(f):
    """Bandes de tissu enroulees (poignees, avant-bras)."""
    if not f.side:
        return
    for y in range(f.h):
        if y % 3 == 0:
            for x in range(f.w):
                f.px(x, y, P_CUIR[1])
        elif y % 3 == 1:
            for x in range(f.w):
                if (x + y) % 4 == 0:
                    f.px(x, y, P_CUIR[4])


def warpaint(color=ROUGE_GUERRE):
    """Trois griffures de peinture de guerre en diagonale."""
    def d(f):
        if f.name not in ('north', 'south'):
            return
        for k in range(3):
            x0 = 1 + k * 2
            for i in range(min(f.h - 1, 4)):
                f.px(x0 + i // 2, 1 + i, color)
    return d


def teeth_band(f):
    """Collier de crocs."""
    if not f.side:
        return
    for x in range(f.w):
        f.px(x, 0, P_CUIR[1])
        if x % 2 == 0 and f.h > 1:
            f.px(x, 1, P_OS[3])
            if f.h > 2:
                f.px(x, 2, P_OS[1])


__all__ = ['ek', 'pal', 'Mat', 'stamp', 'rivets', 'border', 'scratches', 'blotches', 'P_PEAU', 'P_PEAU_PALE', 'P_CUIR', 'P_FER',
           'P_OS', 'P_TISSU', 'P_BOIS', 'P_YEUX', 'ROUILLE', 'ROUGE_GUERRE', 'K', 'PEAU', 'PEAU_SOMBRE', 'CUIR', 'CUIR_SOMBRE', 'FER',
           'FER_ROUILLE', 'OS', 'TISSU', 'BOIS', 'glow_mat', 'face', 'mouth_teeth', 'ear_inner', 'stitches', 'wraps', 'warpaint',
           'teeth_band']
