"""Les 18 autres personnages de quête, style pixel art de Sélène et Kaël. Usage : python3 -B lot.py [dossier d'aperçu]"""
import os, sys
import numpy as np
from PIL import Image, ImageDraw
from kit import Model, rgb, preview
from selene import ROOT, fill, put, shade, flat

GOLD, SILVER, IRON, WOOD, WOOD_D, PAPER, LEATHER, LEATHER_D = "dba93a", "b9c2cc", "6b707a", "8a6038", "54371f", "e9dfc2", "70482a", "432a1a"

def hx(c, f):
    return "".join("%02x" % max(0, min(255, int(v * f))) for v in rgb(c))

def solid(color, amount=.09):
    return lambda p, n: shade(fill(color, p, amount), p, -2, 34, .18)

def build(name, o):
    m = Model(name)
    m.bone("head", (0, 24, 0))
    for s in (-1, 1):
        m.bone(f"leg_{s}", (s * 2, 12, 0))
        m.bone(f"arm_{s}", (s * 5, 22, 0))
    B = m.box
    skin, hc, top, trim = o["skin"], o["hair"], o["top"], o.get("trim", GOLD)
    fem, beard, style = o.get("fem", False), o.get("beard"), o.get("style", "short")
    sk = flat(skin, .04)
    armor, robe, apron = o.get("armor"), o.get("robe"), o.get("apron")

    def face(p, n):
        c = sk(p, n)
        if n[2] > -.9:
            return c
        g = [list("................") for _ in range(16)]
        def row(y, text):
            for i, ch in enumerate(text):
                if ch != " ":
                    g[y][i] = ch
        if style != "bald":
            for y in range(4):
                row(y, "HHHHHHHHHHHHHHHH")
            row(4, "HHh  h  h    hHH" if fem else "Hh            hH")
            row(5, "HH            HH" if fem else "H              H")
            row(6, "H              H")
        row(7, "   bbbb  bbbb   ")
        row(8, "   llll  llll   " if fem else "                ")
        row(9, "   WIiW  WiIW   ")
        row(10, "   WIPW  WPIW   ")
        row(11, "  rr   ss   rr  " if fem or o.get("blush") else "       ss       ")
        if o.get("old"):
            row(5, "    zzzzzzzz    "); row(11, "  z    ss    z  "); row(12, "   z        z   ")
        row(13, "      mmmm      ")
        if fem:
            row(14, "       MM       ")
        if beard:
            row(12, "B    BBBBBB    B"); row(13, "BB  BBmmmmBB  BB"); row(14, "BBBBBBBBBBBBBBBB"); row(15, "BBBBBBBBBBBBBBBB")
        if o.get("scar"):
            for y, x in ((6, 11), (7, 11), (8, 12), (11, 12), (12, 12)):
                g[y][x] = "x"
        pal = dict(H=hc, h=hx(hc, 1.3), b=hx(hc, .7), l="2a140f", W="fbf7f0", I=o.get("eyes", "6a3f1f"),
                   i=hx(o.get("eyes", "6a3f1f"), 1.6), P="14141c", r=hx(skin, .93).replace(hx(skin, .93)[2:], hx(skin, .74)[2:]),
                   s=hx(skin, .86), z=hx(skin, .8), m="a8474e" if fem else hx(skin, .62), M="cf7a74" if fem else hx(skin, .76), B=hx(hc, .92), x=hx(skin, .65))
        col = np.clip(((4 - p[..., 0]) * 2).astype(int), 0, 15)
        line = np.clip(((32 - p[..., 1]) * 2).astype(int), 0, 15)
        for k, v in pal.items():
            mask = np.array([[ch == k for ch in r] for r in g])[line, col]
            c = put(c, mask, v, p, .1 if k in "HhB" else .03)
        return c

    def hair(p, n):
        lock = np.floor((p[..., 0] + p[..., 2]) * 2).astype(int) % 3
        c = fill(hc, p, .09)
        c = put(c, lock == 0, hx(hc, .82), p, .08)
        return put(c, (np.floor(p[..., 1] * 2) == 63 - (lock == 1)) & (lock > 0), hx(hc, 1.35), p, .06)

    def torso(p, n):
        x, y = p[..., 0], p[..., 1]
        ax = np.abs(x)
        c = shade(fill(top, p), p, 12, 24)
        c = put(c, (ax > 3.4) & (np.abs(n[2]) > .5), hx(top, .75), p)
        if n[2] < -.9:
            v = (y - 19) * .5
            c = put(c, ax < v, o.get("shirt", PAPER), p)
            c = put(c, (ax >= v) & (ax < v + .5) & (y > 19), trim, p)
            c = put(c, (ax < .5) & (y < 19) & (np.floor(y * 2) % 3 == 0), trim, p)
        c = put(c, (y < 14.5) & (y > 12.5), LEATHER_D, p, .1)
        if n[2] < -.9:
            c = put(c, (ax < 1.5) & (y < 15) & (y > 12), trim, p)
            c = put(c, (ax < .5) & (y < 14) & (y > 13), o.get("gem", LEATHER_D), p)
        return c

    def skirt(p, n):
        x, y = p[..., 0], p[..., 1]
        c = shade(fill(robe, p), p, 0, 13)
        c = put(c, np.floor(x + p[..., 2] + 20).astype(int) % 3 == 0, hx(robe, .76), p)
        if n[2] < -.9:
            panel = np.abs(x) < 2
            c = np.where(panel[..., None], shade(fill(o.get("panel", PAPER), p, .05), p, 0, 13, .15), c)
            c = put(c, panel & (np.floor((y - np.abs(x)) * 2).astype(int) % 7 == 0) & (y > 3) & (y < 11.5), trim, p)
            c = put(c, (np.abs(x) >= 2) & (np.abs(x) < 2.5), trim, p)
        c = put(c, y < 1.5, trim, p, .12)
        return put(c, (y < .5) | ((y > 2) & (y < 2.5)), hx(trim, .72), p)

    def metal(color):
        def paint(p, n):
            c = shade(fill(color, p, .06), p, -2, 30, .22)
            d = np.floor((p[..., 0] + p[..., 1] + p[..., 2]) * 2).astype(int) % 19
            return put(c, d < 2, hx(color, 1.13), p, .03)
        return paint

    def sleeve(p, n):
        y = p[..., 1]
        c = shade(fill(o.get("sleeve", top), p), p, 12, 24)
        c = put(c, (y < 16) & (y > 14.5), trim, p, .12)
        return put(c, ((y < 16.5) & (y > 16)) | ((y < 14.5) & (y > 14)), hx(trim, .72), p)

    def legs(p, n):
        return shade(fill(o.get("legs", LEATHER), p, .09), p, 3, 12, .25)

    def boot(p, n):
        y = p[..., 1]
        c = fill(o.get("boots", LEATHER_D), p, .1)
        c = put(c, y > 4.5, hx(o.get("boots", LEATHER_D), 1.35), p, .1)
        return put(c, y < .5, "17100a", p)

    # corps
    for s in (-1, 1):
        B(f"leg_{s}", (s * 2, 6, 0), (3.9, 12, 4), legs, "jambe")
        B(f"leg_{s}", (s * 2, 3, -.2), (4.3, 6, 4.8), metal(armor) if armor else boot, "botte")
        a, x = f"arm_{s}", s * 5.55
        bare = o.get("bare")
        B(a, (x, 20, 0), (3, 8, 4), sleeve, "manche")
        B(a, (x, 14.8, 0), (3.3, 4, 4.3), sk if bare else (metal(armor) if armor else sleeve), "avant_bras")
        B(a, (x, 11.9, 0), (2.8, 2, 3.4), flat(o["gloves"], .08) if "gloves" in o else sk, "main")
        if bare:
            B(a, (x, 13.4, 0), (3.6, 1.6, 4.6), flat(LEATHER, .12), "poignet")
    B("body", (0, 18, 0), (8, 12, 4), torso, "buste")
    if robe:
        B("body", (0, 10, 0), (9, 4, 5), skirt, "jupe_haut")
        B("body", (0, 6, 0), (10, 4, 6), skirt, "jupe_milieu")
        B("body", (0, 2.25, 0), (11, 3.5, 7), skirt, "jupe_bas")
    else:
        B("body", (0, 10.5, 0), (8.6, 3.4, 4.6), solid(o.get("flaps", top)), "pans")
    if apron:
        B("body", (0, 17, -2.3), (5.6, 7, .6), flat(apron, .1), "bavette")
        B("body", (0, 9.5, -3.7 if robe else -2.7), (7.4, 9, .6), flat(apron, .1), "tablier")
        B("body", (1.6, 10, -4.2 if robe else -3.2), (3, 2.6, .6), flat(hx(apron, .72), .1), "poche")
        for s in (-1, 1):
            B("body", (s * 2.5, 22.2, -2.35), (.8, 3.6, .5), flat(LEATHER_D), "bretelle")
    if o.get("coat"):
        c = o["coat"]
        for s in (-1, 1):
            B("body", (s * 3.2, 9.5, 0), (2.6, 9, 5.4), solid(c), "basque")
            B("body", (s * 3, 19, -2.3), (2.2, 9, .5), solid(c), "revers")
            B("body", (s * 1.85, 19, -2.45), (.5, 9, .4), flat(trim), "lisere")
        B("body", (0, 9.5, 2.9), (8.6, 9, .6), solid(c), "dos_manteau")
    if armor:
        B("body", (0, 19, -.05), (8.8, 8.6, 5), metal(armor), "plastron")
        B("body", (0, 19, -2.7), (1.2, 8.6, .5), flat(trim), "arete")
        B("body", (0, 23.6, 0), (6, 1.4, 5.4), metal(armor), "gorgerin")
        B("body", (0, 14.2, 0), (9.2, 1.6, 5.4), flat(trim, .12), "ceinture")
        for s in (-1, 1):
            a = f"arm_{s}"
            B(a, (s * 5.9, 23.4, 0), (4.4, 2.4, 5.2), metal(armor), "spaliere")
            B(a, (s * 6.1, 22, 0), (4.2, .9, 5.4), flat(trim), "bord")
            B(f"leg_{s}", (s * 2, 8, -2.2), (3.2, 2.6, .8), metal(armor), "genouillere")
            B("body", (s * 2.8, 11, -2.6), (3, 4, .7), metal(armor), "tassette")
    if o.get("cape"):
        c = o["cape"]
        def cape(p, n, c=c):
            y = p[..., 1]
            v = shade(fill(c, p, .09), p, 2, 23, .3)
            v = put(v, np.floor(p[..., 0] + 20).astype(int) % 3 == 0, hx(c, .8), p)
            return put(v, (y < 6) & (y > 5), trim, p)
        B("body", (0, 14, 3.9 if robe or armor or o.get("coat") else 2.8), (9.4, 19, .6), cape, "cape")
        B("body", (0, 23.7, .9), (9.6, 1.4, 5.2), solid(c), "col_cape")
    if o.get("mantle"):
        c = o["mantle"]
        B("body", (0, 22.6, 0), (9.6, 3.8, 5.8), solid(c), "mantelet")
        B("body", (0, 20.8, 0), (9.9, .7, 6.1), flat(trim), "galon")
        if o.get("gem"):
            B("body", (0, 22.6, -3.15), (1.6, 1.6, .5), flat(trim), "broche")
            B("body", (0, 22.6, -3.45), (.8, .8, .4), flat(o["gem"]), "gemme")
    if o.get("scarf"):
        B("body", (0, 23.7, 0), (9, 2, 5.6), solid(o["scarf"]), "echarpe")
        B("body", (2.2, 20.4, -2.8), (2, 4.6, .6), solid(o["scarf"]), "pan")

    # tête, coiffure, barbe
    B("head", (0, 28, 0), (8, 8, 8), face, "tete")
    m.bone("mouth", (0, 25.25, -3.9), "head")
    mz = -3.9
    B("mouth", (0, 25.05, mz), (2, .9, .1), flat("4a1620", .03), "bouche")
    if style != "bald":
        B("head", (0, 32.25, .1), (8.9, 1.2, 8.9), hair, "dessus")
        B("head", (0, 29, 4.3), (8.9, 6, .8), hair, "nuque")
        for s in (-1, 1):
            B("head", (s * 4.25, 29.6, 1), (.6, 4.8, 7), hair, "cote")
    else:
        for s in (-1, 1):
            B("head", (s * 4.2, 27.5, 2), (.5, 2.6, 4), hair, "couronne")
        B("head", (0, 27.5, 4.2), (8.6, 2.8, .5), hair, "couronne_dos")
    if style == "long":
        B("head", (0, 24, 4.4), (8.8, 9, 1), hair, "longueur")
        for s in (-1, 1):
            B("head", (s * 3.8, 25.5, -4.3), (1, 9, .7), hair, "meche")
    if style == "bun":
        B("head", (0, 31, 5.8), (4.5, 4.5, 3), hair, "chignon")
        B("head", (0, 31, 5.8), (7.5, .5, .5), flat(trim), "epingle")
    if style == "pony":
        B("head", (0, 30.5, 5), (2.6, 2, 1.4), flat(o.get("ribbon", "a8322c")), "ruban")
        for i, (y, z, w) in enumerate(((29, 5.8, 3), (26.8, 6.3, 2.6), (24.6, 6, 2), (22.8, 5.4, 1.4))):
            B("head", (0, y, z), (w, 2.4, w * .8), hair, "queue")
    if style == "braid":
        for i in range(6):
            B("head", (3.9 + (i % 2) * .35, 26.5 - i * 1.7, 1 if i < 2 else -2.9), (1.7, 1.9, 1.7), hair, "tresse")
        B("head", (4.1, 16.8, -2.9), (2, .9, 2), flat(o.get("ribbon", "a8322c")), "noeud")
    if style == "crop":
        for x, z, h in ((-2.5, -1, 1.4), (.5, 1, 2), (2.6, -.5, 1.2), (-.8, 2.8, 1.2)):
            B("head", (x, 33, z), (2, h, 2), hair, "epi")
    if beard:
        for s in (-1, 1):
            B("head", (s * 1.6, 25.75, -4.3), (2.6, .8, .5), hair, "moustache")
            B("head", (s * 3.6, 25.2, -4.1), (1.2, 2.6, .6), hair, "favori")
        B("head", (0, 23.9, -3.9), (7, 1.6, 1.2), hair, "menton")
        if beard in ("long", "braided"):
            B("head", (0, 22, -3.5), (5.6, 2.4, 1.4), hair, "barbe")
            B("head", (0, 20, -3.4), (3.6, 1.8, 1.2), hair, "barbe_bas")
        if beard == "braided":
            for s in (-1, 1):
                B("head", (s * 2.2, 20.5, -4), (1.4, 5, 1.2), hair, "natte")
                B("head", (s * 2.2, 19, -4), (1.7, .8, 1.5), flat(GOLD), "bague")
    if o.get("elf"):
        for s in (-1, 1):
            for i in range(3):
                B("head", (s * (4.6 + i * .7), 28 + i * .9, .2), (.8, 1.6, 1), sk, "oreille")
    if o.get("glasses"):
        for s in (-1, 1):
            for y in (27.75, 26.25):
                B("head", (s * 2, y, -4.45), (3, .35, .3), flat(GOLD), "lunette")
            for dx in (-1.33, 1.33):
                B("head", (s * 2 + dx, 27, -4.45), (.35, 1.8, .3), flat(GOLD), "lunette")
        B("head", (0, 27.4, -4.45), (1, .35, .3), flat(GOLD), "pont")

    hat, hc2 = o.get("hat"), o.get("hatc", top)
    H = lambda c, s, p, l="chapeau": B("head", c, s, p, l)
    if hat == "goggles":
        H((0, 30.6, 0), (9.3, .9, 9.3), flat(LEATHER_D))
        for s in (-1, 1):
            H((s * 2.1, 30.6, -4.8), (3, 2.4, .8), metal("a06a35")); H((s * 2.1, 30.6, -5.3), (1.8, 1.3, .3), flat("74e65a"))
    elif hat == "circlet":
        H((0, 30.6, 0), (9.3, .7, 9.3), flat(GOLD)); H((0, 30.9, -4.8), (1.4, 1.8, .5), flat(o.get("gem", "66d8ff")))
    elif hat == "beret":
        H((.6, 33, .2), (10, 1.8, 9.8), solid(hc2)); H((0, 32.1, 0), (9.2, .9, 9.2), flat(LEATHER_D)); H((1, 34.1, .2), (1, .8, 1), solid(hc2))
    elif hat == "helm":
        H((0, 31.8, 0), (9.4, 3, 9.4), metal(hc2)); H((0, 27.5, 4.5), (9.4, 6, .8), metal(hc2))
        for s in (-1, 1):
            H((s * 4.5, 27.8, .5), (.8, 5.6, 7), metal(hc2))
        for i in range(6):
            H((0, 34 + (1 if 0 < i < 5 else 0), -3.5 + i * 1.4), (1.4, 2.4, 1.5), solid(o.get("plume", "a8322c")), "cimier")
    elif hat == "cap":
        H((0, 32.4, .2), (9.3, 2, 9.3), solid(hc2)); H((0, 31.8, -5.2), (7, .7, 2), solid(hc2))
        for i in range(5):
            H((4.9, 32.4 + i * .9, .5 + i * .8), (.5, 1.6, 1.5), solid(o.get("plume", "d8702a")), "plume")
    elif hat == "hood":
        H((0, 32.7, .3), (10, 1.6, 10), solid(hc2)); H((0, 28, 5), (10, 9.6, 1), solid(hc2))
        for s in (-1, 1):
            H((s * 4.9, 28.3, .6), (.9, 8.8, 8.8), solid(hc2)); H((s * 4.9, 28.5, -4), (1.1, 8.4, .7), flat(trim))
        H((0, 32.6, -4.6), (10.2, 1.2, .8), flat(trim))
    elif hat == "veil":
        H((0, 32.8, .3), (9.6, 1, 9.6), solid(hc2)); H((0, 26, 5), (10, 13, .8), solid(hc2))
        for s in (-1, 1):
            H((s * 4.8, 27.5, 1.5), (.7, 9, 6.6), solid(hc2))
        H((0, 31.7, -4.4), (9.6, .8, .6), flat(GOLD))
        for i in range(-2, 3):
            H((i * 1.7, 30.8, -4.5), (.8, .9, .4), flat(GOLD), "sequin")
    elif hat == "wizard":
        H((0, 31.8, 0), (13, .7, 13), solid(hc2), "bord_chapeau")
        for i, w in enumerate((8.6, 6.8, 5, 3.4, 2)):
            H((i * .35, 33 + i * 1.8, i * .35), (w, 1.9, w), solid(hc2))
        H((0, 32.6, -4.4), (8.8, 1, .4), flat(trim)); H((0, 32.8, -4.75), (1.4, 1.4, .4), flat(o.get("gem", "66d8ff")))

    # objets : x > 0 = main libre (arm_1), x < 0 = arm_-1
    R, L = 7.6, -7.6
    for it in o.get("items", []):
        a1, a0 = "arm_1", "arm_-1"
        if it in ("staff", "halberd", "walking"):
            h = {"staff": 30, "halberd": 34, "walking": 27}[it]
            B(a1, (R, h / 2, -1.6), (1, h, 1), flat(WOOD_D if it != "walking" else WOOD, .12), "hampe")
            if it == "staff":
                for s in (-1, 1):
                    B(a1, (R + s * 1.5, 31, -1.6), (.8, 3.4, 1), flat(GOLD), "griffe")
                B(a1, (R, 29.6, -1.6), (3.6, .8, 1.2), flat(GOLD), "socle")
                B(a1, (R, 31.8, -1.6), (2.2, 3, 2.2), flat(o.get("gem", "66d8ff"), .2), "gemme")
            elif it == "halberd":
                B(a1, (R, 36, -1.6), (.8, 4, .8), metal(SILVER), "pointe"); B(a1, (R, 31.5, -3.6), (.5, 5.4, 3), metal(SILVER), "lame")
                B(a1, (R, 31.5, .2), (.5, 1.4, 2.4), metal(SILVER), "crochet"); B(a1, (R, 28, -1.6), (1.6, 1.2, 1.6), flat(GOLD), "virole")
                B(a1, (R, 26, .3), (.3, 3, 2.6), solid(o.get("plume", "a8322c")), "fanion")
            else:
                B(a1, (R, 27.4, -1.6), (1.9, 1.8, 1.9), flat(WOOD_D), "pommeau"); B(a1, (R + 1.3, 24.5, -1.6), (.6, 2.6, .6), flat("a8322c"), "breloque")
        elif it == "cane":
            B(a1, (R, 6.5, -2), (1, 13, 1), flat(WOOD, .12), "canne"); B(a1, (R, 13.4, -2.8), (1.3, 1.1, 3), flat(WOOD_D), "crosse")
        elif it == "hammer":
            B(a1, (R, 11.8, -4), (1.3, 1.3, 11), flat(WOOD, .12), "manche_marteau"); B(a1, (R, 12.6, -10), (4.4, 7, 4.4), metal(IRON), "masse")
            for s in (-1, 1):
                B(a1, (R, 12.6 + s * 3.6, -10), (4.8, 1, 4.8), metal(SILVER), "frette")
        elif it == "saw":
            B(a1, (R, 11.5, -1.5), (1.4, 3, 2.4), flat(WOOD), "poignee"); B(a1, (R, 9, -5.8), (.4, 3.6, 8), metal(SILVER), "lame")
            for i in range(6):
                B(a1, (R, 6.9, -9 + i * 1.3), (.35, .8, .6), flat(IRON), "dent")
        elif it == "sword":
            B(a1, (R, 11.8, -1.6), (1.2, 1.2, 3.4), flat(LEATHER), "fusee"); B(a1, (R, 11.8, -3.6), (5, 1.4, 1), flat(GOLD), "garde")
            B(a1, (R, 11.8, -9.4), (.6, 2.4, 10.6), metal(SILVER), "lame"); B(a1, (R, 11.8, .5), (1.8, 1.8, 1.4), flat(GOLD), "pommeau")
        elif it == "shield":
            B(a0, (L - .4, 14, -1), (1, 11, 8), metal(SILVER), "ecu"); B(a0, (L - .4, 19.6, -1), (1.3, .9, 8.4), flat(GOLD), "bord")
            B(a0, (L - .4, 7.8, -1), (1, 1.6, 4.4), metal(SILVER), "pointe")
            B(a0, (L - 1.1, 14, -1), (.5, 9, 1.4), flat(GOLD), "croix"); B(a0, (L - 1.1, 15.8, -1), (.5, 1.4, 6), flat(GOLD), "croix")
        elif it in ("book", "scroll", "letter"):
            if it == "book":
                B(a0, (-5.6, 14, -2.8), (4, 5, 1.6), flat(o.get("bookc", "7a2633"), .1), "livre"); B(a0, (-5.4, 14, -2.8), (3.9, 4.4, 1.2), flat(PAPER), "pages")
                B(a0, (-5.6, 14, -3.7), (1.4, 1.8, .4), flat(GOLD), "sceau")
            else:
                B(a0, (-5.6, 12, -2.4), (6, 2, 2), flat(PAPER, .1), "parchemin")
                for s in (-1, 1):
                    B(a0, (-5.6 + s * 3.4, 12, -2.4), (.9, 2.6, 2.6), flat(WOOD), "embout")
                B(a0, (-5.6, 12, -3.6), (1.3, 1.3, .5), flat("c4303a"), "cachet")
        elif it == "keys":
            B("body", (-3.6, 12.8, -2.8), (2, .5, .4), flat(GOLD), "anneau")
            for i in range(3):
                B("body", (-4.2 + i * .7, 11, -2.8), (.4, 3, .4), flat(GOLD), "cle")
        elif it == "basket":
            B(a0, (L, 9.5, -1.5), (5.4, 3.4, 4.6), flat("c9a24e", .18), "panier"); B(a0, (L, 11.5, -1.5), (5.8, .8, 5), flat(WOOD), "bord")
            for s in (-1, 1):
                B(a0, (L + s * 2.4, 13, -1.5), (.6, 2.4, .8), flat(WOOD), "montant")
            B(a0, (L, 14.4, -1.5), (5.4, .6, .8), flat(WOOD), "anse")
            for i in range(3):
                B(a0, (L - 1.6 + i * 1.6, 12.3, -1.5 + (i % 2)), (1.5, 1.6, 3), flat("c78a3d", .2), "pain")
        elif it == "bow":
            for k in range(-5, 6):
                B(a0, (-7.6, 12 + k * 2, -2.4 + k * k * .14), (1, 2.2, 1), flat(WOOD_D if abs(k) < 4 else "a5784a", .1), "arc")
            B(a0, (-7.6, 12, 1.1), (.2, 20, .2), flat("eee8d8", .03), "corde"); B(a0, (-7.6, 12, -2.4), (1.4, 2.8, 1.4), flat(LEATHER), "poignee")
        elif it == "quiver":
            B("body", (-2.2, 20, 4.8), (3, 10, 2.4), flat(o.get("quiver", LEATHER), .1), "carquois")
            for y in (15.6, 24.4):
                B("body", (-2.2, y, 4.8), (3.4, .9, 2.8), flat(GOLD), "cerclage")
            for i, x in enumerate((-3.1, -2.2, -1.3)):
                B("body", (x, 27 + (i == 1), 5.8), (.4, 4, .4), flat("b3895a"), "fleche")
                B("body", (x, 29.4 + (i == 1), 5.8), (.9, 1.8, .9), flat("a8322c" if i != 1 else "f2eee0"), "empennage")
        elif it in ("orb", "flask"):
            g = o.get("gem", "b36bff")
            if it == "orb":
                B(a1, (5.6, 12.6, -2.8), (3, .9, 3), flat(GOLD), "coupe"); B(a1, (5.6, 15, -2.8), (3.6, 3.6, 3.6), flat(g, .25), "orbe")
                B(a1, (6.4, 16, -4.7), (1, 1, .2), flat("ffffff", 0), "reflet")
            else:
                B(a1, (5.6, 13, -2.8), (3.2, 3, 3.2), flat(g, .25), "fiole"); B(a1, (5.6, 15.3, -2.8), (1.2, 1.8, 1.2), flat("e8f4ff"), "col")
                B(a1, (5.6, 16.6, -2.8), (1.5, .9, 1.5), flat(WOOD), "bouchon")
        elif it == "pouch":
            B("body", (3.6, 11.5, -2.8), (2.2, 2.6, 1.4), flat(LEATHER, .1), "bourse"); B("body", (3.6, 12.5, -3), (2.4, .9, 1.5), flat(LEATHER_D, .1), "rabat")
        elif it == "backsword":
            for i in range(8):
                B("body", (-3.6 + i, 13 + i * 1.5, 4.9), (1.6, 1.8, .7), metal(LEATHER_D if i < 6 else IRON), "fourreau")
            B("body", (4, 25, 4.9), (3.6, .9, 1.2), flat(GOLD), "garde"); B("body", (4.6, 26.6, 4.9), (1.1, 2.6, 1.1), flat(LEATHER), "fusee")
        elif it == "embers":
            for i in range(4):
                B("body", (-3 + i * 2, 13.5 + (i % 2) * .8, -2.9), (.9, .9, .6), flat("ffb03a", .2), "braise")
        elif it == "fur":
            B("body", (0, 23.3, 0), (10.4, 2.6, 6.6), flat("7a5b40", .28), "fourrure")
    return m, o.get("scale", (1, 1))

