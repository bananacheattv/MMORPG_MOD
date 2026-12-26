"""Connexions des barrieres, vitres et murets (le jeu ne les recalcule pas pour un monde ecrit directement)."""
from __future__ import annotations

import numpy as np

from anvil import parse_state

NOT_SOLID = ("air", "fence", "pane", "slab", "stairs", "door", "trapdoor", "lantern", "flower", "grass", "carpet", "sign",
             "torch", "wheat", "carrots", "potatoes", "beetroots", "water", "lava", "chain", "campfire", "rod", "pot",
             "dandelion", "poppy", "daisy", "cornflower", "bluet", "allium", "lily", "fern", "vine", "bars", "_wall[",
             "cake", "mmorpg:table", "mmorpg:chaise", "mmorpg:jarre", "farmland", "snow[", "button", "pressure")


def _family(name):
    if name.endswith("_fence") or name.endswith("_fence_gate"):
        return "fence"
    if name.endswith("glass_pane") or name == "minecraft:iron_bars":
        return "pane"
    if name.endswith("_wall") and "sign" not in name:
        return "wall"
    return None


def fix(canvas):
    pal = canvas.pal
    fam = {}
    solid = np.zeros(len(pal.states) + 4096, dtype=bool)
    for i, s in enumerate(pal.states):
        name, _ = parse_state(s)
        f = _family(name)
        if f and not name.endswith("_fence_gate"):
            fam[i] = f
        solid[i] = not any(k in s for k in NOT_SOLID)
    B = canvas.blocks
    targets = [i for i in fam]
    if not targets:
        return 0
    mask = np.isin(B, np.array(targets, dtype=np.uint16))
    ys, zs, xs = np.nonzero(mask)
    count = 0
    for y, z, x in zip(ys, zs, xs):
        cur = int(B[y, z, x])
        name, props = parse_state(pal.states[cur])
        f = fam[cur]
        new = dict(props)
        for key, dz, dx in (("north", -1, 0), ("south", 1, 0), ("west", 0, -1), ("east", 0, 1)):
            zz, xx = z + dz, x + dx
            if not (0 <= zz < canvas.n and 0 <= xx < canvas.n):
                ok = False
            else:
                nb = int(B[y, zz, xx])
                nname = parse_state(pal.states[nb])[0] if nb < len(pal.states) else ""
                nf = _family(nname)
                ok = solid[nb] or nf == f or (f == "fence" and nname.endswith("_fence_gate"))
                if f == "fence" and nf == "fence" and ("nether_brick" in name) != ("nether_brick" in nname):
                    ok = False
            if f == "wall":
                new[key] = "low" if ok else "none"
            else:
                new[key] = "true" if ok else "false"
        if f == "wall":
            above = int(B[y + 1, z, x]) if y + 1 < B.shape[0] else 0
            n_on = sum(new[k] != "none" for k in ("north", "south", "east", "west"))
            straight = (new["north"] != "none" and new["south"] != "none" and new["east"] == "none" and new["west"] == "none") or \
                       (new["east"] != "none" and new["west"] != "none" and new["north"] == "none" and new["south"] == "none")
            new["up"] = "false" if (straight and above == 0) else "true"
        s = name + "[" + ",".join(f"{k}={v}" for k, v in sorted(new.items())) + "]"
        B[y, z, x] = pal(s)
        count += 1
    return count
