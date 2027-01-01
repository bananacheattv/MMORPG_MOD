"""
Noms et icones des butins de monstres : chaque materiau porte le nom du monstre qui le laisse (le premier de
MobMaterials.FLAGSHIP) et reprend ses couleurs. Les identifiants d'objets ne changent pas (inventaires et recettes
conserves). Usage : python3 tools/gen_loot_icons.py  (ecrit textures/item/*.png et les noms dans les deux fichiers de langue).
"""
import math
import os
import random
import re

from PIL import ImageDraw

import hd_items as H
from hd_render import Layer, darken, ellipse, lighten, mix, new_mask, poly, thick_line, union, minus

ASSETS = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'src', 'main', 'resources', 'assets', 'mmorpg')


# ---------------------------------------------------------------------------- formes propres aux butins

def spool(base, acc, glow, seed):
    """Bobine de soie : fil enroule entre deux joues de bois."""
    body = poly([(70, 76), (186, 76), (178, 128), (186, 180), (70, 180), (78, 128)], smooth=8)
    m, d = new_mask()
    for y in range(86, 178, 13):
        d.line([(76, y), (180, y + 10)], fill=255, width=4)
    flanges = union(ellipse((46, 44, 210, 86)), ellipse((46, 170, 210, 214)))
    tail = thick_line([(180, 140), (214, 150), (222, 186), (202, 226), (228, 244)], 6)
    return [Layer(flanges, acc or '#6a4a2a', 'wood', seed, bevel=8, spec=.3), Layer(body, base, 'cloth', seed, bevel=14, spec=.5, glow=glow),
            Layer(H.ImageChops_min(m, body), darken(H._c(base), .25), 'organic', seed, bevel=2, spec=.1), Layer(tail, base, 'cloth', seed, bevel=2, spec=.4)]


def lantern(base, acc, glow, seed):
    handle = minus(ellipse((92, 14, 164, 82)), ellipse((106, 28, 150, 70)))
    cap = poly([(68, 84), (100, 56), (156, 56), (188, 84)])
    glass = poly([(76, 86), (180, 86), (190, 192), (66, 192)])
    bars = union(thick_line([(104, 86), (100, 192)], 9), thick_line([(152, 86), (156, 192)], 9))
    foot = poly([(58, 190), (198, 190), (184, 222), (72, 222)])
    flame = union(ellipse((104, 128, 152, 178)), poly([(106, 146), (130, 96), (150, 146)]))
    return [Layer(union(handle, cap, foot), acc or '#5f6369', 'metal', seed, bevel=7, spec=.8),
            Layer(glass, darken(H._c(base), .45), 'glass', seed, bevel=10, spec=1, alpha=215),
            Layer(flame, base, 'glow', seed, bevel=10, spec=.3, glow=glow or base),
            Layer(bars, acc or '#5f6369', 'metal', seed, bevel=3, spec=.7)]


def thorn(base, acc, glow, seed):
    stem = thick_line([(48, 226), (92, 184), (126, 142), (168, 110), (214, 92)], 26)
    spikes = [poly([(a), (b), (c)]) for a, b, c in (((70, 196), (106, 168), (44, 132)), ((112, 150), (140, 128), (96, 66)),
                                                     ((150, 126), (180, 108), (172, 34)), ((104, 176), (132, 146), (190, 200)),
                                                     ((160, 124), (192, 104), (226, 162)))]
    leafm = poly([(204, 96), (232, 52), (248, 60), (240, 104)], smooth=8)
    return [Layer(stem, base, 'wood', seed, bevel=9, spec=.3), Layer(union(*spikes), lighten(H._c(base), .22), 'bone', seed, bevel=7, spec=.9),
            Layer(leafm, acc or '#62a81c', 'organic', seed, bevel=6, spec=.4, glow=glow)]


def lock_(base, acc, glow, seed):
    """Meche de crin nouee."""
    rnd = random.Random(seed)
    layers = []
    for k, shade in enumerate((0, .18, .34)):
        m, d = new_mask()
        for _ in range(13):
            x0 = 78 + rnd.uniform(-14, 14)
            pts = [(x0, 60 + rnd.uniform(-8, 8))]
            end = (rnd.uniform(110, 232), rnd.uniform(160, 236))
            mid = ((x0 + end[0]) / 2 + rnd.uniform(-6, 40), (60 + end[1]) / 2 - rnd.uniform(0, 30))
            pts += [mid, end]
            d.line(pts, fill=255, width=9, joint='curve')
        layers.append(Layer(m, lighten(H._c(base), shade), 'fur', seed + k, bevel=3, spec=.5, glow=glow))
    tie = thick_line([(52, 96), (112, 56)], 26)
    layers.append(Layer(tie, acc or '#d29438', 'leather', seed, bevel=7, spec=.5))
    return layers


