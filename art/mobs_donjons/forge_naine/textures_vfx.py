#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Textures des effets des mobs de la Forge (textures/entity/forge_vfx/) et leurs oeufs d'apparition.
Usage : python art/mobs_donjons/forge_naine/textures_vfx.py"""
import os
import sys

import numpy as np
from PIL import Image, ImageDraw

ICI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(ICI, '..', '..', 'boss_donjons'))
from textures_commun import oeuf  # noqa: E402

ASSETS = os.path.join(ICI, '..', '..', '..', 'src', 'main', 'resources', 'assets', 'mmorpg')
D = os.path.join(ASSETS, 'textures', 'entity', 'forge_vfx')


def dalle():
    """Dalle eclatee (128) : disque de suie, fissures en eclair a coeur incandescent, cailloux."""
    n = 128
    rnd = np.random.default_rng(5)
    y, x = np.mgrid[0:n, 0:n]
    r = np.hypot(x - 63.5, y - 63.5) / 64
    a = np.zeros((n, n, 4), np.uint8)
    a[..., :3] = (22, 17, 16)
    a[..., 3] = (np.clip(0.95 - r, 0, 1) * 190 * (0.6 + 0.4 * rnd.random((n, n)))).astype(np.uint8)
    im = Image.fromarray(a, 'RGBA')
    g = ImageDraw.Draw(im)
    for k in range(9):
        th = k / 9 * 6.283 + rnd.random() * 0.4
        pts = [(64.0, 64.0)]
        for i in range(1, 7):
            th2 = th + (rnd.random() - 0.5) * 0.7
            px, py = pts[-1]
            pts.append((px + np.cos(th2) * 8.5, py + np.sin(th2) * 8.5))
        for i in range(6):
            g.line([pts[i], pts[i + 1]], fill=(8, 5, 5, 255), width=max(1, 5 - i))
            if i < 4:
                g.line([pts[i], pts[i + 1]], fill=(255, 122, 42, 255) if i < 2 else (168, 32, 10, 255), width=max(1, 2 - i // 2))
    g.ellipse([56, 56, 72, 72], fill=(255, 150, 60, 230))
    g.ellipse([60, 60, 68, 68], fill=(255, 230, 176, 255))
    im.save(os.path.join(D, 'dalle.png'))


def anneau():
    """Anneau de braise (128, additif) : front net a r = 0.86, flammeches vers l'interieur."""
    n = 128
    y, x = np.mgrid[0:n, 0:n].astype(np.float32)
    r = np.hypot(x - 63.5, y - 63.5) / 64
    th = np.arctan2(y - 63.5, x - 63.5)
    tongues = 0.16 + 0.07 * np.sin(th * 17) + 0.05 * np.sin(th * 41 + 2)
    front = np.clip(1 - np.abs(r - 0.86) * 20, 0, 1)
    trail = np.clip((r - (0.86 - tongues)) / tongues, 0, 1) * (r <= 0.86)
    a = np.maximum(front, trail * 0.7)
    col = np.zeros((n, n, 3), np.float32)
    col[:] = (255, 110, 30)
    col[front > 0.55] = (255, 220, 150)
    out = np.dstack([col * a[..., None], a * 255])
    Image.fromarray(np.clip(out, 0, 255).astype(np.uint8), 'RGBA').save(os.path.join(D, 'anneau_braise.png'))


def debris():
    """Bande de 4 debris (16 x 16 chacun) : deux eclats de fer, deux pierres."""
    im = Image.new('RGBA', (64, 16), (0, 0, 0, 0))
    g = ImageDraw.Draw(im)
    shapes = [[(3, 5), (12, 3), (13, 9), (6, 12)], [(4, 3), (9, 2), (12, 13), (6, 11)], [(3, 6), (8, 3), (13, 7), (11, 12), (5, 12)],
              [(4, 5), (11, 4), (12, 11), (3, 10)]]
    cols = [((107, 112, 120), (185, 192, 198)), ((87, 90, 99), (148, 156, 164)), ((59, 54, 54), (100, 92, 88)), ((43, 39, 40), (78, 72, 70))]
    for k, (pts, (base, light)) in enumerate(zip(shapes, cols)):
        q = [(px + k * 16, py) for px, py in pts]
        g.polygon(q, fill=base + (255,), outline=(14, 14, 17, 255))
        g.line([q[0], q[1]], fill=light + (255,), width=1)
    im.save(os.path.join(D, 'debris.png'))


