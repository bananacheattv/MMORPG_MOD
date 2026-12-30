"""Sélène, archiviste : silhouette élancée, robe brodée, capelet, chignon, lunettes et grimoire."""
import math, os, sys
import numpy as np
from PIL import Image
from kit import Model, noise, rgb, preview

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SKIN, HAIR, NAVY, BLUE, CREAM, GOLD, LEATHER = map(rgb, ("f0c4a0", "5a2f1f", "22305e", "3f6fae", "eadfc0", "d9a93a", "5a3320"))

def mix(a, b, t):
    t = np.clip(t, 0, 1)[..., None]
    return a * (1 - t) + b * t

def band(v, center, half):
    return np.clip((half - np.abs(v - center)) * 6 + .5, 0, 1)

def cloth(base, p, folds=0, depth=.2, y0=0, y1=30, cz=0):
    """Tissu : dégradé vertical, plis peints autour du corps, léger grain."""
    ang = np.arctan2(p[..., 0], -(p[..., 2] - cz))
    y = p[..., 1]
    f = .82 + .3 * np.clip((y - y0) / max(y1 - y0, 1), 0, 1)
    if folds:
        w = np.sin(ang * folds + noise(p, .25) * 1.6)
        f = f * (1 + depth * np.where(w > 0, w ** 2 * .7, -(np.abs(w) ** .6)))
    f = f * (1 + .035 * noise(p, 4))
    return base * f[..., None]

def trim(col, mask, p, base=None):
    """Galon doré avec reflets et motif."""
    g = (GOLD if base is None else base) * (.85 + .3 * noise(p, 1.6, 3) + .25 * (np.sin((p[..., 0] + p[..., 2]) * 7) > .5))[..., None]
    return col * (1 - mask[..., None]) + g * mask[..., None]

def skin(p, n):
    c = SKIN * (1 + .025 * noise(p, 2))[..., None]
    return c * (.9 + .1 * np.clip((p[..., 1] - 12) / 16, 0, 1))[..., None]

def face(p, n):
    x, y = p[..., 0], p[..., 1]
    c = SKIN * (1 + .02 * noise(p, 2))[..., None]
    c = mix(c, rgb("d99a7e"), (26.6 - y) / 1.6)                      # ombre sous le menton
    if n[2] > -.35:
        return c
    ax = np.abs(x)
    c = mix(c, rgb("e8897c"), (1 - np.hypot((ax - 1.75) / .9, (y - 27.6) / .55)) * .8)   # pommettes
    def ell(cx, cy, rx, ry, k=9):
        return np.clip((1 - np.hypot((ax - cx) / rx, (y - cy) / ry)) * k, 0, 1)
    c = mix(c, rgb("fbf6f0"), ell(1.3, 28.55, .82, .56))              # blanc de l'œil
    iris = ell(1.24, 28.5, .46, .55)
    c = mix(c, mix(rgb("17345c") + 0 * c, rgb("5fb4e8"), (28.75 - y) / .6), iris)
    c = mix(c, rgb("101018"), ell(1.24, 28.52, .2, .27))
    c = mix(c, rgb("ffffff"), np.clip((1 - np.hypot((x - np.sign(x) * 1.24 + .17) / .14, (y - 28.74) / .14)) * 6, 0, 1))
    lash = band(y, 29.12 - .16 * (ax - 1.3) ** 2, .14) * band(ax, 1.38, .9)
    c = mix(c, rgb("2a140f"), lash)
    c = mix(c, rgb("b97f66"), band(y, 27.96, .05) * band(ax, 1.3, .6))        # paupière basse
    brow = band(y, 29.78 - .22 * (ax - 1.45) ** 2, .13) * band(ax, 1.4, .85)
    c = mix(c, HAIR * .9 + 0 * c, brow)
    c = mix(c, rgb("c9826a"), band(y, 27.42, .12) * band(x, .08, .22))        # nez
    c = mix(c, rgb("b04a52"), band(y, 26.62 + .1 * x * x, .11) * band(x, 0, .72))
    c = mix(c, rgb("d97a78"), band(y, 26.38 + .12 * x * x, .12) * band(x, 0, .42))
    return c