def stinger(base, acc, glow, seed):
    bulb = ellipse((34, 138, 132, 236))
    outer, inner = [], []
    for i in range(31):
        t = i / 30
        x = 92 + 130 * t
        y = 180 - 150 * t ** 1.5
        w = 52 * (1 - t) ** 1.1 + 2
        outer.append((x - w * .45, y - w * .45))
        inner.append((x + w * .45, y + w * .45))
    spur = poly(outer + inner[::-1])
    drop = union(ellipse((206, 62, 232, 88)), poly([(208, 70), (219, 38), (231, 70)]))
    stripes = union(thick_line([(38, 176), (100, 236)], 14), thick_line([(66, 142), (134, 210)], 14))
    return [Layer(bulb, base, 'scale', seed, bevel=16, spec=.7), Layer(H.ImageChops_min(stripes, bulb), darken(H._c(base), .45), 'organic', seed, bevel=3, spec=.2),
            Layer(spur, lighten(H._c(base), .15), 'bone', seed, bevel=10, spec=1), Layer(drop, acc or '#8af0e2', 'glow', seed, bevel=8, spec=1, glow=glow or acc)]


def wing(base, acc, glow, seed):
    upper = poly([(30, 196), (58, 110), (126, 46), (206, 22), (238, 44), (214, 92), (150, 140), (80, 184)], smooth=12)
    lower = poly([(34, 204), (96, 180), (166, 162), (214, 172), (192, 210), (126, 224), (70, 220)], smooth=12)
    veins = union(*[thick_line([(34, 200), p], 5) for p in ((222, 40), (200, 84), (146, 128), (110, 70))],
                  *[thick_line([(34, 206), p], 5) for p in ((202, 180), (140, 214))],
                  thick_line([(92, 128), (150, 92), (206, 60)], 3), thick_line([(86, 162), (130, 140)], 3))
    wings = union(upper, lower)
    return [Layer(wings, base, 'glass', seed, bevel=10, spec=1, alpha=225, glow=glow), Layer(H.ImageChops_min(veins, wings), acc or darken(H._c(base), .5), 'metal', seed, bevel=2, spec=.5)]


def leg(base, acc, glow, seed):
    segs = union(thick_line([(46, 214), (88, 96)], 30), thick_line([(88, 96), (170, 62)], 26), thick_line([(170, 62), (216, 178)], 18))
    claw = poly([(206, 172), (228, 170), (226, 232)])
    joints = union(ellipse((66, 74, 112, 120)), ellipse((150, 42, 192, 84)), ellipse((26, 194, 70, 238)))
    hairs, d = new_mask()
    rnd = random.Random(seed)
    for _ in range(40):
        a, b = rnd.choice((((46, 214), (88, 96)), ((88, 96), (170, 62)), ((170, 62), (216, 178))))
        t = rnd.random()
        x, y = a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t
        d.line([(x, y), (x + rnd.uniform(-24, 24), y + rnd.uniform(-24, 24))], fill=255, width=3)
    return [Layer(hairs, lighten(H._c(base), .25), 'fur', seed, bevel=1, spec=.2), Layer(segs, base, 'scale', seed, bevel=9, spec=.6),
            Layer(joints, acc or darken(H._c(base), .3), 'scale', seed, bevel=10, spec=.7, glow=glow), Layer(claw, lighten(H._c(base), .5), 'bone', seed, bevel=5, spec=1)]


def tail(base, acc, glow, seed):
    rnd = random.Random(seed)

    def spine(t):
        return 46 + 150 * t + 26 * math.sin(t * math.pi), 224 - 180 * t ** 1.2

    def body(t0, t1, grow=1.0):
        left, right = [], []
        for i in range(25):
            t = t0 + (t1 - t0) * i / 24
            x, y = spine(t)
            w = (12 + 78 * math.sin(math.pi * min(1, t * .9 + .04)) ** 1.4) * grow
            w *= 1 + (.14 if i % 3 == 0 else 0)
            left.append((x - w * .55, y - w * .35))
            right.append((x + w * .55, y + w * .35))
        return poly(left + right[::-1])

    return [Layer(body(0, 1), base, 'fur', seed, bevel=16, spec=.4, glow=glow), Layer(body(.72, 1, .96), acc or '#ffffff', 'fur', seed + 1, bevel=10, spec=.5),
            Layer(body(0, .1, 1.5), darken(H._c(base), .3), 'fur', seed + 2, bevel=6, spec=.2)]


def pane(base, acc, glow, seed):
    """Eclat de vitrail : verres colores sertis de plomb."""
    outline = poly([(74, 22), (176, 40), (224, 130), (170, 232), (66, 214), (32, 112)])
    cells = [(((74, 22), (128, 120), (32, 112)), base), (((74, 22), (176, 40), (128, 120)), acc or '#d8901e'),
             (((176, 40), (224, 130), (128, 120)), base), (((224, 130), (170, 232), (128, 120)), lighten(H._c(base), .35)),
             (((170, 232), (66, 214), (128, 120)), acc or '#d8901e'), (((66, 214), (32, 112), (128, 120)), lighten(H._c(base), .2))]
    layers = [Layer(poly(list(p)), c, 'gem', seed + i, bevel=5, spec=1, glow=glow) for i, (p, c) in enumerate(cells)]
    lead = union(*[thick_line([(128, 120), p], 9) for p in ((74, 22), (176, 40), (224, 130), (170, 232), (66, 214), (32, 112))],
                 thick_line([(74, 22), (176, 40), (224, 130), (170, 232), (66, 214), (32, 112), (74, 22)], 12))
    layers.append(Layer(H.ImageChops_min(lead, union(outline, lead)), '#4a4a56', 'metal', seed, bevel=4, spec=.8))
    return layers


