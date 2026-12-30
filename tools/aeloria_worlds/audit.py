"""Controle de l'open world : blocs qui flottent (groupes de blocs relies a rien) par tuile.

python audit.py "0,0;-512,-512"     construit les tuiles en memoire (comme openworld.py) et liste les groupes flottants.
Un groupe est flottant s'il ne touche ni le bas du monde ni le bord de la tuile (il peut continuer dans la voisine).
"""
from __future__ import annotations

import json
import sys
from collections import Counter

import numpy as np
from scipy import ndimage

from gen.canvas import Y0

from gen.gravity import carries  # noqa: E402  (memes regles que le nettoyage)


def floating(c, min_size=1, intended=()):
    """Groupes flottants de la tuile : liste de dicts (taille, bbox monde, blocs dominants)."""
    names = c.pal.states
    solid_ids = np.array([carries(s) for s in names], dtype=bool)
    solid = solid_ids[c.blocks]
    lab, n = ndimage.label(solid, structure=np.ones((3, 3, 3), dtype=bool))   # comme gravity : diagonale = tient
    if n == 0:
        return []
    keep = np.zeros(n + 1, dtype=bool)
    for face in (lab[0], lab[:, 0, :], lab[:, -1, :], lab[:, :, 0], lab[:, :, -1]):
        keep[np.unique(face)] = True
    keep[0] = True
    sizes = np.bincount(lab.ravel(), minlength=n + 1)
    out = []
    objs = ndimage.find_objects(lab)
    for i in range(1, n + 1):
        if keep[i] or sizes[i] < min_size:
            continue
        sl = objs[i - 1]
        sub = c.blocks[sl][lab[sl] == i]
        top = Counter(names[b].split("[")[0].replace("minecraft:", "") for b in sub.tolist()).most_common(3)
        y, z, x = sl
        box = [c.x0 + x.start, Y0 + y.start, c.z0 + z.start, c.x0 + x.stop - 1, Y0 + y.stop - 1, c.z0 + z.stop - 1]
        if any(a[0] <= box[0] and box[3] <= a[2] and a[1] <= box[2] and box[5] <= a[3] for a in intended):
            continue
        out.append({"n": int(sizes[i]), "box": box, "blocs": top})
    out.sort(key=lambda d: -d["n"])
    return out


def main(tiles):
    import openworld
    lv = openworld.levels()
    for t in tiles.split(";"):
        x0, z0 = (int(v) for v in t.split(","))
        c, _ = openworld.make_tile(x0, z0, lv)
        f = floating(c, intended=openworld.FLOATING_OK)
        print(json.dumps({"tuile": [x0, z0], "groupes": len(f), "blocs": sum(d["n"] for d in f), "pires": f[:12]}, ensure_ascii=False))


if __name__ == "__main__":
    main(sys.argv[1])
