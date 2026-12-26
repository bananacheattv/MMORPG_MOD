"""Phase 3 : prototype du secteur F6 (X 0..499, Z 0..499 ; tuile de region r.0.0).

python prototype.py DOSSIER_MONDE   ecrit dimensions/minecraft/overworld/region/r.0.0.mca dans un monde existant
(le monde doit avoir ete cree par le serveur NeoForge 26.3 avec le mod, generateur plat vide).
"""
from __future__ import annotations

import json
import os
import sys
import time

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import plan  # noqa: E402
from gen import connect, states, surface, vegetation, village  # noqa: E402
from gen.canvas import Canvas  # noqa: E402
from gen.terrain import Terrain  # noqa: E402


def plan_roads():
    pos = {p[0]: (p[4], p[5]) for p in plan.POIS}
    out = []
    for a, b in plan.ROUTES:
        if {a, b} & {"riverwatch", "marais"} and "aetherfall" in (a, b):
            continue        # remplacees par les rues de Riverwatch
        A, B = pos[a], pos[b]
        mid = ((A[0] + B[0]) / 2 + (B[1] - A[1]) * 0.08, (A[1] + B[1]) / 2 - (B[0] - A[0]) * 0.08)
        out.append(([A, mid, B], 3))
    return out


def main(world):
    t0 = time.time()
    x0 = z0 = 0
    T = Terrain(x0, z0)
    flats = [(0, 0, 140, None)] + village.flats_for_terrain()
    T.finish(flats=flats, roads=plan_roads() + village.roads_for_terrain())
    t_terrain = time.time() - t0
    c = Canvas(x0, z0)
    h, w = surface.lay(c, T)
    lots, report = village.build(c, T, h, w)
    # zones interdites a la vegetation : lots, routes, Aetherfall (chantier de la ville principale)
    forbid = T.crop(T.road_mask).copy()
    for x1, z1, x2, z2 in lots.rects:
        forbid[max(0, z1 - 2 - z0):max(0, z2 + 3 - z0), max(0, x1 - 2 - x0):max(0, x2 + 3 - x0)] = True
    X, Z = T.crop(T.X), T.crop(T.Z)
    forbid |= np.hypot(X, Z) < 150
    vegetation.scatter(c, T, h, w, forbid)
    n_conn = connect.fix(c)
    unknown = states.check(c.pal.states)
    if unknown:
        raise SystemExit(f"blocs inconnus dans la palette : {unknown}")
    t_build = time.time() - t0 - t_terrain
    region_dir = os.path.join(world, "dimensions", "minecraft", "overworld", "region")
    c.write(region_dir)
    t_total = time.time() - t0
    size = os.path.getsize(os.path.join(region_dir, "r.0.0.mca"))
    stats = {"secteur": "F6", "x": [0, 499], "z": [0, 499], "tuile": "r.0.0.mca", "maisons": report["maisons"],
             "lieux": report["lieux"], "pnj_reserves": report.get("pnj", []), "etats_de_blocs": len(c.pal.states),
             "blocs_mmorpg": sorted({s.split("[")[0] for s in c.pal.states if s.startswith("mmorpg:")}),
             "connexions_corrigees": n_conn, "blocs_verifies": unknown == [], "temps_terrain_s": round(t_terrain, 1), "temps_construction_s": round(t_build, 1),
             "temps_total_s": round(t_total, 1), "taille_region_mo": round(size / 2 ** 20, 2),
             "hauteur_sol": [int(h.min()), int(h.max())], "spawn": [300, int(h[250, 300]) + 1, 262]}
    with open(os.path.join(world, "prototype_f6.json"), "w", encoding="utf-8") as f:
        json.dump(stats, f, ensure_ascii=False, indent=1)
    print(json.dumps({k: v for k, v in stats.items() if k not in ("lieux", "pnj_reserves")}, ensure_ascii=False))
    return stats


if __name__ == "__main__":
    main(sys.argv[1])
