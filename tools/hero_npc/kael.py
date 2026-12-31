"""Kaël, éclaireur : bandana rouge, écharpe, cuir et cape courte, arc et carquois (style pixel art de Sélène)."""
import os, sys
import numpy as np
from PIL import Image
from kit import Model, preview
from selene import ROOT, fill, put, shade, flat

skin = flat("d8a377", .04)
GREEN, GREEN_D, LEATHER, LEATHER_D, GOLD = "4a6b34", "354f26", "7a5230", "4a3020", "d8a730"

def face(p, n):
    c = skin(p, n)
    if n[2] > -.9:
        return c
    rows = [
        "HHHHHHHHHHHHHHHH", "HHHHHHHHHHHHHHHH", "HHHHHHHHHHHHHHHH", "HHHHHHhHHHHhHHHH",
        "HHhhS.hHHhS.hhHH", "HH..........hhHH", "H..............H", "h..bbbb..bbbb..h",
        "h..............h", "...WIiW..WiIW...", "...WIPW..WPIW...", "..c....ss......c",
        "...z........z...", "..z...mmmm.M.z..", "...z...MMM..z...", "....zzzzzzzz...."]
    pal = dict(H="d9a94a", h="f0c96a", b="7a5420", W="fbf7f0", I="4a9a52", i="8fdc8a", P="12301a",
               s="bd855f", c="c98a64", z="c29468", m="9a4a40", M="b86a5a", S="d8a377")
    col = np.clip(((4 - p[..., 0]) * 2).astype(int), 0, 15)
    row = np.clip(((32 - p[..., 1]) * 2).astype(int), 0, 15)
    for k, v in pal.items():
        mask = np.array([[ch == k for ch in r] for r in rows])[row, col]
        c = put(c, mask, v, p, .04 if k not in "Hh" else .1)
    return c

def hair(p, n):
    lock = np.floor((p[..., 0] + p[..., 2]) * 2).astype(int) % 3
    c = fill("d9a94a", p, .09)
    c = put(c, lock == 0, "b98a34", p, .08)
    return put(c, (np.floor(p[..., 1] * 2) == 63 - (lock == 1)) & (lock > 0), "f5d27a", p, .06)

def tunic(p, n):
    x, y = p[..., 0], p[..., 1]
    ax = np.abs(x)
    c = shade(fill(GREEN, p), p, 12, 24)
    c = put(c, (ax > 3.4) & (np.abs(n[2]) > .5), GREEN_D, p)
    if n[2] < -.9:
        c = put(c, (ax < (y - 19) * .5), "e3d6b4", p)                                 # chemise
        c = put(c, (ax < .5) & (y < 19) & (np.floor(y * 2) % 3 == 0), "e3d6b4", p)    # laçage
    strap = np.abs(x - (y - 18) * .62 * (1 if n[2] < 0 else -1)) < .8                # baudrier croisé
    c = put(c, strap & (np.abs(n[2]) > .9), LEATHER, p, .1)
    c = put(c, strap & (np.abs(n[2]) > .9) & (np.floor(y * 2) % 4 == 0), LEATHER_D, p)
    c = put(c, (y < 14.5) & (y > 12.5), LEATHER_D, p, .1)
    if n[2] < -.9:
        c = put(c, (ax < 1.5) & (y < 15) & (y > 12), GOLD, p)
        c = put(c, (ax < .5) & (y < 14) & (y > 13), LEATHER_D, p)
    return c

def flaps(p, n):
    """Pans de la tunique sur les hanches."""
    c = shade(fill(GREEN, p), p, 8, 12, .2)
    c = put(c, p[..., 1] < 9, "c9a13c", p, .1)
    if n[2] < -.9:
        c = put(c, np.abs(p[..., 0]) < .5, LEATHER_D, p)
    return c

def trousers(p, n):
    y = p[..., 1]
    c = shade(fill("8a6a45", p, .09), p, 4, 12, .25)
    return put(c, (np.abs(y - 8.5) < .6) & (n[2] < -.5), LEATHER, p, .1)

def boot(p, n):
    y = p[..., 1]
    c = fill(LEATHER, p, .1)
    c = put(c, y > 4.5, "a5784a", p, .1)
    c = put(c, (np.abs(y - 3) < .3), LEATHER_D, p)
    c = put(c, (np.abs(y - 3) < .6) & (np.abs(n[2]) > .9) & (np.abs(np.abs(p[..., 0]) - 2) < .6), GOLD, p)
    return put(c, y < .5, "1d120a", p)

def cape(p, n):
    y = p[..., 1]
    c = shade(fill("2f4a2a", p, .09), p, 10, 23, .3)
    c = put(c, np.floor(p[..., 0] + 20).astype(int) % 3 == 0, "263c22", p)
    return put(c, (y < 11) & (np.floor(p[..., 0] * 2) % 4 != 0), "1c2e19", p)

def scarf(p, n):
    c = shade(fill("a8322c", p, .08), p, 22, 25, .25)
    return put(c, np.floor((p[..., 0] + p[..., 1] + p[..., 2]) * 2).astype(int) % 5 == 0, "7e2220", p)