LOT = {
 "borin": dict(skin="d9a077", hair="a8461f", beard="braided", eyes="3c8a4c", top="6e4a2c", legs="3a3c44", apron="432a1a", hat="goggles", bare=True, items=["hammer", "pouch"], scale=(1.22, .8)),
 "elyra": dict(skin="efc3a0", hair="e8e6de", style="long", fem=True, eyes="2f6fb0", top="1f6b6e", legs="1d2647", armor=SILVER, cape="1f6b6e", hat="circlet", gem="4fe0dc", items=["staff", "scroll"], scale=(1, 1.03)),
 "neria": dict(skin="9a6240", hair="241a18", style="pony", ribbon="dba93a", fem=True, scar=True, top="6e1f34", legs="33353c", armor="b0793a", cape="a32a2c", bare=True, items=["sword", "shield"], scale=(1.03, 1.01)),
 "maelys": dict(skin="f2c7a6", hair="e0b255", style="pony", fem=True, eyes="2f6fb0", top="c0706f", robe="c0706f", panel="f3ecd8", apron="f3ecd8", trim="f3ecd8", items=["basket"], scale=(.96, .95)),
 "orin": dict(skin="c98d63", hair="9a9a98", beard="short", old=True, top="6c6b33", legs="6e4a2c", apron="9a673a", hat="beret", hatc="6e4a2c", bare=True, items=["saw", "pouch"]),
 "lysandre": dict(skin="efc3a0", hair="2a201d", style="bun", fem=True, eyes="3c8a4c", glasses=True, top="6e1f34", coat="6e1f34", legs="33353c", items=["book", "keys"], bookc="1d2647"),
 "erian": dict(skin="c98d63", hair="5a3417", eyes="3c8a4c", top="55602e", legs="432a1a", hat="hood", hatc="3f5a2c", trim="6a4a2a", cape="3f5a2c", scarf="6e4a2c", gloves="6a3d22", items=["bow", "quiver"]),
 "vael": dict(skin="c98d63", hair="9a9a98", beard="short", old=True, scar=True, top="2b4a86", legs="1d2647", armor=SILVER, cape="2b4a86", hat="helm", hatc=SILVER, plume="2b4a86", gloves="432a1a", items=["halberd"], scale=(1.08, 1.06)),
 "thorgal": dict(skin="8a5636", hair="2a201d", style="bald", beard="braided", top="33353c", legs="6e4a2c", apron="432a1a", bare=True, items=["hammer"], scale=(1.28, 1.18)),
 "brenn": dict(skin="c98d63", hair="6b3f22", beard="long", top="8a5f38", legs="55602e", hat="cap", hatc="55602e", cape="7a5b40", trim="b98f2e", gloves="432a1a", items=["walking", "fur", "pouch"], scale=(1.1, 1.01)),
 "orion": dict(skin="d9b39a", hair="17151a", style="long", eyes="7a5cff", top="1d2647", robe="1d2647", panel="3a2463", trim="9a6aff", hat="hood", hatc="17151a", cape="17151a", mantle="3a2463", gem="b36bff", items=["staff", "orb"], scale=(1, 1.05)),
 "sora": dict(skin="efc3a0", hair="17151a", style="braid", fem=True, top="e7d6ab", robe="e7d6ab", panel="1f6b6e", trim="b98f2e", hat="veil", hatc="1f6b6e", mantle="c4902f", gem="ffc84a", items=["cane", "flask"], scale=(.97, .96)),
 "ashe": dict(skin="8a5636", hair="c4451f", style="crop", beard="short", eyes="d9822b", top="33353c", coat="8c2a24", legs="432a1a", scarf="d8702a", trim="d8902f", gloves="432a1a", items=["bow", "quiver", "pouch", "embers"]),
 "maitre_classes": dict(skin="d9b39a", hair="e6e4dc", style="long", beard="long", old=True, eyes="2f6fb0", top="efe6cd", robe="efe6cd", panel="6e1f34", cape="6e1f34", hat="circlet", gem="ffc84a", items=["staff", "book"], bookc="2b4a86", scale=(1, 1.04)),
 "master_guerrier": dict(skin="c98d63", hair="241a18", style="crop", beard="short", scar=True, top="a32a2c", legs="33353c", armor=IRON, cape="a32a2c", bare=True, items=["sword", "backsword"], scale=(1.22, 1.1)),
 "master_mage": dict(skin="efc3a0", hair="b9b9b8", style="long", fem=True, eyes="3c8a4c", old=True, top="54307a", robe="54307a", panel="1d2647", mantle="1d2647", gem="b36bff", hat="wizard", hatc="1d2647", items=["staff", "orb"]),
 "master_archer": dict(skin="f2c7a6", hair="e0b255", style="braid", ribbon="4f8c2f", fem=True, elf=True, eyes="3c8a4c", top="7f9a72", coat="3f6b34", legs="3f6b34", hat="circlet", gem="74e65a", gloves="9a673a", items=["bow", "quiver"], scale=(.98, 1.03)),
 "master_paladin": dict(skin="8a5636", hair="3a2416", beard="short", top="efe6cd", legs="6f727a", armor=SILVER, cape="2b4a86", hat="helm", hatc=SILVER, plume="dba93a", gloves="6b707a", items=["sword", "shield"], scale=(1.15, 1.1)),
}

