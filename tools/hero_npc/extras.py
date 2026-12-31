"""Accessoires et ornements propres à chaque personnage du lot."""
import math, random
import numpy as np
from selene import fill, flat, put
from details import GOLD, IRON, LEATHER, LEATHER_D, PAPER, SILVER, WOOD, across, cloth, edges, emblem, gem, leather, plate, px, wood

def x_borin(B, k):
    for i, c in enumerate((SILVER, IRON, "a06a35")):                      # ciseaux à la ceinture
        B("body", (-3.4 + i * 1.3, 12, -3.3), (.7, 2.6, .5), plate(c), "ciseau"); B("body", (-3.4 + i * 1.3, 13.8, -3.3), (.9, 1.4, .7), wood(WOOD), "manche")
    for s in (-1, 1):
        B(f"arm_{s}", (s * 5.7, 23.2, 0), (4, 2.2, 5), leather(LEATHER, GOLD), "epauliere")
        B("head", (s * 2.2, 17.8, -4), (1.2, 1, 1), k["hair"], "pointe")
    B("body", (0, 18, 2.8), (6, 7, 1.6), leather(LEATHER), "sacoche_dos"); B("body", (0, 20.6, 3.1), (6.3, 2.2, 1.6), leather(LEATHER_D), "rabat")
    B("body", (0, 22.4, 3.2), (7.4, 2, 2), cloth("6c6b33", stitch=True), "couverture")

def x_elyra(B, k):
    for s in (-1, 1):                                                       # ailettes de diadème et étole
        for i in range(3):
            B("head", (s * (4.9 + i * .4), 31.4 + i * 1.1, .6 + i * .7), (.5, 1.8, 2.4 - i * .5), flat(GOLD, .12), "ailette")
        B("body", (s * 3.3, 9.5, -3.1), (1.4, 7, .4), cloth("1f6b6e", GOLD, 6.2, "losanges"), "etole")
    B("head", (0, 21.5, 5), (2, 1, .6), flat(GOLD), "barrette")
    B("body", (0, 23.3, -3), (2, 2, .6), plate(GOLD), "medaillon"); B("body", (0, 23.3, -3.4), (1, 1, .4), gem(k["core"]), "gemme")

def x_neria(B, k):
    for s in (-1, 1):                                                       # couronne de laurier, jupe de cuir
        for i in range(4):
            B("head", (s * (1.4 + i * 1.1), 31 + (i % 2) * .4, -4.6 + max(0, i - 2) * 1.2), (1.2, .9, .6), flat(GOLD, .15), "laurier")
        for i in range(3):
            B("body", (s * (.8 + i * 1.6), 8.6, -3), (1.2, 3.4, .4), leather(LEATHER, GOLD), "lambrequin")
    B("body", (0, 19, 3.2), (6, 6, .8), leather(LEATHER, GOLD), "dorsale")

def x_maelys(B, k):
    B("head", (0, 31.95, .1), (9.5, 2.1, 9.5), cloth("f3ecd8", "c0706f", 31), "fichu"); B("head", (0, 29.4, 4.9), (4, 3, .8), cloth("f3ecd8", stitch=True), "fichu_dos")
    for x, y, c in ((-3.6, 32, "e8574f"), (-2.4, 32.7, "ffd45e"), (-3.2, 33.1, "ffffff")):
        B("head", (x, y, -4.9), (1.3, 1.3, .8), lambda p, n, c=c: put(fill(c, p), edges(p, n) > 0, "ffe9a0", p), "fleur")
    for s in (-1, 1):
        B("body", (s * 1.2, 13.6, 2.8), (2, 1.8, .7), cloth("f3ecd8", stitch=True), "noeud"); B("body", (s * .9, 11, 3), (1, 4, .5), cloth("f3ecd8", "c0706f", 9), "ruban")
    B("body", (0, 23.7, -2.5), (3.4, 1, .6), cloth("f3ecd8", stitch=True), "col"); B("body", (0, 23.3, -2.9), (1, 1, .4), gem("e8574f"), "broche")

