# -*- coding: utf-8 -*-
"""Textures HD des effets visuels (assets/mmorpg/textures/fx/), remplace les anciennes textures basse resolution de gen_fx.py.

Style : lumiere douce et organique (bruit fractal, volutes, eclats casses), plus de cercles parfaits.
Les effets lumineux sont blancs (couleur donnee par les sommets, rendu additif : alpha = luminance) ;
fumee, poussiere, roche et brulure sont rendues en translucide (alpha propre).
Planches animees (flipbook) : grille 4 x 4 de 16 images, lues de gauche a droite puis de haut en bas.

usage : python tools/gen_fx_hd.py
"""
import math
import os

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

OUT = os.path.join(os.path.dirname(__file__), '..', 'src', 'main', 'resources', 'assets', 'mmorpg', 'textures', 'fx')
RNG = np.random.default_rng(1729)


# ------------------------------------------------------------------------------------------------ outils

def noise(h, w, cells, seed, wrap_x=False):
    """Bruit de valeur lisse (grille aleatoire agrandie en bicubique), valeurs 0..1."""
    r = np.random.default_rng(seed)
    gy, gx = max(2, int(cells * h / max(h, w))), max(2, int(cells * w / max(h, w)))
    g = r.random((gy + 3, gx + 3)).astype(np.float32)
    if wrap_x:
        g[:, -3:] = g[:, :3]
    im = Image.fromarray((g * 255).astype(np.uint8)).resize((int(w * (gx + 3) / gx), int(h * (gy + 3) / gy)), Image.BICUBIC)
    a = np.asarray(im, dtype=np.float32)[: h, : w] / 255.0
    return a


def fbm(h, w, cells, seed, octaves=4, wrap_x=False):
    tot, amp, s = np.zeros((h, w), np.float32), 1.0, 0.0
    for o in range(octaves):
        tot += amp * noise(h, w, cells * 2 ** o, seed + o * 101, wrap_x)
        s += amp
        amp *= 0.5
    return tot / s


def periodic_fbm(h, w, cells, seed, octaves=4):
    """Bruit periodique en x (pour les textures repetees le long d'un arc ou d'un cylindre)."""
    a = fbm(h, w * 2, cells * 2, seed, octaves)
    x = np.linspace(0, 1, w, dtype=np.float32)[None, :]
    return a[:, :w] * (1 - x) + a[:, w:] * x


def smooth(e0, e1, x):
    t = np.clip((x - e0) / (e1 - e0), 0, 1)
    return t * t * (3 - 2 * t)


def polar(n):
    y, x = np.mgrid[0:n, 0:n].astype(np.float32)
    x, y = (x + 0.5) / n * 2 - 1, (y + 0.5) / n * 2 - 1
    return np.sqrt(x * x + y * y), np.arctan2(y, x), x, y


def save_lum(name, lum):
    """Texture additive : blanc, alpha = intensite."""
    v = (np.clip(lum, 0, 1) * 255).astype(np.uint8)
    Image.fromarray(np.dstack([v, v, v, v]), 'RGBA').save(os.path.join(OUT, name + '.png'))


def save_rgba(name, rgb, alpha):
    rgb = (np.clip(rgb, 0, 1) * 255).astype(np.uint8)
    a = (np.clip(alpha, 0, 1) * 255).astype(np.uint8)
    Image.fromarray(np.dstack([rgb, a]), 'RGBA').save(os.path.join(OUT, name + '.png'))


