"""Constructions dessinees dans Moxel : le meme script JS (tools/aeloria_worlds/moxel/zones/*.js) est execute ici par
node (moxel/run.cjs, memes fonctions set/get que Moxel) puis estampille dans la tuile, au bloc pres identique a l'apercu Moxel."""
from __future__ import annotations

import json
import os
import subprocess

import numpy as np

from gen.canvas import H, Y0

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "moxel")
CACHE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".cache_moxel")


def load(zone: str, glob: dict | None = None):
    """Execute zones/<zone>.js, ou poi.js avec les variables glob (KEY...) ; cache invalide si le script ou lib.js change.
    Renvoie (palette, tableau N x 4)."""
    src = os.path.join(ROOT, "poi.js") if zone == "poi" else os.path.join(ROOT, "zones", zone + ".js")
    lib = os.path.join(ROOT, "lib.js")
    os.makedirs(CACHE, exist_ok=True)
    out = os.path.join(CACHE, zone + ("_" + glob["KEY"] if glob else "") + ".json")
    newest = max(os.path.getmtime(src), os.path.getmtime(lib), os.path.getmtime(os.path.join(ROOT, "run.cjs")))
    if not os.path.exists(out) or os.path.getmtime(out) < newest:
        subprocess.run(["node", os.path.join(ROOT, "run.cjs"), src, out, json.dumps(glob or {})], check=True, capture_output=True)
    with open(out, encoding="utf-8") as f:
        d = json.load(f)
    return d["palette"], np.array(d["xyzp"], dtype=np.int32).reshape(-1, 4)


def stamp(canvas, zone: str, ox: int, oy: int, oz: int, glob: dict | None = None) -> int:
    """Pose la zone avec son origine locale (0, 0, 0) en (ox, oy, oz) monde. L'air du script remplace le terrain."""
    pal, a = load(zone, glob)
    ids = np.array([canvas.pal(s) for s in pal], dtype=np.uint16)
    lx = a[:, 0] + ox - canvas.x0
    ly = a[:, 1] + oy - Y0
    lz = a[:, 2] + oz - canvas.z0
    m = (lx >= 0) & (lx < canvas.n) & (lz >= 0) & (lz < canvas.n) & (ly >= 0) & (ly < H)
    canvas.blocks[ly[m], lz[m], lx[m]] = ids[a[m, 3]]
    return int(m.sum())
