"""Sélène, archiviste, en formes Minecraft : cubes du joueur, couches en relief et pixel art (2 texels par unité)."""
import os, sys
import numpy as np
from PIL import Image
from kit import Model, rgb, preview

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

def grain(p, amount=.07):
    """Variation pixel par pixel, comme un skin peint à la main."""
    q = np.floor(p * 2)
    h = np.modf(np.abs(np.sin(q @ np.array([12.99, 78.23, 37.71])) * 43758.5453))[0]
    return 1 + (np.floor(h * 4) / 3 - .5) * amount * 2

def fill(color, p, amount=.07):
    return rgb(color) * grain(p, amount)[..., None]

def put(c, mask, color, p, amount=.05):
    return np.where(mask[..., None], fill(color, p, amount), c)

def shade(c, p, y0, y1, k=.22):
    return c * (1 - k + k * np.clip((p[..., 1] - y0) / (y1 - y0), 0, 1))[..., None]

def flat(color, amount=.07):
    return lambda p, n: fill(color, p, amount)

skin = flat("eab893", .04)
NAVY, NAVY_D, BLUE, BLUE_L, CREAM, GOLD, GOLD_D = "26376b", "1b2750", "3f72b0", "5b93cc", "e9dfc2", "e0ae3c", "a87a24"

def face(p, n):
    """Visage 16 x 16 peint pixel par pixel ; les autres faces de la tête sont de la peau."""
    c = skin(p, n)
    if n[2] > -.9:
        return c
    rows = [  # du haut (y = 32) vers le bas (y = 24)
        "HHHHHHHHHHHHHHHH", "HHHHHHHHHHHHHHHH", "HHHHHHHHHHHHHHHH", "HHHHHhHHHHhHHHHH",
        "HHHhS.hHHh..HhHH", "HHh..........hHH", "HH............HH", "HH.bbbb..bbbb.HH",
        "HH............HH", "H..WIiW..WiIW..H", "H..WIPW..WPIW..H", "H.rr...ss...rr.H",
        "H..............H", "h.....mmmm.....h", "......sMMs......", "................"]
    pal = dict(H="5a2f1f", h="7a4329", b="4a2618", l="2a140f", W="fbf7f0", I="4d9fe0", i="8fd0ff", P="15233f",
               r="e8948a", s="d69d7c", m="b4545a", M="d97c7a", S="eab893")
    col = np.clip(((4 - p[..., 0]) * 2).astype(int), 0, 15)
    row = np.clip(((32 - p[..., 1]) * 2).astype(int), 0, 15)
    for k, v in pal.items():
        mask = np.array([[ch == k for ch in r] for r in rows])[row, col]
        c = put(c, mask, v, p, .04 if k not in "Hh" else .1)
    return c

def hair(p, n):
    x, y, z = p[..., 0], p[..., 1], p[..., 2]
    lock = np.floor((x + z) * 2).astype(int) % 3
    c = fill("5a2f1f", p, .09)
    c = put(c, lock == 0, "4a2518", p, .08)
    return put(c, (np.floor(y * 2) == 62 - (lock == 1)) & (lock > 0), "8a4c2c", p, .08)     # bande de reflet

def bodice(p, n):
    x, y = p[..., 0], p[..., 1]
    ax = np.abs(x)
    c = shade(fill(NAVY, p), p, 12, 24)
    c = put(c, (ax > 3.4) & (np.abs(n[2]) > .5), NAVY_D, p)
    if n[2] < -.9:
        v = (y - 17.5) * .45
        c = put(c, (ax < v), CREAM, p)
        c = put(c, (ax >= v) & (ax < v + .5) & (y > 17.5), GOLD, p)
        c = put(c, (ax < 1) & (y < 18.5) & (y > 14) & ((np.floor(y * 2) + np.floor(x * 2)) % 3 == 0), GOLD, p)
    c = put(c, (y < 14) & (y > 12), "5a3320", p, .1)
    c = put(c, ((y < 14) & (y > 13.5)) | ((y < 12.5) & (y > 12)), GOLD_D, p)
    if n[2] < -.9:
        c = put(c, (ax < 1.5) & (y < 14.5) & (y > 11.5), GOLD, p)
        c = put(c, (ax < .5) & (y < 13.5) & (y > 12.5), "66d8ff", p)
    return c