def flame_in_wax(base, acc, glow, seed):
    """Moignon de cierge allume (Chandeleur)."""
    wax = union(poly([(80, 130), (176, 130), (184, 222), (72, 222)]), ellipse((80, 112, 176, 150)), ellipse((60, 200, 196, 244)))
    drips = union(thick_line([(96, 132), (94, 184)], 20), thick_line([(160, 132), (164, 168)], 18), ellipse((84, 172, 106, 196)))
    wick = thick_line([(128, 132), (130, 98)], 7)
    fl = union(ellipse((100, 58, 158, 116)), poly([(103, 78), (134, 6), (156, 80)]))
    core = union(ellipse((116, 80, 144, 112)), poly([(118, 90), (131, 52), (143, 92)]))
    return [Layer(wax, acc or '#e2d9ad', 'organic', seed, bevel=14, spec=.5), Layer(drips, lighten(H._c(acc or '#e2d9ad'), .25), 'organic', seed, bevel=7, spec=.6),
            Layer(wick, '#2a2018', 'wood', seed, bevel=2, spec=0), Layer(fl, base, 'glow', seed, bevel=10, spec=.3, glow=glow or base),
            Layer(core, '#fff2c8', 'glow', seed, bevel=6, spec=.3, glow='#ffffff')]


H.KINDS.update({'spool': spool, 'lantern': lantern, 'thorn': thorn, 'lock': lock_, 'stinger': stinger, 'wing': wing, 'leg': leg,
                'tail': tail, 'pane': pane, 'candle': flame_in_wax})

def scales(base, acc, glow, seed):
    """Trois ecailles imbriquees en pointe."""
    def one(cx, cy, r):
        return poly([(cx - r, cy - r * .45), (cx - r * .55, cy - r), (cx + r * .55, cy - r), (cx + r, cy - r * .45), (cx + r * .6, cy + r * .45), (cx, cy + r * 1.15), (cx - r * .6, cy + r * .45)], smooth=4)
    layers = []
    for i, (x, y, r) in enumerate(((82, 84, 56), (174, 84, 56), (128, 146, 70))):
        layers.append(Layer(one(x, y, r), mix(H._c(base), (255, 255, 255), .06 * i), 'scale', seed + i, bevel=12, spec=.9))
        rib = thick_line([(x, y - r * .6), (x, y + r * .8)], 8)
        layers.append(Layer(rib, acc or lighten(H._c(base), .35), 'glow' if glow else 'bone', seed + i, bevel=3, spec=.5, glow=glow))
    return layers


def elytron(base, acc, glow, seed):
    """Elytre de scarabee : deux etuis bombes rayes."""
    left = poly([(124, 44), (78, 52), (48, 104), (52, 170), (86, 220), (124, 236)], smooth=14)
    right = poly([(132, 44), (178, 52), (208, 104), (204, 170), (170, 220), (132, 236)], smooth=14)
    head = ellipse((98, 14, 158, 64))
    stripes = union(*[thick_line([(x, 60), (x2, 206)], 10) for x, x2 in ((98, 92), (74, 70), (158, 164), (182, 186))])
    return [Layer(head, acc or '#1e367e', 'metal', seed, bevel=9, spec=.8), Layer(union(left, right), base, 'metal', seed, bevel=20, spec=1, glow=glow),
            Layer(H.ImageChops_min(stripes, union(left, right)), acc or '#1e367e', 'gem', seed, bevel=3, spec=.6)]


def plate(base, acc, glow, seed):
    """Plaque de cuirasse herissee de givre."""
    body = poly([(44, 96), (128, 66), (212, 96), (198, 180), (128, 226), (58, 180)], smooth=8)
    spikes = union(*[poly([(x - 18, y), (x, y - h), (x + 18, y)]) for x, y, h in ((72, 92, 52), (128, 74, 66), (184, 92, 52))])
    rivets = union(*[ellipse((x - 8, y - 8, x + 8, y + 8)) for x, y in ((70, 116), (186, 116), (80, 172), (176, 172), (128, 204))])
    ridge = thick_line([(128, 74), (128, 216)], 10)
    return [Layer(spikes, acc or '#e3fbff', 'crystal', seed, bevel=6, spec=1, glow=glow), Layer(body, base, 'metal', seed, bevel=16, spec=.8),
            Layer(ridge, lighten(H._c(base), .25), 'metal', seed, bevel=4, spec=.8), Layer(rivets, darken(H._c(base), .4), 'metal', seed, bevel=4, spec=.9)]


