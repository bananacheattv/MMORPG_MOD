#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Habillage des barres de vie des boss (textures/gui/boss_bar/) : pour chaque boss un cadre peint 600 x 116 (le double des
300 x 58 pixels d'interface de BossBarHud) avec son portrait (rendu de son vrai modele) dans le medaillon, et le remplissage
de la barre 468 x 26.

Le cadre laisse la fente de la barre transparente (BX = 60, BY = 19, 230 x 13 en interface) : la barre, la trainee de degats et
les effets sont dessines dessous par le jeu ; les textes (nom, niveau, vie) par-dessus, sur la plaque sombre.

Usage : python art/hud/barres_boss.py [cle ...]   (sans argument : tous)"""
import importlib
import math
import os
import random
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

ICI = os.path.dirname(os.path.abspath(__file__))
ART = os.path.join(ICI, '..')
OUT = os.path.join(ART, '..', 'src', 'main', 'resources', 'assets', 'mmorpg', 'textures', 'gui', 'boss_bar')
SS = 4                                   # sur-echantillonnage du dessin (anti-crenelage), le cadre final est a l'echelle 2
W, H = 600, 116
BAR = (120, 38, 580, 64)                 # fente de la barre (echelle 2)
MED = (56, 58, 50)                       # medaillon : centre, rayon exterieur
FILL_W, FILL_H = 468, 26


def hexc(h, a=255):
    h = h.lstrip('#')
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4)) + (a,)


# Themes : bord (sombre, moyen, clair, eclat), gemmes, teinte de la plaque, barre (sombre, moyen, clair), ornement, portrait
THEMES = {
    'defaut': dict(rim=('#2a1c10', '#7a5524', '#c8963e', '#ffe6a0'), gem='#ff7a3c', plate='#120c10', bar=('#5a0c0c', '#b81e1e', '#ff6a50'),
                   orn='filigrane', portrait=None),
    'geodrax': dict(rim=('#1c1719', '#4a3f40', '#857775', '#c9bcb6'), gem='#b57bff', plate='#0f0a16', bar=('#3a0f6a', '#8a3fd8', '#e2c0ff'),
                    orn='cristaux', portrait=('boss_donjons', 'geodrax', 345, 6, 3.0, (0.36, 0.56, 0.62)), sky='#2a1248'),
    'morvran': dict(rim=('#0a1216', '#2a3a40', '#8a6a2a', '#e8c878'), gem='#5cdcda', plate='#061014', bar=('#06343a', '#1a9aa0', '#b4fff6'),
                    orn='cordage', portrait=('boss_donjons', 'morvran', 340, 6, 3.4, (0.5, 0.2, 0.62)), sky='#0a2a30'),
    'mycorhize': dict(rim=('#140e0a', '#3c2a1a', '#6a5a44', '#c8e070'), gem='#a2e44e', plate='#0a0e0c', bar=('#28480c', '#6abb2c', '#dcff9a'),
                      orn='champignons', portrait=('boss_donjons', 'mycorhize', 340, 2, 3.0, (0.5, 0.25, 0.74)), sky='#1a1030'),
    'ronceraine': dict(rim=('#0e120a', '#2c3a1a', '#5a6e34', '#d8e8a0'), gem='#e66a7e', plate='#0c0a08', bar=('#560c1e', '#c83652', '#ffb8c0'),
                       orn='ronces', portrait=('boss_donjons', 'ronceraine', 340, 2, 3.0, (0.5, 0.2, 0.62)), sky='#1c2a14'),
    'fornax': dict(rim=('#0e0c0c', '#35302c', '#94461e', '#ffd090'), gem='#ff7a1c', plate='#0c0a09', bar=('#5a1404', '#e04a0c', '#ffdc78'),
                   orn='forge', portrait=('boss_donjons', 'fornax', 340, 4, 3.0, (0.45, 0.24, 0.55)), sky='#2a1206'),
    'ysolde': dict(rim=('#140c12', '#4a3444', '#c8ccd8', '#f4f8ff'), gem='#72d6d6', plate='#0c080c', bar=('#4a0e30', '#ae447e', '#ffc8e0'),
                   orn='bal', portrait=('boss_donjons', 'ysolde', 340, 4, 3.4, (0.5, 0.33, 0.66)), sky='#1a1028'),
    'jadeon': dict(rim=('#06140e', '#1c4a34', '#b68424', '#f4d170'), gem='#6ceba6', plate='#06100c', bar=('#0b3a26', '#2a9a5e', '#c8ffde'),
                   orn='jade', portrait=('boss_donjons', 'jadeon', 340, 4, 3.0, (0.5, 0.28, 0.6)), sky='#0e2a1e'),
    'alchimere': dict(rim=('#0c1206', '#2e3a10', '#8c6a1e', '#dfbb5a'), gem='#9ee034', plate='#080c04', bar=('#24400a', '#74b41e', '#e6ffaa'),
                      orn='alambic', portrait=('boss_donjons', 'alchimere', 330, 4, 3.4, (0.5, 0.2, 0.62)), sky='#142008'),
    'thalassar': dict(rim=('#020a12', '#164358', '#8c6a1e', '#e8c060'), gem='#52e2ee', plate='#02080e', bar=('#05404a', '#1ab4c4', '#a8fcff'),
                      orn='abysse', portrait=('boss_donjons', 'thalassar', 25, 6, 3.0, (0.6, 0.22, 0.7)), sky='#04141f'),
    'palimpseste': dict(rim=('#0a0614', '#2c1a4e', '#8c6a1e', '#e8c060'), gem='#7080ff', plate='#06040e', bar=('#1c1a5a', '#5a64e8', '#c8d2ff'),
                        orn='grimoire', portrait=('boss_donjons', 'palimpseste', 20, 4, 2.6, (0.5, 0.2, 0.62)), sky='#0a0818'),
    'invictus': dict(rim=('#140a06', '#5a4a3a', '#a88a4a', '#fff0b0'), gem='#ffd860', plate='#0e0806', bar=('#5a1410', '#b84034', '#ffd0a0'),
                     orn='arene', portrait=('boss_donjons', 'invictus', 20, 4, 3.0, (0.5, 0.16, 0.6)), sky='#2a1a10'),
    'cadran': dict(rim=('#120a06', '#4a2c16', '#b08a40', '#ffe6a0'), gem='#ffa03c', plate='#0c0806', bar=('#4a2410', '#c06a1e', '#ffd890'),
                   orn='horloge', portrait=('boss_donjons', 'cadran', 20, 4, 3.0, (0.5, 0.42, 0.56)), sky='#1e120a'),
    'cyclone': dict(rim=('#0a0e16', '#2a3444', '#8a96a6', '#e4ecf4'), gem='#78beff', plate='#060a12', bar=('#0c2a5a', '#2a78d8', '#bfe4ff'),
                    orn='tempete', portrait=('boss_donjons', 'cyclone', 20, 4, 3.0, (0.5, 0.2, 0.46)), sky='#0e1626'),
    'silence': dict(rim=('#060a0b', '#1e2a2e', '#7c8a86', '#d6ece6'), gem='#3cc8bc', plate='#040808', bar=('#04403c', '#1ea69c', '#b4fff2'),
                    orn='silence', portrait=('boss_donjons', 'silence', 20, 4, 3.0, (0.58, 0.18, 0.44)), sky='#081414'),
    'vesperal': dict(rim=('#0e0a12', '#3a2c44', '#8a6a2a', '#f4d890'), gem='#b480ff', plate='#0a0810', bar=('#2e0e52', '#8a48d0', '#e6ccff'),
                     orn='orgue', portrait=('boss_donjons', 'vesperal', 340, 4, 3.0, (0.45, 0.2, 0.6)), sky='#1a1028'),
    'gobelin_chef_de_guerre': dict(rim=('#1a1610', '#4c4232', '#8c7a58', '#d8c79a'), gem='#90d040', plate='#0e0f0a',
                                   bar=('#2e4a0e', '#6aa020', '#c8f070'), orn='rivets',
                                   portrait=('famille_gobelin', 'gobelin_chef_de_guerre', 340, 4, 8.0, (0.55, 0.2, 0.45)), sky='#1c2a10'),
    'pharaos': dict(rim=('#2a1e08', '#7a5a18', '#d8a838', '#fff0a0'), gem='#3ad0e0', plate='#120e08', bar=('#5a3a08', '#c08a18', '#ffe070'),
                    orn='filigrane', portrait=('famille_desert', 'pharaos', 340, 4, 8.0, (0.46, 0.11, 0.5)), sky='#2a2010'),
    'volcarion': dict(rim=('#140c0a', '#3a2620', '#6a4434', '#ff9a40'), gem='#ff6a12', plate='#120806', bar=('#5a1004', '#d84a0c', '#ffd86a'),
                      orn='flammes', portrait=('famille_feu', 'volcarion', 340, 4, 5.2, (0.53, 0.16, 0.5)), sky='#3a1006'),
    'borealis': dict(rim=('#0e1a24', '#3a6078', '#8ac0dc', '#f0fbff'), gem='#7fd8ff', plate='#08101a', bar=('#0c3a5a', '#2e8ac8', '#c8f0ff'),
                     orn='glace', portrait=('famille_glace', 'borealis', 20, 8, 4.8, (0.68, 0.42, 0.6)), sky='#0c2a40'),
    'nihilarque': dict(rim=('#0c0612', '#2c1a44', '#5a3a8a', '#e6c0ff'), gem='#d88cff', plate='#0a0610', bar=('#2a0a4a', '#8a2ad0', '#f0c8ff'),
                       orn='cristaux', portrait=('famille_end', 'nihilarque', 0, 8, 3.2, (0.5, 0.25, 0.55)), sky='#1a0830'),
    'matriastre': dict(rim=('#10160a', '#34481c', '#6a8a34', '#d8f080'), gem='#a8e83a', plate='#0a0e06', bar=('#2a4a06', '#6aaa14', '#d8ff80'),
                       orn='gouttes', portrait=('famille_acide', 'matriastre', 340, 4, 5.2, (0.45, 0.3, 0.45)), sky='#1a2a08'),
}


def big():
    return Image.new('RGBA', (W * SS, H * SS), (0, 0, 0, 0))


def S(v):
    return int(round(v * SS))


def down(im):
    return im.resize((im.width // SS, im.height // SS), Image.LANCZOS)


def lerp(c1, c2, t):
    return tuple(int(c1[i] + (c2[i] - c1[i]) * t) for i in range(len(c1)))


def portrait_image(spec, size):
    """Rendu du modele du boss (entity_kit), recadre sur la tete, carre size x size ; None si le modele est introuvable."""
    pkg, key, yaw, pitch, sc, (fx, fy, fs) = spec
    d = os.path.join(ART, pkg)
    if not os.path.isdir(d):
        return None
    sys.path.insert(0, ART)
    sys.path.insert(0, d)
    try:
        for name in ('style', key):
            sys.modules.pop(name, None)
        mod = importlib.import_module(key)
        import entity_kit as ek
        m = mod.build()
        if hasattr(mod, 'animations'):
            mod.animations(m)
        tex, emi = ek.build_texture(m)
        im = ek.render(m, tex, emi, yaw=yaw, pitch=pitch, scale=sc)
    except Exception as e:                       # modele absent ou incompatible : medaillon sans portrait
        print(f'  portrait {key} indisponible : {e}')
        return None
    finally:
        sys.path.remove(d)
        sys.path.remove(ART)
    side = fs * im.width
    cx, cy = fx * im.width, fy * im.height
    box = (int(cx - side / 2), int(cy - side / 2), int(cx + side / 2), int(cy + side / 2))
    canvas = Image.new('RGBA', (box[2] - box[0], box[3] - box[1]), (0, 0, 0, 0))
    canvas.alpha_composite(im, (-box[0], -box[1]))
    return canvas.resize((size, size), Image.LANCZOS)


def stone_noise(w, h, seed, base, var=18):
    rnd = np.random.default_rng(seed)
    n = rnd.normal(0, 1, (h // 4 + 1, w // 4 + 1))
    n = np.kron(n, np.ones((4, 4)))[:h, :w]
    n = (n * 0.6 + rnd.normal(0, 1, (h, w)) * 0.4) * var
    arr = np.zeros((h, w, 4), np.float32)
    for i in range(3):
        arr[..., i] = base[i] + n
    arr[..., 3] = 255
    return Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), 'RGBA')


def frame(key, th):
    rim = [hexc(c) for c in th['rim']]
    gem = hexc(th['gem'])
    plate = hexc(th['plate'])
    rnd = random.Random(sum(map(ord, key)))
    im = big()
    d = ImageDraw.Draw(im)
    # ---- plaque sombre (sous les textes), degrade et liseres
    px0, py0, px1, py1 = 78, 6, 594, 104
    shade = Image.new('RGBA', im.size, (0, 0, 0, 0))
    ImageDraw.Draw(shade).rounded_rectangle([S(px0 - 2), S(py0 + 4), S(px1 + 4), S(py1 + 6)], radius=S(16), fill=(0, 0, 0, 150))
    im.alpha_composite(shade.filter(ImageFilter.GaussianBlur(S(4))))
    grad = Image.new('RGBA', im.size, (0, 0, 0, 0))
    gd = ImageDraw.Draw(grad)
    for y in range(S(py0), S(py1)):
        t = (y - S(py0)) / (S(py1) - S(py0))
        c = lerp(lerp(plate, hexc(th.get('sky', '#000000')), 0.35), plate, t)
        gd.line([(S(px0), y), (S(px1), y)], fill=c[:3] + (236,))
    mask = Image.new('L', im.size, 0)
    ImageDraw.Draw(mask).rounded_rectangle([S(px0), S(py0), S(px1), S(py1)], radius=S(14), fill=255)
    im.paste(grad, (0, 0), mask)
    band = Image.new('L', im.size, 0)
    bd = ImageDraw.Draw(band)
    bd.rounded_rectangle([S(px0), S(py0), S(px1), S(py1)], radius=S(14), fill=255)
    bd.rounded_rectangle([S(px0 + 5), S(py0 + 5), S(px1 - 5), S(py1 - 5)], radius=S(10), fill=0)
    im.paste(stone_noise(im.width, im.height, len(key), rim[1], 22 if th['orn'] in ('cristaux', 'rivets') else 8), (0, 0), band)
    d.rounded_rectangle([S(px0), S(py0), S(px1), S(py1)], radius=S(14), outline=rim[0], width=S(2))
    d.rounded_rectangle([S(px0 + 1.5), S(py0 + 1.5), S(px1 - 1.5), S(py1 - 1.5)], radius=S(13), outline=rim[2][:3] + (150,), width=S(1))
    d.rounded_rectangle([S(px0 + 5), S(py0 + 5), S(px1 - 5), S(py1 - 5)], radius=S(10), outline=rim[0], width=S(1))
    # ---- fente de la barre : chanfrein sombre puis bord clair, interieur transparent
    x0, y0, x1, y1 = BAR
    d.rounded_rectangle([S(x0 - 7), S(y0 - 7), S(x1 + 7), S(y1 + 7)], radius=S(8), fill=rim[0])
    d.rounded_rectangle([S(x0 - 5), S(y0 - 5), S(x1 + 5), S(y1 + 5)], radius=S(6), fill=rim[2])
    d.rounded_rectangle([S(x0 - 3), S(y0 - 3), S(x1 + 3), S(y1 + 3)], radius=S(4), fill=rim[1])
    d.rounded_rectangle([S(x0 - 1), S(y0 - 1), S(x1 + 1), S(y1 + 1)], radius=S(2), fill=(8, 6, 10, 255))
    d.line([(S(x0 - 4), S(y0 - 5)), (S(x1 + 4), S(y0 - 5))], fill=rim[3][:3] + (160,), width=S(1))
    # embouts de la fente : petits fleurons a gauche et a droite
    for ex, sgn in ((x0 - 7, -1), (x1 + 7, 1)):
        cy = (y0 + y1) / 2
        pts = [(S(ex), S(cy - 9)), (S(ex + 9 * sgn), S(cy)), (S(ex), S(cy + 9))]
        d.polygon(pts, fill=rim[2], outline=rim[0])
        d.ellipse([S(ex + 3 * sgn - 2.5), S(cy - 2.5), S(ex + 3 * sgn + 2.5), S(cy + 2.5)], fill=gem)
    ornament(im, th, rim, gem, rnd)
    # ---- medaillon (portrait)
    cx, cy, r = MED
    sh = Image.new('RGBA', im.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh).ellipse([S(cx - r - 2), S(cy - r + 3), S(cx + r + 4), S(cy + r + 7)], fill=(0, 0, 0, 170))
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(S(4))))
    d = ImageDraw.Draw(im)
    d.ellipse([S(cx - r), S(cy - r), S(cx + r), S(cy + r)], fill=rim[0])
    d.ellipse([S(cx - r + 2), S(cy - r + 2), S(cx + r - 2), S(cy + r - 2)], fill=rim[2])
    d.ellipse([S(cx - r + 5), S(cy - r + 5), S(cx + r - 5), S(cy + r - 5)], fill=rim[1])
    ri = r - 9
    sky = hexc(th.get('sky', '#1a1420'))
    bg = Image.new('RGBA', im.size, (0, 0, 0, 0))
    bgd = ImageDraw.Draw(bg)
    for k in range(S(ri), 0, -1):
        t = k / S(ri)
        bgd.ellipse([S(cx) - k, S(cy) - k, S(cx) + k, S(cy) + k], fill=lerp(lerp(sky, (255, 255, 255, 255), 0.18), (6, 4, 8, 255), t ** 1.6))
    im.alpha_composite(bg)
    if th.get('portrait'):
        p = portrait_image(th['portrait'], S(2 * ri + 6))
        if p is not None:
            pm = Image.new('L', im.size, 0)
            ImageDraw.Draw(pm).ellipse([S(cx - ri), S(cy - ri), S(cx + ri), S(cy + ri)], fill=255)
            layer = Image.new('RGBA', im.size, (0, 0, 0, 0))
            layer.alpha_composite(p, (S(cx - ri - 3), S(cy - ri - 3)))
            clipped = Image.new('RGBA', im.size, (0, 0, 0, 0))
            clipped.paste(layer, (0, 0), Image.fromarray(np.minimum(np.asarray(pm), np.asarray(layer.split()[3]))))
            im.alpha_composite(clipped)
    else:
        emblem(im, cx, cy, ri, rim, gem)
    d = ImageDraw.Draw(im)
    # vignette interieure et reflet
    vg = Image.new('RGBA', im.size, (0, 0, 0, 0))
    ImageDraw.Draw(vg).ellipse([S(cx - ri), S(cy - ri), S(cx + ri), S(cy + ri)], outline=(0, 0, 0, 170), width=S(5))
    im.alpha_composite(vg.filter(ImageFilter.GaussianBlur(S(2))))
    d.arc([S(cx - ri + 3), S(cy - ri + 3), S(cx + ri - 3), S(cy + ri - 3)], 200, 300, fill=(255, 255, 255, 70), width=S(2))
    d.ellipse([S(cx - ri), S(cy - ri), S(cx + ri), S(cy + ri)], outline=rim[0], width=S(2))
    # gemmes du medaillon (4 points cardinaux)
    for a in (90, 210, 330):
        gx, gy = cx + math.cos(math.radians(a)) * (r - 3.5), cy + math.sin(math.radians(a)) * (r - 3.5)
        gemstone(d, gx, gy, 5.5, gem, rim[0])
    out = down(im)
    a = np.asarray(out).copy()
    a[BAR[1]:BAR[3], BAR[0]:BAR[2], 3] = 0
    return Image.fromarray(a, 'RGBA')


def gemstone(d, x, y, rr, gem, dark):
    pts = [(S(x), S(y - rr)), (S(x + rr), S(y)), (S(x), S(y + rr)), (S(x - rr), S(y))]
    d.polygon(pts, fill=gem, outline=dark)
    light = lerp(gem, (255, 255, 255, 255), 0.6)
    d.polygon([(S(x), S(y - rr + 1.5)), (S(x + rr * 0.45), S(y - rr * 0.1)), (S(x), S(y)), (S(x - rr * 0.45), S(y - rr * 0.1))], fill=light)


def ornament(im, th, rim, gem, rnd):
    d = ImageDraw.Draw(im)
    o = th['orn']
    if o == 'cristaux':
        # grappes de cristaux qui percent le bord de la plaque (haut droite, bas, extremite droite)
        # grappe a l'extremite droite (vers le haut et la droite), petites grappes sous la plaque, eclats autour du medaillon
        for (bx, by, ang, n, size, spread) in ((574, 102, -98, 6, 46, 34), (594, 52, -50, 2, 12, 14), (250, 102, 75, 3, 12, 30),
                                                (450, 102, 100, 3, 11, 30), (20, 22, -130, 3, 22, 25), (14, 92, 150, 2, 16, 20)):
            for k in range(n):
                a = math.radians(ang + (k - (n - 1) / 2) * spread / max(1, n - 1) * 2 + rnd.uniform(-6, 6))
                ln = size * (1.0 if k == n // 2 else rnd.uniform(0.5, 0.8))
                prism(d, bx + rnd.uniform(-3, 3), by + rnd.uniform(-2, 2), a, ln, max(2.0, ln * 0.2), gem, rim[0])
    elif o == 'glace':
        for (bx, by, ang, n, size) in ((560, 8, -80, 4, 22), (430, 6, -95, 3, 14), (590, 60, -5, 3, 18), (320, 104, 92, 3, 12)):
            for k in range(n):
                a = math.radians(ang + rnd.uniform(-25, 25))
                prism(d, bx + rnd.uniform(-6, 6), by, a, size * rnd.uniform(0.6, 1.0), size * 0.18, gem, rim[0])
    elif o == 'flammes':
        for k in range(9):
            bx = 200 + k * 46 + rnd.uniform(-8, 8)
            h = rnd.uniform(8, 16)
            flame(d, bx, 8, h, gem, rim[3])
        flame(d, 590, 50, 22, gem, rim[3], side=True)
    elif o == 'rivets':
        for x in range(110, 590, 34):
            for y in (12, 98):
                d.ellipse([S(x - 3), S(y - 3), S(x + 3), S(y + 3)], fill=rim[2], outline=rim[0])
                d.ellipse([S(x - 1.5), S(y - 2), S(x + 0.5), S(y)], fill=rim[3])
        for (bx, by, ang) in ((575, 8, -60), (590, 70, 10), (100, 6, -120)):
            a = math.radians(ang)
            prism(d, bx, by, a, 18, 5, hexc('#e8dcc0'), rim[0])          # defenses
    elif o == 'champignons':
        # petits champignons a chapeau bleu-vert tachete qui poussent sur le bord, filaments de mycelium qui pendent dessous
        stem, stem_d = hexc('#cbbea2'), hexc('#5e5042')
        cap, cap_d, cap_l = hexc('#1f5e6a'), hexc('#0f1d2e'), hexc('#45a49a')
        gill = hexc('#7c3aa4')
        for (x, h, r) in ((132, 4, 5), (143, 3, 4), (238, 5, 6), (249, 3, 4), (360, 4, 5), (470, 5, 6), (482, 3, 4), (562, 4, 5), (576, 6, 6)):
            y = 13
            d.rectangle([S(x - 1.6), S(y - h), S(x + 1.6), S(y + 1)], fill=stem, outline=stem_d)
            d.rectangle([S(x - r + 1), S(y - h - 1), S(x + r - 1), S(y - h + 0.6)], fill=gill)
            d.pieslice([S(x - r), S(y - h - r * 0.9), S(x + r), S(y - h + r * 0.9)], 180, 360, fill=cap, outline=cap_d)
            d.arc([S(x - r + 1.5), S(y - h - r * 0.7), S(x + r - 1.5), S(y - h + r * 0.7)], 200, 260, fill=cap_l, width=S(1))
            for k in range(2 if r > 6 else 1):
                sx, sy = x + rnd.uniform(-r * 0.5, r * 0.5), y - h - rnd.uniform(1.5, r * 0.6)
                d.ellipse([S(sx - 1.1), S(sy - 1.1), S(sx + 1.1), S(sy + 1.1)], fill=gem)
        thread = hexc('#d4cede', 170)
        for k in range(10):
            x = 150 + k * 44 + rnd.uniform(-10, 10)
            ln = rnd.uniform(6, 16)
            pts = [(x + math.sin(t * 2.0 + k) * 1.6, 103 + t * ln) for t in [i / 8 for i in range(9)]]
            d.line([(S(px), S(py)) for px, py in pts], fill=thread, width=S(1))
            d.ellipse([S(pts[-1][0] - 1.4), S(pts[-1][1] - 1.4), S(pts[-1][0] + 1.4), S(pts[-1][1] + 1.4)], fill=gem[:3] + (200,))
    elif o == 'forge':
        # plaques rivetees de cuivre le long des bords, braises qui montent, chaines qui pendent dessous ; enclume et marteau au bout
        cu, cu_d, cu_l = hexc('#94461e'), hexc('#2a1006'), hexc('#eca85e')
        iron, iron_d, iron_l = hexc('#47403a'), hexc('#0e0c0c'), hexc('#786d62')
        for y in (9, 101):
            for x in range(104, 512, 6):
                d.rectangle([S(x - 2.6), S(y - 2.2), S(x + 2.6), S(y + 2.2)], fill=iron, outline=iron_d)
            for x in range(110, 512, 30):
                d.ellipse([S(x - 2.8), S(y - 2.8), S(x + 2.8), S(y + 2.8)], fill=cu, outline=cu_d)
                d.ellipse([S(x - 1.4), S(y - 1.8), S(x + 0.2), S(y - 0.4)], fill=cu_l)
        for k in range(18):
            x, y = 120 + rnd.uniform(0, 390), rnd.uniform(1, 7)
            rr = rnd.uniform(0.7, 1.5)
            d.ellipse([S(x - rr), S(y - rr), S(x + rr), S(y + rr)], fill=gem if k % 3 else hexc('#ffdc78'))
        for k in range(6):
            x = 150 + k * 64 + rnd.uniform(-8, 8)
            ln = int(rnd.uniform(3, 6))
            for j in range(ln):
                yy = 105 + j * 3.2
                if j % 2:
                    d.rectangle([S(x - 0.8), S(yy - 1.6), S(x + 0.8), S(yy + 1.6)], outline=iron_l, width=S(0.8))
                else:
                    d.ellipse([S(x - 1.6), S(yy - 1.6), S(x + 1.6), S(yy + 1.6)], outline=iron_l, width=S(0.8))
        ax, ay = 540, 13                                               # enclume
        d.polygon([(S(ax - 26), S(ay - 6)), (S(ax + 22), S(ay - 6)), (S(ax + 22), S(ay + 2)), (S(ax - 10), S(ay + 2)), (S(ax - 26), S(ay - 2))],
                  fill=iron, outline=iron_d)
        d.line([(S(ax - 24), S(ay - 5.5)), (S(ax + 21), S(ay - 5.5))], fill=iron_l, width=S(1))
        d.rectangle([S(ax - 7), S(ay + 2), S(ax + 9), S(ay + 9)], fill=iron, outline=iron_d)
        d.rectangle([S(ax - 13), S(ay + 9), S(ax + 15), S(ay + 14)], fill=iron, outline=iron_d)
        d.rectangle([S(ax - 18), S(ay - 6.5), S(ax + 8), S(ay - 5)], fill=gem)
        hx, hy = 584, 15                                               # marteau pose en travers
        d.line([(S(hx - 18), S(hy + 14)), (S(hx - 2), S(hy - 2))], fill=cu_d, width=S(3.4))
        d.line([(S(hx - 18), S(hy + 14)), (S(hx - 2), S(hy - 2))], fill=cu, width=S(2))
        d.polygon([(S(hx - 9), S(hy - 13)), (S(hx + 6), S(hy + 2)), (S(hx - 1), S(hy + 9)), (S(hx - 16), S(hy - 6))], fill=iron, outline=iron_d)
        d.line([(S(hx - 8), S(hy - 11)), (S(hx + 4), S(hy + 1))], fill=iron_l, width=S(1))
    elif o == 'alambic':
        # tuyaux de cuivre rivetes le long du bord haut, gouttes d'acide qui pendent dessous, fiole ronde de vitriol au bout
        cu, cu_d, cu_l = hexc('#b8602a'), hexc('#3a1606'), hexc('#eca85e')
        ac, ac_d, ac_l = hexc('#9ee034'), hexc('#2c4a08'), hexc('#f0ffb4')
        d.rectangle([S(110), S(2), S(514), S(8)], fill=cu, outline=cu_d)
        d.line([(S(112), S(4)), (S(512), S(4))], fill=cu_l, width=S(1))
        for x in range(130, 512, 46):                                  # bagues rivetees
            d.rectangle([S(x - 3), S(0), S(x + 3), S(10)], fill=hexc('#dfbb5a'), outline=cu_d)
            d.ellipse([S(x - 1), S(4), S(x + 1), S(6)], fill=cu_d)
        for k, x in enumerate(range(150, 512, 62)):                    # gouttes d'acide sous la plaque
            ln = (8, 5, 10, 6, 7, 4)[k % 6]
            d.line([(S(x), S(100)), (S(x), S(100 + ln))], fill=ac, width=S(2))
            d.ellipse([S(x - 2), S(100 + ln), S(x + 2), S(104 + ln)], fill=ac_l, outline=ac_d)
        bx, by = 566, 56                                               # fiole ronde
        d.rectangle([S(bx - 7), S(by - 44), S(bx + 7), S(by - 22)], fill=hexc('#38605c'), outline=hexc('#0a1416'), width=S(2))
        d.rectangle([S(bx - 9), S(by - 48), S(bx + 9), S(by - 42)], fill=hexc('#8c5e36'), outline=cu_d)
        d.ellipse([S(bx - 30), S(by - 28), S(bx + 30), S(by + 32)], fill=hexc('#1a302f'), outline=hexc('#0a1416'), width=S(2))
        d.chord([S(bx - 27), S(by - 25), S(bx + 27), S(by + 29)], 0, 180, fill=ac)
        d.line([(S(bx - 26), S(by + 2)), (S(bx + 26), S(by + 2))], fill=ac_l, width=S(1))
        for (cx, cy, rr) in ((-10, 14, 4), (6, 20, 3), (12, 8, 2), (-4, 24, 2)):
            d.ellipse([S(bx + cx - rr), S(by + cy - rr), S(bx + cx + rr), S(by + cy + rr)], outline=ac_l, width=S(1))
        d.arc([S(bx - 22), S(by - 20), S(bx + 10), S(by + 14)], 200, 260, fill=hexc('#c0e0d8'), width=S(2))
    elif o == 'grimoire':
        # rayonnage de dos de livres sur le bord haut (cuirs violet, bleu, sang, nerfs d'or), chaine qui pend sous la plaque
        # avec un cadenas d'or, grimoire ouvert au bout avec l'oeil arcanique et la plume
        au, au_d, au_l = hexc('#d8a838'), hexc('#4a3008'), hexc('#fff0b4')
        cuirs = [hexc(c) for c in ('#5a2a7a', '#22346a', '#7a2a26', '#3e1a5a', '#2c4a82', '#8a3a30')]
        x, k = 112, 0
        while x < 508:                                                 # dos de livres serres
            w = (7, 9, 6, 8, 10, 7, 9)[k % 7]
            h = (8, 10, 7, 9, 8, 11, 9)[k % 7]
            c = cuirs[k % len(cuirs)]
            d.rectangle([S(x), S(10 - h), S(x + w - 1), S(10)], fill=c, outline=hexc('#08040e'))
            d.line([(S(x + 1), S(10 - h + 2)), (S(x + w - 2), S(10 - h + 2))], fill=au, width=S(1))
            d.line([(S(x + 1), S(8)), (S(x + w - 2), S(8))], fill=au_d, width=S(1))
            x += w + 1
            k += 1
        d.rectangle([S(110), S(9), S(514), S(12)], fill=hexc('#3a2410'), outline=hexc('#140a04'))
        for x0 in range(150, 500, 120):                                # chaines qui pendent avec cadenas
            for j in range(2):
                yy = 100 + j * 3.0
                d.ellipse([S(x0 - 1.6), S(yy), S(x0 + 1.6), S(yy + 3.2)], outline=hexc('#8a8e98'), width=S(1))
            d.arc([S(x0 - 2.5), S(105), S(x0 + 2.5), S(110)], 180, 360, fill=au_d, width=S(1))
            d.rectangle([S(x0 - 3.5), S(107.5), S(x0 + 3.5), S(113)], fill=au, outline=au_d)
            d.point([(S(x0), S(110))], fill=au_d)
        bx, by = 566, 58                                               # grimoire ouvert
        d.polygon([(S(bx - 32), S(by - 4)), (S(bx), S(by + 2)), (S(bx), S(by + 26)), (S(bx - 32), S(by + 18))], fill=hexc('#5a2a7a'), outline=hexc('#140a1e'))
        d.polygon([(S(bx + 32), S(by - 4)), (S(bx), S(by + 2)), (S(bx), S(by + 26)), (S(bx + 32), S(by + 18))], fill=hexc('#5a2a7a'), outline=hexc('#140a1e'))
        d.polygon([(S(bx - 29), S(by - 7)), (S(bx), S(by - 1)), (S(bx), S(by + 22)), (S(bx - 29), S(by + 14))], fill=hexc('#e8dec2'), outline=hexc('#8a7a58'))
        d.polygon([(S(bx + 29), S(by - 7)), (S(bx), S(by - 1)), (S(bx), S(by + 22)), (S(bx + 29), S(by + 14))], fill=hexc('#e8dec2'), outline=hexc('#8a7a58'))
        for j in range(5):                                             # lignes de texte
            yl = by - 2 + j * 4
            d.line([(S(bx - 25), S(yl - 3)), (S(bx - 4), S(yl + 1))], fill=hexc('#3a3450'), width=S(1))
            d.line([(S(bx + 4), S(yl + 1)), (S(bx + 25), S(yl - 3))], fill=hexc('#3a3450'), width=S(1))
        d.ellipse([S(bx - 15), S(by - 40), S(bx + 15), S(by - 16)], fill=au, outline=au_d, width=S(2))   # oeil arcanique serti
        d.ellipse([S(bx - 11), S(by - 36), S(bx + 11), S(by - 20)], fill=hexc('#2a2c96'))
        d.ellipse([S(bx - 7), S(by - 33), S(bx + 7), S(by - 23)], fill=gem)
        d.ellipse([S(bx - 2.5), S(by - 31), S(bx + 2.5), S(by - 25)], fill=hexc('#04040c'))
        d.ellipse([S(bx - 5), S(by - 32), S(bx - 2), S(by - 29)], fill=hexc('#e4ecff'))
        d.line([(S(bx + 14), S(by + 30)), (S(bx + 40), S(by - 22))], fill=hexc('#d8d0c0'), width=S(2))   # plume
        d.polygon([(S(bx + 40), S(by - 22)), (S(bx + 30), S(by - 8)), (S(bx + 26), S(by - 12)), (S(bx + 37), S(by - 26))], fill=hexc('#eee8f4'), outline=hexc('#8a8498'))
    elif o == 'arene':
        # corniche de marbre a meandre d'or sur le bord haut, branches de laurier aux deux bouts, draperie pourpre en festons
        # sous la plaque (glands d'or), scutum pourpre au laurier d'or et glaive croise au bout
        au, au_d, au_l = hexc('#d8a838'), hexc('#4a3008'), hexc('#fff0b4')
        mar, mar_d, mar_l = hexc('#d8d2c6'), hexc('#6a6458'), hexc('#f8f4ec')
        pou, pou_d = hexc('#8a2a22'), hexc('#3a0c08')
        d.rectangle([S(110), S(2), S(514), S(11)], fill=mar, outline=mar_d)                 # corniche
        d.line([(S(111), S(3)), (S(513), S(3))], fill=mar_l, width=S(1))
        for x0 in range(114, 508, 8):                                                       # meandre (grecque)
            d.line([(S(x0), S(9)), (S(x0), S(5)), (S(x0 + 5), S(5)), (S(x0 + 5), S(8)), (S(x0 + 2.5), S(8)), (S(x0 + 2.5), S(6.5))], fill=au_d, width=S(1))
        for side in (-1, 1):                                                                # laurier sous la corniche
            for j in range(11):
                lx = 312 + side * (10 + j * 8.5)
                ly = 15 + 0.012 * (j * 8.5) ** 1.35
                d.line([(S(lx - side * 8.5), S(ly - 0.3)), (S(lx), S(ly))], fill=au_d, width=S(1))
                for up in (-1, 1):
                    cx, cy = lx + side * 2.5, ly + up * 2.6
                    ang = side * (35 if up < 0 else -35)
                    pts = []
                    for t in range(12):
                        a = t / 11 * math.pi * 2
                        px, py = math.cos(a) * 3.6, math.sin(a) * 1.4
                        ca, sa = math.cos(math.radians(ang)), math.sin(math.radians(ang))
                        pts.append((S(cx + px * ca - py * sa), S(cy + px * sa + py * ca)))
                    d.polygon(pts, fill=au if (j + up) % 2 else au_l, outline=au_d)
        d.ellipse([S(306), S(10), S(318), S(22)], fill=au, outline=au_d, width=S(1))
        d.ellipse([S(309), S(13), S(315), S(19)], fill=hexc('#b84034'), outline=au_d)
        for x0 in range(132, 500, 46):                                                      # festons de draperie
            d.chord([S(x0), S(88), S(x0 + 46), S(112)], 0, 180, fill=pou, outline=pou_d)
            d.arc([S(x0 + 4), S(92), S(x0 + 42), S(108)], 10, 170, fill=hexc('#b84034'), width=S(1))
            d.line([(S(x0), S(98)), (S(x0), S(106))], fill=au, width=S(1))
            d.ellipse([S(x0 - 2), S(105), S(x0 + 2), S(110)], fill=au, outline=au_d)
        bx, by = 548, 20                                                                    # glaive croise derriere le scutum
        d.line([(S(bx - 24), S(by + 14)), (S(bx + 26), S(by - 14))], fill=hexc('#cfd4dc'), width=S(3))
        d.line([(S(bx - 24), S(by + 14)), (S(bx + 26), S(by - 14))], fill=hexc('#f4f6fa'), width=S(1))
        d.polygon([(S(bx + 26), S(by - 15.5)), (S(bx + 33), S(by - 19)), (S(bx + 27.5), S(by - 12.5))], fill=hexc('#f4f6fa'))
        d.line([(S(bx - 27), S(by + 8)), (S(bx - 20), S(by + 19))], fill=au, width=S(3))
        d.line([(S(bx - 24), S(by + 14)), (S(bx - 31), S(by + 18))], fill=hexc('#5a3018'), width=S(4))
        d.rounded_rectangle([S(bx - 11), S(by - 15), S(bx + 11), S(by + 15)], radius=S(4), fill=pou, outline=au_d, width=S(2))   # scutum
        d.rounded_rectangle([S(bx - 8.5), S(by - 12.5), S(bx + 8.5), S(by + 12.5)], radius=S(3), outline=au, width=S(1))
        d.line([(S(bx - 8.5), S(by)), (S(bx + 8.5), S(by))], fill=au, width=S(1))
        d.line([(S(bx), S(by - 12.5)), (S(bx), S(by + 12.5))], fill=au, width=S(1))
        d.ellipse([S(bx - 3.5), S(by - 3.5), S(bx + 3.5), S(by + 3.5)], fill=au, outline=au_d, width=S(1))
    elif o == 'horloge':
        # corniche de noyer en marqueterie (losanges clairs) cerclee de laiton sur le bord haut, rang de dents d'engrenage,
        # poids d'horloge a coucou (pommes de pin) qui pendent sous la plaque, petit cadran d'email au bout avec ses aiguilles
        la, la_d, la_l = hexc('#d8a848'), hexc('#4a3008'), hexc('#fff0b4')
        noy, noy_d, noy_l = hexc('#5a3418'), hexc('#1e0e06'), hexc('#9a6a3a')
        d.rectangle([S(110), S(1), S(514), S(11)], fill=noy, outline=noy_d)                # corniche de noyer
        d.line([(S(111), S(2)), (S(513), S(2))], fill=la, width=S(1))
        d.line([(S(111), S(10)), (S(513), S(10))], fill=la_d, width=S(1))
        for x0 in range(116, 508, 12):                                                      # marqueterie
            d.polygon([(S(x0), S(6)), (S(x0 + 4), S(3.5)), (S(x0 + 8), S(6)), (S(x0 + 4), S(8.5))], fill=noy_l, outline=noy_d)
            d.point([(S(x0 + 4), S(6))], fill=la_l)
        for x0 in range(112, 512, 6):                                                       # dents d'engrenage
            d.polygon([(S(x0), S(11)), (S(x0 + 4), S(11)), (S(x0 + 3.2), S(14)), (S(x0 + 0.8), S(14))], fill=la, outline=la_d)
        for k, x0 in enumerate(range(150, 500, 88)):                                        # poids qui pendent
            ln = (6, 10, 4, 8)[k % 4]
            for j in range(0, ln, 3):
                d.ellipse([S(x0 - 1.4), S(100 + j), S(x0 + 1.4), S(103 + j)], outline=hexc('#a88a50'), width=S(1))
            yy = 100 + ln
            d.rounded_rectangle([S(x0 - 3.5), S(yy), S(x0 + 3.5), S(yy + 11)], radius=S(3), fill=hexc('#6a4a2a'), outline=la_d)
            for j in range(3):
                d.arc([S(x0 - 3.5), S(yy + 1 + j * 3), S(x0 + 3.5), S(yy + 5 + j * 3)], 20, 160, fill=la, width=S(1))
            d.polygon([(S(x0 - 2), S(yy)), (S(x0 + 2), S(yy)), (S(x0), S(yy - 2))], fill=la)
        bx, by = 548, 20                                                                    # cadran d'email au bout
        d.ellipse([S(bx - 17), S(by - 17), S(bx + 17), S(by + 17)], fill=la, outline=la_d, width=S(2))
        d.ellipse([S(bx - 14), S(by - 14), S(bx + 14), S(by + 14)], fill=hexc('#f4ecd6'), outline=hexc('#8a6a30'), width=S(1))
        for k in range(12):
            a = math.radians(k * 30)
            r0, r1 = (9.5, 13) if k % 3 == 0 else (11, 13)
            d.line([(S(bx + r0 * math.sin(a)), S(by - r0 * math.cos(a))), (S(bx + r1 * math.sin(a)), S(by - r1 * math.cos(a)))],
                   fill=hexc('#2a1a10'), width=S(2 if k % 3 == 0 else 1))
        d.line([(S(bx), S(by)), (S(bx + 6.5 * math.sin(math.radians(300))), S(by - 6.5 * math.cos(math.radians(300))))], fill=hexc('#1a1008'), width=S(2))
        d.line([(S(bx), S(by)), (S(bx + 10.5 * math.sin(math.radians(60))), S(by - 10.5 * math.cos(math.radians(60))))], fill=hexc('#1a1008'), width=S(1))
        d.ellipse([S(bx - 2), S(by - 2), S(bx + 2), S(by + 2)], fill=gem, outline=la_d)
    elif o == 'tempete':
        # corniche de marbre d'orage fendue sur le bord haut, nuees qui roulent dessus, eclairs qui tombent sous la plaque,
        # oeil du cyclone au bout dans un tourbillon de nuages
        bo, bo_l = hexc('#78beff'), hexc('#f4fbff')
        mar, mar_d, mar_l = hexc('#7a8692'), hexc('#2a3240'), hexc('#c0cad2')
        nu, nu_d = hexc('#b8bec8'), hexc('#5a6270')
        d.rectangle([S(110), S(3), S(514), S(11)], fill=mar, outline=mar_d)
        d.line([(S(111), S(4)), (S(513), S(4))], fill=mar_l, width=S(1))
        for x0 in range(130, 500, 37):                                                      # felures de foudre dans la corniche
            pts = [(S(x0), S(4)), (S(x0 + 3), S(7)), (S(x0 + 1), S(8)), (S(x0 + 4), S(11))]
            d.line(pts, fill=bo, width=S(1))
        for k, x0 in enumerate(range(118, 506, 22)):                                        # nuees qui roulent sur la corniche
            rr = (5, 7, 6, 8, 5, 6)[k % 6]
            d.ellipse([S(x0 - rr), S(3 - rr * 0.6), S(x0 + rr), S(3 + rr * 0.6)], fill=nu, outline=nu_d)
        for k, x0 in enumerate(range(150, 500, 70)):                                        # eclairs sous la plaque
            ln = (12, 8, 14, 9, 11)[k % 5]
            pts = [(S(x0), S(100)), (S(x0 + 3), S(100 + ln * 0.4)), (S(x0 - 1), S(100 + ln * 0.55)), (S(x0 + 2), S(100 + ln))]
            d.line(pts, fill=bo, width=S(2))
            d.line(pts, fill=bo_l, width=S(1))
        bx, by = 548, 20                                                                    # oeil du cyclone
        for k in range(4):
            rr = 18 - k * 3.5
            d.arc([S(bx - rr), S(by - rr * 0.8), S(bx + rr), S(by + rr * 0.8)], 200 + k * 40, 520 + k * 40, fill=nu if k % 2 == 0 else nu_d, width=S(3))
        d.ellipse([S(bx - 8), S(by - 6), S(bx + 8), S(by + 6)], fill=hexc('#e4ecf4'), outline=mar_d, width=S(1))
        d.ellipse([S(bx - 5), S(by - 5), S(bx + 5), S(by + 5)], fill=bo, outline=hexc('#1a52c0'))
        d.ellipse([S(bx - 2), S(by - 2), S(bx + 2), S(by + 2)], fill=hexc('#060a14'))
        d.point([(S(bx - 2.5), S(by - 2.5))], fill=bo_l)
    elif o == 'silence':
        # corniche de basalte de la cite engloutie, cloches muettes (sans battant) qui pendent a des chainettes, couture sarcelle
        # sous la plaque (la bouche cousue), masque aux yeux vides au bout dans une aureole de fer brisee
        te, te_l = hexc('#3cc8bc'), hexc('#b4fff2')
        ba, ba_d, ba_l = hexc('#33444a'), hexc('#0a0f11'), hexc('#748a8e')
        br, br_d, br_l = hexc('#a07830'), hexc('#3a2810'), hexc('#dcb860')
        fe = hexc('#3c4146')
        d.rectangle([S(110), S(3), S(514), S(10)], fill=ba, outline=ba_d)
        d.line([(S(111), S(4)), (S(513), S(4))], fill=ba_l, width=S(1))
        for x0 in range(124, 506, 31):                                                      # felures sarcelle
            d.line([(S(x0), S(5)), (S(x0 + 2), S(7)), (S(x0 + 1), S(9))], fill=te, width=S(1))
        for k, x0 in enumerate(range(150, 500, 58)):                                        # cloches muettes sous la plaque
            ln = (4, 7, 5, 8, 6, 5)[k % 6]
            d.line([(S(x0), S(100)), (S(x0), S(100 + ln))], fill=fe, width=S(1))
            y0 = 100 + ln
            d.polygon([(S(x0 - 2), S(y0)), (S(x0 + 2), S(y0)), (S(x0 + 4), S(y0 + 7)), (S(x0 - 4), S(y0 + 7))], fill=br, outline=br_d)
            d.line([(S(x0 - 5), S(y0 + 7)), (S(x0 + 5), S(y0 + 7))], fill=br_l, width=S(1))
        for x0 in range(140, 500, 12):                                                      # couture : points croises
            d.line([(S(x0), S(97)), (S(x0 + 6), S(97))], fill=hexc('#1e2a2e'), width=S(1))
            d.line([(S(x0 + 3), S(95)), (S(x0 + 3), S(99))], fill=te, width=S(1))
        bx, by = 548, 20                                                                    # masque dans l'aureole brisee
        for a0, a1 in ((200, 280), (300, 380), (400, 470)):
            d.arc([S(bx - 17), S(by - 17), S(bx + 17), S(by + 17)], a0, a1, fill=fe, width=S(3))
        d.ellipse([S(bx - 8), S(by - 11), S(bx + 8), S(by + 11)], fill=hexc('#bfc1bb'), outline=hexc('#3a3c3a'), width=S(1))
        for sx in (-1, 1):
            d.line([(S(bx + sx * 4 - 2), S(by - 3)), (S(bx + sx * 4 + 2), S(by - 3))], fill=hexc('#040808'), width=S(2))
            d.line([(S(bx + sx * 4), S(by - 1)), (S(bx + sx * 4), S(by + 4))], fill=te, width=S(1))
        d.line([(S(bx - 4), S(by + 6)), (S(bx + 4), S(by + 6))], fill=hexc('#5a5d5a'), width=S(1))
        for x in (-3, 0, 3):
            d.line([(S(bx + x), S(by + 4.5)), (S(bx + x), S(by + 7.5))], fill=te_l, width=S(1))
    elif o == 'abysse':
        # frise d'or du temple englouti en vagues le long du bord haut (perles de nacre), algues qui pendent sous la plaque
        # semees de points luminescents, branche de corail et coquille d'or au bout
        au, au_d, au_l = hexc('#d8a838'), hexc('#4a3008'), hexc('#fff0b4')
        cy_, cy_d = hexc('#52e2ee'), hexc('#0a5060')
        d.rectangle([S(110), S(3), S(514), S(9)], fill=au_d)
        pts = [(S(x), S(6 + 2.6 * math.sin(x * 0.12))) for x in range(110, 515, 2)]
        d.line(pts, fill=au, width=S(3))
        d.line([(x, y - S(1)) for x, y in pts], fill=au_l, width=S(1))
        for x in range(128, 512, 26):                                  # perles de nacre
            d.ellipse([S(x - 2), S(8), S(x + 2), S(12)], fill=hexc('#e8f2ee'), outline=hexc('#5a7a74'))
        for k, x in enumerate(range(140, 512, 44)):                     # algues qui pendent
            ln = (12, 8, 15, 9, 11, 7, 13, 10, 9)[k % 9]
            pts = [(S(x + 2.0 * math.sin(j * 0.9 + k)), S(100 + j)) for j in range(0, ln + 1)]
            d.line(pts, fill=hexc('#1e6a50'), width=S(2))
            d.ellipse([S(x - 1.2), S(100 + ln - 1), S(x + 1.2), S(100 + ln + 1.4)], fill=cy_)
        bx, by = 566, 54                                               # coquille d'or et corail
        for k in range(5):                                             # branches de corail derriere
            a = math.radians(-60 + k * 30)
            d.line([(S(bx), S(by + 20)), (S(bx + 34 * math.sin(a)), S(by + 20 - 40 * math.cos(a)))], fill=hexc('#c04a3a'), width=S(4))
            d.ellipse([S(bx + 34 * math.sin(a) - 3), S(by + 20 - 40 * math.cos(a) - 3), S(bx + 34 * math.sin(a) + 3), S(by + 20 - 40 * math.cos(a) + 3)],
                      fill=hexc('#f07a5e'))
        d.pieslice([S(bx - 28), S(by - 26), S(bx + 28), S(by + 30)], 180, 360, fill=au, outline=au_d, width=S(2))
        for k in range(7):                                             # cotes de la coquille
            a = math.radians(180 + 12 + k * 26)
            d.line([(S(bx), S(by + 2)), (S(bx + 27 * math.cos(a)), S(by + 2 + 27 * math.sin(a)))], fill=au_d, width=S(1))
        d.rectangle([S(bx - 8), S(by + 2), S(bx + 8), S(by + 10)], fill=au, outline=au_d)
        d.ellipse([S(bx - 6), S(by - 10), S(bx + 6), S(by + 2)], fill=cy_, outline=cy_d, width=S(1))
        d.ellipse([S(bx - 3), S(by - 7), S(bx), S(by - 4)], fill=hexc('#ecffff'))
    elif o == 'jade':
        # toit de pagode en tuiles vertes au-dessus de la plaque (coins releves), clochettes d'or qui pendent dessous,
        # disque bi au bout, nuages d'or sur le bord
        tile, tile_d, tile_l = hexc('#2a8e5c'), hexc('#06241a'), hexc('#6ccb92')
        au, au_d, au_l = hexc('#dcac3c'), hexc('#56380c'), hexc('#fff0b4')
        for x in range(112, 512, 8):                                   # rang de tuiles sur le bord haut
            d.rectangle([S(x - 3.6), S(3), S(x + 3.6), S(10)], fill=tile, outline=tile_d)
            d.line([(S(x - 2.6), S(4)), (S(x - 2.6), S(9))], fill=tile_l, width=S(1))
        for (cx, sx) in ((108, -1), (516, 1)):                          # coins releves
            d.polygon([(S(cx), S(3)), (S(cx + sx * 14), S(-2)), (S(cx + sx * 16), S(1)), (S(cx + sx * 4), S(10))], fill=tile, outline=tile_d)
            d.ellipse([S(cx + sx * 15 - 2), S(-3), S(cx + sx * 15 + 2), S(1)], fill=au, outline=au_d)
        for x in range(140, 512, 54):                                  # clochettes
            d.line([(S(x), S(102)), (S(x), S(106))], fill=au_d, width=S(1))
            d.polygon([(S(x - 3), S(110)), (S(x - 2), S(106)), (S(x + 2), S(106)), (S(x + 3), S(110))], fill=au, outline=au_d)
            d.ellipse([S(x - 1), S(110), S(x + 1), S(112)], fill=gem)
        for x in range(160, 512, 90):                                  # nuages d'or sur le bord bas
            for k in range(3):
                d.arc([S(x - 6 + k * 4), S(96), S(x + k * 4), S(104)], 180, 360, fill=au_l, width=S(1))
        bx, by = 566, 52                                               # disque bi
        d.ellipse([S(bx - 30), S(by - 30), S(bx + 30), S(by + 30)], fill=tile, outline=tile_d, width=S(2))
        d.ellipse([S(bx - 24), S(by - 24), S(bx + 24), S(by + 24)], outline=tile_l, width=S(1))
        for k in range(16):
            a = k * math.pi / 8
            d.ellipse([S(bx + math.cos(a) * 18 - 1.5), S(by + math.sin(a) * 18 - 1.5), S(bx + math.cos(a) * 18 + 1.5), S(by + math.sin(a) * 18 + 1.5)],
                      fill=tile_l)
        d.ellipse([S(bx - 11), S(by - 11), S(bx + 11), S(by + 11)], fill=au, outline=au_d, width=S(2))
        d.ellipse([S(bx - 7), S(by - 7), S(bx + 7), S(by + 7)], fill=hexc('#06100c'))
    elif o == 'bal':
        # dentelle d'argent festonnee sous la plaque, rang de perles sur le bord haut, bougies spectrales,
        # eventail de soie ouvert au bout et loup de bal pose dessus
        ag, ag_d, ag_l = hexc('#aab2c0'), hexc('#24202a'), hexc('#f4f8ff')
        silk_c, silk_d, silk_l = hexc('#902e64'), hexc('#3a0e26'), hexc('#f0a8c8')
        lace = hexc('#e8ecf4', 200)
        for x in range(112, 516, 12):                                  # festons de dentelle
            d.arc([S(x - 6), S(98), S(x + 6), S(110)], 0, 180, fill=lace, width=S(1))
            d.ellipse([S(x - 1), S(108), S(x + 1), S(110)], fill=lace)
            d.ellipse([S(x + 5), S(102), S(x + 7), S(104)], fill=ag)
        for x in range(108, 516, 7):                                   # perles
            d.ellipse([S(x - 2.2), S(7), S(x + 2.2), S(11.4)], fill=hexc('#e8e4ee'), outline=ag_d)
            d.ellipse([S(x - 1.2), S(7.6), S(x - 0.1), S(8.8)], fill=ag_l)
        for x in (180, 300, 420):                                      # bougies a flamme spectrale
            d.rectangle([S(x - 1.6), S(5), S(x + 1.6), S(10)], fill=hexc('#ece6dc'), outline=ag_d)
            d.ellipse([S(x - 2.2), S(0), S(x + 2.2), S(5.4)], fill=gem[:3] + (170,))
            d.ellipse([S(x - 1.0), S(1.6), S(x + 1.0), S(4.6)], fill=hexc('#e8fffc'))
        fx, fy = 566, 46                                               # eventail ouvert
        for k in range(9):
            a0 = math.radians(-160 + k * 15)
            a1 = math.radians(-160 + (k + 1) * 15)
            r = 40
            pts = [(S(fx), S(fy)), (S(fx + math.cos(a0) * r), S(fy + math.sin(a0) * r)), (S(fx + math.cos(a1) * r), S(fy + math.sin(a1) * r))]
            d.polygon(pts, fill=silk_c if k % 2 else silk_d, outline=silk_d)
            d.line([(S(fx), S(fy)), (S(fx + math.cos(a0) * r), S(fy + math.sin(a0) * r))], fill=ag, width=S(1))
            d.arc([S(fx - r + 3), S(fy - r + 3), S(fx + r - 3), S(fy + r - 3)], -160 + k * 15, -145 + k * 15, fill=silk_l, width=S(1))
        d.ellipse([S(fx - 3), S(fy - 3), S(fx + 3), S(fy + 3)], fill=ag, outline=ag_d)
        mx, my = 520, 22                                               # loup de bal
        d.polygon([(S(mx - 16), S(my - 4)), (S(mx - 4), S(my - 6)), (S(mx), S(my - 2)), (S(mx + 4), S(my - 6)), (S(mx + 16), S(my - 4)),
                   (S(mx + 12), S(my + 4)), (S(mx + 3), S(my + 3)), (S(mx), S(my + 1)), (S(mx - 3), S(my + 3)), (S(mx - 12), S(my + 4))],
                  fill=ag, outline=ag_d)
        for sx in (-8, 8):
            d.ellipse([S(mx + sx - 3.6), S(my - 2.6), S(mx + sx + 3.6), S(my + 1.6)], fill=hexc('#0c080c'))
        d.line([(S(mx - 14), S(my - 4)), (S(mx - 2), S(my - 5))], fill=ag_l, width=S(1))
    elif o == 'orgue':
        # facade d'orgue en bronze qui se dresse au bout de la plaque, cierges allumes sur le bord, cire qui coule dessous,
        # chapelet de perles d'os le long du bord bas
        brz, brz_d, brz_l, brz_h = hexc('#8a6428'), hexc('#2e1e0a'), hexc('#d8a848'), hexc('#fff0b0')
        mouth = hexc('#120a06')
        for k, (h, w) in enumerate(((17, 6), (22, 7), (26, 8), (28, 8), (24, 7), (19, 6))):
            x = 520 + k * 11
            top, bot = 30 - h, 30
            d.rectangle([S(x - w / 2), S(top), S(x + w / 2), S(bot)], fill=brz, outline=brz_d)
            d.rectangle([S(x - w / 2 + 1), S(top + 1), S(x - w / 2 + 2.4), S(bot - 1)], fill=brz_l)
            d.line([(S(x + w / 2 - 1.2), S(top + 1)), (S(x + w / 2 - 1.2), S(bot - 1))], fill=brz_h, width=S(0.6))
            d.rectangle([S(x - w / 2 - 0.8), S(top - 1.4), S(x + w / 2 + 0.8), S(top + 0.8)], fill=brz_l, outline=brz_d)
            my = top + h * 0.62
            d.polygon([(S(x - w / 2 + 1.2), S(my)), (S(x + w / 2 - 1.2), S(my)), (S(x), S(my - w * 0.55))], fill=mouth)
            d.line([(S(x - w / 2 + 1.2), S(my + 0.8)), (S(x + w / 2 - 1.2), S(my + 0.8))], fill=brz_d, width=S(0.8))
        wax, wax_d, wick = hexc('#ece0c0'), hexc('#8a7a5a'), hexc('#2a1a10')
        for (x, h) in ((150, 6), (160, 4), (290, 5), (410, 6), (420, 4), (470, 5)):
            y = 14
            d.rectangle([S(x - 2.2), S(y - h), S(x + 2.2), S(y + 1)], fill=wax, outline=wax_d)
            d.ellipse([S(x - 2.2), S(y - h - 1), S(x + 2.2), S(y - h + 1)], fill=lerp(wax, (255, 255, 255, 255), 0.4))
            d.line([(S(x), S(y - h - 1)), (S(x), S(y - h - 2.4))], fill=wick, width=S(0.7))
            flame(d, x, y - h - 2.0, 4.8, gem, hexc('#fff4d8'))
        for k in range(14):
            x = 130 + k * 32 + rnd.uniform(-8, 8)
            ln = rnd.uniform(3, 9)
            d.rounded_rectangle([S(x - 1.3), S(101), S(x + 1.3), S(101 + ln)], radius=S(1.3), fill=wax, outline=wax_d)
        bead = hexc('#e0d2b0')
        for x in range(108, 516, 9):
            yb = 102.5 + 1.6 * math.sin(x / 31.0)
            d.ellipse([S(x - 2.1), S(yb - 2.1), S(x + 2.1), S(yb + 2.1)], fill=bead, outline=hexc('#4a3e2a'))
        for x in (300, 560):                                            # croix dorees
            y = 102
            d.rectangle([S(x - 1.2), S(y - 5), S(x + 1.2), S(y + 7)], fill=hexc('#f4c858'), outline=brz_d)
            d.rectangle([S(x - 4), S(y - 2.2), S(x + 4), S(y + 0.2)], fill=hexc('#f4c858'), outline=brz_d)
    elif o == 'ronces':
        # tige de ronce qui serpente le long des deux bords, epines rouge sombre, feuilles, petites roses ; grande rose au bout
        vine, vine_d, vine_l = hexc('#3a4c22'), hexc('#141c0c'), hexc('#839645')
        leaf, leaf_d = hexc('#357a32'), hexc('#143018')
        rose, rose_d, rose_l = hexc('#a41f3c'), hexc('#3a0814'), hexc('#e66a7e')
        thorn = hexc('#2a1610')
        for y0, ph in ((10, 0.0), (100, 1.7)):
            pts = [(x, y0 + 2.6 * math.sin(x / 23.0 + ph)) for x in range(104, 588, 4)]
            d.line([(S(x), S(y)) for x, y in pts], fill=vine_d, width=S(4.2))
            d.line([(S(x), S(y)) for x, y in pts], fill=vine, width=S(2.6))
            d.line([(S(x), S(y - 0.8)) for x, y in pts], fill=vine_l, width=S(0.8))
            for i in range(3, len(pts) - 1, 4):
                x, y = pts[i]
                sgn = 1 if (i // 4) % 2 else -1
                d.polygon([(S(x - 1.4), S(y)), (S(x + 1.4), S(y)), (S(x + 0.6), S(y + sgn * 4.2))], fill=thorn)
            for k in range(6):
                x = 140 + k * 76 + rnd.uniform(-10, 10)
                y = y0 + 2.6 * math.sin(x / 23.0 + ph)
                sgn = -1 if y0 < 50 else 1
                d.ellipse([S(x - 5), S(y + sgn * 1 - 2.2), S(x + 5), S(y + sgn * 1 + 2.2)], fill=leaf, outline=leaf_d)
                d.line([(S(x - 4), S(y + sgn)), (S(x + 4), S(y + sgn))], fill=vine_l, width=S(0.7))
        for (x, y, r) in ((230, 10, 5.5), (400, 100, 5.0), (520, 10, 4.5)):
            for k in range(5):
                a = k * 72 + 18
                px, py = x + math.cos(math.radians(a)) * r * 0.55, y + math.sin(math.radians(a)) * r * 0.55
                d.ellipse([S(px - r * 0.6), S(py - r * 0.6), S(px + r * 0.6), S(py + r * 0.6)], fill=rose, outline=rose_d)
            d.ellipse([S(x - r * 0.45), S(y - r * 0.45), S(x + r * 0.45), S(y + r * 0.45)], fill=rose_l, outline=rose_d)
            d.ellipse([S(x - 1), S(y - 1), S(x + 1), S(y + 1)], fill=hexc('#f4c840'))
        ax, ay, R = 578, 55, 16                                         # grande rose a l'extremite droite
        for ring, (n, rr, col) in enumerate(((7, R, rose), (6, R * 0.68, hexc('#c83652')), (5, R * 0.4, rose_l))):
            for k in range(n):
                a = math.radians(k * 360 / n + ring * 20)
                px, py = ax + math.cos(a) * rr * 0.5, ay + math.sin(a) * rr * 0.5
                d.ellipse([S(px - rr * 0.55), S(py - rr * 0.55), S(px + rr * 0.55), S(py + rr * 0.55)], fill=col, outline=rose_d)
        d.ellipse([S(ax - 3.2), S(ay - 3.2), S(ax + 3.2), S(ay + 3.2)], fill=hexc('#f4c840'), outline=hexc('#6a4608'))
    elif o == 'cordage':
        # vrai cordage de navire tresse le long de la plaque, rivets de laiton, algues qui pendent, ancre a l'extremite
        hemp, hemp_d, hemp_l = hexc('#8a7450'), hexc('#3e3020'), hexc('#c8b088')
        for y in (9, 101):
            for x in range(104, 584, 7):
                d.ellipse([S(x - 4.2), S(y - 2.6), S(x + 4.2), S(y + 2.6)], fill=hemp, outline=hemp_d)
                d.line([(S(x - 3), S(y + 1.8)), (S(x + 2.5), S(y - 1.8))], fill=hemp_l, width=S(1))
        for x in range(124, 590, 58):
            for y in (9, 101):
                d.ellipse([S(x - 3.4), S(y - 3.4), S(x + 3.4), S(y + 3.4)], fill=rim[2], outline=rim[0])
                d.ellipse([S(x - 1.6), S(y - 2.2), S(x + 0.4), S(y - 0.2)], fill=rim[3])
        weed = hexc('#2f5a3a')
        for k in range(7):
            x = 170 + k * 60 + rnd.uniform(-12, 12)
            ln = rnd.uniform(8, 18)
            pts = [(x + math.sin(t * 2.4 + k) * 2.2, 103 + t * ln) for t in [i / 8 for i in range(9)]]
            d.line([(S(px), S(py)) for px, py in pts], fill=weed, width=S(2.2))
            d.ellipse([S(pts[-1][0] - 1.6), S(pts[-1][1] - 1.6), S(pts[-1][0] + 1.6), S(pts[-1][1] + 1.6)], fill=gem[:3] + (170,))
        ax, ay = 586, 56                                                  # petite ancre de laiton
        d.line([(S(ax), S(ay - 24)), (S(ax), S(ay + 20))], fill=rim[2], width=S(4))
        d.ellipse([S(ax - 6), S(ay - 34), S(ax + 6), S(ay - 22)], outline=rim[2], width=S(3))
        d.line([(S(ax - 11), S(ay - 15)), (S(ax + 11), S(ay - 15))], fill=rim[2], width=S(4))
        d.arc([S(ax - 16), S(ay + 2), S(ax + 16), S(ay + 26)], 20, 160, fill=rim[2], width=S(4))
        for sx in (-1, 1):
            tx, ty = ax + sx * 15, ay + 12
            d.polygon([(S(tx), S(ty - 7)), (S(tx + sx * 5), S(ty + 1)), (S(tx - sx * 3), S(ty + 3))], fill=rim[2])
        d.line([(S(ax - 1.5), S(ay - 20)), (S(ax - 1.5), S(ay + 16))], fill=rim[3], width=S(1))
    elif o == 'gouttes':
        for k in range(8):
            x = 180 + k * 52 + rnd.uniform(-10, 10)
            ln = rnd.uniform(6, 14)
            d.rounded_rectangle([S(x - 2.2), S(103), S(x + 2.2), S(103 + ln)], radius=S(2), fill=gem)
            d.ellipse([S(x - 3.5), S(101 + ln), S(x + 3.5), S(108 + ln)], fill=gem)
            d.ellipse([S(x - 1.5), S(103 + ln), S(x), S(105 + ln)], fill=(255, 255, 220, 200))
    else:                                                                  # filigrane dore
        for x0, x1 in ((96, 330), (360, 586)):
            for y in (10, 100):
                d.line([(S(x0), S(y)), (S(x1), S(y))], fill=rim[2][:3] + (150,), width=S(1))
        for x in (345,):
            for y in (10, 100):
                gemstone(d, x, y, 4.5, gem, rim[0])
        for y in (10, 100):
            for x in range(110, 586, 40):
                if abs(x - 345) > 20:
                    d.ellipse([S(x - 1.5), S(y - 1.5), S(x + 1.5), S(y + 1.5)], fill=rim[3])


def prism(d, x, y, a, ln, w, col, dark):
    """Prisme de cristal pointu partant de (x, y) dans la direction a."""
    ca, sa = math.cos(a), math.sin(a)
    nx, ny = -sa, ca
    tip = (x + ca * ln, y + sa * ln)
    b1 = (x + nx * w, y + ny * w)
    b2 = (x - nx * w, y - ny * w)
    s1 = (x + ca * ln * 0.75 + nx * w, y + sa * ln * 0.75 + ny * w)
    s2 = (x + ca * ln * 0.75 - nx * w, y + sa * ln * 0.75 - ny * w)
    light = lerp(col, (255, 255, 255, 255), 0.55)
    darkc = lerp(col, (0, 0, 0, 255), 0.45)
    pts = [b1, s1, tip, s2, b2]
    d.polygon([(S(px), S(py)) for px, py in pts], fill=col, outline=dark)
    d.polygon([(S(px), S(py)) for px, py in (b1, s1, tip, (x + ca * ln * 0.7, y + sa * ln * 0.7), (x, y))], fill=light)
    d.polygon([(S(px), S(py)) for px, py in ((x, y), (x + ca * ln * 0.7, y + sa * ln * 0.7), tip, s2, b2)], fill=darkc)
    d.line([(S(x + ca * ln * 0.2), S(y + sa * ln * 0.2)), (S(tip[0]), S(tip[1]))], fill=(255, 255, 255, 140), width=S(0.6))


def flame(d, x, y, h, col, hot, side=False):
    pts = []
    for k in range(13):
        t = k / 12
        ang = math.pi * t
        rr = h * (0.35 + 0.65 * math.sin(ang) ** 0.6)
        if side:
            pts.append((x + math.sin(ang) * rr, y - h * 0.5 + t * h))
        else:
            pts.append((x - h * 0.4 + t * h * 0.8, y - math.sin(ang) * rr * (1.2 if 4 < k < 8 else 0.8)))
    d.polygon([(S(px), S(py)) for px, py in pts], fill=col)
    if not side:
        d.ellipse([S(x - h * 0.18), S(y - h * 0.55), S(x + h * 0.18), S(y)], fill=hot)


def emblem(im, cx, cy, r, rim, gem):
    """Medaillon par defaut : crane cornu stylise."""
    d = ImageDraw.Draw(im)
    bone = lerp(rim[3], (255, 255, 255, 255), 0.3)
    d.polygon([(S(cx - r * 0.55), S(cy - r * 0.25)), (S(cx - r * 0.8), S(cy - r * 0.8)), (S(cx - r * 0.3), S(cy - r * 0.45))], fill=rim[2])
    d.polygon([(S(cx + r * 0.55), S(cy - r * 0.25)), (S(cx + r * 0.8), S(cy - r * 0.8)), (S(cx + r * 0.3), S(cy - r * 0.45))], fill=rim[2])
    d.ellipse([S(cx - r * 0.5), S(cy - r * 0.55), S(cx + r * 0.5), S(cy + r * 0.3)], fill=bone)
    d.rounded_rectangle([S(cx - r * 0.3), S(cy + r * 0.1), S(cx + r * 0.3), S(cy + r * 0.5)], radius=S(3), fill=bone)
    for sx in (-1, 1):
        d.ellipse([S(cx + sx * r * 0.22 - r * 0.15), S(cy - r * 0.22), S(cx + sx * r * 0.22 + r * 0.15), S(cy + r * 0.05)], fill=(20, 8, 8, 255))
        d.ellipse([S(cx + sx * r * 0.22 - r * 0.06), S(cy - r * 0.13), S(cx + sx * r * 0.22 + r * 0.06), S(cy - r * 0.02)], fill=gem)
    for k in range(-2, 3):
        d.line([(S(cx + k * r * 0.11), S(cy + r * 0.28)), (S(cx + k * r * 0.11), S(cy + r * 0.48))], fill=(40, 30, 30, 255), width=S(1))


def fill(th):
    """Remplissage 468 x 26 : degrade vertical (reflet en haut, ombre en bas), stries obliques et grain de la matiere."""
    dark, mid, light = (hexc(c) for c in th['bar'])
    a = np.zeros((FILL_H, FILL_W, 4), np.float32)
    rnd = np.random.default_rng(3)
    for y in range(FILL_H):
        t = y / (FILL_H - 1)
        if t < 0.18:
            c = lerp(light, mid, t / 0.18)
        elif t < 0.6:
            c = mid
        else:
            c = lerp(mid, dark, (t - 0.6) / 0.4)
        a[y, :, :3] = c[:3]
    x = np.arange(FILL_W)[None, :]
    y = np.arange(FILL_H)[:, None]
    stripes = ((x + y * 1.2) % 22 < 9).astype(np.float32) * 0.08
    grain = rnd.normal(0, 0.035, (FILL_H, FILL_W))
    a[..., :3] *= (1.0 + stripes + grain)[..., None]
    a[1:3, :, :3] = a[1:3, :, :3] * 0.6 + 255 * 0.4                     # liseret de lumiere
    a[-2:, :, :3] *= 0.6
    a[..., 3] = 255
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), 'RGBA')


def main(keys):
    os.makedirs(OUT, exist_ok=True)
    for key in keys:
        th = THEMES[key]
        print(key)
        frame(key, th).save(os.path.join(OUT, f'{key}_cadre.png'))
        fill(th).save(os.path.join(OUT, f'{key}_barre.png'))


if __name__ == '__main__':
    main(sys.argv[1:] or list(THEMES))
