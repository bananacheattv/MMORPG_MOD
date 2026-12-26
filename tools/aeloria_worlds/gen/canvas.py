"""Tuile de blocs (512 x 512 colonnes, y de Y0 a Y0+H-1) ecrite en coordonnees absolues, avec decoupage aux bords."""
from __future__ import annotations

import numpy as np

from anvil import Palette, chunk_nbt, write_region

Y0, H = -64, 448


class Canvas:
    def __init__(self, x0, z0, n=512, palette: Palette | None = None):
        self.x0, self.z0, self.n = x0, z0, n
        self.pal = palette or Palette()
        self.blocks = np.zeros((H, n, n), dtype=np.uint16)       # [y, z, x]
        self.biome = np.zeros((n // 4, n // 4), dtype=np.uint8)  # [z, x] par 4x4
        self.biome_names = ["minecraft:plains"]
        self.block_entities = {}                                 # (x, y, z) -> nbt Compound

    # ------------------------------------------------------------- acces
    def inside(self, x, z):
        return self.x0 <= x < self.x0 + self.n and self.z0 <= z < self.z0 + self.n

    def set(self, x, y, z, state):
        lx, lz, ly = x - self.x0, z - self.z0, y - Y0
        if 0 <= lx < self.n and 0 <= lz < self.n and 0 <= ly < H:
            self.blocks[ly, lz, lx] = self.pal(state) if isinstance(state, str) else state

    def get(self, x, y, z):
        lx, lz, ly = x - self.x0, z - self.z0, y - Y0
        if 0 <= lx < self.n and 0 <= lz < self.n and 0 <= ly < H:
            return self.pal.states[self.blocks[ly, lz, lx]]
        return "minecraft:air"

    def is_air(self, x, y, z):
        lx, lz, ly = x - self.x0, z - self.z0, y - Y0
        if 0 <= lx < self.n and 0 <= lz < self.n and 0 <= ly < H:
            return self.blocks[ly, lz, lx] == 0
        return True

    def fill(self, x1, y1, z1, x2, y2, z2, state):
        xa, xb = sorted((x1, x2))
        ya, yb = sorted((y1, y2))
        za, zb = sorted((z1, z2))
        lx1, lx2 = max(xa - self.x0, 0), min(xb - self.x0, self.n - 1)
        lz1, lz2 = max(za - self.z0, 0), min(zb - self.z0, self.n - 1)
        ly1, ly2 = max(ya - Y0, 0), min(yb - Y0, H - 1)
        if lx1 > lx2 or lz1 > lz2 or ly1 > ly2:
            return
        v = self.pal(state) if isinstance(state, str) else state
        self.blocks[ly1:ly2 + 1, lz1:lz2 + 1, lx1:lx2 + 1] = v

    def biome_id(self, name):
        if name not in self.biome_names:
            self.biome_names.append(name)
        return self.biome_names.index(name)

    def sign(self, x, y, z, lines, state="minecraft:oak_sign[rotation=0]"):
        from nbtlib import Byte, Compound, Int, List, String
        self.set(x, y, z, state)
        msgs = [String(l) for l in (list(lines) + ["", "", "", ""])[:4]]
        side = lambda m: Compound({"messages": List[String](m), "color": String("black"), "has_glowing_text": Byte(0)})
        self.block_entities[(x, y, z)] = Compound({"id": String("minecraft:sign"), "x": Int(x), "y": Int(y), "z": Int(z),
                                                   "is_waxed": Byte(1), "front_text": side(msgs),
                                                   "back_text": side([String("")] * 4)})

    # ------------------------------------------------------------- export
    def write(self, region_dir):
        """Ecrit les fichiers de region couverts par la tuile (tuile alignee sur 512)."""
        import os
        assert self.x0 % 512 == 0 and self.z0 % 512 == 0 and self.n == 512
        rx, rz = self.x0 // 512, self.z0 // 512
        chunks = {}
        for cz in range(32):
            for cx in range(32):
                b = self.blocks[:, cz * 16:(cz + 1) * 16, cx * 16:(cx + 1) * 16]
                bio = self.biome[cz * 4:(cz + 1) * 4, cx * 4:(cx + 1) * 4]
                acx, acz = rx * 32 + cx, rz * 32 + cz
                bes = [v for (x, y, z), v in self.block_entities.items() if x >> 4 == acx and z >> 4 == acz]
                chunks[(acx, acz)] = chunk_nbt(acx, acz, b, Y0, self.pal, bio, self.biome_names, bes)
        write_region(os.path.join(region_dir, f"r.{rx}.{rz}.mca"), chunks)


def _json_str(s):
    import json
    return json.dumps(s, ensure_ascii=False)
