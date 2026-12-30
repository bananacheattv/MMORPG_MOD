# -*- coding: utf-8 -*-
"""Textures VFX du Grand Cadran (Tour de l'Horloge) : laiton, ambre de la chaudiere, email ivoire, bleu du temps fige.
Additives pre-multipliees par l'alpha (save_add) ; translucides (save) pour le cadran au sol et les aiguilles couchees."""
import math
import os

import numpy as np
from PIL import Image, ImageDraw, ImageFont

from textures_commun import ent_dir, oeuf, planche
from textures_invictus import _polar, _blur, _rgba, _noise, _drops, _ssw

BRASS = (232, 186, 90)
AMBER = (255, 160, 60)
PALE = (255, 240, 200)
TIME = (150, 210, 255)
IVORY = (246, 238, 214)
D = ent_dir('cadran')


def save_add(a, name):
    a = a.astype(np.float32).copy()
    a[..., :3] *= a[..., 3:4] / 255.0
    Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), 'RGBA').save(os.path.join(D, name))


def save(a, name):
    Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), 'RGBA').save(os.path.join(D, name))


def _font(size):
    for name in ('DejaVuSerif-Bold.ttf', 'DejaVuSans-Bold.ttf'):
        try:
            return ImageFont.truetype(name, size)
        except OSError:
            continue
    return ImageFont.load_default()


ROMAN = ['XII', 'I', 'II', 'III', 'IV', 'V', 'VI', 'VII', 'VIII', 'IX', 'X', 'XI']


def taille():
    """Taille de l'aiguille-lame (256, additif) : croissant de laiton en fusion, coeur blanc, etincelles d'ambre."""
    n = 256
    r, a = _polar(n)
    nz = _noise(n, 24)
    ang = (a + math.pi) / (2 * math.pi)
    sweep = np.clip((ang - 0.08) / 0.6, 0, 1) * (ang < 0.7)
    band = np.clip(1 - np.abs(r - 0.78) / (0.04 + 0.1 * sweep), 0, 1) * sweep ** 0.8
    core = np.clip(1 - np.abs(r - 0.8) / 0.022, 0, 1) * sweep
    ticks = ((np.abs(np.sin(a * 30)) < 0.08) * (np.abs(r - 0.66) < 0.04) * sweep)          # graduations dans la traine
    sparks = _drops(n, 30, 1.0, 2.5, 0.7, 0.95, 3) * (ang < 0.75)
    v = np.clip(band * 0.8 + core + ticks * 0.7 + sparks + 0.25 * nz * band, 0, 1)
    save_add(_rgba(v, PALE, BRASS, core + sparks), 'taille.png')


def balancier():
    """Fauche du balancier (256, additif) : eventail (demi-disque haut) de laiton, stries de vitesse, bord brillant."""
    n = 256
    r, a = _polar(n)
    nz = _noise(n, 18)
    top = (a < 0) & (r < 0.98)
    ang = np.clip(-a / math.pi, 0, 1)
    streak = (np.sin(r * 60 + nz * 4) * 0.5 + 0.5) ** 4
    edge = np.clip(1 - np.abs(r - 0.92) / 0.05, 0, 1)
    fan = np.clip(r / 0.95, 0, 1) ** 1.5
    v = np.clip((fan * 0.35 + streak * 0.35 * fan + edge) * (0.4 + 0.6 * np.sin(ang * math.pi)), 0, 1) * top
    save_add(_rgba(v, PALE, BRASS, edge), 'balancier.png')


