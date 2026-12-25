"""Cartes de planification (pas des rendus du terrain) : python render_maps.py DOSSIER_SORTIE"""
import math
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont

import plan

FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
FONTB = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def font(size, bold=False):
    try:
        return ImageFont.truetype(FONTB if bold else FONT, size)
    except OSError:
        return ImageFont.load_default()


def value_noise(n, cells, seed):
    rng = np.random.default_rng(seed)
    g = rng.random((cells + 2, cells + 2))
    t = np.linspace(0, cells, n, endpoint=False)
    i = t.astype(int)
    f = t - i
    f = f * f * (3 - 2 * f)
    a = g[i][:, i] * (1 - f)[None, :] + g[i][:, i + 1] * f[None, :]
    b = g[i + 1][:, i] * (1 - f)[None, :] + g[i + 1][:, i + 1] * f[None, :]
    return a * (1 - f)[:, None] + b * f[:, None]


def warped_regions(px):
    """Regions avec frontieres deformees (meme principe que le futur terrain)."""
    scale = (plan.WORLD_MAX - plan.WORLD_MIN + 1) / px
    wx = sum(value_noise(px, c, s) * a for c, s, a in ((6, 1, 1.0), (14, 2, 0.45), (32, 3, 0.2))) - 0.825
    wz = sum(value_noise(px, c, s) * a for c, s, a in ((6, 4, 1.0), (14, 5, 0.45), (32, 6, 0.2))) - 0.825
    wx = wx / max(1e-6, np.abs(wx).max())
    wz = wz / max(1e-6, np.abs(wz).max())
    ys, xs = np.mgrid[0:px, 0:px]
    bx = plan.WORLD_MIN + xs * scale + wx * plan.WARP
    bz = plan.WORLD_MIN + ys * scale + wz * plan.WARP
    keys = list(plan.REGIONS)
    lut = np.zeros((plan.GRID, plan.GRID), dtype=np.int32)
    for k, (_, _, cols, rows, _) in plan.REGIONS.items():
        for c in cols:
            for r in rows:
                lut[r, c] = keys.index(k)
    c = np.clip(((bx - plan.WORLD_MIN) // plan.SECTOR).astype(int), 0, 9)
    r = np.clip(((bz - plan.WORLD_MIN) // plan.SECTOR).astype(int), 0, 9)
    return lut[r, c], keys


def to_px(x, z, px):
    s = px / (plan.WORLD_MAX - plan.WORLD_MIN + 1)
    return (x - plan.WORLD_MIN) * s, (z - plan.WORLD_MIN) * s


ICON = {"ville": ((255, 215, 90), 9), "village": ((255, 255, 255), 6), "donjon": ((40, 20, 60), 6),
        "arene": ((220, 30, 30), 7), "passage": ((255, 160, 40), 8), "poi": ((70, 180, 255), 5),
        "mine": ((90, 70, 50), 5), "grotte": ((90, 70, 50), 5)}


def general_map(out, px=2000, labels=True, grid=True, name="carte_generale.png"):
    idx, keys = warped_regions(px)
    cols = np.array([plan.REGIONS[k][4] for k in keys], dtype=np.uint8)
    img = cols[idx]
    shade = (value_noise(px, 40, 9) * 30 - 15).astype(np.int16)
    img = np.clip(img.astype(np.int16) + shade[..., None], 0, 255).astype(np.uint8)
    # frontieres
    edge = (idx[1:, :-1] != idx[:-1, :-1]) | (idx[:-1, 1:] != idx[:-1, :-1])
    img[:-1, :-1][edge] = (30, 24, 20)
    map_im = Image.fromarray(img, "RGB")
    panel = int(px * 0.22)
    im = Image.new("RGB", (px + panel, px), (20, 16, 24))
    im.paste(map_im, (0, 0))
    d = ImageDraw.Draw(im)
    if grid:
        for i in range(plan.GRID + 1):
            p = i * px / plan.GRID
            d.line([(p, 0), (p, px)], fill=(0, 0, 0), width=1)
            d.line([(0, p), (px, p)], fill=(0, 0, 0), width=1)
        for r in range(plan.GRID):
            for c in range(plan.GRID):
                d.text((c * px / 10 + 6, r * px / 10 + 4), plan.sector_name(c, r), fill=(0, 0, 0), font=font(px // 90))
    pos = {p[0]: p for p in plan.POIS}
    for a, b in plan.ROUTES:
        A, B = pos[a], pos[b]
        d.line([to_px(A[4], A[5], px), to_px(B[4], B[5], px)], fill=(120, 84, 40), width=max(2, px // 500))
    title_at = {"START": (0, 750), "GOBLIN": (-1650, 170), "ACID": (1300, -170), "BONE": (1650, -1350),
                "IGNIS": (-1650, 1350), "FROST": (-1650, -1050), "VOID": (1650, 1400), "CROWN": (0, -1350),
                "CINDER": (0, 2280)}
    for k, (n, lv, cols_, rows_, _) in plan.REGIONS.items():
        cx, cy = to_px(*title_at[k], px)
        cy += px / 25
        t = f"{n}\nniv. {lv}"
        f = font(px // 62, True)
        bb = d.multiline_textbbox((0, 0), t, font=f, align="center")
        d.multiline_text((cx - bb[2] / 2, cy - bb[3] / 2 - px / 25), t, fill=(255, 255, 255), font=f, align="center",
                         stroke_width=3, stroke_fill=(0, 0, 0))
    for k, n, t, reg, x, z, rad in plan.POIS:
        X, Y = to_px(x, z, px)
        col, s = ICON[t]
        s = s * px / 2000
        if t == "arene":
            d.ellipse([X - rad * px / 5000, Y - rad * px / 5000, X + rad * px / 5000, Y + rad * px / 5000], outline=col, width=3)
        else:
            d.rectangle([X - s, Y - s, X + s, Y + s], fill=col, outline=(0, 0, 0))
        if labels and t != "arene":
            lab = f"{n.split(' : ')[-1]} ({x},{z})"
            f = font(px // 130)
            w = d.textlength(lab, font=f)
            tx = X + s + 4 if X + s + 4 + w < px - 4 else X - s - 4 - w
            ty = Y - 8
            if k == "grande_faille":
                tx, ty = X - w / 2, Y + s + 2
            d.text((tx, ty), lab, fill=(255, 255, 255), font=f, stroke_width=2, stroke_fill=(0, 0, 0))
    # legende
    lx, ly = px + 20, 30
    d.text((lx, ly - 4), "Aeloria :\nThe Shattered Realms", fill=(255, 215, 120), font=font(px // 70, True))
    ly += 90 * px / 2000
    for i, (t, lab) in enumerate((("ville", "Ville"), ("village", "Village / point secondaire"), ("donjon", "Donjon"),
                                  ("arene", "Arene de boss"), ("passage", "Passage"), ("poi", "Point d'interet"))):
        col, s = ICON[t]
        y = ly + i * 28 * px / 2000
        d.rectangle([lx, y, lx + 14, y + 14], fill=col, outline=(255, 255, 255))
        d.text((lx + 24, y - 2), lab, fill=(255, 255, 255), font=font(px // 110))
    y = ly + 7 * 28 * px / 2000
    for k, (n, lv, _, _, col) in plan.REGIONS.items():
        d.rectangle([lx, y, lx + 14, y + 14], fill=col, outline=(255, 255, 255))
        d.text((lx + 24, y - 2), f"{n} ({lv})", fill=(255, 255, 255), font=font(px // 120))
        y += 26 * px / 2000
    d.multiline_text((lx, px - 120 * px / 2000), "Plan, pas un rendu du terrain.\nNord en haut. X vers l'est,\nZ vers le sud. 5000 x 5000 blocs.",
                     fill=(200, 200, 200), font=font(px // 130))
    im.save(os.path.join(out, name))


def grid_map(out, px=1500):
    im = Image.new("RGB", (px, px), (240, 236, 226))
    d = ImageDraw.Draw(im)
    g = plan.grid()
    cs = px / 10
    for r in range(10):
        for c in range(10):
            k = g[r][c]
            d.rectangle([c * cs, r * cs, (c + 1) * cs - 1, (r + 1) * cs - 1], fill=plan.REGIONS[k][4], outline=(0, 0, 0))
            x0, z0, x1, z1 = plan.sector_bounds(c, r)
            d.text((c * cs + 6, r * cs + 6), plan.sector_name(c, r), fill=(0, 0, 0), font=font(int(cs / 5), True))
            d.text((c * cs + 6, r * cs + cs * 0.38), plan.REGIONS[k][0], fill=(0, 0, 0), font=font(int(cs / 10)))
            d.text((c * cs + 6, r * cs + cs * 0.62), f"X {x0}..{x1}\nZ {z0}..{z1}", fill=(0, 0, 0), font=font(int(cs / 12)))
    im.save(os.path.join(out, "grille_100_secteurs.png"))


def sanctuary_map(out, px=1000):
    im = Image.new("RGB", (px, px), (104, 150, 76))
    d = ImageDraw.Draw(im)
    s = px / 500

    def P(x, z):
        return (x + 250) * s, (z + 250) * s
    colors = {"chateau": (150, 140, 170), "place": (214, 200, 170), "marchand": (200, 120, 70), "guilde": (110, 90, 160),
              "sanctuaire": (90, 120, 220), "portails": (60, 60, 90), "residentiel": (180, 150, 110),
              "jardins": (70, 170, 90), "statue_n": (230, 200, 80), "portails": (0, 0, 0), "rassemblement": (190, 180, 160), "caserne": (140, 110, 90)}
    for k, n, x, z, hx, hz in sorted(plan.SANCTUARY, key=lambda e: -e[4] * e[5]):
        if k == "portails":
            d.ellipse([*P(x - hx, z - hz), *P(x + hx, z + hz)], outline=(40, 30, 70), width=4)
            continue
        d.rectangle([*P(x - hx, z - hz), *P(x + hx, z + hz)], fill=colors[k], outline=(0, 0, 0))
        d.text(P(x - hx + 3, z - hz + 3), n, fill=(0, 0, 0), font=font(px // 60, True))
    for reg, x, z in plan.PORTALS:
        X, Y = P(x, z)
        d.ellipse([X - 9, Y - 9, X + 9, Y + 9], fill=(150, 60, 220), outline=(255, 255, 255), width=2)
        d.text((X + 11, Y - 7), plan.REGIONS[reg][0], fill=(255, 255, 255), font=font(px // 70), stroke_width=2, stroke_fill=(0, 0, 0))
    d.line([P(0, -85), P(0, 90)], fill=(214, 200, 170), width=int(14 * s))
    d.line([P(-250, 5), P(250, 5)], fill=(214, 200, 170), width=int(10 * s))
    d.text((8, px - 26), "Aeloria Sanctuary 500x500 (X/Z -250..249) - plan, pas un rendu", fill=(255, 255, 255), font=font(px // 60))
    im.save(os.path.join(out, "sanctuary_plan.png"))


if __name__ == "__main__":
    out = sys.argv[1]
    os.makedirs(out, exist_ok=True)
    general_map(out)
    general_map(out, px=1400, labels=False, grid=False, name="carte_regions.png")
    grid_map(out)
    sanctuary_map(out)
    print("ok")