def scaled(m, sx, sy):
    """Carrure et taille du personnage, appliquées après la peinture."""
    f = (sx, sy, sx)
    for g in m.bones.values():
        g["origin"] = [v * k for v, k in zip(g["origin"], f)]
        for c in g["children"]:
            for k, v in c.get("vertices", {}).items():
                c["vertices"][k] = [a * b for a, b in zip(v, f)]
    m.tris = [([[a * b for a, b in zip(p, f)] for p in verts], uv) for verts, uv in m.tris]

if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else "/tmp/lot"
    os.makedirs(out, exist_ok=True)
    res = os.path.join(ROOT, "src/main/resources/assets/mmorpg")
    views = []
    for name, spec in LOT.items():
        m, (sx, sy) = build(name, spec)
        scaled(m, sx, sy)
        m.save(f"{res}/bbmodels/guides/{name}.json", f"{res}/textures/entity/hero_npc/{name}.png", f"mmorpg:textures/entity/hero_npc/{name}.png")
        sheet = Image.new("RGB", (640, 560))
        for i, a in enumerate((0, -40)):
            sheet.paste(preview(m, a, W=320, H=560, scale=12.5), (i * 320, 0))
        ImageDraw.Draw(sheet).text((8, 8), name, fill="white")
        views.append(sheet)
    for n in range(3):
        page = Image.new("RGB", (640 * 3, 1120))
        for i, v in enumerate(views[n * 6:n * 6 + 6]):
            page.paste(v, (i % 3 * 640, i // 3 * 560))
        page.save(f"{out}/lot{n + 1}.png")
    print(len(views), "personnages")
