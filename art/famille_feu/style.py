# -*- coding: utf-8 -*-
"""Style commun de la famille de feu : basalte noir fendu de veines de magma incandescent, braises et cendres, flammes
vives (degrade rouge sombre -> orange -> jaune -> blanc), laiton bruni par la chaleur et obsidienne violacee. Tous les mobs
de la famille sont construits a l'echelle 2 (32 texels par bloc) et rendus a 0,5 (meme socle que la famille du desert)."""
import entity_kit as ek
from entity_kit import pal, Mat, stamp, cracks, blotches

P_BASALTE = pal('#0e0a09', '#1a1311', '#2a1f1a', '#3c2c24', '#523c30', '#6b4f3e', '#866652')
P_MAGMA = pal('#4a0802', '#8a1604', '#c83508', '#f06a12', '#ffa52a', '#ffd86a', '#fff6d6')
P_FLAMME = pal('#b52a06', '#e2500c', '#f9801a', '#ffb02e', '#ffd75e', '#fff2b0')
P_PEAU = pal('#22090a', '#3a0f0e', '#561714', '#72211a', '#8f2f20', '#ad4429', '#c95d35')
P_CENDRE = pal('#1d1a19', '#322d2a', '#4b443f', '#675e57', '#878075', '#aaa296')
P_LAITON = pal('#2f1d0a', '#563510', '#845516', '#b07d22', '#d6a838', '#f2d276', '#fff0b8')
P_OBSI = pal('#08060c', '#140e1c', '#22172e', '#352345', '#4c3263', '#6a4a86')
P_SOIE = pal('#2a050a', '#4a0a12', '#6e1219', '#951c1f', '#bb2f26')
P_PLUME = pal('#080607', '#110d0e', '#1b1517', '#271e20', '#352829', '#463436')

BASALTE = Mat(P_BASALTE, level=0.6, noise=0.32, scale=2.5, grad=0.25, up=0.15, down=-0.3, rim=0.15, speck=0.05,
              decos=[cracks(P_MAGMA[2:5], n=0.9, length=(3, 7), glow=True, core=P_MAGMA[5], side_only=True)])
BASALTE_PLEIN = Mat(P_BASALTE, level=0.66, noise=0.3, scale=2, grad=0.3, up=0.2, down=-0.3, rim=0.2, speck=0.05)
BASALTE_SOMBRE = Mat(P_BASALTE, level=0.3, noise=0.28, scale=2, grad=0.2, down=-0.3, speck=0.04)
MAGMA = Mat(P_MAGMA, level=0.6, noise=0.45, scale=1.5, grad=0.3, glow=True)
MAGMA_SOMBRE = Mat(P_MAGMA, level=0.35, noise=0.45, scale=1.5, grad=0.25, glow=True)
FLAMME = Mat(P_FLAMME, level=0.6, noise=0.4, scale=1.5, grad=0.5, up=0.2, down=-0.2, glow=True)
PEAU = Mat(P_PEAU, level=0.55, noise=0.16, scale=3, grad=0.35, up=0.15, down=-0.3, rim=0.15)
PEAU_SOMBRE = Mat(P_PEAU, level=0.35, noise=0.25, scale=2, grad=0.25, down=-0.3)
CENDRE = Mat(P_CENDRE, level=0.5, noise=0.35, scale=2, grad=0.2, speck=0.06)
LAITON = Mat(P_LAITON, level=0.55, noise=0.22, scale=2, grad=0.35, up=0.25, rim=0.25, speck=0.04)
LAITON_SOMBRE = Mat(P_LAITON, level=0.35, noise=0.22, scale=2, grad=0.3, rim=0.2)
OBSI = Mat(P_OBSI, level=0.5, noise=0.25, scale=1.5, grad=0.4, up=0.25, rim=0.3)
SOIE = Mat(P_SOIE, level=0.55, noise=0.2, scale=(1, 3), grad=0.3, speck=0.03)
PLUME = Mat(P_PLUME, level=0.55, noise=0.3, scale=(1, 2), grad=0.3, up=0.2, rim=0.15, speck=0.04)

C = {'K': (8, 5, 4), 'k': P_BASALTE[1], 'W': P_MAGMA[6], 'Y': P_MAGMA[5], 'y': P_MAGMA[4], 'o': P_MAGMA[3], 'r': P_MAGMA[2],
     'R': P_MAGMA[1], 'B': P_LAITON[5], 'b': P_LAITON[3], 'n': P_LAITON[1], 'P': P_PEAU[5], 'p': P_PEAU[2], 'v': P_OBSI[4],
     'V': P_OBSI[2], 'c': P_CENDRE[3], 's': P_SOIE[3]}