def x_orin(B, k):
    for i, x in enumerate((-2.6, 0, 2.6)):
        B("body", (x, 20 + i * .8, 3 + i * .1), (2.2, 15, .8), wood(("b3895a", "9c7444", "c59a68")[i]), "planche")
    for y in (17, 23):
        B("body", (0, y, 3.5), (8.6, .8, .5), leather(LEATHER_D), "sangle")
    B("head", (4.7, 29, -1.4), (.5, .5, 4), flat("d8902f"), "crayon"); B("head", (4.7, 29, -3.6), (.4, .4, .6), flat("20160f"), "mine")
    B("body", (-3.4, 12, -3.4), (2, 2, .8), plate("a06a35", GOLD), "metre"); B("body", (-3.4, 10.4, -3.4), (.8, 1.6, .3), flat("f0d878", .2), "ruban")
    for s in (-1, 1):
        B(f"arm_{s}", (s * 5.55, 16.9, 0), (3.5, 1.2, 4.5), cloth("e3d6b4", stitch=True), "retrousse")

def x_lysandre(B, k):
    B("body", (0, 22.2, -2.75), (2.6, 2.6, .5), cloth("f7f2e4", GOLD, 21), "jabot"); B("body", (0, 23.4, -3), (1.4, 1.4, .5), plate(GOLD), "camee"); B("body", (0, 23.4, -3.3), (.7, .7, .3), gem("74e65a"), "gemme")
    B("body", (0, 14, 3.3), (5, 1.4, .5), plate(GOLD), "martingale")
    B("body", (-3.8, 19, 3.8), (2, 9, 2), leather("1d2647", GOLD), "etui")
    for y in (15, 23.4):
        B("body", (-3.8, y, 3.8), (2.3, .8, 2.3), flat(GOLD), "bague")
    for s in (-1, 1):
        B(f"arm_{s}", (s * 5.6, 23.4, 0), (3.7, 1.6, 4.6), cloth("6e1f34", GOLD, 22.7), "epaulette")
        for i in range(3):
            B(f"arm_{s}", (s * 7.5, 22.3, -1.4 + i * 1.4), (.4, 1.2, .6), flat(GOLD), "frange")
    B("head", (2.8, 33.4, 5.6), (.5, 3, .5), flat("f2eee0"), "plume_ecriture")

def x_erian(B, k):
    r = random.Random(4)
    leaf = lambda p, n: put(fill("4f8c2f", p, .15), px(p[..., 0] + p[..., 1]) % 3 == 0, "7bbf4a", p)
    for i in range(12):                                                     # feuilles accrochées à la cape et au capuchon
        s = r.choice((-1, 1))
        if i % 2:
            B("head", (s * r.uniform(1, 4.6), r.uniform(33.3, 33.8), r.uniform(-4, 4)), (1.4, .7, 1.4), leaf, "feuille")
        else:
            B("body", (s * r.uniform(1, 4.6), r.uniform(19, 23.6), 3.3), (1.3, 1.3, .5), leaf, "feuille")
    B("body", (-3.2, 12, -3), (1, 3.6, .8), leather(LEATHER_D, SILVER), "fourreau"); B("body", (-3.2, 14.6, -3), (.9, 1.8, .9), wood(WOOD), "dague")
    for i in range(7):                                                      # baudrier
        B("body", (3.2 - i, 15.6 + i * 1.05, -2.2), (1.2, 1.4, .4), leather(LEATHER), "baudrier")
    B("body", (0, 18.8, -2.5), (1.4, 1.4, .4), plate(SILVER), "fibule")