def _heart_mask():
    return union(ellipse((40, 54, 136, 150)), ellipse((120, 54, 216, 150)), poly([(46, 120), (210, 120), (128, 222)]))


def heart_cracked(base, acc, glow, seed):
    m = _heart_mask()
    cracks = union(thick_line([(128, 72), (112, 112), (140, 138), (120, 172), (130, 210)], 9), thick_line([(112, 112), (70, 124), (58, 104)], 7),
                   thick_line([(140, 138), (178, 128), (190, 96)], 7), thick_line([(120, 172), (92, 180)], 6))
    return [Layer(m, darken(H._c(base), .35), 'stone', seed, bevel=18, spec=.5), Layer(H.ImageChops_min(cracks, m), lighten(H._c(base), .25), 'glow', seed, bevel=3, spec=.5, glow=glow or base)]


def heart_ice(base, acc, glow, seed):
    m = _heart_mask()
    spikes = union(*[poly([a, b, c]) for a, b, c in (((60, 70), (30, 20), (96, 56)), ((110, 66), (128, 10), (146, 66)), ((160, 56), (226, 20), (196, 70)),
                                                      ((48, 140), (12, 166), (78, 172)), ((208, 140), (244, 166), (178, 172)))])
    return [Layer(spikes, lighten(H._c(base), .35), 'crystal', seed, bevel=5, spec=1, glow=glow), Layer(m, base, 'crystal', seed + 1, bevel=10, spec=1, glow=glow or base)]


def heart_vines(base, acc, glow, seed):
    m = _heart_mask()
    vine = union(thick_line([(30, 96), (90, 132), (150, 112), (222, 140)], 13), thick_line([(52, 176), (112, 166), (168, 190), (206, 178)], 11))
    thorns = union(*[poly([(x - 9, y), (x, y - 30), (x + 9, y)]) for x, y in ((62, 114), (120, 122), (184, 126), (92, 168), (160, 186))])
    bloom = union(*[ellipse((x - 17, y - 17, x + 17, y + 17)) for x, y in ((150, 60), (176, 72), (158, 88), (134, 74))])
    return [Layer(m, base, 'organic', seed, bevel=18, spec=.7), Layer(union(vine, thorns), '#3e2218', 'wood', seed, bevel=5, spec=.3),
            Layer(bloom, acc or '#fff0a0', 'organic', seed, bevel=8, spec=.6, glow=glow)]


def heart_star(base, acc, glow, seed):
    m = _heart_mask()
    pts = []
    for i in range(16):
        r = (70 if i % 4 == 0 else 38 if i % 2 == 0 else 14)
        a = -math.pi / 2 + i * math.pi / 8
        pts.append((128 + math.cos(a) * r, 130 + math.sin(a) * r))
    return [Layer(m, base, 'gem', seed, bevel=14, spec=1), Layer(poly(pts), acc or '#f6dcff', 'glow', seed, bevel=6, spec=.6, glow=glow or '#ffffff')]


def gland(base, acc, glow, seed):
    sac = union(ellipse((54, 86, 190, 226)), poly([(96, 104), (140, 30), (170, 44), (168, 118)], smooth=8))
    nodes = union(*[ellipse((x - r, y - r, x + r, y + r)) for x, y, r in ((88, 130, 18), (150, 168, 24), (100, 186, 14), (160, 116, 12))])
    tube = thick_line([(146, 44), (164, 18), (196, 22)], 14)
    drop = union(ellipse((198, 44, 226, 72)), poly([(200, 54), (212, 22), (224, 54)]))
    return [Layer(tube, darken(H._c(base), .35), 'organic', seed, bevel=5, spec=.5), Layer(sac, base, 'glass', seed, bevel=24, spec=1, alpha=232, glow=glow),
            Layer(nodes, lighten(H._c(base), .4), 'glow', seed, bevel=9, spec=.8, glow=glow or base), Layer(drop, lighten(H._c(base), .3), 'glow', seed, bevel=7, spec=1, glow=base)]


def fangs_pair(base, acc, glow, seed):
    """Deux cheliceres recourbees."""
    def hook(sign):
        outer, inner = [], []
        for i in range(25):
            t = i / 24
            a = math.pi * (.05 + .9 * t)
            x = 128 + sign * (34 + 64 * math.sin(a))
            y = 66 + 160 * t
            x = 128 + sign * (24 + 78 * math.sin(a) ** .8) if t < .98 else 128 + sign * 14
            w = 44 * (1 - t) + 3
            outer.append((x + w * .5, y))
            inner.append((x - w * .5, y))
        return poly(outer + inner[::-1])
    root = poly([(60, 40), (128, 22), (196, 40), (180, 88), (128, 78), (76, 88)], smooth=10)
    return [Layer(union(hook(1), hook(-1)), base, 'bone', seed, bevel=11, spec=1, glow=glow), Layer(root, acc or '#423a4c', 'fur', seed, bevel=12, spec=.2)]


