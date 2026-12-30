"""Emblemes 3D des classes du hub (epees croisees, arc, chapeau de mage, fiole de moine) avec panneau grave.

    python tools/gen_class_emblems.py [--preview DOSSIER]

Ecrit : bbmodels/deco_embleme_*.bbmodel (editable dans Blockbench, texture integree), le modele runtime lu par ImportedModel,
sa texture, l'icone, le blockstate, la loot table et les textes. Blocs declares dans DecorExtraList.java.
Face avant vers -z : poser le bloc avec facing = cote d'ou l'on doit lire le panneau.
"""
import json
import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageOps

sys.path.insert(0, str(Path(__file__).resolve().parent))
import gen_decor_bb as D
import bbmount_lib as L
from gen_decor_bb import B, Bc, G, cyl, new, ROOT, RES

SCALE = 1.7                                             # echelle finale : ~10 blocs de large au-dessus d'un portail de 13
STEEL, STEEL2 = ('metal', '#c4ccd8'), ('metal', '#eef3fa')
DARK = ('metal', '#3a3d48')
GOLD, GOLD2 = ('gold', '#dca832'), ('gold', '#f6d468')
WOOD, WOOD2 = ('wood', '#7a4e2c'), ('wood', '#4a2d1a')
LEATHER = ('leather', '#5e2f22')
RUBY, EMER, AMET = ('crystal', '#e0304a'), ('crystal', '#38c860'), ('crystal', '#a050f0')
CX, CY = 0, 68                                          # centre de l'embleme


def rbox(m, cx, cy, z0, z1, hw, y0, y1, mat, ang, pivot=None):
    """Boite d'axe vertical puis inclinee de ang degres dans le plan de face."""
    m.box(G, (cx - hw, y0, z0), (cx + hw, y1, z1), mat, (0, 0, ang), pivot or (cx, cy, 0))


def ring(m, r, w, z0, z1, mat, n=16, cy=CY):
    seg = 2 * r * math.tan(math.pi / n) / 2 + w * .32
    for i in range(n):
        a = 360 * i / n
        m.box(G, (-seg, cy + r - w, z0), (seg, cy + r, z1), mat, (0, 0, a), (0, cy, 0))


def plaque(m, accent):
    B(m, (-46, 8, -3), (46, 32, 3), WOOD)
    for y in (8, 14, 20, 26):
        B(m, (-45, y, -3.5), (45, y + 5.4, -2.5), WOOD2)
    for a, b in (((-49, 5, -5), (49, 9, 5)), ((-49, 31, -5), (49, 35, 5))):
        B(m, a, b, WOOD)
    for s in (-1, 1):
        B(m, (s * 49 - 3, 3, -5.6), (s * 49 + 3, 37, 5.6), WOOD2)
        for y in (3, 34):
            B(m, (s * 49 - 3.8, y, -6.4), (s * 49 + 3.8, y + 3.2, 6.4), GOLD)
        Bc(m, s * 49, 0, 37.2, 41, 2.6, 2.6, GOLD2)
        m.box(G, (s * 49 - 1.9, 41, -1.9), (s * 49 + 1.9, 44.8, 1.9), accent, (0, 45, 0), (s * 49, 41, 0))
        for y in (0,):
            B(m, (s * 30 - 3, 0, -4), (s * 30 + 3, 6, 4), DARK)
        for y in (11, 29):
            Bc(m, s * 42.5, -4, y - 1, y + 1, 1, 1, GOLD2)
    m.text = (-44, 9.4, 44, 31.6)                       # zone gravee (x0, y0, x1, y1)
    m.box(G, (-41, 9.6, -4.1), (41, 31, -3.4), ('dark', '#2c1c12'))
    m.text_box = m.boxes[-1]
    m.box(G, (-7, 34, -4), (7, 41, 4), DARK)            # support de l'embleme
    B(m, (-9, 34.6, -5), (9, 37, 5), GOLD)