def skirt(p, n):
    x, y, z = p[..., 0], p[..., 1], p[..., 2]
    ax = np.abs(x)
    c = shade(fill(NAVY, p), p, 0, 13)
    fold = np.floor((x + z + 20) * 1.0).astype(int) % 3
    c = put(c, fold == 0, NAVY_D, p)
    if n[2] < -.9:
        panel = ax < 2
        c = np.where(panel[..., None], shade(fill(CREAM, p, .04), p, 0, 13, .15), c)
        dy = np.floor((y - ax) * 2).astype(int) % 6
        c = put(c, panel & (dy == 0) & (y > 3.5) & (y < 11.5), "b89848", p)
        c = put(c, (ax >= 2) & (ax < 2.5), GOLD, p)
    c = put(c, (y < 1.5), GOLD, p, .12)
    c = put(c, (y < .5) | ((y > 2) & (y < 2.5)), GOLD_D, p)
    stars = (y > 3) & (y < 4) & (np.floor((x + z + 20) * 2).astype(int) % 5 < 2) & ((ax > 3) | (n[2] > -.9))
    return put(c, stars, GOLD, p)

def capelet(p, n):
    x, y = p[..., 0], p[..., 1]
    c = shade(fill(BLUE, p), p, 20, 24.5, .2)
    c = put(c, y > 23.5, BLUE_L, p)
    c = put(c, (y < 21.5) & (y > 20.5) & ((np.floor((x + p[..., 2]) * 2).astype(int) % 4 != 0) | (y > 21)), GOLD, p, .1)
    if n[2] < -.9:
        c = put(c, (np.abs(x) + np.abs(y - 22.8) < 1.8), GOLD, p)
        c = put(c, (np.abs(x) + np.abs(y - 22.8) < .9), "66d8ff", p)
        c = put(c, (np.abs(x + .25) < .3) & (np.abs(y - 23.1) < .3), "eafcff", p)
    return c

def sleeve(p, n):
    y = p[..., 1]
    c = shade(fill(NAVY, p), p, 12, 24)
    c = put(c, (y < 16) & (y > 14.5), GOLD, p, .12)
    return put(c, ((y < 16.5) & (y > 16)) | ((y < 14.5) & (y > 14)), GOLD_D, p)

def boots(p, n):
    c = fill("5a3320", p, .1)
    return put(c, p[..., 1] < .5, "2a1710", p)