def antler(base, acc, glow, seed):
    main = thick_line([(96, 236), (104, 168), (128, 116), (168, 72), (206, 26)], 22)
    tines = union(thick_line([(104, 170), (58, 138), (40, 84)], 16), thick_line([(126, 118), (96, 72), (98, 24)], 14),
                  thick_line([(160, 80), (212, 96), (238, 76)], 12))
    base_ = ellipse((68, 208, 128, 246))
    return [Layer(union(main, tines), base, 'crystal', seed, bevel=8, spec=1, glow=glow or base), Layer(base_, '#8a7a6a', 'bone', seed, bevel=9, spec=.3)]


def moss(base, acc, glow, seed):
    rnd = random.Random(seed)
    rock = poly([(36, 216), (60, 150), (128, 124), (202, 152), (222, 216)], smooth=12)
    tuft, d = new_mask()
    for _ in range(90):
        x = rnd.uniform(44, 212)
        top = 112 + ((x - 128) / 90) ** 2 * 60
        y = rnd.uniform(top, top + 44)
        r = rnd.uniform(8, 17)
        d.ellipse((x - r, y - r, x + r, y + r), fill=255)
    sprigs = union(*[union(thick_line([(x, y), (x + dx, y - 56)], 5), ellipse((x + dx - 11, y - 70, x + dx + 11, y - 48))) for x, y, dx in ((82, 140, -14), (134, 118, 6), (180, 138, 20))])
    return [Layer(rock, acc or '#7b7d72', 'stone', seed, bevel=12, spec=.3), Layer(tuft, base, 'fur', seed, bevel=6, spec=.3), Layer(sprigs, lighten(H._c(base), .3), 'organic', seed, bevel=4, spec=.6, glow=glow)]


def algae(base, acc, glow, seed):
    strands = []
    for i, (x, ph) in enumerate(((76, 0), (112, 2.2), (150, 1), (182, 3.4))):
        pts = [(x + 24 * math.sin(ph + t / 4.0), 232 - t * (9 + (i % 2) * 1.6)) for t in range(22)]
        leaves = union(*[ellipse((pts[k][0] - 13, pts[k][1] - 8, pts[k][0] + 13, pts[k][1] + 8)) for k in range(4, 22, 5)])
        strands.append(Layer(union(thick_line(pts, 14), leaves), mix(H._c(base), (255, 255, 255), .08 * i), 'organic', seed + i, bevel=5, spec=.7, glow=glow))
    knot = ellipse((76, 208, 180, 244))
    return strands + [Layer(knot, acc or '#6f786b', 'stone', seed, bevel=8, spec=.3)]


def club(base, acc, glow, seed):
    head = poly([(128, 40), (178, 22), (228, 60), (222, 118), (176, 132), (126, 104)], smooth=10)
    handle = thick_line([(38, 226), (150, 106)], 30)
    wrap = union(*[thick_line([(46 + k * 16, 200 - k * 17), (68 + k * 16, 222 - k * 17)], 9) for k in range(3)])
    studs = union(*[poly([(x - 12, y + 10), (x, y - 16), (x + 12, y + 10)]) for x, y in ((158, 36), (216, 58), (224, 108), (134, 66))])
    crack = thick_line([(176, 40), (168, 66), (186, 84), (178, 112)], 6)
    return [Layer(studs, '#8a8e98', 'metal', seed, bevel=5, spec=1), Layer(union(handle, head), base, 'wood', seed, bevel=16, spec=.3),
            Layer(wrap, '#c8b088', 'cloth', seed, bevel=3, spec=.3), Layer(H.ImageChops_min(crack, head), acc or '#2e1c10', 'organic', seed, bevel=2, spec=.2)]


def knot(base, acc, glow, seed):
    trunk = blob = poly([(58, 74), (128, 48), (200, 72), (216, 140), (190, 204), (124, 222), (60, 194), (40, 134)], smooth=12)
    rings = union(*[minus(ellipse((128 - r, 136 - r * .8, 128 + r, 136 + r * .8)), ellipse((128 - r + 8, 136 - r * .8 + 7, 128 + r - 8, 136 + r * .8 - 7))) for r in (24, 46, 68)])
    sprout = union(thick_line([(170, 70), (196, 34)], 10), ellipse((186, 12, 232, 44)), ellipse((150, 14, 190, 42)))
    return [Layer(trunk, base, 'wood', seed, bevel=16, spec=.3), Layer(H.ImageChops_min(rings, blob), darken(H._c(base), .45), 'wood', seed, bevel=2, spec=.1),
            Layer(sprout, acc or '#55903d', 'organic', seed, bevel=7, spec=.5)]


