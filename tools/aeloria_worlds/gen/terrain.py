"""Relief global de The Shattered Realms : hauteur, eau et biome par colonne, en coordonnees absolues.

Chaque region a son profil ; les profils sont fondus sur ~50 blocs a travers des frontieres deformees (plan.WARP).
Les frontieres « fermees » du plan recoivent une crête ; les rivieres, routes et plateaux des villes sont tailles ici.
"""
from __future__ import annotations

import math

import numpy as np

import plan
from gen.noise import fbm, ridged, vnoise

SEA = 62
KEYS = list(plan.REGIONS)
MARGIN = 96


def box_blur(a, r):
    """Flou carre de rayon r (sommes cumulees), bords etendus."""
    if r <= 0:
        return a
    p = np.pad(a, r, mode="edge").astype(np.float64)
    c = p.cumsum(0).cumsum(1)
    c = np.pad(c, ((1, 0), (1, 0)))
    n = 2 * r + 1
    s = c[n:, n:] - c[:-n, n:] - c[n:, :-n] + c[:-n, :-n]
    return s / (n * n)


def warped_index(X, Z):
    wx = fbm(X, Z, 700, 3, 11) * 2.2 + fbm(X, Z, 160, 2, 12) * 0.6
    wz = fbm(X, Z, 700, 3, 13) * 2.2 + fbm(X, Z, 160, 2, 14) * 0.6
    bx = X + np.clip(wx, -1, 1) * plan.WARP
    bz = Z + np.clip(wz, -1, 1) * plan.WARP
    c = np.clip(((bx - plan.WORLD_MIN) // plan.SECTOR).astype(int), 0, plan.GRID - 1)
    r = np.clip(((bz - plan.WORLD_MIN) // plan.SECTOR).astype(int), 0, plan.GRID - 1)
    lut = np.zeros((plan.GRID, plan.GRID), dtype=np.int32)
    for k, (_, _, cols, rows, _) in plan.REGIONS.items():
        for cc in cols:
            for rr in rows:
                lut[rr, cc] = KEYS.index(k)
    return lut[r, c]


# ------------------------------------------------------------------ profils par region
def F(X, Z, scale, octaves, seed):
    """fbm etire dans [-1, 1]."""
    return np.clip(fbm(X, Z, scale, octaves, seed) * 2.1, -1, 1)


def profile(key, X, Z):
    if key == "START":
        return 72 + 13 * F(X, Z, 520, 4, 21) + 4 * F(X, Z, 120, 3, 22) + 10 * np.maximum(0, F(X, Z, 260, 3, 23)) ** 1.5
    if key == "GOBLIN":
        return 74 + 22 * F(X, Z, 300, 4, 31) + 18 * ridged(X, Z, 170, 3, 32)
    if key == "ACID":
        return SEA + 1 + 5 * F(X, Z, 180, 4, 41) + 3 * F(X, Z, 45, 2, 42)
    if key == "BONE":
        h = 80 + 26 * F(X, Z, 340, 4, 51)
        return h + 5 * np.floor((h - 70) / 6)          # gradins rocheux
    if key == "IGNIS":
        return 78 + 30 * ridged(X, Z, 260, 4, 61) + 10 * F(X, Z, 90, 2, 62)
    if key == "FROST":
        return 96 + 110 * ridged(X, Z, 420, 4, 71) ** 1.4 + 14 * F(X, Z, 120, 3, 72)
    if key == "VOID":
        return 66 + 26 * F(X, Z, 380, 4, 81) + 8 * ridged(X, Z, 120, 2, 82)
    if key == "CROWN":
        return 120 + 90 * ridged(X, Z, 320, 4, 91) + 10 * F(X, Z, 100, 2, 92)
    if key == "CINDER":
        return 80 + 28 * ridged(X, Z, 240, 3, 95) + 8 * F(X, Z, 80, 2, 96)
    raise KeyError(key)


REGION_BIOME = {"START": "minecraft:plains", "GOBLIN": "minecraft:dark_forest", "ACID": "minecraft:swamp",
                "BONE": "minecraft:windswept_gravelly_hills", "IGNIS": "minecraft:basalt_deltas",
                "FROST": "minecraft:snowy_slopes", "VOID": "minecraft:end_highlands", "CROWN": "minecraft:stony_peaks",
                "CINDER": "minecraft:badlands"}

# ------------------------------------------------------------------ rivieres (polylignes, niveau d'eau de l'amont vers l'aval)
RIVERS = [
    {"nom": "Riviere de l'Aube", "points": [(60, -980), (300, -720), (430, -420), (390, -120), (420, 120), (392, 250),
                                             (430, 420), (360, 700), (180, 990)],
     "eau": (72, 64), "largeur": (7, 12)},
]


def spline(points, step=8.0):
    """Catmull-Rom : polyligne lissee passant par les points."""
    P = [points[0]] + list(points) + [points[-1]]
    out = []
    for i in range(1, len(P) - 2):
        p0, p1, p2, p3 = P[i - 1], P[i], P[i + 1], P[i + 2]
        n = max(2, int(math.hypot(p2[0] - p1[0], p2[1] - p1[1]) / step))
        for j in range(n):
            t = j / n
            t2, t3 = t * t, t * t * t
            out.append(tuple(0.5 * (2 * p1[k] + (-p0[k] + p2[k]) * t + (2 * p0[k] - 5 * p1[k] + 4 * p2[k] - p3[k]) * t2
                                    + (-p0[k] + 3 * p1[k] - 3 * p2[k] + p3[k]) * t3) for k in (0, 1)))
    out.append(tuple(points[-1]))
    return out


def _segments(points):
    for (ax, az), (bx, bz) in zip(points, points[1:]):
        yield ax, az, bx, bz


def polyline_field(X, Z, points, meander_seed=0, meander=0.0):
    """Distance a la polyligne et abscisse curviligne normalisee (0..1)."""
    if meander:
        X = X + fbm(X, Z, 90, 2, meander_seed) * meander
        Z = Z + fbm(X, Z, 90, 2, meander_seed + 1) * meander
    best = np.full(X.shape, 1e9)
    tbest = np.zeros(X.shape)
    lens = [math.hypot(bx - ax, bz - az) for ax, az, bx, bz in _segments(points)]
    total, acc = sum(lens), 0.0
    for (ax, az, bx, bz), L in zip(_segments(points), lens):
        dx, dz = bx - ax, bz - az
        t = np.clip(((X - ax) * dx + (Z - az) * dz) / (L * L), 0, 1)
        d = np.hypot(X - (ax + t * dx), Z - (az + t * dz))
        m = d < best
        best = np.where(m, d, best)
        tbest = np.where(m, (acc + t * L) / total, tbest)
        acc += L
    return best, tbest


def smoothstep(e0, e1, x):
    t = np.clip((x - e0) / (e1 - e0), 0, 1)
    return t * t * (3 - 2 * t)


class Terrain:
    """Champs d'une tuile carree [x0, x0+n) x [z0, z0+n)."""

    def __init__(self, x0, z0, n=512):
        self.x0, self.z0, self.n = x0, z0, n
        m = MARGIN
        xs = np.arange(x0 - m, x0 + n + m, dtype=np.float64)
        zs = np.arange(z0 - m, z0 + n + m, dtype=np.float64)
        X, Z = np.meshgrid(xs, zs)          # [z, x]
        self.X, self.Z = X, Z
        idx = warped_index(X, Z)
        self.region_full = idx
        H = np.zeros(X.shape)
        W = np.zeros(X.shape)
        self.weights = {}
        for i, k in enumerate(KEYS):
            mask = (idx == i).astype(np.float64)
            if not mask.any():
                continue
            w = box_blur(mask, 28)
            w = box_blur(w, 20)
            self.weights[k] = w
            H += w * profile(k, X, Z)
            W += w
        H /= np.maximum(W, 1e-9)
        # crêtes sur les frontieres fermees
        for a, b in plan.CLOSED_BORDERS:
            if a in self.weights and b in self.weights:
                e = box_blur(np.minimum(self.weights[a], self.weights[b]), 6)
                ridge = smoothstep(0.02, 0.35, e) * (34 + 26 * ridged(X, Z, 70, 2, 7))
                H = H + ridge
        self.ridge_mask = H.copy()
        self.water = np.full(X.shape, -999.0)
        self.river = np.zeros(X.shape, dtype=bool)
        self._carve_rivers()
        self.height = H
        self.flat_masks = []

    # rivieres : lit creuse, berges en pente douce, niveau d'eau decroissant vers l'aval
    def _carve_rivers(self):
        self._river_fields = []
        for r in RIVERS:
            d, t = polyline_field(self.X, self.Z, spline(r["points"]), 5, 22)
            wl = r["eau"][0] + (r["eau"][1] - r["eau"][0]) * t
            width = r["largeur"][0] + (r["largeur"][1] - r["largeur"][0]) * t + 2 * fbm(self.X, self.Z, 60, 2, 6)
            self._river_fields.append((d, wl, width))

    def finish(self, flats=(), roads=()):
        """flats : [(x, z, rayon, niveau ou None)] plateaux de construction ; roads : polylignes [(pts, largeur)]."""
        H = self.height
        X, Z = self.X, self.Z
        for x, z, rad, level in flats:
            d = np.hypot(X - x, Z - z)
            lvl = level if level is not None else float(np.median(H[d < rad]))
            k = 1 - smoothstep(rad * 0.85, rad * 1.6, d)
            H = H * (1 - k) + lvl * k
        for d, wl, width in self._river_fields:
            bed = wl - 2.5 - 2.0 * smoothstep(width * 0.9, 0, d)
            bank = wl + 1 + (d - width) * 0.35
            inside = d < width
            H = np.where(inside, np.minimum(H, bed), H)
            near = (d >= width) & (d < width + 26)
            H = np.where(near, np.minimum(H, np.maximum(bank, wl + 1)), H)
            self.water = np.where(inside, np.maximum(self.water, wl), self.water)
            self.river |= inside
        self.road_mask = np.zeros(H.shape, dtype=bool)
        self.road_level = np.zeros(H.shape)
        self.bridge = np.zeros(H.shape, dtype=bool)
        for pts, width in roads:
            d, _ = polyline_field(X, Z, spline(pts), 9, 10)
            near = d < width + 6
            if not near.any():
                continue
            smooth = box_blur(np.where(self.water > H, self.water + 2, H), 9)
            k = 1 - smoothstep(width * 0.6, width + 6, d)
            H = np.where(near, H * (1 - k) + smooth * k, H)
            on = d < width * 0.6 + 0.8
            self.road_mask |= on
            self.road_level = np.where(on, smooth, self.road_level)
            self.bridge |= on & (self.water > H - 0.5)
        H = np.where(self.water > -900, H, np.maximum(H, SEA - 30))
        self.height = H
        # mer interieure basse (marais) : eau la ou le sol passe sous SEA en region acide
        if "ACID" in self.weights:
            low = (H < SEA) & (self.weights["ACID"] > 0.5)
            self.water = np.where(low, np.maximum(self.water, SEA), self.water)
        self.region = self.region_full
        return self

    def crop(self, a):
        m = MARGIN
        return a[m:m + self.n, m:m + self.n]