def x_vael(B, k):
    for i in range(8):                                                      # écharpe de commandement
        B("body", (-3.4 + i, 15.4 + i * 1.05, -2.95), (1.3, 1.6, .4), cloth("a32a2c"), "echarpe")
    for i, c in enumerate(("ffc84a", "66d8ff", "e8574f")):                 # médailles
        x = -1.2 - i * 1.2
        B("body", (x, 22, -3), (.9, 1, .3), flat(("a32a2c", "2b4a86", "3f6b34")[i]), "ruban"); B("body", (x, 21, -3.05), (.9, .9, .4), gem(c), "medaille")
    for s in (-1, 1):
        for i in range(4):
            B(f"arm_{s}", (s * 7.6, 21, -1.8 + i * 1.2), (.4, 1.4, .7), flat(GOLD), "frange")

def x_thorgal(B, k):
    def tattoo(p, n):
        y = px(p[..., 1])
        return put(k["sk"](p, n), (y % 6 == 0) | ((y + px(across(p, n) + 20)) % 6 == 0), "3a2a4a", p)
    for s in (-1, 1):
        B(f"arm_{s}", (s * 5.55, 18.6, 0), (3.2, 3.6, 4.2), tattoo, "tatouage"); B(f"arm_{s}", (s * 5.7, 22.8, 0), (4, 3, 5), leather(LEATHER, SILVER), "epauliere")
        B("head", (s * 4.4, 26.4, 0), (.4, 1.4, .8), flat(GOLD), "anneau")
        B("body", (-3 + s * .4, 11.5, -3.4), (.7, 5, .6), plate(IRON), "pince")
    B("body", (-3, 14.2, -3.4), (2, 1, .7), plate(IRON), "charniere")
    for i in range(5):
        B("body", (-2.6 + i * 1.3, 7 + (i % 2), -3.2), (.6, .6, .3), flat("ffb03a", .2), "braise")
    B("head", (0, 32.1, 0), (8.2, .4, 8.2), lambda p, n: put(k["sk"](p, n), px(p[..., 0] + 20) % 5 == 0, "3a2a4a", p), "tatouage_crane")

def x_brenn(B, k):
    for i, c in enumerate(("8d8a86", "a8653a", "d8c8a8")):                 # queues de fourrure
        B("body", (-3.4 + i * 1.3, 10.6, -3.1), (1.1, 3.4, 1), flat(c, .28), "queue"); B("body", (-3.4 + i * 1.3, 8.6, -3.1), (.8, 1, .8), flat("f2eee0", .1), "bout")
    B("body", (0, 18, 3.9), (8.6, 9, 1.2), flat("7a5b40", .3), "peau"); B("body", (0, 12.8, 4), (5, 2.4, 1), flat("5c4330", .3), "peau_bas")
    for i in range(5):                                                      # cor de chasse
        B("body", (4.6, 14.4 + abs(i - 2) * .7, -2 + i * 1.1), (1 + i * .25, 1 + i * .25, 1.3), flat("e3d3ae" if i < 4 else GOLD, .12), "cor")
    for i in range(6):                                                      # collier de crocs
        B("body", (-2.5 + i, 18.6 - (.9 if 1 < i < 4 else 0), -2.4), (.6, 1.2, .5), flat("f2eee0", .08), "croc")

def x_orion(B, k):
    for x, y, z, w in ((-6.6, 27, 1, 1.4), (6.2, 26, 3, 1.1), (-7, 22, 4, .9), (0, 37, 0, 1.6), (4.6, 35.5, 2, .9)):
        B("body", (x, y, z), (w, w * 1.6, w), gem("b36bff"), "eclat")      # éclats en lévitation
    for s in (-1, 1):
        for i in range(4):
            B("body", (s * (.6 + i * .8), 19 + i * .8, -3.2), (.6, .6, .4), flat(SILVER), "chaine")
        B(f"arm_{s}", (s * 5.6, 23.2, 0), (4, 2.2, 5), cloth("17151a", "9a6aff", 22.4, "runes"), "epaulette")
    B("body", (0, 18, -3.1), (2, 2, .5), plate(SILVER), "pendentif"); B("body", (0, 18, -3.45), (1, 1, .3), gem("b36bff"), "oeil")