def hair(p, n):
    ang = np.arctan2(p[..., 0], -p[..., 2])
    s = noise(np.stack([ang * 9, p[..., 1] * .35, ang * 0], -1), 1, 5)
    f = .72 + .38 * s + .3 * np.exp(-((p[..., 1] - 30.6 - .5 * noise(p, .8)) / .55) ** 2)    # reflet
    f = f * (.8 + .25 * np.clip((p[..., 1] - 18) / 13, 0, 1))
    return HAIR * f[..., None]

def robe(p, n):
    x, y, z = p[..., 0], p[..., 1], p[..., 2]
    c = cloth(NAVY, p, folds=7, depth=.28, y0=0, y1=18)
    front = (z < 0).astype(float)
    half = 1.05 + (18 - y) * .055                                             # tablier crème devant
    panel = np.clip((half - np.abs(x)) * 5, 0, 1) * front
    pc = cloth(CREAM, p, y0=0, y1=18)
    d = np.abs((np.abs(x) * 1.1 + np.mod(y, 2.6) - 1.3))                      # losanges brodés
    pc = mix(pc, rgb("9a7a2c"), band(d, .7, .09) * (y < 13) * (y > 2.6))
    c = c * (1 - panel[..., None]) + pc * panel[..., None]
    c = trim(c, band(np.abs(x), half, .17) * front, p)
    c = trim(c, np.maximum(band(y, 1.35, .42), band(y, 2.45, .12)), p)
    stars = band(np.hypot(np.mod(np.arctan2(x, -z) * 3.2, 2) - 1, y - 4.2), 0, .34) * (1 - panel)
    return trim(c, stars, p)

def bodice(p, n):
    x, y, z = p[..., 0], p[..., 1], p[..., 2]
    c = cloth(NAVY, p, folds=5, depth=.1, y0=17, y1=24)
    front = (z < 0).astype(float)
    v = np.clip((np.abs(x) < (y - 19) * .42).astype(float), 0, 1) * front
    c = c * (1 - v[..., None]) + cloth(CREAM, p, y0=17, y1=24) * v[..., None]
    c = trim(c, band(np.abs(x), (y - 19) * .42, .16) * front * (y > 19), p)
    lace = front * (y < 19.4) * (y > 17.6)
    c = trim(c, band(np.abs(x + .55 * np.sin(y * 6)), 0, .08) * lace, p)
    belt = band(y, 17.35, .55)
    c = c * (1 - belt[..., None]) + cloth(LEATHER, p, y0=16, y1=18) * belt[..., None]
    c = trim(c, np.maximum(band(y, 17.95, .1), band(y, 16.8, .1)), p)
    buckle = front * band(np.hypot(x, y - 17.35), 0, .62)
    c = trim(c, buckle, p)
    return mix(c, rgb("66d8ff"), front * band(np.hypot(x, y - 17.35), 0, .26))

def capelet(p, n):
    x, y, z = p[..., 0], p[..., 1], p[..., 2]
    c = cloth(BLUE, p, folds=9, depth=.14, y0=20, y1=25.5)
    scallop = 20.85 + .22 * np.abs(np.sin(np.arctan2(x, -z) * 9))
    c = trim(c, np.maximum(band(y, scallop, .24), band(y, 24.9, .18)), p)
    gem = (z < 0) * band(np.hypot(x, y - 23.55), 0, .55)
    c = trim(c, (z < 0) * band(np.hypot(x, y - 23.55), 0, .85), p)
    return mix(c, mix(rgb("1f8fd0") + 0 * c, rgb("bff3ff"), (y - 23.3) * 1.6), gem)

def sleeve(p, n):
    y = p[..., 1]
    c = cloth(NAVY, p, folds=4, depth=.14, y0=13, y1=24)
    c = trim(c, np.maximum(band(y, 15.05, .32), band(y, 15.85, .09)), p)
    return c

def boots(p, n):
    c = cloth(LEATHER, p, y0=0, y1=4)
    c = mix(c, rgb("20120c"), band(p[..., 1], .15, .3))
    return c

def leather(color):
    def paint(p, n):
        return rgb(color) * (.92 + .16 * noise(p, 1.3, 9) + .05 * noise(p, 5))[..., None]
    return paint