def rouage():
    """Roue dentee lancee (128, additif, tourne) : couronne de 12 dents, rayons, moyeu, contour d'ambre incandescent."""
    n = 128

    def dr(d, k):
        c = n * k / 2
        R, Ri = 0.78 * c, 0.6 * c
        pts = []
        for t in range(12 * 4):
            ang = t / 48 * 2 * math.pi
            rr = R if (t % 4) in (1, 2) else Ri + 0.06 * c
            pts.append((c + math.cos(ang) * rr, c + math.sin(ang) * rr))
        d.polygon(pts, fill=255)
        d.ellipse([c - 0.42 * c, c - 0.42 * c, c + 0.42 * c, c + 0.42 * c], fill=0)
        for j in range(5):
            ang = j / 5 * 2 * math.pi
            d.line([(c, c), (c + math.cos(ang) * 0.46 * c, c + math.sin(ang) * 0.46 * c)], fill=255, width=int(0.1 * c))
        d.ellipse([c - 0.14 * c, c - 0.14 * c, c + 0.14 * c, c + 0.14 * c], fill=255)
    m = _ssw(n, n, dr)
    edge = np.clip(m - _blur(m, 1.6), 0, 1) * 2.4
    nz = _noise(n, 10)
    v = np.clip(m * (0.45 + 0.3 * nz) + edge, 0, 1)
    out = _rgba(v, PALE, BRASS, edge)
    glow = _blur(m, 5) * 0.5 * (1 - m)
    out[..., 3] = np.maximum(out[..., 3], glow * 255)
    out[..., :3] = np.where((glow > 0.02)[..., None] & (m < 0.1)[..., None], np.array(AMBER, np.float32), out[..., :3])
    save_add(out, 'rouage.png')


def glas():
    """Onde du carillon (256, additif) : anneau epais qui vibre (trois cretes), fines ondes de son en echo a l'interieur."""
    n = 256
    r, a = _polar(n)
    wob = 0.015 * np.sin(a * 12)
    crest = np.clip(1 - np.abs(r - 0.9 - wob) / 0.05, 0, 1)
    echo = sum(np.clip(1 - np.abs(r - k - wob) / 0.012, 0, 1) * (0.5 - k * 0.4) for k in (0.78, 0.68, 0.6))
    v = np.clip(crest + echo, 0, 1) * (r < 0.99)
    save_add(_rgba(v, PALE, BRASS, crest), 'glas.png')


def fige():
    """Cadran du temps fige (256, additif) : cercle bleu glace, douze index, aiguille arretee, givre de secondes."""
    n = 256
    r, a = _polar(n)
    ring = np.clip(1 - np.abs(r - 0.9) / 0.035, 0, 1) + np.clip(1 - np.abs(r - 0.82) / 0.012, 0, 1) * 0.7
    idx = ((np.abs(((a / (2 * math.pi) * 12) % 1) - 0.5) > 0.47) * (r > 0.66) * (r < 0.78)).astype(np.float32)
    mins = ((np.abs(((a / (2 * math.pi) * 60) % 1) - 0.5) > 0.44) * (r > 0.74) * (r < 0.78)).astype(np.float32) * 0.6
    frost = np.clip(_noise(n, 8) - 0.55, 0, 1) * 2 * (r < 0.82) * 0.35
    v = np.clip(ring + idx + mins + frost, 0, 1) * (r < 0.99)
    save_add(_rgba(v, (236, 248, 255), TIME, ring + idx), 'fige.png')