def flammes():
    """Bande de 4 images de flamme (32 x 32, additif) : coeur blanc-jaune puis orange, puis rouge sombre dechiquete."""
    n = 32
    rnd = np.random.default_rng(9)
    out = np.zeros((n, n * 4, 4), np.float32)
    y, x = np.mgrid[0:n, 0:n].astype(np.float32)
    r = np.hypot(x - 15.5, y - 15.5) / 16
    cols = [((255, 236, 180), (255, 140, 40)), ((255, 180, 80), (230, 80, 16)), ((255, 120, 30), (170, 30, 8)), ((180, 50, 12), (80, 14, 6))]
    for k, (core, edge) in enumerate(cols):
        nz = np.asarray(Image.fromarray((rnd.random((7, 7)) * 255).astype(np.uint8)).resize((n, n), Image.BICUBIC), np.float32) / 255
        a = np.clip((0.95 - r - (nz - 0.5) * (0.5 + 0.2 * k)) * 3, 0, 1)
        t = np.clip(r * 1.8, 0, 1)[..., None]
        col = np.array(core, np.float32) * (1 - t) + np.array(edge, np.float32) * t
        out[:, k * n:(k + 1) * n, :3] = col * a[..., None]
        out[:, k * n:(k + 1) * n, 3] = a * 255
    Image.fromarray(np.clip(out, 0, 255).astype(np.uint8), 'RGBA').save(os.path.join(D, 'flammes.png'))


def flaque():
    """Flaque de braises (64) : charbons noirs cercles de rouge et d'orange."""
    n = 64
    rnd = np.random.default_rng(13)
    im = Image.new('RGBA', (n, n), (0, 0, 0, 0))
    g = ImageDraw.Draw(im)
    for _ in range(90):
        a, r = rnd.random() * 6.283, rnd.random() ** 0.6 * 28
        cx, cy, s = 32 + np.cos(a) * r, 32 + np.sin(a) * r, 2 + rnd.random() * 3.5
        hot = [(255, 176, 80), (224, 68, 16), (168, 32, 10)][min(2, int(r / 10))]
        g.ellipse([cx - s, cy - s, cx + s, cy + s], fill=hot + (235,))
        g.ellipse([cx - s * 0.55, cy - s * 0.55, cx + s * 0.55, cy + s * 0.55], fill=(29, 26, 27, 240) if rnd.random() < 0.6 else (255, 122, 42, 255))
    im.save(os.path.join(D, 'flaque_braise.png'))


def rivet():
    """Rivet (32 x 8, pointe a droite) : tige d'acier, tete ronde a gauche, pointe chauffee."""
    im = Image.new('RGBA', (32, 8), (0, 0, 0, 0))
    g = ImageDraw.Draw(im)
    g.rectangle([4, 2, 25, 5], fill=(148, 156, 164, 255), outline=(35, 38, 43, 255))
    g.line([(5, 3), (24, 3)], fill=(223, 228, 231, 255))
    g.ellipse([0, 0, 7, 7], fill=(114, 122, 131, 255), outline=(35, 38, 43, 255))
    g.polygon([(25, 1), (31, 3), (31, 4), (25, 6)], fill=(255, 176, 80, 255), outline=(224, 68, 16, 255))
    im.save(os.path.join(D, 'rivet.png'))


def nappe_fonte():
    """Nappe de fonte (64) : metal incandescent, croutes noires flottantes, bord sombre dechiquete."""
    n = 64
    rnd = np.random.default_rng(17)
    y, x = np.mgrid[0:n, 0:n].astype(np.float32)
    r = np.hypot(x - 31.5, y - 31.5) / 32
    def nz(g):
        return np.asarray(Image.fromarray((rnd.random((g, g)) * 255).astype(np.uint8)).resize((n, n), Image.BICUBIC), np.float32) / 255
    heat = np.clip(nz(9) * 1.6 - 0.3 - r * 0.25, 0, 1)
    pal = np.array([(58, 8, 4), (168, 32, 10), (224, 68, 16), (255, 122, 42), (255, 176, 80), (255, 230, 176)], np.float32)
    col = pal[np.clip((heat * 5.99).astype(int), 0, 5)]
    crust = (nz(12) > 0.66) | (r > 0.82 + (nz(10) - 0.5) * 0.25)
    col[crust] = (30, 25, 26)
    a = np.where(r < 0.95 + (nz(8) - 0.5) * 0.2, 255, 0)
    Image.fromarray(np.dstack([col, a]).astype(np.uint8), 'RGBA').save(os.path.join(D, 'nappe_fonte.png'))