def spearhead(base, acc, glow, seed):
    blade = poly([(224, 24), (196, 126), (134, 178), (96, 140), (126, 66)])
    ridge = thick_line([(214, 36), (120, 154)], 9)
    shaft = thick_line([(40, 226), (118, 150)], 20)
    wrap = union(thick_line([(82, 156), (112, 188)], 11), thick_line([(98, 140), (128, 172)], 11))
    return [Layer(shaft, '#5a3478', 'wood', seed, bevel=7, spec=.4), Layer(blade, base, 'crystal', seed, bevel=7, spec=1, glow=glow or base),
            Layer(ridge, lighten(H._c(base), .45), 'glow', seed, bevel=3, spec=.7, glow=glow), Layer(wrap, '#d88cff', 'cloth', seed, bevel=3, spec=.3)]


def gear(base, acc, glow, seed):
    """Morceau d'anneau d'astrolabe, dent et astre."""
    arc = minus(ellipse((22, 22, 234, 234)), ellipse((64, 64, 192, 192)))
    arc = minus(arc, poly([(128, 128), (256, 128), (256, 256), (60, 256)]))
    ticks = union(*[thick_line([(128 + math.cos(a) * 70, 128 + math.sin(a) * 70), (128 + math.cos(a) * 92, 128 + math.sin(a) * 92)], 6)
                    for a in [math.pi * (.9 + k * .11) for k in range(9)]])
    pts = []
    for i in range(8):
        r = 46 if i % 2 == 0 else 13
        a = -math.pi / 2 + i * math.pi / 4
        pts.append((168 + math.cos(a) * r, 168 + math.sin(a) * r))
    return [Layer(arc, base, 'gold', seed, bevel=9, spec=1), Layer(H.ImageChops_min(ticks, arc), '#2e1209', 'metal', seed, bevel=2, spec=.2),
            Layer(poly(pts), acc or '#90bcff', 'glow', seed, bevel=5, spec=.8, glow=glow or acc)]


def magma(base, acc, glow, seed):
    body = poly([(70, 46), (160, 34), (218, 98), (196, 192), (120, 228), (46, 176), (38, 100)])
    cracks = union(thick_line([(76, 60), (116, 112), (98, 160), (126, 220)], 11), thick_line([(116, 112), (180, 100), (212, 104)], 10),
                   thick_line([(98, 160), (46, 168)], 9), thick_line([(180, 100), (172, 170), (196, 188)], 8))
    return [Layer(body, base, 'stone', seed, bevel=18, spec=.5), Layer(H.ImageChops_min(cracks, body), acc or '#ffa52a', 'glow', seed, bevel=3, spec=.5, glow=glow or acc)]


H.KINDS.update({'scales': scales, 'elytron': elytron, 'plate': plate, 'heart_cracked': heart_cracked, 'heart_ice': heart_ice, 'heart_vines': heart_vines,
                'heart_star': heart_star, 'gland': gland, 'mandibles': fangs_pair, 'antler': antler, 'moss': moss, 'algae': algae, 'club': club, 'knot': knot,
                'spearhead': spearhead, 'gear': gear, 'magma': magma})