def guerrier():
    m = new('deco_embleme_guerrier', 101); plaque(m, RUBY)
    for r, z0, z1, mat in ((21, 5, 7, WOOD2), (18, 4, 7.6, ('banner_flat', '#8e1a22')),):   # bouclier rond
        for a in (0, 22.5, 45, 67.5, 90, 112.5, 135, 157.5):
            k = r * math.tan(math.radians(11.25))
            m.box(G, (-r, CY - k, z0 + a * .0008), (r, CY + k, z1 - a * .0008), mat if mat[0] != 'banner_flat' else ('cloth_plain', mat[1]), (0, 0, a), (0, CY, 0))
    ring(m, 22.5, 3.4, 3.4, 8, GOLD)
    for i in range(8):
        a = math.radians(i * 45 + 22.5)
        Bc(m, math.cos(a) * 20.8, 3.2, CY + math.sin(a) * 20.8 - 1.1, CY + math.sin(a) * 20.8 + 1.1, 1.1, .9, GOLD2)
    for z, s in ((-3.2, 1), (.6, -1)):                   # deux epees croisees
        ang = s * -42
        o = (0, CY - 2, z)
        def bx(hw, y0, y1, hz, mat, dx=0):
            m.box(G, (dx - hw, CY + y0, z - hz), (dx + hw, CY + y1, z + hz), mat, (0, 0, ang), o)
        bx(3.3, -14, 26, .7, STEEL)
        bx(1.0, -14, 29, 1.25, STEEL2)                   # arete
        for q in (-1, 1):
            bx(.45, -14, 26, .4, STEEL2, q * 3.5)        # tranchants
        for i, w in enumerate((2.8, 2.2, 1.6, 1.0, .5)):
            bx(w, 26 + i * 1.7, 27.9 + i * 1.7, .7 - i * .06, STEEL)
        bx(9, -18, -14, 1.9, GOLD)                       # garde
        for q in (-1, 1):
            bx(1.6, -17, -11, 2.2, GOLD2, q * 9.4)
            bx(1.0, -11, -9, 1.5, GOLD2, q * 9.8)
        bx(2.4, -18.8, -12.6, 2.4, GOLD2)
        bx(1.3, -17.4, -14.4, 2.9, RUBY)
        bx(1.5, -28, -18, 1.5, LEATHER)                  # poignee gainee
        for k in range(4):
            bx(1.8, -26.6 + k * 2.2, -25.8 + k * 2.2, 1.8, GOLD)
        bx(2.7, -32.4, -28, 2.7, GOLD)
        bx(1.4, -31.4, -29, 3.2, RUBY)
    return m


def archer():
    m = new('deco_embleme_archer', 102); plaque(m, EMER)
    tilt = -38
    def R(x, y):
        a = math.radians(tilt)
        return (x * math.cos(a) - y * math.sin(a), CY + x * math.sin(a) + y * math.cos(a))
    def seg(p, q, hw, hz, mat, z=0, over=.5):
        (x0, y0), (x1, y1) = R(*p), R(*q)
        ln = math.hypot(x1 - x0, y1 - y0); cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
        ang = math.degrees(math.atan2(y1 - y0, x1 - x0))
        m.box(G, (cx - ln / 2 - over, cy - hw, z - hz), (cx + ln / 2 + over, cy + hw, z + hz), mat, (0, 0, ang), (cx, cy, 0))
    pts = []                                             # branche double courbure
    for i in range(13):
        t = i / 12
        pts.append((13 - 21 * t ** 1.9 + 3.5 * max(0, t - .72) * 3.3, 5 + 24.5 * t))
    for s in (1, -1):
        P = [(x, y * s) for x, y in pts]
        for i in range(12):
            w = 2.7 - i * .13
            seg(P[i], P[i + 1], w, 2.3 - i * .1, WOOD)
            seg((P[i][0] + w * .75, P[i][1]), (P[i + 1][0] + w * .75, P[i + 1][1]), .8, 2.6 - i * .1, WOOD2)
            if i in (1, 5, 9):
                seg(P[i], (P[i][0] * .6 + P[i + 1][0] * .4, P[i][1] * .6 + P[i + 1][1] * .4), w + .8, 3, GOLD)
        seg(P[12], (P[12][0] + 3, P[12][1] + 3.4 * s), 1.5, 1.6, GOLD2)
        seg((P[3][0] + 2.5, P[3][1]), (P[3][0] + 7, P[3][1] + 4 * s), .9, .7, EMER)       # feuilles
        seg((P[6][0] + 2.5, P[6][1]), (P[6][0] + 6.4, P[6][1] + 4.6 * s), .8, .7, EMER)
        seg((P[12][0] + .6, P[12][1]), (-15, 0), .38, .38, ('bone', '#f4f0e4'))           # corde tendue
    seg((13.2, -5.6), (13.2, 5.6), 3, 2.8, LEATHER)
    for y in (-5.4, 0, 5.4):
        seg((13.2, y - .8), (13.2, y + .8), 3.6, 3.3, GOLD)
    seg((-15, 0), (32, 0), .95, .95, ('wood', '#c79a5e'), -3.2)                            # fleche
    for i, w in enumerate((3.8, 3.0, 2.2, 1.4, .6)):
        seg((31 + i * 1.8, 0), (32.8 + i * 1.8, 0), w, .8, STEEL2 if i % 2 else STEEL, -3.2, .1)
    seg((29.5, 0), (31, 0), 1.7, 1.7, GOLD, -3.2)
    for s in (1, -1):
        for i in range(4):
            seg((-18 + i * 2.6, 2 * s), (-14.6 + i * 2.6, 2 * s), 1.9 - i * .35, .5, ('feather', '#2f9a44', '#8fe08a'), -3.2, .1)
    seg((-18, 0), (-9, 0), .5, 2.6, ('feather', '#e8e4d8', '#ffffff'), -3.2)
    return m


