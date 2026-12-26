"""Outils de construction en repere local (u vers la droite, v vers l'arriere, facade en v = 0) tournes vers le monde."""
from __future__ import annotations

FACINGS = ["north", "east", "south", "west"]


class Frame:
    """Repere local : origine (ox, oz), sol y0, rotation rot (0 = facade vers le nord, puis sens horaire)."""

    def __init__(self, canvas, ox, y0, oz, rot):
        self.c, self.ox, self.y0, self.oz, self.rot = canvas, ox, y0, oz, rot % 4

    def xz(self, u, v):
        r = self.rot
        if r == 0:
            return self.ox + u, self.oz + v
        if r == 1:
            return self.ox - v, self.oz + u
        if r == 2:
            return self.ox - u, self.oz - v
        return self.ox + v, self.oz - u

    def state(self, s):
        if "[" not in s or self.rot == 0:
            return s
        name, rest = s.split("[", 1)
        props = []
        for kv in rest.rstrip("]").split(","):
            k, v = kv.split("=", 1)
            if k == "facing" and v in FACINGS:
                v = FACINGS[(FACINGS.index(v) + self.rot) % 4]
            elif k == "axis" and v in ("x", "z") and self.rot % 2 == 1:
                v = "z" if v == "x" else "x"
            elif k == "rotation":
                v = str((int(v) + 4 * self.rot) % 16)
            elif k in ("north", "east", "south", "west"):
                pass
            props.append(f"{k}={v}")
        # proprietes de connexion (barrieres, vitres) : tourner les cles
        out = []
        for kv in props:
            k, v = kv.split("=", 1)
            if k in FACINGS and self.rot:
                k = FACINGS[(FACINGS.index(k) + self.rot) % 4]
            out.append(f"{k}={v}")
        return f"{name}[{','.join(out)}]"

    def set(self, u, y, v, s):
        x, z = self.xz(u, v)
        self.c.set(x, self.y0 + y, z, self.state(s))

    def get(self, u, y, v):
        x, z = self.xz(u, v)
        return self.c.get(x, self.y0 + y, z)

    def air(self, u, y, v):
        x, z = self.xz(u, v)
        return self.c.is_air(x, self.y0 + y, z)

    def fill(self, u1, y1, v1, u2, y2, v2, s):
        st = self.state(s)
        for u in range(min(u1, u2), max(u1, u2) + 1):
            for v in range(min(v1, v2), max(v1, v2) + 1):
                x, z = self.xz(u, v)
                self.c.fill(x, self.y0 + min(y1, y2), z, x, self.y0 + max(y1, y2), z, st)

    def sign(self, u, y, v, lines, wood="oak", facing="north"):
        x, z = self.xz(u, v)
        f = FACINGS[(FACINGS.index(facing) + self.rot) % 4]
        self.c.sign(x, self.y0 + y, z, lines, f"minecraft:{wood}_wall_sign[facing={f},waterlogged=false]")


def ground_fill(canvas, x, z, top_y, ground_h, state="minecraft:cobblestone"):
    """Fondation : remplit de top_y vers le bas jusqu'au terrain."""
    for y in range(top_y, ground_h - 1, -1):
        canvas.set(x, y, z, state)