# id -> (nom, forme, couleur, accent, lueur, halo) ; couleurs relevees sur la texture du monstre
LOOT = {
    # ---- gobelins
    'oreille_gobelin': ("Oreille de Gobelin", 'ear', '#6e8c3b', '#b8685a', None, None),
    'ferraille_gobeline': ("Ferraille de Gobelin", 'scrap', '#71757d', '#8a5a30', None, None),
    'ecorce_ancienne': ("Gourdin brisé de Cogneur", 'club', '#6a4424', '#ffb14a', None, None),
    'defense_orc': ("Défense de Cogneur", 'tusk', '#eadfb4', '#526d2c', None, None),
    'poussiere_ame': ("Poussière de Chaman Gobelin", 'dust', '#ffd84a', None, '#fff08a', None),
    'sang_orc': ("Sang de Gobelin Artificier", 'vial', '#6fae2e', '#96683c', None, None),
    'couronne_roi_gobelin': ("Couronne de Gorbag", 'crown', '#d8a01a', '#ee3a1a', None, None),
    # ---- Mine d'Amethyste
    'acier_orc': ("Acier de Picassier", 'ingot', '#5a5054', '#ba84f2', None, None),
    'gemme_brute': ("Gemme de Cristalope", 'gem', '#9a7ad0', None, '#e8cbff', None),
    'croc_loup': ("Croc de Chauvelame", 'fang', '#e8cbff', '#4d2e54', '#ba84f2', None),
    'griffe_loup': ("Griffe de Drusier", 'claw', '#857775', '#342c2e', '#ba84f2', None),
    'lanterne_luciole': ("Lanterne de Lanterneux", 'lantern', '#d8a6ff', '#5f6369', '#d8a6ff', '#b56ae6'),
    'cristal_arcanique': ("Cristal de Géodrax", 'crystal', '#b090cd', None, '#e8cbff', None),
    # ---- Crypte gobeline
    'mousse_vivante': ("Mousse de Mousserain", 'moss', '#57882e', '#7b7d72', '#9be36a', None),
    'noyau_flamme': ("Cierge de Chandeleur", 'candle', '#ff9a2a', '#c6bb8c', '#ffc864', None),
    'ecusson_funeraire': ("Écusson de Fossoyeur", 'seal', '#5a5340', '#ffc864', None, None),
    'phalange_osselet': ("Phalange de Ratelier", 'bone', '#c9bc96', '#82291f', None, None),
    'fragment_ossuaire': ("Dalle de Mousserain", 'fragment', '#96988b', None, None, None),
    # ---- Galion des Brumes
    'carapace_cuivre': ("Carapace de Crabesque", 'shell', '#b15027', None, None, None),
    'roseau_enchante': ("Algue de Noyeur", 'algae', '#4c7a51', '#6f786b', '#96d2ea', None),
    'insigne_bandit': ("Insigne de Mortier", 'seal', '#6297a6', '#d0a040', None, None),
    'fumee_djinn': ("Fiole de brume de Brumelin", 'vial', '#8cc8dc', '#3a2d1d', '#96d2ea', '#5fa8c8'),
    'plume_sylvestre': ("Plume de Goélande", 'feather', '#d6e3e8', '#899da8', '#96d2ea', None),
    # ---- Grotte mycelienne
    'peau_crapaud': ("Peau de Sporgeon", 'leather', '#2a7c80', '#a8987e', None, None),
    'croc_hydre': ("Croc de Sporgeon", 'fang', '#d8d0b8', '#2a7c80', None, None),
    'chapeau_luisant': ("Chapeau de Sporelin", 'mushroom', '#bfb08e', '#dcd0ae', '#93a835', None),
    'venin_marais': ("Venin de Morillon", 'vial', '#7c3aa4', '#827260', '#a85fd0', None),
    'soie_araignee': ("Soie de Filandre", 'spool', '#d5cfde', '#423a4c', None, None),
    'patte_araignee': ("Patte de Filandre", 'leg', '#655b70', '#aea6b8', '#a2e44e', None),
    'griffe_vide': ("Crochet de Filandre", 'mandibles', '#aea6b8', '#423a4c', '#6abb2c', None),
    'fourrure_sombre': ("Toison de Truffard", 'fur', '#55403a', None, None, None),
    # ---- famille du Pallastre
    'mucus_acide': ("Mucus de Pallastre", 'slime', '#b8dc44', None, '#d7f26b', None),
    'glande_venin': ("Glande de Vénéflore", 'gland', '#86bd22', None, '#d6f86a', None),
    'perle_acide': ("Perle de Matriastre", 'pearl', '#86bd22', None, '#b0e03a', '#86bd22'),
    # ---- Jardins suspendus
    'noeud_racine': ("Nœud de Topiaire", 'knot', '#673116', '#55903d', None, None),
    'defense_ronce': ("Épine de Ronceline", 'thorn', '#6a5242', '#62a81c', None, None),
    'seve_lumineuse': ("Nectar de Mantaflore", 'vial', '#e862a2', '#82b44c', '#f6e060', None),
    'elytre_polaire': ("Aile de Libellame", 'wing', '#9ad8d0', '#34424a', '#5ad4c8', None),
    'coeur_racine': ("Cœur de Ronceraine", 'heart_vines', '#357a32', None, '#f4c840', '#d29a1e'),
    # ---- famille du desert et Tombeau des Sables
    'os_maudit': ("Os de Chacalos", 'bone', '#c9b693', '#3cc9bb', '#8af0e2', None),
    'dard_scorpion': ("Dard de Scorpios", 'stinger', '#a99373', '#3cc9bb', '#8af0e2', None),
    'crane_maudit': ("Crâne d'Ossecolosse", 'skull', '#ddd2b0', '#7290cc', '#a2bce8', None),
    'bandelette_ancienne': ("Bandelette d'Embaumos", 'cloth', '#c2b48e', '#584a6a', None, None),
    'relique_funeraire': ("Relique d'Ushabti", 'ring', '#26a08c', '#1e367e', '#d0fff4', None),
    'scarabee_or': ("Élytre d'or de Scarabor", 'elytron', '#e2aa2c', None, '#fff0a8', '#f6cc58'),
    # ---- Catacombes
    'ichor_cryptes': ("Ichor de Chantre", 'vial', '#4e6aa8', '#d5cdb1', '#7290cc', None),
    'voile_spectral': ("Voile de Valseur", 'cloth', '#8a4ea4', '#e6fff6', '#a4ecd8', None),
    'maillon_spectral': ("Maillon de Flagellant", 'chain', '#8a766c', None, '#ff7a2a', None),
    'joyau_cryptes': ("Joyau de Gargouillard", 'gem', '#5870b0', None, '#dbe8ff', '#7290cc'),
    'couronne_cryptes': ("Couronne de Vespéral", 'crown', '#b18fcb', '#a466ee', None, None),
    # ---- Manoir, Temple de Jade
    'phylactere_liche': ("Phylactère de Necrith", 'amulet', '#5a326e', '#d88cff', '#b04ee6', '#b04ee6'),
    'queue_renard': ("Queue de Vulpenne", 'tail', '#d4d2d8', '#64e0cc', None, None),
    'plume_harpie': ("Plume d'Horakhet", 'feather', '#e2aa2c', '#1e367e', '#48c8b0', None),
    # ---- famille de feu
    'braise_djinn': ("Braise de Djinnar", 'flame', '#f06a12', '#ffd86a', None, None),
    'carapace_volcanique': ("Écaille de Magmasaure", 'magma', '#523c30', None, '#f06a12', None),
    'cendre_ardente': ("Cendre de Cendrier", 'dust', '#74547a', None, '#ffd250', None),
    'coeur_infernal': ("Cœur de Volcarion", 'heart_cracked', '#c83508', None, '#ffa72a', '#f06a12'),
    'crin_cendre': ("Crin de Sagittaure", 'lock', '#864f2d', '#d29438', None, None),
    # ---- Temple englouti
    'croc_wyrm': ("Croc de Murénoir", 'fang', '#d8f4ec', '#186764', '#80fcf0', None),
    'ecaille_hydre': ("Écaille d'Abyssin", 'scales', '#2c8c7a', None, '#80fcf0', None),
    # ---- famille des glaces
    'eclat_givre': ("Ramure de Cervigel", 'antler', '#a8e8fb', None, '#e2fbff', None),
    'noyau_glace': ("Noyau de Yétigel", 'orb', '#4ea6d6', '#e3fbff', '#a8e8fb', '#89d2f2'),
    'fourrure_polaire': ("Fourrure d'Hermigel", 'fur', '#dce8f2', None, None, None),
    'carapace_givree': ("Cuirasse d'Oursigel", 'plate', '#a6b7cc', None, '#a8e8fb', None),
    'coeur_glace_eternelle': ("Cœur de Glasonneur", 'heart_ice', '#6cc6ec', None, '#f5fdff', '#c0faff'),
    'ecaille_boreale': ("Vitrail de Vitrailline", 'pane', '#62aed0', '#d8901e', '#c0faff', '#70e8ff'),
    # ---- Bibliotheque, Tour de l'horloge
    'poussiere_etoile': ("Poussière de Grimoirin", 'dust', '#e4d29c', None, '#fff088', '#e8c444'),
    'eclat_astral': ("Éclat d'Astrolabe", 'gear', '#c09424', None, '#90bcff', None),
    'poudre_astrale': ("Sable de Chronophage", 'dust', '#544082', None, '#54d0a4', None),
    # ---- famille de l'End, Citadelle
    'essence_neant': ("Essence de Dracith", 'orb', '#4f0e78', '#d78cfd', '#d88cff', '#b04ee6'),
    'plaque_neant': ("Plaque de Golith", 'stone', '#a29d6a', '#b04ee6', '#d88cff', None),
    'eclat_fracture': ("Fer de Javelith", 'spearhead', '#a173c4', None, '#d88cff', '#b04ee6'),
    'coeur_etoile': ("Cœur de Nihilarque", 'heart_star', '#5a326e', None, '#d88cff', '#b04ee6'),
    'plaque_fracturee': ("Éclat de Purpurgarde", 'scrap', '#8c548e', '#48244e', '#dca8ff', None),
    'pupille_chaos': ("Œil d'Oracline", 'eye', '#b45cff', '#341e5a', '#dca8ff', '#b45cff'),
}


