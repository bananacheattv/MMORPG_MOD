"""Peinture détaillée des héros : emblèmes, broderies, coutures, gravures (tout au texel près)."""
import numpy as np
from kit import rgb
from selene import fill, put, shade

GOLD, SILVER, IRON, WOOD, WOOD_D, PAPER, LEATHER, LEATHER_D = "dba93a", "b9c2cc", "6b707a", "8a6038", "54371f", "e9dfc2", "70482a", "432a1a"

EMBLEMS = {
 "enclume": ["#########", ".#######.", "...###...", "...###...", "..#####..", ".#######."],
 "arbre":   ["...###...", ".#######.", "#########", ".##.#.##.", "....#....", "....#....", "..#####.."],
 "laurier": [".#.....#.", "##..o..##", "#..ooo..#", "##..o..##", ".##...##.", "..#####.."],
 "fleur":   ["..#.#..", ".##.##.", "..ooo..", "##ooo##", "..ooo..", ".##.##.", "..#.#.."],
 "equerre": ["#......", "##.....", "#.#....", "#..#...", "#...#..", "#######"],
 "cle":     ["..###..", "..#.#..", "..###..", "...#...", "...#...", "...##..", "...#...", "...##.."],
 "feuille": ["....##.", "..####.", ".##o##.", ".#o###.", "#o###..", "o......"],
 "lion":    ["#..#..#", "#.###.#", "#######", ".#o#o#.", ".#####.", "..###..", "...#..."],
 "flamme":  ["...#...", "..##...", "..###..", ".##o##.", "##ooo##", "##ooo##", ".##o##.", "..###.."],
 "cerf":    ["#.#.#.#", "#.#.#.#", ".##.##.", "..###..", ".#o#o#.", "..###..", "...#..."],
 "oeil":    ["...###...", ".##...##.", "#...o...#", "#..ooo..#", "#...o...#", ".##...##.", "...###..."],
 "ankh":    ["..###..", ".#...#.", ".#...#.", "..###..", "#######", "...#...", "...#...", "...#..."],
 "etoile":  ["...#...", "...#...", "..###..", "###o###", "..###..", "...#...", "...#..."],
 "epees":   ["#.....#", "##...##", ".##.##.", "..###..", "..###..", "o##.##o", ".o...o."],
 "lune":    ["..###..", ".##....", "##...#.", "##..###", "##...#.", ".##....", "..###.."],
 "soleil":  ["#..#..#", ".#.#.#.", "..ooo..", "##ooo##", "..ooo..", ".#.#.#.", "#..#..#"],
}

def hx(c, f):
    return "".join("%02x" % max(0, min(255, int(v * f))) for v in rgb(c))

def px(v):
    return np.floor(v * 2 + 1e-6).astype(int)

def across(p, n):
    """Coordonnée horizontale le long de la face."""
    return p[..., 0] if abs(n[2]) > .5 or abs(n[1]) > .5 else p[..., 2]

def edges(p, n):
    """Distance (en texels) au bord de la face peinte : sert aux coutures, liserés et arêtes."""
    h, w = p.shape[:2]
    i, j = np.mgrid[0:h, 0:w]
    return np.minimum(np.minimum(i - 1, h - 2 - i), np.minimum(j - 1, w - 2 - j))      # une marge d'un texel autour

def emblem(c, p, name, cx, cy, color, core, x=None):
    g = EMBLEMS[name]
    h, w = len(g), len(g[0])
    u = px((p[..., 0] if x is None else x) - cx + w / 4)
    v = h - 1 - px(p[..., 1] - cy + h / 4)
    ok = (u >= 0) & (u < w) & (v >= 0) & (v < h)
    a = np.array([list(r) for r in g])
    ch = np.where(ok, a[np.clip(v, 0, h - 1), np.clip(u, 0, w - 1)], ".")
    return put(put(c, ch == "#", color, p), ch == "o", core, p)