def mage():
    m = new('deco_embleme_mage', 103); plaque(m, AMET)
    BL, BL2, PU = ('cloth_plain', '#2c46c0'), ('cloth_plain', '#22348e'), ('cloth_plain', '#5a2fb0')
    y = 43
    def disc(cx, cz, y0, y1, r, mat, tx=0, tz=0):
        k = r * math.tan(math.radians(11.25))
        for i, a in enumerate((0, 22.5, 45, 67.5, 90, 112.5, 135, 157.5)):
            m.box(G, (cx - r, y0 + i * .012, cz - k), (cx + r, y1 - i * .012, cz + k), mat, (tx, a, tz), (cx, y0, cz))
    disc(0, 0, y, y + 1.6, 27, BL2)                      # bord large
    disc(0, 0, y + 1.2, y + 2.8, 25.4, BL)
    ringy = 26.4
    for i in range(16):                                  # lisere dore + bord releve
        a = 360 * i / 16
        m.box(G, (-5.6, y + .4 + .3 * math.cos(math.radians(a * 2)), -ringy - 1.2), (5.6, y + 3 + 1.1 * math.cos(math.radians(a * 2)), -ringy + .6), GOLD, (0, a, 0), (0, y, 0))
    disc(0, 0, y + 2.6, y + 8.2, 15.6, PU)               # ruban
    disc(0, 0, y + 2.8, y + 4, 16.1, GOLD); disc(0, 0, y + 7.2, y + 8.4, 16.1, GOLD)
    prof = []
    n = 15
    for i in range(n):
        t = i / (n - 1)
        prof.append((13.8 * (1 - t) ** .92 + 1.2, 11.5 * max(0, t - .45) ** 1.6 * 3.0, y + 8 + 43 * t * (1 - .13 * t)))
    for i in range(n - 1):
        r, cx, y0 = prof[i]; y1 = prof[i + 1][2]
        disc(cx, 0, y0, y1 + .5, r, BL if i % 3 else BL2, 0, 0)
    tx, ty = prof[-1][1], prof[-1][2]
    for i, (dx, dy, r) in enumerate(((3, .6, 1.9), (5.4, -1.4, 1.6), (6.6, -4, 1.3))):   # pointe retombante
        m.box(G, (tx + dx - r - .6, ty + dy - r, -r), (tx + dx + r + .6, ty + dy + r, r), BL, (0, 0, -20 - 25 * i), (tx + dx, ty + dy, 0))
    m.box(G, (tx + 5.2, ty - 9.4, -1.6), (tx + 8.4, ty - 6.2, 1.6), GOLD2, (0, 0, 45), (tx + 6.8, ty - 7.8, 0))
    B(m, (-5, y + 2, -17.6), (5, y + 9.6, -15.4), GOLD)  # boucle
    B(m, (-3, y + 3.8, -18), (3, y + 7.8, -15.4), AMET)
    def star(cx, cy, z, s):
        for a in (0, 45):
            m.box(G, (cx - s, cy - s, z), (cx + s, cy + s, z + 1.3), GOLD2, (0, 0, a), (cx, cy, 0))
        m.box(G, (cx - s * .3, cy - s * 1.9, z + .2), (cx + s * .3, cy + s * 1.9, z + 1.2), GOLD2)
        m.box(G, (cx - s * 1.9, cy - s * .3, z + .2), (cx + s * 1.9, cy + s * .3, z + 1.2), GOLD2)
    star(-4, y + 16, -13.4, 2.1); star(5, y + 24, -10.4, 1.6); star(1.5, y + 34, -7.2, 1.2)
    for i in range(5):                                   # cristaux flottants
        a = math.radians(i * 72 + 18); x, z = math.cos(a) * 31, math.sin(a) * 31
        yy = y + 16 + (i % 3) * 8
        for h, w in ((3.6, 1.3), (2.4, 2.1)):
            m.box(G, (x - w, yy - h, z - w), (x + w, yy + h, z + w), AMET if i % 2 else ('crystal', '#58a8ff'), (0, 45, 0), (x, yy, z))
    return m