def x_sora(B, k):
    for s in (-1, 1):
        for i in range(3):
            B(f"arm_{s}", (s * 5.6, 13.6 + i * .9, 0), (3.9, .5, 4.9), flat((GOLD, "1f6b6e", GOLD)[i]), "bracelet")
        B("body", (s * 2.2, 8.5, -3.6), (.5, 8, .4), flat(GOLD, .15), "perles")
    B("body", (0, 19.4, -2.9), (1, 1, .5), flat(GOLD), "collier"); B("body", (0, 18, -3), (2.4, .7, .5), flat(GOLD), "ankh"); B("body", (0, 17, -3), (.7, 2, .5), flat(GOLD), "ankh")
    B("arm_-1", (-5.6, 8.6, -2), (2.6, 3.4, 2.6), lambda p, n: put(gem("ffc84a")(p, n), edges(p, n) == 0, LEATHER_D, p), "lanterne")
    B("arm_-1", (-5.6, 10.6, -2), (3, .7, 3), flat(GOLD), "toit"); B("arm_-1", (-5.6, 11.3, -2), (.6, .9, .6), flat(GOLD), "anneau"); B("arm_-1", (-5.6, 6.7, -2), (3, .6, 3), flat(GOLD), "socle")

def x_ashe(B, k):
    ember = lambda p, n: put(leather("33353c")(p, n), (px(p[..., 1]) * 2 + px(across(p, n) + 20)) % 7 == 0, "ff9a3a", p)
    for i in range(5):                                                      # flammes du carquois, épaulières braisées
        B("body", (-3.2 + i * .55, 31 + (i * 7 % 3) * .7, 5.8), (.8, 1.8, .8), gem(("ffb03a", "ff7a2a", "ffd45e")[i % 3]), "flamme")
    for s in (-1, 1):
        B(f"arm_{s}", (s * 5.6, 23.1, 0), (3.8, 2.2, 4.8), ember, "epauliere")
        B("head", (s * 2.6, 26.1, -4.06), (1.6, .4, .1), flat("33353c"), "cendre")
    B("body", (-3.4, 12, -3), (1.6, 2.6, 1.2), gem("ff7a2a"), "fiole"); B("body", (-3.4, 13.6, -3), (.9, .8, .9), wood(WOOD), "bouchon")
    B("body", (0, 18, 3.2), (5, 1, .5), plate("d8902f"), "sangle_dos")