def frieze(c, p, n, y0, color, kind):
    """Frise brodée haute de 3 texels à partir de y0."""
    u, v = px(across(p, n) + 20), px(p[..., 1] - y0)
    pat = {"points": ["#...", ".#.#", "#..."], "vagues": ["##..", "..##", "...."], "dents": ["#.#.", "####", "...."],
           "losanges": [".#..", "#.#.", ".#.."], "runes": ["#.##.", "##..#", "#.#.#"], "feuilles": ["#..#.", ".##..", "..#.."],
           "grecque": ["####.", "#..#.", "#.##."]}[kind]
    a = np.array([list(r) for r in pat])
    ok = (v >= 0) & (v < 3)
    return put(c, ok & (a[np.clip(2 - v, 0, 2), u % a.shape[1]] == "#"), color, p)

def cloth(color, trim=None, hem=None, kind=None, stitch=False, y0=0, y1=24):
    """Tissu : plis, reflet, ourlet galonné et frise facultative au-dessus."""
    def paint(p, n):
        y = p[..., 1]
        c = shade(fill(color, p, .08), p, y0, y1, .22)
        f = px(across(p, n) + 20) % 7
        c = put(c, f == 0, hx(color, .78), p); c = put(c, f == 1, hx(color, 1.12), p)
        if hem is not None and abs(n[1]) < .5:
            c = put(c, (y >= hem) & (y < hem + .5), hx(trim, .7), p); c = put(c, (y >= hem + .5) & (y < hem + 1), trim, p, .1)
            if kind:
                c = frieze(c, p, n, hem + 1.5, trim, kind)
        if stitch:
            c = put(c, (edges(p, n) == 0) & ((px(p[..., 0]) + px(y)) % 2 == 0), hx(color, 1.45), p)
        return c
    return paint

def leather(color, studs=None):
    """Cuir : arêtes usées, surpiqûre, rivets."""
    def paint(p, n):
        e = edges(p, n)
        c = fill(color, p, .11)
        c = put(c, e == 0, hx(color, .72), p)
        if min(p.shape[:2]) > 7:
            c = put(c, (e == 1) & ((px(p[..., 0]) + px(p[..., 1]) + px(p[..., 2])) % 2 == 0), hx(color, 1.5), p)
        if studs and min(p.shape[:2]) > 5:
            c = put(c, (e == 1) & ((px(across(p, n) + 20) % 4 == 0) & (px(p[..., 1]) % 4 == 0)), studs, p)
        return c
    return paint

def plate(color, trim=None, lines=0, rivets=True):
    """Métal : arêtes claires en haut, sombres en bas, joints de plaques, rivets et liseré."""
    def paint(p, n):
        h, w = p.shape[:2]
        i, j = np.mgrid[0:h, 0:w]
        e = edges(p, n)
        c = shade(fill(color, p, .05), p, p[..., 1].min() - 3, p[..., 1].max() + .1, .25)
        c = put(c, (i + j) % 13 == 4, hx(color, 1.12), p, .03)
        if lines and h > 7:
            c = put(c, (i % lines == 0) & (e > 0), hx(color, .62), p, .03)
            c = put(c, (i % lines == 1) & (e > 0), hx(color, 1.25), p, .03)
        c = put(c, e == 0, trim or hx(color, .7), p, .08)
        c = put(c, (i <= 1) & (trim is None), hx(color, 1.3), p, .03)
        if rivets and min(h, w) > 7:
            corner = (np.minimum(i - 1, h - 2 - i) == 2) & (np.minimum(j - 1, w - 2 - j) == 2)
            c = put(c, corner, hx(trim or color, 1.35), p, .02)
        return c
    return paint

def wood(color):
    def paint(p, n):
        y = p[..., 1]
        c = fill(color, p, .1)
        c = put(c, (px(across(p, n) + 20) + px(y) // 5) % 4 == 0, hx(color, .75), p)
        return put(c, px(y) % 9 == 0, hx(color, .6), p)
    return paint

def gem(color):
    """Pierre taillée : facettes claires en haut, sombres en bas, éclat blanc."""
    def paint(p, n):
        h, w = p.shape[:2]
        i, j = np.mgrid[0:h, 0:w]
        c = fill(color, p, .08)
        c = put(c, i + j < (h + w) * .33, hx(color, 1.35), p)
        c = put(c, i + j > (h + w) * .68, hx(color, .62), p)
        return put(c, (i <= 2) & (i >= 1) & (j <= 2) & (j >= 1) & (min(h, w) > 4), "ffffff", p, 0)
    return paint