def moine():
    m = new('deco_embleme_moine', 104); plaque(m, ('crystal', '#ffb030'))
    LIQ, LIQ2 = ('glowc', '#f4a018'), ('crystal', '#ffb52e')
    GL, GL2 = ('crystal', '#bfe6ee'), ('crystal', '#e8fbff')
    cy, R = 62, 20
    n = 14
    def disc(y0, y1, r, mat):
        k = r * math.tan(math.radians(11.25))
        for i, a in enumerate((0, 22.5, 45, 67.5, 90, 112.5, 135, 157.5)):
            m.box(G, (-r, y0 + i * .01, -k), (r, y1 - i * .01, k), mat, (0, a, 0), (0, y0, 0))
    for i in range(n):
        y0, y1 = cy - R + 2 * R * i / n, cy - R + 2 * R * (i + 1) / n
        c = (y0 + y1) / 2 - cy
        r = max(8.5, math.sqrt(max(0, R * R - c * c)))
        disc(y0, y1, r, (LIQ2 if i % 3 else LIQ) if i < 8 else GL if i % 2 else GL2)
    disc(cy + 2.4, cy + 4, 20.4, ('glowc', '#ffd870'))   # surface du liquide
    disc(38, 43.6, 11, GOLD); disc(43, 45, 9.6, GOLD2)
    disc(cy + R - 1, cy + R + 3, 7.4, GOLD)
    disc(cy + R + 3, cy + R + 14, 5.6, GL); disc(cy + R + 7, cy + R + 9, 6.1, GOLD2)
    disc(cy + R + 13, cy + R + 16.6, 8, GL2)
    disc(cy + R + 16, cy + R + 23, 5.2, ('wood', '#a87846')); disc(cy + R + 22, cy + R + 24, 5.9, ('wood', '#8a5c34'))
    for i in range(4):                                   # cerclage dore
        a = i * 90 + 45
        for k in range(12):
            t = math.radians(-80 + 160 * k / 11)
            y, r = cy + math.sin(t) * (R + .3), math.cos(t) * (R + .3)
            m.box(G, (r - .6, y - 3.2, -1.1), (r + 1.2, y + 3.2, 1.1), GOLD, (0, a, math.degrees(t)), (0, 0, 0)) if False else None
            ar = math.radians(a); x, z = math.cos(ar) * r, math.sin(ar) * r
            m.box(G, (x - 1.2, y - 2.6, z - 1.2), (x + 1.2, y + 2.6, z + 1.2), GOLD, (0, a, 0), (x, y, z))
    m.box(G, (-6.6, cy - 6.6, -21.8), (6.6, cy + 6.6, -18.6), GOLD, (0, 0, 45), (0, cy, 0))   # medaillon
    m.box(G, (-5, cy - 5, -22.4), (5, cy + 5, -19), ('glowc', '#fff0b0'), (0, 0, 45), (0, cy, 0))
    m.box(G, (-1.3, cy - 5.4, -23.2), (1.3, cy + 5.4, -21), GOLD); m.box(G, (-4.4, cy + .4, -23.2), (4.4, cy + 2.8, -21), GOLD)
    for x, y, z, s in ((-9, cy - 6, -17.6, 1.6), (10, cy - 9, -15.4, 1.3), (12, cy + 1, -16, 1.0), (-12, cy - 1, -15.6, 1.1), (5, cy - 13, -15.6, 1.2)):
        Bc(m, x, z, y - s, y + s, s, s, ('glowc', '#fff2c0'))
    return m


MODELS = {'guerrier': (guerrier, 'Guerrier', 'Warrior', 12), 'archer': (archer, 'Archer', 'Archer', 12),
          'mage': (mage, 'Mage', 'Mage', 12), 'moine': (moine, 'Moine', 'Monk', 14)}