def cercle_rune():
    """Cercle de runes (128, additif) : deux anneaux, douze runes naines anguleuses, etoile centrale."""
    n = 128
    rnd = np.random.default_rng(23)
    im = Image.new('RGBA', (n, n), (0, 0, 0, 0))
    g = ImageDraw.Draw(im)
    blue, pale = (80, 168, 220, 255), (200, 240, 255, 255)
    for rad, w in ((61, 2), (46, 1), (20, 1)):
        g.ellipse([64 - rad, 64 - rad, 63 + rad, 63 + rad], outline=blue, width=w)
    for k in range(12):
        th = k / 12 * 6.283
        cx, cy = 64 + np.cos(th) * 53.5, 64 + np.sin(th) * 53.5
        g.line([(cx, cy - 5), (cx, cy + 5)], fill=pale, width=2)
        for _ in range(2):
            y0, y1 = rnd.integers(-5, 5), rnd.integers(-5, 5)
            g.line([(cx, cy + y0), (cx + rnd.choice([-4, 4]), cy + y1)], fill=pale, width=1)
    pts = [(64 + np.cos(k / 8 * 6.283) * (44 if k % 2 == 0 else 20), 64 + np.sin(k / 8 * 6.283) * (44 if k % 2 == 0 else 20)) for k in range(8)]
    g.polygon(pts, outline=blue)
    im.save(os.path.join(D, 'cercle_rune.png'))


if __name__ == '__main__':
    os.makedirs(D, exist_ok=True)
    dalle()
    anneau()
    debris()
    marks = [(x, 7, (185, 192, 198)) for x in range(5, 11)] + [(7, 8, (107, 112, 120)), (8, 8, (107, 112, 120)),
             (6, 10, (255, 122, 42)), (7, 10, (255, 230, 176)), (8, 10, (255, 230, 176)), (9, 10, (255, 122, 42))]
    oeuf('enclumier', [(25, 26, 30), (39, 41, 46), (79, 83, 90), (107, 112, 120)], [(138, 84, 28), (176, 116, 42), (68, 61, 60)], marks)
    flammes()
    flaque()
    marks2 = [(x, y, (176, 116, 42)) for x in range(4, 12) for y in (6, 12)] + [(x, y, (78, 49, 28)) for x in range(5, 11) for y in (8, 10)] + [(7, 9, (255, 176, 80)), (8, 9, (255, 122, 42))]
    oeuf('soufflet', [(36, 21, 11), (56, 34, 19), (102, 67, 40), (127, 88, 54)], [(210, 154, 68), (138, 84, 28), (255, 122, 42)], marks2)
    rivet()
    marks3 = [(x, y, (176, 116, 42)) for x in range(5, 11) for y in range(6, 12)] + [(7, 8, (255, 122, 42)), (8, 8, (255, 230, 176)), (7, 9, (168, 32, 10)), (8, 9, (255, 122, 42))]
    oeuf('rivetier', [(36, 18, 6), (63, 34, 11), (98, 56, 18), (138, 84, 28)], [(57, 60, 66), (107, 112, 120), (240, 200, 120)], marks3)
    nappe_fonte()
    cercle_rune()
    marks4 = [(7, 6, (107, 112, 120)), (8, 6, (107, 112, 120)), (6, 9, (255, 230, 176)), (9, 9, (255, 230, 176)), (6, 11, (255, 176, 80)), (7, 12, (255, 230, 176)), (8, 12, (255, 230, 176)), (9, 11, (255, 176, 80))]
    oeuf('fondeur', [(30, 24, 26), (110, 16, 6), (224, 68, 16), (255, 122, 42)], [(29, 26, 27), (255, 176, 80), (78, 72, 70)], marks4)
    marks5 = [(x, 7, (138, 84, 28)) for x in range(4, 12)] + [(6, 8, (224, 248, 255)), (9, 8, (224, 248, 255))] + [(x, y, (188, 200, 204)) for x in range(6, 10) for y in (10, 11, 12)]
    oeuf('runegarde', [(20, 30, 48), (39, 41, 46), (79, 83, 90), (143, 149, 156)], [(80, 168, 220), (140, 212, 248), (176, 116, 42)], marks5)
