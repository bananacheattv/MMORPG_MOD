"""Medaillons des barres de vie des monstres (anneau dore + icone). Sortie : textures/gui/hud/medaillon_*.png (64x64)."""
from PIL import Image, ImageDraw
import os, sys
S = 4; N = 64 * S
OUT = sys.argv[1] if len(sys.argv) > 1 else "src/main/resources/assets/mmorpg/textures/gui/hud"

def base():
    im = Image.new("RGBA", (N, N), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    c = N / 2
    def circ(r, fill): d.ellipse((c - r, c - r, c + r, c + r), fill=fill)
    circ(31.5 * S, (40, 26, 8, 255))          # contour sombre
    circ(30 * S, (150, 104, 30, 255))         # or fonce
    circ(28.5 * S, (233, 186, 82, 255))       # or
    d.ellipse((c - 28.5 * S, c - 28.5 * S, c + 28.5 * S, c + 10 * S), fill=(250, 214, 120, 255))  # reflet haut
    circ(25 * S, (150, 104, 30, 255))
    circ(23.5 * S, (22, 16, 30, 255))         # fond
    circ(21 * S, (12, 10, 18, 255))
    return im, d

def poly(d, pts, fill):
    d.polygon([(x * S, y * S) for x, y in pts], fill=fill)

def sword(d):
    red, dark, hi = (220, 48, 48, 255), (130, 20, 24, 255), (255, 120, 110, 255)
    # lame diagonale (haut droit -> bas gauche)
    poly(d, [(44, 14), (49, 15), (48, 19), (28, 39), (24, 36)], dark)
    poly(d, [(44, 14), (49, 15), (47, 17), (26, 38), (25, 36)], red)
    poly(d, [(45, 15), (47, 16), (27, 36), (26, 35)], hi)
    poly(d, [(19, 33), (22, 30), (34, 42), (31, 45)], dark)    # garde
    poly(d, [(20, 33), (22, 31), (33, 42), (31, 44)], red)
    poly(d, [(25, 39), (28, 42), (19, 51), (16, 48)], dark)    # poignee
    poly(d, [(25, 40), (27, 42), (19, 50), (17, 48)], red)
    d.ellipse((12 * S, 47 * S, 19 * S, 54 * S), fill=red)       # pommeau

def skull(d):
    w, s = (236, 226, 210, 255), (200, 40, 40, 255)
    d.ellipse((19 * S, 15 * S, 45 * S, 40 * S), fill=w)
    d.rectangle((24 * S, 35 * S, 40 * S, 46 * S), fill=w)
    d.ellipse((23 * S, 25 * S, 30 * S, 33 * S), fill=s)
    d.ellipse((34 * S, 25 * S, 41 * S, 33 * S), fill=s)
    poly(d, [(32, 33), (30, 38), (34, 38)], (40, 20, 20, 255))
    for x in (27, 31, 35): d.rectangle((x * S, 41 * S, (x + 1) * S, 46 * S), fill=(60, 30, 30, 255))

def crown(d):  # joueur / PNJ
    g = (110, 190, 255, 255)
    poly(d, [(18, 42), (18, 22), (25, 31), (32, 18), (39, 31), (46, 22), (46, 42)], g)
    d.rectangle((18 * S, 42 * S, 46 * S, 46 * S), fill=(70, 130, 210, 255))

os.makedirs(OUT, exist_ok=True)
for name, fn in (("monstre", sword), ("boss", skull), ("joueur", crown)):
    im, d = base(); fn(d)
    im.resize((64, 64), Image.LANCZOS).save(os.path.join(OUT, "medaillon_" + name + ".png"))
print("ok")