def font(px):
    for p in ('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 'C:/Windows/Fonts/verdanab.ttf'):
        if Path(p).exists():
            return ImageFont.truetype(p, px)
    return ImageFont.load_default(px)


def engrave(m, tex, title):
    """Grave le nom et « Testez la classe » en pixels nets sur la face avant du panneau."""
    x0, y0, x1, y1 = m.text_box['uv']['north']
    w, h = x1 - x0, y1 - y0
    def line(txt, px, color, shadow):
        f = font(px); bb = f.getbbox(txt)
        mask = Image.new('L', (bb[2] + 2, bb[3] + 2)); ImageDraw.Draw(mask).text((0, 0), txt, 255, font=f)
        mask = mask.crop(mask.getbbox()).point(lambda v: 255 if v > 110 else 0)
        return mask, color, shadow
    rows = [(line(title, 15, (255, 214, 92), (74, 40, 8)), .60, .07), (line('Testez la classe', 11, (250, 244, 226), (40, 26, 16)), .24, .71)]
    for (mask, col, sh), rel, top in rows:
        nh = int(h * rel); nw = int(mask.width * nh / mask.height)
        if nw > w * .94:
            nh = int(nh * w * .94 / nw); nw = int(w * .94)
        mk = mask.resize((nw, nh), Image.NEAREST)
        px, py = x0 + (w - nw) // 2, y0 + int(h * top)
        o = max(1, h // 40)
        tex.paste(sh + (255,), (px + o, py + o), mk); tex.paste(col + (255,), (px, py), mk)
    return tex


def main():
    prev = Path(sys.argv[sys.argv.index('--preview') + 1]) if '--preview' in sys.argv else None
    langs = {}
    for name, (fn, fr, en, light) in MODELS.items():
        key = f'deco_embleme_{name}'
        m = fn()
        for b in m.boxes:                                # mise a l'echelle, base conservee au sol
            for k in ('from', 'to', 'origin'):
                b[k] = [round(v * SCALE, 4) for v in b[k]]
        tex, _ = m.build([], density=2.2)
        engrave(m, tex, fr)
        data = L.to_bbmodel(m, tex, [])
        runtime, png = L.bbmodel_to_runtime(data)
        (ROOT / 'bbmodels' / f'{key}.bbmodel').write_text(json.dumps(data, separators=(',', ':')), encoding='utf-8')
        (RES / f'bbmodels/props/{key}.json').write_text(json.dumps(runtime, separators=(',', ':')), encoding='utf-8')
        (RES / f'textures/imported/props/{key}.png').write_bytes(png)
        ImageOps.mirror(L.render(m, tex, -20, -14, 256)).resize((64, 64), Image.LANCZOS).save(RES / f'textures/item/{key}.png')
        (RES / f'models/item/{key}.json').write_text(json.dumps({'parent': 'minecraft:item/generated', 'textures': {'layer0': f'mmorpg:item/{key}'}}, indent=2), encoding='utf-8')
        (RES / f'items/{key}.json').write_text(json.dumps({'model': {'type': 'minecraft:model', 'model': f'mmorpg:item/{key}'}}, indent=2), encoding='utf-8')
        (RES / f'blockstates/{key}.json').write_text(json.dumps({'variants': {f'facing={d}': {'model': 'mmorpg:block/coffre_donjon'} for d in ('north', 'east', 'south', 'west')}}, separators=(',', ':')), encoding='utf-8')
        loot = {'type': 'minecraft:block', 'pools': [{'rolls': 1, 'entries': [{'type': 'minecraft:item', 'name': f'mmorpg:{key}'}], 'conditions': [{'condition': 'minecraft:survives_explosion'}]}], 'random_sequence': f'mmorpg:blocks/{key}'}
        (ROOT / f'src/main/resources/data/mmorpg/loot_table/blocks/{key}.json').write_text(json.dumps(loot, separators=(',', ':')), encoding='utf-8')
        langs[f'block.mmorpg.{key}'] = (f'Emblème de classe : {fr}', f'Class Emblem: {en}')
        lo = np.min([b['from'] for b in m.boxes], 0); hi = np.max([b['to'] for b in m.boxes], 0)
        print(key, len(m.boxes), 'cubes', 'densite', round(m.density, 2), 'emprise blocs', np.round((hi - lo) / 16, 1))
        if prev:
            prev.mkdir(parents=True, exist_ok=True)
            ImageOps.mirror(L.render(m, tex, -20, -10, 760)).save(prev / f'{key}.png')
    D.lang_update(langs)


if __name__ == '__main__':
    main()