def build():
    m = Model("selene")
    m.bone("head", (0, 24, 0))
    for s in (-1, 1):
        m.bone(f"leg_{s}", (s * 2, 12, 0))
        m.bone(f"arm_{s}", (s * 5, 22, 0))
    B = m.box
    for s in (-1, 1):
        B(f"leg_{s}", (s * 2, 6, 0), (3.9, 12, 4), boots, "jambe")
        B(f"leg_{s}", (s * 2, 1.5, -.5), (4.2, 3, 5), boots, "botte")
    # buste et robe en trois paliers, comme un cube qui s'évase
    B("body", (0, 18, 0), (8, 12, 4), bodice, "buste")
    B("body", (0, 10, 0), (9, 4, 5), skirt, "jupe_haut")
    B("body", (0, 6, 0), (10, 4, 6), skirt, "jupe_milieu")
    B("body", (0, 2.25, 0), (11, 3.5, 7), skirt, "jupe_bas")
    B("body", (0, 22.5, 0), (9, 4, 5.2), capelet, "capelet")
    B("body", (0, 24.2, .3), (6, .9, 5), capelet, "col")
    for s in (-1, 1):
        a = f"arm_{s}"
        x = s * 5.55
        B(a, (x, 20, 0), (3, 8, 4), sleeve, "manche")
        B(a, (x, 15.5, 0), (3.6, 3, 4.6), sleeve, "manchette")
        B(a, (x, 13, 0), (2.8, 2, 3.4), skin, "main")
    # tête cubique, chevelure en couches, chignon
    B("head", (0, 28, 0), (8, 8, 8), face, "tete")
    m.bone("mouth", (0, 25.25, -3.9), "head")           # cachée dans la tête, avancée pendant la parole
    B("mouth", (0, 25.05, -3.9), (2, .9, .1), flat("4a1620", .03), "bouche")
    B("head", (0, 32.25, .1), (9, 1, 9), hair, "cheveux_dessus")
    B("head", (0, 27, 4.35), (9, 10, .8), hair, "cheveux_dos")
    for s in (-1, 1):
        B("head", (s * 4.25, 29.5, 1), (.6, 5, 7), hair, "cheveux_cote")
        B("head", (s * 4.3, 26, 2.5), (.6, 3, 4), hair, "cheveux_nuque")
        B("head", (s * 3.75, 26, -4.3), (1, 8, .7), hair, "meche")
    B("head", (-2.5, 31, -4.3), (3, 2, .6), hair, "frange")
    B("head", (2, 31.5, -4.3), (4.5, 1, .6), hair, "frange")
    B("head", (0, 31, 6), (4.5, 4.5, 3), hair, "chignon")
    B("head", (0, 31, 6), (7.5, .5, .5), flat(GOLD), "epingle")
    for s in (-1, 1):
        B("head", (s * 3.8, 31, 6), (1, 1, 1), flat("66d8ff"), "perle")
        # lunettes : montures carrées devant les yeux
        cx = s * 2
        for y in (27.75, 26.25):
            B("head", (cx, y, -4.45), (3, .35, .3), flat(GOLD), "lunette")
        for dx in (-1.33, 1.33):
            B("head", (cx + dx, 27, -4.45), (.35, 1.8, .3), flat(GOLD), "lunette")
    B("head", (0, 27.4, -4.45), (1, .35, .3), flat(GOLD), "lunette")

    def cover(p, n):
        c = fill("7a2633", p, .1)
        x, y = p[..., 0] + 5.6, p[..., 1] - 14
        c = put(c, (np.abs(x) > 1.2) & (np.abs(y) > 1.7), GOLD, p)
        return put(c, np.abs(x) + np.abs(y) < 1.2, GOLD, p) if n[2] < -.9 else c
    B("arm_-1", (-5.6, 14, -2.7), (4, 5, 1.6), cover, "grimoire")
    B("arm_-1", (-5.4, 14, -2.7), (3.9, 4.4, 1.2), flat("e9dfc2", .1), "pages")
    B("body", (4.3, 11.5, -2.6), (2.4, 3, 1.6), flat("6a3d22", .1), "sacoche")
    B("body", (4.3, 12.6, -2.8), (2.6, 1, 1.8), flat("4a2818", .1), "rabat")
    B("body", (4.3, 12.2, -3.75), (.6, .6, .3), flat(GOLD), "boucle")
    for x in (3.7, 4.9):
        B("body", (x, 13.8, -2.5), (.9, 1.8, .9), flat("e9dfc2"), "rouleau")
    return m

if __name__ == "__main__":
    m = build()
    res = os.path.join(ROOT, "src/main/resources/assets/mmorpg")
    m.save(res + "/bbmodels/guides/selene.json", res + "/textures/entity/hero_npc/selene.png", "mmorpg:textures/entity/hero_npc/selene.png")
    sheet = Image.new("RGB", (420 * 4, 640))
    for i, a in enumerate((0, -35, 90, 180)):
        sheet.paste(preview(m, a, scale=16), (i * 420, 0))
    sheet.save(sys.argv[1] if len(sys.argv) > 1 else "/tmp/selene.png")
    print("volumes", m.n, "atlas rempli jusqu'à", m.y + m.row)