def sheet(name, frames, size, mode='lum'):
    """Assemble 16 images (lum, ou (rgb, alpha)) en planche 4 x 4."""
    if mode == 'lum':
        big = np.zeros((size * 4, size * 4), np.float32)
        for i, f in enumerate(frames):
            big[(i // 4) * size:(i // 4 + 1) * size, (i % 4) * size:(i % 4 + 1) * size] = f
        save_lum(name, big)
    else:
        rgb, al = np.zeros((size * 4, size * 4, 3), np.float32), np.zeros((size * 4, size * 4), np.float32)
        for i, (c, a) in enumerate(frames):
            rgb[(i // 4) * size:(i // 4 + 1) * size, (i % 4) * size:(i % 4 + 1) * size] = c
            al[(i // 4) * size:(i // 4 + 1) * size, (i % 4) * size:(i % 4 + 1) * size] = a
        save_rgba(name, rgb, al)


# ------------------------------------------------------------------------------------------------ lueurs

def glow():
    r, _, _, _ = polar(128)
    save_lum('glow', 0.85 * np.exp(-(r / 0.16) ** 2) + 0.55 * np.exp(-r * 4.2) * smooth(1.0, 0.7, r))


def spark():
    r, th, x, y = polar(64)
    rays = np.exp(-np.abs(x) * 26) * np.exp(-np.abs(y) * 2.6) + np.exp(-np.abs(y) * 26) * np.exp(-np.abs(x) * 2.6)
    d = np.abs(x + y) / 1.414, np.abs(x - y) / 1.414
    rays2 = 0.35 * (np.exp(-d[0] * 30) * np.exp(-d[1] * 5) + np.exp(-d[1] * 30) * np.exp(-d[0] * 5))
    save_lum('spark', (np.exp(-(r / 0.12) ** 2) + 0.9 * rays + rays2 + 0.3 * np.exp(-r * 5)) * smooth(1.0, 0.8, r))


def streak():
    h, w = 32, 128
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    u, v = (x + 0.5) / w, (y + 0.5) / h * 2 - 1
    # tete brillante a droite (u = 1), queue effilee a gauche
    core = np.exp(-(v / (0.12 + 0.3 * u)) ** 2) * u ** 1.6
    head = np.exp(-(((u - 0.9) / 0.08) ** 2 + (v / 0.35) ** 2))
    save_lum('streak', np.clip(core + 0.8 * head, 0, 1) * smooth(1.0, 0.96, u))


def ring():
    """Anneau d'energie : bord fin et brillant, interieur en volutes, casse par endroits."""
    n = 256
    r, th, x, y = polar(n)
    nz = fbm(n, n, 6, 11)
    nz2 = fbm(n, n, 14, 12)
    edge = 0.86 + (nz - 0.5) * 0.05
    line = np.exp(-((r - edge) / 0.018) ** 2)
    inner = smooth(0.35, edge, r) ** 2.2 * smooth(edge + 0.02, edge - 0.01, r) * (0.25 + 0.75 * nz2)
    broken = 0.35 + 0.65 * smooth(0.35, 0.6, fbm(n, n, 5, 13))
    save_lum('ring', np.clip((line * 1.1 + inner * 0.55) * broken, 0, 1) * smooth(1.0, 0.96, r))


def shock():
    """Onde de choc au sol : front large et poudreux qui s'estompe vers le centre."""
    n = 256
    r, th, x, y = polar(n)
    nz = fbm(n, n, 8, 21)
    front = 0.84 + (nz - 0.5) * 0.08
    wall = smooth(0.2, front, r) ** 3 * smooth(front + 0.06, front - 0.005, r)
    dust = 0.45 + 0.55 * fbm(n, n, 18, 22)
    save_lum('shock', np.clip(wall * dust * 1.2 + np.exp(-((r - front) / 0.012) ** 2) * 0.6, 0, 1))


def wave():
    """Mur d'energie (cylindre : u autour, v = 1 en bas, 0 en haut) : volutes verticales qui se dechirent vers le haut."""
    h, w = 128, 128
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    v = (y + 0.5) / h
    nz = periodic_fbm(h, w, 6, 31)
    streaks = periodic_fbm(1, w, 18, 32, 3)[0][None, :].repeat(h, 0)
    height = 0.25 + 0.75 * nz[0:1, :].repeat(h, 0) * 0 + 0.55 * streaks + 0.3 * nz
    top = smooth(1 - height, 1 - height + 0.35, v)
    save_lum('wave', np.clip(top * (0.4 + 0.6 * streaks) * v ** 0.6 * 1.25, 0, 1))


def beam():
    """Rayon : u le long, v en travers ; coeur brillant, bords en filaments qui defilent."""
    h, w = 64, 128
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    v = (y + 0.5) / h * 2 - 1
    fil = periodic_fbm(h, w, 10, 41)
    core = np.exp(-(v / 0.16) ** 2)
    halo = np.exp(-(v / 0.55) ** 2) * (0.3 + 0.7 * fil)
    save_lum('beam', np.clip(core + halo * 0.6, 0, 1))


def slash():
    """Croissant de lame : u le long de l'arc (fondu vers u = 0), v = 0 au bord exterieur tranchant, 1 a l'interieur."""
    h, w = 64, 256
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    u, v = (x + 0.5) / w, (y + 0.5) / h
    lines = periodic_fbm(h, 1, 40, 51, 3)[:, 0][:, None].repeat(w, 1)   # stries paralleles a l'arc
    tear = periodic_fbm(h, w, 8, 52)
    edge = np.exp(-((v - 0.07) / 0.035) ** 2)
    body = smooth(0.0, 0.08, v) * smooth(1.0, 0.1, v) ** 1.6 * (0.35 + 0.65 * lines) * (0.5 + 0.5 * tear)
    fade = 0.25 + 0.75 * u
    save_lum('slash', np.clip((edge * 1.2 + body * 0.75) * fade, 0, 1))


def hexgrid():
    """Pavage hexagonal (repete sur la sphere du bouclier) : aretes fines et lumineuses."""
    w, h = 256, 222                      # 4 colonnes x 2 periodes verticales (1 : 1,732)
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    px, py = (x + 0.5) / w * 4, (y + 0.5) / h * 2 * 1.732
    rx, ry = 1.0, 1.732
    ax, ay = np.mod(px, rx) - 0.5, np.mod(py, ry) - 0.866
    bx, by = np.mod(px - 0.5, rx) - 0.5, np.mod(py - 0.866, ry) - 0.866
    use_a = ax * ax + ay * ay < bx * bx + by * by
    gx, gy = np.abs(np.where(use_a, ax, bx)), np.abs(np.where(use_a, ay, by))
    d = np.maximum(gx * 0.5 + gy * 0.866, gx) / 0.5       # 1 sur l'arete
    edge = np.exp(-((d - 1.0) / 0.05) ** 2) + 0.15 * smooth(0.4, 1.0, d)
    save_lum('hex', np.clip(edge * (0.6 + 0.4 * fbm(h, w, 8, 61)), 0, 1))


# ------------------------------------------------------------------------------------------------ cercle runique

def glyph(d, cx, cy, s, rng, w):
    """Glyphe procedural : 2 a 4 traits et arcs dans une cellule."""
    pts = [(cx + (rng.random() - 0.5) * s, cy + (rng.random() - 0.5) * s) for _ in range(5)]
    for k in range(rng.integers(2, 5)):
        a, b = pts[rng.integers(0, 5)], pts[rng.integers(0, 5)]
        d.line([a, b], fill=255, width=w)
    if rng.random() < 0.5:
        rr = s * 0.25
        d.arc([cx - rr, cy - rr, cx + rr, cy + rr], rng.integers(0, 180), rng.integers(200, 360), fill=255, width=w)


def rune_circle():
    S, n = 2048, 512
    im = Image.new('L', (S, S), 0)
    d = ImageDraw.Draw(im)
    c = S / 2
    rng = np.random.default_rng(71)

    def circ(r, w):
        d.ellipse([c - r, c - r, c + r, c + r], outline=255, width=w)
    circ(S * 0.485, 10)
    circ(S * 0.465, 4)
    circ(S * 0.385, 8)
    circ(S * 0.365, 3)
    circ(S * 0.22, 6)
    circ(S * 0.08, 5)
    # bande de glyphes
    for k in range(28):
        a = k / 28 * math.tau
        rr = S * 0.425
        g = Image.new('L', (140, 140), 0)
        glyph(ImageDraw.Draw(g), 70, 70, 90, rng, 9)
        g = g.rotate(-math.degrees(a) - 90, Image.BICUBIC)
        im.paste(255, (int(c + math.cos(a) * rr - 70), int(c + math.sin(a) * rr - 70)), g)
    # graduations
    for k in range(120):
        a = k / 120 * math.tau
        r0, r1 = S * 0.365, S * (0.35 if k % 5 else 0.335)
        d.line([(c + math.cos(a) * r0, c + math.sin(a) * r0), (c + math.cos(a) * r1, c + math.sin(a) * r1)], fill=255, width=4)
    # heptagramme
    pts = [(c + math.cos(k / 7 * math.tau - math.pi / 2) * S * 0.36, c + math.sin(k / 7 * math.tau - math.pi / 2) * S * 0.36) for k in range(7)]
    for k in range(7):
        d.line([pts[k], pts[(k + 3) % 7]], fill=255, width=7)
    for p in pts:
        rr = S * 0.03
        d.ellipse([p[0] - rr, p[1] - rr, p[0] + rr, p[1] + rr], outline=255, width=6)
    # glyphes interieurs
    for k in range(7):
        a = (k + 0.5) / 7 * math.tau - math.pi / 2
        glyph(d, c + math.cos(a) * S * 0.15, c + math.sin(a) * S * 0.15, S * 0.05, rng, 7)
    lines = np.asarray(im.resize((n, n), Image.LANCZOS), np.float32) / 255
    bloom = np.asarray(im.resize((n, n), Image.LANCZOS).filter(ImageFilter.GaussianBlur(6)), np.float32) / 255
    r, _, _, _ = polar(n)
    inner = 0.12 * smooth(0.5, 0.0, r) + 0.08 * np.exp(-((r - 0.75) / 0.2) ** 2)
    save_lum('rune_circle', np.clip(lines + bloom * 0.9 + inner, 0, 1))


def rune_mark():
    S, n = 512, 128
    im = Image.new('L', (S, S), 0)
    d = ImageDraw.Draw(im)
    c = S / 2
    d.ellipse([20, 20, S - 20, S - 20], outline=255, width=14)
    d.polygon([(c, 70), (S - 110, c), (c, S - 70), (110, c)], outline=255, width=0)
    d.line([(c, 70), (S - 110, c), (c, S - 70), (110, c), (c, 70)], fill=255, width=14)
    d.line([(c, 150), (c, S - 150)], fill=255, width=16)
    d.ellipse([c - 26, c - 26, c + 26, c + 26], fill=255)
    lines = np.asarray(im.resize((n, n), Image.LANCZOS), np.float32) / 255
    bloom = np.asarray(im.resize((n, n), Image.LANCZOS).filter(ImageFilter.GaussianBlur(4)), np.float32) / 255
    save_lum('rune_mark', np.clip(lines + bloom, 0, 1))


def shield():
    S, n = 512, 128
    im = Image.new('L', (S, S), 0)
    d = ImageDraw.Draw(im)
    outline = [(60, 50), (S - 60, 50), (S - 60, 260), (S / 2, S - 30), (60, 260)]
    d.line(outline + [outline[0]], fill=255, width=16, joint='curve')
    inner = [(110, 100), (S - 110, 100), (S - 110, 250), (S / 2, S - 100), (110, 250)]
    d.line(inner + [inner[0]], fill=170, width=7, joint='curve')
    d.line([(S / 2, 130), (S / 2, 380)], fill=220, width=12)
    d.line([(170, 210), (S - 170, 210)], fill=220, width=12)
    lines = np.asarray(im.resize((n, n), Image.LANCZOS), np.float32) / 255
    fill = Image.new('L', (S, S), 0)
    ImageDraw.Draw(fill).polygon(outline, fill=60)
    fillv = np.asarray(fill.resize((n, n), Image.LANCZOS).filter(ImageFilter.GaussianBlur(3)), np.float32) / 255
    bloom = np.asarray(im.resize((n, n), Image.LANCZOS).filter(ImageFilter.GaussianBlur(5)), np.float32) / 255
    save_lum('shield', np.clip(lines + bloom * 0.8 + fillv * (0.5 + 0.5 * fbm(n, n, 8, 81)), 0, 1))


# ------------------------------------------------------------------------------------------------ fissures, brulure

def crack():
    """Fissures lumineuses ramifiees partant du centre (decal au sol, additif)."""
    S, n = 1024, 256
    im = Image.new('L', (S, S), 0)
    d = ImageDraw.Draw(im)
    rng = np.random.default_rng(91)

    def branch(x, y, a, length, w, depth):
        steps = int(length / 18)
        for _ in range(steps):
            a += rng.normal(0, 0.28)
            nx, ny = x + math.cos(a) * 18, y + math.sin(a) * 18
            d.line([(x, y), (nx, ny)], fill=255, width=max(1, int(w)))
            x, y, w = nx, ny, w * 0.965
            if depth < 2 and rng.random() < 0.07:
                branch(x, y, a + rng.choice([-1, 1]) * rng.uniform(0.5, 1.1), length * 0.45, w * 0.7, depth + 1)
    for k in range(11):
        a = k / 11 * math.tau + rng.uniform(-0.2, 0.2)
        branch(S / 2 + math.cos(a) * 30, S / 2 + math.sin(a) * 30, a, S * rng.uniform(0.32, 0.46), 14, 0)
    d.ellipse([S / 2 - 50, S / 2 - 50, S / 2 + 50, S / 2 + 50], fill=255)
    lines = np.asarray(im.resize((n, n), Image.LANCZOS), np.float32) / 255
    bloom = np.asarray(im.resize((n, n), Image.LANCZOS).filter(ImageFilter.GaussianBlur(5)), np.float32) / 255
    r, _, _, _ = polar(n)
    save_lum('crack', np.clip(lines * 1.2 + bloom * 1.1, 0, 1) * smooth(1.0, 0.85, r))


def scorch():
    """Marque de brulure / terre retournee (translucide, sombre, bord irregulier)."""
    n = 256
    r, th, x, y = polar(n)
    nz = fbm(n, n, 7, 101)
    edge = 0.62 + (nz - 0.5) * 0.45
    a = smooth(edge, edge - 0.3, r) * (0.55 + 0.45 * fbm(n, n, 20, 102))
    col = np.dstack([0.09 + 0.06 * nz, 0.07 + 0.04 * nz, 0.06 + 0.03 * nz])
    save_rgba('scorch', col, a * 0.9)


# ------------------------------------------------------------------------------------------------ matieres

def shard():
    """Pic de glace (translucide colore) : facettes, coeur lumineux, pointe en haut."""
    h, w = 128, 64
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    u, v = (x + 0.5) / w * 2 - 1, (y + 0.5) / h
    half = 0.95 * v ** 0.85
    inside = smooth(half, half - 0.06, np.abs(u))
    facet = np.where(u < 0, 0.75 + 0.25 * v, 1.0 - 0.15 * v) * (0.85 + 0.15 * fbm(h, w, 6, 111))
    core = np.exp(-(u / (0.18 * v + 0.02)) ** 2) * 0.5
    edge = np.exp(-((np.abs(u) - half + 0.03) / 0.03) ** 2) * inside
    rgb = np.dstack([0.62 * facet + core + edge * 0.4, 0.84 * facet + core + edge * 0.3, 1.0 * facet + core * 0.5 + edge * 0.2])
    save_rgba('shard', rgb, inside * (0.55 + 0.35 * v + edge * 0.4))


def rock():
    n = 64
    r, th, x, y = polar(n)
    nz = fbm(n, n, 5, 121)
    edge = 0.75 + (nz - 0.5) * 0.4 + 0.08 * np.cos(th * 5 + 1.3)
    inside = smooth(edge, edge - 0.08, r)
    light = 0.55 + 0.45 * np.clip(-(x + y) * 0.7 + 0.3, -1, 1) * 0.5 + 0.25 * (fbm(n, n, 12, 122) - 0.5)
    rgb = np.dstack([light * 0.55, light * 0.47, light * 0.4])
    save_rgba('rock', rgb, inside)


def smoke_sheet():
    """Fumee / poussiere : 16 images, la bouffee gonfle, se dechire et s'efface (translucide, gris clair)."""
    n = 128
    r, th, x, y = polar(n)
    frames = []
    for i in range(16):
        k = i / 15
        nz = fbm(n, n, 5, 131 + i * 0) * 0.6 + fbm(n, n, 11, 140 + i) * 0.4
        rad = 0.62 + 0.33 * k
        dens = smooth(rad, rad * 0.25, r + (nz - 0.5) * (0.35 + 0.3 * k))
        thin = smooth(0.25 + 0.5 * k, 0.75 + 0.2 * k, nz)
        a = np.clip(dens * (0.45 + 0.75 * thin), 0, 1) * (1 - k ** 1.8) * 0.95
        shade = 0.72 + 0.28 * np.clip(0.5 - y * 0.6 + (nz - 0.5), 0, 1)
        frames.append((np.dstack([shade, shade, shade]), a))
    sheet('smoke', frames, n, 'rgba')


def flame_sheet():
    """Flamme qui monte et se tord (16 images, additif)."""
    n = 128
    y, x = np.mgrid[0:n, 0:n].astype(np.float32)
    u, v = (x + 0.5) / n * 2 - 1, (y + 0.5) / n
    frames = []
    for i in range(16):
        k = i / 15
        nz = fbm(n, n, 6, 151 + i * 7, 3)
        sway = (nz - 0.5) * 0.5 * (1 - v)
        width = 0.55 * (v ** 0.7) * (1 - 0.5 * k)
        body = smooth(width, width * 0.2, np.abs(u + sway))
        tips = smooth(0.15 + 0.45 * k, 0.55 + 0.4 * k, v + (nz - 0.5) * 0.6)
        core = np.exp(-((u + sway * 0.5) / (0.18 * v + 0.03)) ** 2) * v ** 2
        frames.append(np.clip(body * tips * (0.6 + 0.4 * nz) + core * 0.6 * (1 - k), 0, 1) * (1 - k ** 3))
    sheet('flame', frames, n)


def burst_sheet():
    """Explosion : flash, boule qui gonfle en volutes et se disperse (16 images, additif)."""
    n = 128
    r, th, x, y = polar(n)
    frames = []
    for i in range(16):
        k = i / 15
        nz = fbm(n, n, 6, 171, 4)
        nz2 = fbm(n, n, 12, 172 + i, 3)
        rad = 0.55 + 0.42 * (1 - (1 - k) ** 2)
        shell = smooth(rad, rad * 0.45, r + (nz - 0.5) * 0.4)
        hollow = smooth(rad * max(0.0, 1.2 * k - 0.35), rad * (0.25 + 0.7 * k), r + (nz2 - 0.5) * 0.3) if k > 0.3 else 1
        rays = 0.5 * np.clip(np.cos(th * 9 + nz * 6) * 0.5 + 0.5, 0, 1) ** 8 * smooth(rad * 1.25, rad * 0.4, r) * (1 - k)
        flash = np.exp(-(r / 0.35) ** 2) * max(0, 1 - k * 3)
        frames.append(np.clip(shell * hollow * (0.55 + 0.65 * nz2) * (1 - k ** 2.2) * 1.15 + rays * 0.6 + flash, 0, 1))
    sheet('burst', frames, n)


def wisp():
    """Volute de vent incurvee (u le long, v en travers), pour les tourbillons et les ruees."""
    h, w = 32, 256
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    u, v = (x + 0.5) / w, (y + 0.5) / h * 2 - 1
    c = 0.25 * np.sin(u * math.pi * 1.5)
    thick = 0.15 + 0.35 * np.sin(u * math.pi)
    lum = np.exp(-((v - c) / thick) ** 2) * np.sin(u * math.pi) ** 1.2 * (0.5 + 0.5 * periodic_fbm(h, w, 12, 181))
    save_lum('wisp', np.clip(lum, 0, 1))


def main():
    os.makedirs(OUT, exist_ok=True)
    for f in (glow, spark, streak, ring, shock, wave, beam, slash, hexgrid, rune_circle, rune_mark, shield, crack, scorch, shard, rock,
              smoke_sheet, flame_sheet, burst_sheet, wisp):
        f()
        print('ok', f.__name__)


if __name__ == '__main__':
    main()