def gold(p, n):
    return GOLD * (.85 + .3 * noise(p, 2, 7) + .35 * (np.sin((p[..., 0] + p[..., 1]) * 4) > .8))[..., None]

def build():
    m = Model("selene")
    m.bone("head", (0, 25.4, 0))
    for s in (-1, 1):
        m.bone(f"leg_{s}", (s * 1.4, 15, 0))
        m.bone(f"arm_{s}", (s * 3.9, 23.4, 0))
    # jambes et bottines
    for s in (-1, 1):
        x = s * 1.35
        m.loft(f"leg_{s}", [(1, .95, 1.05, x, 0), (7, 1.0, 1.05, x, 0), (15, 1.3, 1.35, x, 0)], boots, 8)
        m.loft(f"leg_{s}", [(0, 1.15, 1.75, x, -.5), (1.1, 1.15, 1.65, x, -.45), (2.1, 1.0, 1.1, x, 0)], boots, 8)
    # robe évasée, buste cintré
    m.loft("body", [(.9, 5.3, 4.5), (4, 4.7, 3.9), (9, 3.7, 3.0), (13.5, 3.15, 2.35), (16.4, 2.75, 1.85), (17.4, 2.35, 1.55)],
           robe, 28, cap_top=False, cap_bot=True, power=.9)
    m.loft("body", [(16.7, 2.45, 1.65), (18, 2.25, 1.5), (20.5, 2.8, 1.9), (22.2, 3.15, 2.05), (23.6, 3.35, 1.8), (24.7, 2.2, 1.35)],
           bodice, 20)
    m.loft("body", [(20.6, 4.5, 2.75), (22.6, 4.25, 2.55), (24.1, 3.55, 2.1), (25.1, 1.55, 1.45)], capelet, 28, cap_top=False, cap_bot=False, power=.85)
    m.loft("body", [(24.4, .9, .9), (25.9, .85, .85)], skin, 10, cap_bot=False)
    m.loft("body", [(24.6, 1.25, 1.2), (25.3, 1.15, 1.1)], capelet, 12, cap_bot=False, cap_top=False)
    # bras : manches évasées et mains
    for s in (-1, 1):
        a = f"arm_{s}"
        m.loft(a, [(14.6, 1.55, 1.6, s * 5.05, 0), (16.4, 1.05, 1.15, s * 4.85, 0), (19, .82, .92, s * 4.5, 0),
                   (22.5, .95, 1.05, s * 3.95, 0), (23.9, .8, .9, s * 3.5, 0)], sleeve, 12, cap_bot=True)
        m.loft(a, [(12.2, .42, .55, s * 5.15, -.15), (13.4, .62, .72, s * 5.12, -.1), (14.9, .5, .58, s * 5.05, 0)], skin, 8)
        m.box(a, (s * 4.6, 13.6, -.65), (.4, 1.3, .45), skin, taper=.8)
    # tête
    m.loft("head", [(25.55, .75, 1.2, 0, -.55), (26.2, 1.95, 2.15, 0, -.25), (27.3, 2.75, 2.65), (29, 3.05, 2.85),
                    (30.8, 2.95, 2.85), (32, 2.15, 2.15), (32.55, .9, .9)], face, 24, power=.82)
    for s in (-1, 1):
        m.box("head", (s * 3.08, 28.2, .25), (.35, 1.1, .8), skin)
        m.box("head", (s * 3.3, 27.35, .2), (.25, .7, .3), gold)
    # chevelure : calotte, mèches, chignon, pointes dans le dos
    m.loft("head", [(29.7, 3.35, 2.6, 0, .7), (30.9, 3.32, 3.2, 0, .1), (32.2, 2.6, 2.6, 0, .1), (33.1, 1.3, 1.4, 0, .2)],
           hair, 24, "cheveux", cap_bot=False, power=.85)
    m.loft("head", [(24.2, 2.1, .7, 0, 2.5), (26.5, 3.0, 1.15, 0, 2.2), (29, 3.35, 1.45, 0, 1.85), (31.2, 3.1, 1.6, 0, 1.3)],
           hair, 18, "nuque", power=.85)
    fringe = [(-2.45, 29.55, .75, -2.45), (-1.35, 30.0, .8, -2.9), (-.1, 30.35, .8, -3.05), (1.2, 30.55, .75, -2.95), (2.4, 29.9, .7, -2.5)]
    for x, low, w, z in fringe:
        m.loft("head", [(low, .08, .1, x - .45, z), (low + .7, w * .75, .28, x - .15, z + .02), (31.6, w, .5, x * .85, z + .45),
                        (32.4, w * .6, .4, x * .65, z + 1.3)], hair, 8, "frange")
    for s in (-1, 1):
        m.loft("head", [(25.6, .25, .5, s * 2.9, 1.5), (27.6, .45, 1.2, s * 3.0, 1.3), (30, .55, 1.6, s * 2.95, .9), (31.6, .5, 1.6, s * 2.7, .6)],
               hair, 10, "tempe")
        m.loft("head", [(22.6, .12, .12, s * 3.25, -1.5), (24.6, .42, .42, s * 3.45, -1.55), (26.8, .34, .38, s * 3.15, -1.7),
                        (29, .55, .6, s * 3.1, -1.4), (31.2, .6, 1.0, s * 2.85, -.8)], hair, 8, "meche")
    m.loft("head", [(29.6, .9, .7, 0, 3.6), (30.6, 2.0, 1.5, 0, 3.8), (31.9, 1.9, 1.45, 0, 3.7), (32.8, .8, .7, 0, 3.5)], hair, 16, "chignon")
    for s in (-1, 1):
        m.box("head", (s * 1.9, 32.1, 4.1), (3.4, .22, .22), gold)
        m.box("head", (s * 3.6, 32.1, 4.1), (.6, .6, .6), gold)
    # lunettes fines
    for s in (-1, 1):
        for y in (29.42, 27.72):
            m.box("head", (s * 1.35, y, -3.12), (1.9, .13, .12), gold)
        for x in (.45, 2.25):
            m.box("head", (s * x, 28.57, -3.12), (.13, 1.7, .12), gold)
        m.box("head", (s * 2.75, 28.9, -2.0), (.12, .12, 2.3), gold)
    m.box("head", (0, 28.9, -3.15), (.8, .12, .12), gold)
    # grimoire dans la main droite, sacoche à parchemins
    m.box("arm_-1", (-5.4, 14.6, -1.55), (3.3, 4.2, 1.0), leather("7a2430"), "livre")
    m.box("arm_-1", (-5.25, 14.6, -1.55), (3.1, 3.85, 1.15), leather("e6d6a8"), "pages")
    for z in (-2.13, -.97):
        m.box("arm_-1", (-5.4, 14.6, z), (3.45, 4.35, .18), leather("7a2430"), "plat")
    for dx in (-1.45, 1.45):
        for dy in (-1.85, 1.85):
            m.box("arm_-1", (-5.4 + dx, 14.6 + dy, -2.25), (.6, .6, .15), gold)
    m.box("arm_-1", (-5.4, 14.6, -2.27), (1.1, 1.5, .15), gold, taper=.4)
    m.box("body", (3.35, 15.4, -1.2), (1.9, 2.3, 1.4), leather("6a3d22"), "sacoche")
    m.box("body", (3.35, 16.3, -1.35), (2.05, .8, 1.5), leather("4a2818"), "rabat")
    m.box("body", (3.35, 15.7, -2.1), (.5, .5, .2), gold)
    for x in (2.8, 3.9):
        m.box("body", (x, 17.1, -1.1), (.75, 1.6, .75), leather("e6d6a8"), "rouleau")
    return m

if __name__ == "__main__":
    m = build()
    res = os.path.join(ROOT, "src/main/resources/assets/mmorpg")
    os.makedirs(res + "/textures/entity/hero_npc", exist_ok=True)
    m.save(res + "/bbmodels/guides/selene.json", res + "/textures/entity/hero_npc/selene.png", "mmorpg:textures/entity/hero_npc/selene.png")
    views = [preview(m, a) for a in (0, -35, 90, 180)]
    sheet = Image.new("RGB", (420 * 4, 640))
    for i, v in enumerate(views):
        sheet.paste(v, (i * 420, 0))
    sheet.save(sys.argv[1] if len(sys.argv) > 1 else "/tmp/selene.png")
    print("volumes", m.n, "atlas rempli jusqu'à", m.y + m.row)
