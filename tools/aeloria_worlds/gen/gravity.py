"""Aucun bloc qui vole : apres generation, chaque groupe de blocs relie a rien est soit ancre au sol (troncs, racines, piliers :
la colonne descend jusqu'au sol), soit retire. Les zones voulues (ile du temple flottant) sont epargnees."""
from __future__ import annotations

import numpy as np
from scipy import ndimage

from gen.canvas import Y0

NO_SUPPORT = {"air", "cave_air", "water", "lava", "short_grass", "tall_grass", "fern", "large_fern", "snow", "seagrass",
              "tall_seagrass", "kelp", "kelp_plant", "lily_pad", "dead_bush", "vine", "glow_lichen"}
# blocs qui peuvent prolonger leur colonne jusqu'au sol (le meme bloc descend)
ANCHOR = ("_log", "_stem", "mangrove_roots", "basalt", "_wood", "bone_block", "obsidian", "purpur_pillar", "_wall", "_fence")
MAX_DROP = 24


def _base(state):
    return state.split("[")[0].split(":")[-1]


def carries(state):
    b = _base(state)
    return b not in NO_SUPPORT and not b.endswith("_carpet")


def _floating(c, solid):
    lab, n = ndimage.label(solid, structure=np.ones((3, 3, 3), dtype=bool))   # un contact en diagonale tient (branches, angles)
    keep = np.zeros(n + 1, dtype=bool)
    keep[np.unique(lab[0])] = True                       # touche le bas du monde
    for face in (lab[:, 0, :], lab[:, -1, :], lab[:, :, 0], lab[:, :, -1]):
        keep[np.unique(face)] = True                     # continue dans la tuile voisine
    keep[0] = True
    return lab, n, keep


def settle(c, intended=()):
    """Ancre ou retire les groupes flottants de la tuile. Renvoie (ancres, retires) en nombre de blocs."""
    names = c.pal.states
    carry = np.array([carries(s) for s in names], dtype=bool)
    anchor = np.array([any(k in _base(s) for k in ANCHOR) for s in names], dtype=bool)
    solid = carry[c.blocks]
    lab, n, keep = _floating(c, solid)
    objs = ndimage.find_objects(lab)

    def spared(sl):
        y, z, x = sl
        x1, x2, z1, z2 = c.x0 + x.start, c.x0 + x.stop - 1, c.z0 + z.start, c.z0 + z.stop - 1
        return any(a[0] <= x1 and x2 <= a[2] and a[1] <= z1 and z2 <= a[3] for a in intended)

    anchored = 0
    for i in range(1, n + 1):
        if keep[i] or objs[i - 1] is None or spared(objs[i - 1]):
            continue
        sl = objs[i - 1]
        y, z, x = sl
        sub = lab[sl] == i
        ids = c.blocks[sl]
        # colonnes de la couche la plus basse de chaque (x, z) du groupe
        has = sub.any(axis=0)
        low = np.argmax(sub, axis=0)
        base = low[has].min()                            # seule la base du groupe (pied du tronc, du pilier) descend
        for lz, lx in zip(*np.nonzero(has)):
            ly = low[lz, lx]
            if ly > base + 1:
                continue
            b = ids[ly, lz, lx]
            if not anchor[b]:
                continue
            gy, gz, gx = y.start + ly, z.start + lz, x.start + lx
            col = c.blocks[:gy, gz, gx]
            below = np.nonzero(carry[col])[0]
            if len(below) == 0 or gy - below[-1] - 1 > MAX_DROP:
                continue
            fill = names[b]
            if "axis=" in fill:
                fill = fill.replace("axis=x", "axis=y").replace("axis=z", "axis=y")
            c.blocks[below[-1] + 1:gy, gz, gx] = c.pal(fill)
            anchored += gy - below[-1] - 1
    # tout ce qui flotte encore est retire
    carry = np.array([carries(s) for s in c.pal.states], dtype=bool)
    solid = carry[c.blocks]
    lab, n, keep = _floating(c, solid)
    objs = ndimage.find_objects(lab)
    removed = 0
    for i in range(1, n + 1):
        if keep[i] or objs[i - 1] is None or spared(objs[i - 1]):
            continue
        sl = objs[i - 1]
        m = lab[sl] == i
        c.blocks[sl][m] = 0
        removed += int(m.sum())
    # plantes et lianes restees sans appui
    _orphans(c)
    return anchored, removed


def _orphans(c):
    """Herbes/fleurs/lianes/nenuphars sans support (sol retire ou arbre retire)."""
    names = c.pal.states
    carry = np.array([carries(s) for s in names], dtype=bool)
    B = c.blocks
    S = carry[B]
    plant = np.array([not _base(s).startswith("potted_") and _base(s) in ("short_grass", "tall_grass", "fern", "large_fern", "dead_bush") or _base(s).endswith(("_tulip", "poppy", "dandelion", "allium", "azure_bluet", "oxeye_daisy", "cornflower", "lily_of_the_valley", "_mushroom"))
                      for s in names], dtype=bool)
    vine = np.array([_base(s) in ("vine", "glow_lichen") for s in names], dtype=bool)
    P = plant[B]
    P[1:] &= ~S[:-1]
    P[0] = False
    B[P] = 0
    V = vine[B]
    nb = np.zeros_like(S)
    nb[:, 1:, :] |= S[:, :-1, :]; nb[:, :-1, :] |= S[:, 1:, :]
    nb[:, :, 1:] |= S[:, :, :-1]; nb[:, :, :-1] |= S[:, :, 1:]
    nb[:-1] |= S[1:] | V[1:]                          # accrochee au-dessus (bloc ou liane)
    B[V & ~nb] = 0