def build(preview=None):
    from PIL import Image
    icons = []
    for i, (item, (fr, shape, base, accent, glow, halo)) in enumerate(sorted(LOOT.items())):
        img = H.render_item(shape, base, accent, glow, seed=300 + i, halo=halo, sparkle=bool(halo))
        img.save(os.path.join(ASSETS, 'textures', 'item', item + '.png'))
        icons.append((item, img))
    for lang in ('fr_fr', 'en_us'):          # en_us porte aussi les noms francais : toute l'interface du mod est en francais
        p = os.path.join(ASSETS, 'lang', lang + '.json')
        s = open(p, 'rb').read().decode('utf-8')
        for item, row in LOOT.items():
            s, n = re.subn(r'("item\.mmorpg\.%s"\s*:\s*)"(?:[^"\\]|\\.)*"' % item, lambda m: m.group(1) + '"' + row[0] + '"', s)
            if n != 1:
                raise SystemExit(f'{lang}: item.mmorpg.{item} trouve {n} fois')
        open(p, 'wb').write(s.encode('utf-8'))
    if preview:
        sheet = Image.new('RGBA', (10 * 140, ((len(icons) + 9) // 10) * 150), (34, 28, 48, 255))
        d = ImageDraw.Draw(sheet)
        for k, (item, img) in enumerate(icons):
            x, y = (k % 10) * 140, (k // 10) * 150
            sheet.alpha_composite(img.convert('RGBA').resize((128, 128), Image.NEAREST), (x + 6, y + 2))
            d.text((x + 6, y + 134), item[:22], fill=(220, 214, 235, 255))
        sheet.save(preview)
    print(len(icons), 'butins')


if __name__ == '__main__':
    import sys
    build(sys.argv[1] if len(sys.argv) > 1 else None)