def cadran_sol():
    """Cadran geant au sol (512, translucide) : couronne d'email ivoire, chiffres romains noirs, index des minutes, filets de
    laiton, centre ouvert (le sable de la tour se voit au milieu)."""
    n = 512
    k = 2
    im = Image.new('RGBA', (n * k, n * k), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    c = n * k / 2
    R0, R1 = 0.98 * c, 0.7 * c
    d.ellipse([c - R0, c - R0, c + R0, c + R0], fill=(*IVORY, 235))
    d.ellipse([c - R1, c - R1, c + R1, c + R1], fill=(0, 0, 0, 0))
    for rr, w, col in ((R0, 10, (150, 112, 40, 255)), (R0 - 14, 3, (60, 44, 20, 255)), (R1, 8, (150, 112, 40, 255)), (R1 + 12, 3, (60, 44, 20, 255))):
        d.ellipse([c - rr, c - rr, c + rr, c + rr], outline=col, width=w)
    for t in range(60):                                                                 # minutes
        ang = math.radians(t * 6 - 90)
        big = t % 5 == 0
        r0, r1 = (R1 + 16, R1 + 44) if big else (R1 + 16, R1 + 28)
        d.line([(c + math.cos(ang) * r0, c + math.sin(ang) * r0), (c + math.cos(ang) * r1, c + math.sin(ang) * r1)],
               fill=(40, 30, 20, 255), width=8 if big else 3)
    f = _font(int(0.13 * c))
    for h, txt in enumerate(ROMAN):                                                     # chiffres romains, tetes vers le centre
        ang = math.radians(h * 30 - 90)
        rr = (R0 + R1 + 40) / 2 + 10
        tw = d.textbbox((0, 0), txt, font=f)
        timg = Image.new('RGBA', (tw[2] - tw[0] + 8, tw[3] - tw[1] + 8), (0, 0, 0, 0))
        ImageDraw.Draw(timg).text((4 - tw[0], 4 - tw[1]), txt, font=f, fill=(34, 24, 16, 255))
        timg = timg.rotate(-h * 30, resample=Image.BICUBIC, expand=True)
        x, y = c + math.cos(ang) * rr, c + math.sin(ang) * rr
        im.alpha_composite(timg, (int(x - timg.width / 2), int(y - timg.height / 2)))
    im = im.resize((n, n), Image.LANCZOS)
    a = np.asarray(im).astype(np.float32)
    nz = _noise(n, 30)
    a[..., :3] *= (0.86 + 0.2 * nz)[..., None]                                         # email patine
    save(a, 'cadran_sol.png')


def aiguille(name, w, h, spade):
    """Aiguille couchee au sol (translucide, base en bas, pointe en haut) : acier bleui, contre-poids rond, pointe en losange
    (heures, spade=True) ou en fleche fine (minutes)."""
    k = 4

    def dr(d, kk):
        cx = w * kk / 2
        d.rectangle([cx - w * kk * 0.12, h * kk * 0.12, cx + w * kk * 0.12, h * kk * 0.86], fill=255)
        d.ellipse([cx - w * kk * 0.36, h * kk * 0.82, cx + w * kk * 0.36, h * kk * 0.82 + w * kk * 0.72], fill=255)  # contre-poids
        if spade:
            d.polygon([(cx, h * kk * 0.0), (cx + w * kk * 0.46, h * kk * 0.12), (cx, h * kk * 0.26), (cx - w * kk * 0.46, h * kk * 0.12)], fill=255)
            d.ellipse([cx - w * kk * 0.3, h * kk * 0.3, cx + w * kk * 0.3, h * kk * 0.3 + w * kk * 0.6], outline=255, width=int(w * kk * 0.1))
        else:
            d.polygon([(cx, 0), (cx + w * kk * 0.3, h * kk * 0.1), (cx - w * kk * 0.3, h * kk * 0.1)], fill=255)
    m = _ssw(w, h, dr, k)
    y = np.mgrid[0:h, 0:w][0].astype(np.float32) / h
    out = np.zeros((h, w, 4), np.float32)
    base = np.array((40, 52, 86), np.float32) * (1 - y[..., None]) + np.array((26, 30, 52), np.float32) * y[..., None]
    edge = np.clip(m - _blur(m, 1.2), 0, 1) * 2
    out[..., :3] = base + np.array((120, 150, 210), np.float32) * edge[..., None] * 0.6
    out[..., 3] = m * 255
    save(out, name)


def trotteuse():
    """Trotteuse (32 x 512, additif, base en bas) : fine aiguille rouge ambre, contre-poids en anneau, lueur."""
    w, h = 32, 512

    def dr(d, kk):
        cx = w * kk / 2
        d.rectangle([cx - 2 * kk, 0, cx + 2 * kk, h * kk * 0.9], fill=255)
        d.ellipse([cx - 9 * kk, h * kk * 0.86, cx + 9 * kk, h * kk * 0.86 + 18 * kk], outline=255, width=3 * kk)
    m = _ssw(w, h, dr, 4)
    glow = _blur(m, 4) * 0.6
    v = np.clip(m + glow, 0, 1)
    save_add(_rgba(v, (255, 230, 200), (255, 90, 50), m), 'trotteuse.png')


def heure():
    """Cadran de l'heure a atteindre (256, additif, sans aiguilles : elles sont dessinees par le rendu) : disque d'email
    lumineux, index, couronne de laiton, halo d'ambre."""
    n = 256
    r, a = _polar(n)
    disk = (r < 0.82).astype(np.float32) * 0.35
    ring = np.clip(1 - np.abs(r - 0.86) / 0.05, 0, 1)
    idx = ((np.abs(((a / (2 * math.pi) * 12) % 1) - 0.5) > 0.46) * (r > 0.64) * (r < 0.78)).astype(np.float32)
    halo = np.clip(1 - np.abs(r - 0.92) / 0.08, 0, 1) * 0.5
    v = np.clip(disk + ring + idx + halo, 0, 1) * (r < 0.99)
    save_add(_rgba(v, IVORY, BRASS, ring + idx), 'heure.png')


def spirale():
    """Rembobinage (256, additif) : spirale d'ambre qui s'enroule vers le centre, fleches de retour en arriere."""
    n = 256
    r, a = _polar(n)
    s = (a / (2 * math.pi) + r * 2.5) % 1
    arm = np.clip(1 - np.abs(s - 0.5) / 0.06, 0, 1) * np.clip(r / 0.2, 0, 1) * (r < 0.96)
    v = np.clip(arm * (0.4 + 0.6 * r), 0, 1)
    save_add(_rgba(v, PALE, AMBER, arm * r), 'spirale.png')


def impact():
    """Impact (256, additif) : etoile d'eclats de laiton, cercle de rivets, coeur d'ambre."""
    n = 256
    r, a = _polar(n)
    nz = _noise(n, 16)
    star = np.clip(1 - np.abs(np.sin(a * 6 + nz)) * 3 - r, 0, 1)
    ring = np.clip(1 - np.abs(r - 0.7) / 0.03, 0, 1)
    rivets = ((np.abs(((a / (2 * math.pi) * 24) % 1) - 0.5) < 0.12) * (np.abs(r - 0.78) < 0.03)).astype(np.float32)
    core = np.clip(1 - r / 0.3, 0, 1)
    v = np.clip(star + ring * 0.8 + rivets + core, 0, 1) * (r < 0.99)
    save_add(_rgba(v, PALE, AMBER, core + rivets), 'impact.png')


def oeuf_cadran():
    shell = [(46, 26, 14), (92, 56, 30), (142, 92, 52), (190, 140, 80)]
    mark = [(x, y, (246, 238, 214)) for x in range(6, 10) for y in range(6, 10)] + [(8, 6, (30, 24, 20)), (8, 7, (30, 24, 20)), (9, 8, (30, 24, 20))]
    oeuf('cadran', shell, [(232, 186, 90), (255, 160, 60), (60, 44, 20)], mark)


if __name__ == '__main__':
    taille()
    balancier()
    rouage()
    glas()
    fige()
    cadran_sol()
    aiguille('aiguille_sol_h.png', 64, 384, True)
    aiguille('aiguille_sol_m.png', 48, 512, False)
    trotteuse()
    heure()
    spirale()
    impact()
    oeuf_cadran()
    names = ('taille.png', 'balancier.png', 'rouage.png', 'glas.png', 'fige.png', 'cadran_sol.png', 'aiguille_sol_h.png', 'aiguille_sol_m.png', 'trotteuse.png',
             'heure.png', 'spirale.png', 'impact.png')
    planche('cadran', [os.path.join(D, n) for n in names])