GLOW = 'WYyor'


def eyes(w=2, gap=2, dy=1, h=1, brow=True):
    """Deux yeux incandescents (coeur blanc, bord orange), sourcils de basalte au-dessus."""
    rows = []
    if brow:
        rows.append('K' * (w + 1) + '.' * max(0, gap - 2) + 'K' * (w + 1) if gap >= 2 else 'K' * (2 * w + gap))
    eye = 'W' * (w - 1) + 'y' if w > 1 else 'Y'
    rows += [eye + '.' * gap + eye[::-1]] * h
    width = max(len(r) for r in rows)
    rows = [r.center(width, '.') for r in rows]
    return stamp(rows, C, glow=GLOW, ay='t', dy=dy)


def veins(n=1.2, length=(3, 8)):
    """Veines de magma (cracks lumineux) sur toutes les faces laterales."""
    return cracks(P_MAGMA[2:5], n=n, length=length, glow=True, core=P_MAGMA[5], side_only=True)


def ember_tip(f):
    """Bout incandescent (griffes, cornes, pointes) : dessus blanc-jaune, haut des cotes orange."""
    if f.name in ('up', 'down'):
        for x in range(f.w):
            for y in range(f.h):
                f.px(x, y, P_MAGMA[5], glow=True)
    elif f.side:
        for y in range(min(3, f.h)):
            for x in range(f.w):
                f.px(x, y, P_MAGMA[4] if y else P_MAGMA[5], glow=True)


def flame_grad(f):
    """Flamme : degrade vertical du rouge sombre (bas) au jaune pale (haut), flammeches dechiquetees en haut."""
    if not f.side:
        for x in range(f.w):
            for y in range(f.h):
                f.px(x, y, P_FLAMME[4 if f.name == 'up' else 1], glow=True)
        return
    n = len(P_FLAMME)
    for y in range(f.h):
        k = 1.0 - y / max(1, f.h - 1)
        for x in range(f.w):
            j = k + 0.18 * (((x * 7 + y * 3) % 5) / 4.0 - 0.5)
            f.px(x, y, P_FLAMME[max(0, min(n - 1, int(j * n)))], glow=True)


def ember_edge(f):
    """Liseret de braise sur le bord bas (plumes, ecailles, pans) : la chaleur rougeoie aux pointes."""
    if not f.side or f.h < 2:
        return
    for x in range(f.w):
        f.px(x, f.h - 1, P_MAGMA[3] if x % 2 else P_MAGMA[2], glow=True)
        if x % 3 == 1 and f.h > 3:
            f.px(x, f.h - 2, P_MAGMA[2], glow=True)


def scales(every=3, dark=None):
    """Ecailles en quinconce : petits arcs sombres reguliers."""
    dk = dark or P_BASALTE[1]

    def d(f):
        if f.w < 3 or f.h < 3:
            return
        for y in range(0, f.h, every):
            off = (y // every) % 2 * (every // 2 + 1)
            for x in range(off, f.w, every + 1):
                f.px(x, y, dk)
                f.px(x + 1, y + 1 if y + 1 < f.h else y, dk)
    return d


def feathers(every=2):
    """Rangees de plumes : bandes sombres verticales separees de reflets, pointes de braise en bas."""
    def d(f):
        if not f.side:
            return
        for x in range(f.w):
            if x % every == 0:
                for y in range(f.h):
                    f.px(x, y, P_PLUME[0])
            elif x % (every * 3) == 1:
                for y in range(0, f.h, 2):
                    f.px(x, y, P_PLUME[4])
        ember_edge(f)
    return d


def brass_band(f):
    """Bande de laiton gravee (bracelets, colliers, ceinture) : liseres clairs, gemmes de magma."""
    if not f.side:
        return
    for x in range(f.w):
        f.px(x, 0, P_LAITON[5])
        f.px(x, f.h - 1, P_LAITON[1])
        if f.h >= 3 and x % 4 == 1:
            f.px(x, f.h // 2, P_MAGMA[4], glow=True)
            if x + 1 < f.w:
                f.px(x + 1, f.h // 2, P_MAGMA[2], glow=True)


def runes(f):
    """Tatouages de runes incandescentes (lignes et chevrons) sur la peau."""
    if not f.side or f.w < 4 or f.h < 4:
        return
    for y in range(2, f.h - 1, 5):
        for x in range(1, f.w - 1):
            if (x + y) % 7 in (0, 1, 2) and (x + 2 * y) % 11:
                f.px(x, y, P_MAGMA[2], glow=True)
        cx = f.w // 2
        if y + 1 < f.h - 1:
            f.px(cx, y + 1, P_MAGMA[4], glow=True)