def x_classes(B, k):
    for i, c in enumerate(("e8574f", "b36bff", "74e65a", "66d8ff")):       # un médaillon par classe
        x, y = (-3.1, 3.1)[i % 2], (19.6, 16.6)[i // 2]
        B("body", (x, y, -2.3), (1.9, 1.9, .5), plate(GOLD), "medaillon"); B("body", (x, y, -2.65), (1, 1, .3), gem(c), "gemme")
    for s in (-1, 1):
        B("body", (s * 3.1, 8, -3.4), (1.5, 9, .4), cloth("6e1f34", GOLD, 4, "losanges"), "etole"); B("body", (s * 3.1, 22, -2.2), (1.5, 2.6, .4), cloth("6e1f34", stitch=True), "etole_haut")
        B(f"arm_{s}", (s * 5.7, 23.2, 0), (3.9, 2, 4.9), cloth("6e1f34", GOLD, 22.4, "grecque"), "epaulette")
    B("head", (0, 21, -4.4), (2.2, .9, .8), flat(GOLD), "anneau_barbe")

def x_guerrier(B, k):
    B("body", (0, 24.2, .2), (10, 2, 6.2), flat("6a4a30", .3), "fourrure")
    for s in (-1, 1):
        for i in range(2):
            B(f"arm_{s}", (s * (6.4 + i * 1.4), 26 - i * .5, 0), (.9, 2 - i * .4, .9), flat("e3d3ae", .1), "pointe")
        B("body", (s * 2.8, 13.9, -3.2), (1.6, 1.6, .5), lambda p, n: put(fill("e3d3ae", p), (edges(p, n) == 1) & (px(p[..., 1]) % 2 == 0), "20160f", p), "crane")
        B("head", (s * 2.6, 26.6, -4.06), (2, .4, .1), flat("a32a2c"), "peinture"); B("head", (s * 2.6, 26.1, -4.06), (1.4, .3, .1), flat("a32a2c"), "peinture")

def x_mage(B, k):
    for w, h in ((1.4, 1.4), (.6, 2.4), (2.4, .6)):
        B("head", (1.5, 41.9, 1.6), (w, h, .6 + w * .05), flat(GOLD), "etoile")
    for i, c in enumerate(("66d8ff", "e8574f", "74e65a")):
        B("body", (-3.3 + i * 1.3, 11.8, -3), (.9, 1.8, .9), gem(c), "fiole"); B("body", (-3.3 + i * 1.3, 13, -3), (.6, .6, .6), wood(WOOD), "bouchon")
    B("body", (0, 18, -2.4), (1.2, 2, .5), gem("b36bff"), "pendentif")

def x_archer(B, k):
    leaf = lambda p, n: put(fill("5a9a3c", p, .1), px(p[..., 0] * 1.5 + p[..., 1] + 20) % 4 == 0, "8fd05e", p)
    for s in (-1, 1):                                                       # mantelet de feuilles
        for j in range(2):
            for i in range(3):
                B("body", (s * (1 + i * 1.7), 23.2 - j * 1.5 - i * .15, -2.7 - j * .1), (1.7, 1.8, .5), leaf, "feuille"); B("body", (s * (1 + i * 1.7), 23.2 - j * 1.5, 3.3), (1.7, 1.8, .5), leaf, "feuille")
        B(f"arm_{s}", (s * 5.8, 23.2, 0), (4, 2, 5), leaf, "epaulette"); B(f"arm_{s}", (s * 6.4, 21.8, 0), (3, 1.2, 4), leaf, "epaulette_bas")
        for i in range(3):
            B("head", (s * (2.4 + i * .9), 31.9 + i * .3, -4.4 + i * .5), (1.1, .8, .8), leaf, "couronne")
    for i, c in enumerate(("f2eee0", "74e65a")):
        B("head", (-4.8, 27 - i * 2, 2.6 + i), (.4, 3.4, 1), flat(c, .12), "plume")

def x_paladin(B, k):
    B("body", (0, 8.6, -3.3), (4, 8, .5), lambda p, n: emblem(cloth("efe6cd", GOLD, 4.8, "losanges")(p, n), p, "soleil", 0, 9.4, GOLD, "ffd45e") if n[2] < -.9 else fill("efe6cd", p), "tabard")
    for i in range(7):                                                      # auréole solaire derrière le casque
        t = math.radians(-75 + i * 25)
        B("head", (math.sin(t) * 6.4, 29 + math.cos(t) * 6.4, 5.4), (1.3, 1.3 if i % 2 else 2.2, .5), flat(GOLD, .15), "rayon")
    for s in (-1, 1):
        B("body", (s * 3, 12.4, -3.2), (1.6, 2, .8), leather("e9dfc2", GOLD), "sceau"); B("body", (s * 3, 10.6, -3.2), (.9, 2.2, .3), flat(PAPER), "voeu")
    B("body", (0, 23.6, -3), (1.8, 1.8, .5), plate(GOLD), "medaillon"); B("body", (0, 23.6, -3.35), (.9, .9, .3), gem("ffd45e"), "gemme")

EXTRAS = dict(borin=x_borin, elyra=x_elyra, neria=x_neria, maelys=x_maelys, orin=x_orin, lysandre=x_lysandre, erian=x_erian, vael=x_vael, thorgal=x_thorgal,
              brenn=x_brenn, orion=x_orion, sora=x_sora, ashe=x_ashe, maitre_classes=x_classes, master_guerrier=x_guerrier, master_mage=x_mage,
              master_archer=x_archer, master_paladin=x_paladin)