def bracer(p, n):
    y = p[..., 1]
    c = fill(LEATHER, p, .1)
    c = put(c, np.floor(y * 2) % 3 == 0, LEATHER_D, p)
    return put(c, y > 16.5, GOLD, p)

def build():
    m = Model("kael")
    m.bone("head", (0, 24, 0))
    for s in (-1, 1):
        m.bone(f"leg_{s}", (s * 2, 12, 0))
        m.bone(f"arm_{s}", (s * 5, 22, 0))
    B = m.box
    for s in (-1, 1):
        B(f"leg_{s}", (s * 2, 6, 0), (3.9, 12, 4), trousers, "jambe")
        B(f"leg_{s}", (s * 2, 3, -.2), (4.3, 6, 4.8), boot, "botte")
        a, x = f"arm_{s}", s * 5.55
        B(a, (x, 20, 0), (3, 8, 4), flat(GREEN, .08), "manche")
        B(a, (x, 23, 0), (3.6, 2.4, 4.6), flat(LEATHER, .1), "epaule")
        B(a, (x, 14.8, 0), (3.3, 4, 4.3), bracer, "brassard")
        B(a, (x, 11.9, 0), (2.8, 2, 3.4), skin, "main")
    B("body", (0, 18, 0), (8, 12, 4), tunic, "buste")
    B("body", (0, 10.5, 0), (8.6, 3.4, 4.6), flaps, "pans")
    B("body", (0, 17, 2.7), (8.6, 13, .6), cape, "cape")
    B("body", (0, 23.6, 0), (9, 2.2, 5.6), scarf, "echarpe")
    B("body", (2.2, 20.3, -2.7), (2, 4.6, .6), scarf, "pan_echarpe")
    B("body", (3.6, 11.5, -2.8), (2.2, 2.6, 1.4), flat(LEATHER, .1), "bourse")
    B("body", (3.6, 12.5, -3), (2.4, .9, 1.5), flat(LEATHER_D, .1), "rabat")
    # carquois et flèches dans le dos
    B("body", (-2.2, 20, 4.4), (3, 10, 2.4), flat(LEATHER, .1), "carquois")
    for y in (15.6, 24.4):
        B("body", (-2.2, y, 4.4), (3.4, .9, 2.8), flat(GOLD), "cerclage")
    for i, x in enumerate((-3.1, -2.2, -1.3)):
        B("body", (x, 27 + (i == 1), 5.7), (.4, 4, .4), flat("b3895a"), "fleche")
        B("body", (x, 29.4 + (i == 1), 5.7), (.9, 1.8, .9), flat("a8322c" if i != 1 else "f2eee0"), "empennage")
    # tête
    B("head", (0, 28, 0), (8, 8, 8), face, "tete")
    m.bone("mouth", (0, 25.25, -3.9), "head")
    B("mouth", (.25, 25.05, -3.9), (2, .9, .1), flat("4a1620", .03), "bouche")
    B("head", (0, 32.25, .2), (8.8, 1.2, 8.8), hair, "cheveux_dessus")
    B("head", (0, 28.5, 4.3), (8.8, 7, .8), hair, "cheveux_dos")
    for s in (-1, 1):
        B("head", (s * 4.25, 29.5, 1.2), (.6, 5, 6.4), hair, "cheveux_cote")
    for x, y, w, h in ((-3, 31.2, 2.4, 1.8), (-.6, 31.6, 2.6, 1.2), (2.4, 31.3, 3.2, 1.6)):
        B("head", (x, y, -4.3), (w, h, .7), hair, "meche")
    for x, z, h in ((-2.5, -1, 1.4), (.5, 1, 2), (2.6, -.5, 1.2), (-.8, 2.8, 1.2)):
        B("head", (x, 33, z), (2, h, 2), hair, "epi")
    B("head", (0, 30.6, 0), (9.2, 1.2, 9.2), scarf, "bandana")
    B("head", (2.6, 30, 4.9), (1.8, 1.8, 1.2), scarf, "noeud")
    for dx, dy in ((2.2, 28), (3.4, 27.4)):
        B("head", (dx, dy, 5), (.9, 3.2, .5), scarf, "pan")
    # arc tenu dans la main droite
    for k in range(-5, 6):
        z = -2.4 + k * k * .14
        B("arm_-1", (-7.55, 12 + k * 2, z), (1, 2.2, 1), flat("4e331e" if abs(k) < 4 else "a5784a", .1), "arc")
    B("arm_-1", (-7.55, 12, 1.1), (.2, 20, .2), flat("eee8d8", .03), "corde")
    B("arm_-1", (-7.55, 12, -2.4), (1.4, 2.8, 1.4), flat(LEATHER, .1), "poignee")
    return m

if __name__ == "__main__":
    m = build()
    res = os.path.join(ROOT, "src/main/resources/assets/mmorpg")
    m.save(res + "/bbmodels/guides/kael.json", res + "/textures/entity/hero_npc/kael.png", "mmorpg:textures/entity/hero_npc/kael.png")
    sheet = Image.new("RGB", (420 * 4, 640))
    for i, a in enumerate((0, -35, 90, 180)):
        sheet.paste(preview(m, a, scale=16), (i * 420, 0))
    sheet.save(sys.argv[1] if len(sys.argv) > 1 else "/tmp/kael.png")
    print("volumes", m.n)
