"""Prepare un donjon pour le rendu local : modeles de blocs du jar client -> boites texturees (rendu/rendu.c).
python3 bake.py DONJON.json SORTIE.bin     (DONJON.json ecrit par build.cjs --rendu)"""
from __future__ import annotations

import functools
import io
import json
import math
import os
import struct
import sys
import zipfile

import numpy as np
from PIL import Image

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), *[".."] * 5))
JAR = os.path.expanduser("~/.gradle/caches/neoformruntime/artifacts/minecraft_26.3_client.jar")
ZIP = zipfile.ZipFile(JAR)
MOD = os.path.join(ROOT, "src/main/resources/assets/mmorpg")
GREEN, WATER = (0x59, 0xAE, 0x30), (0x3F, 0x76, 0xE4)
LIGHT = {
    "glowstone": 15, "sea_lantern": 15, "shroomlight": 15, "lantern": 15, "soul_lantern": 10, "torch": 14, "wall_torch": 14, "soul_torch": 10, "soul_wall_torch": 10,
    "jack_o_lantern": 15, "end_rod": 14, "lava": 15, "fire": 15, "soul_fire": 10, "magma_block": 3, "crying_obsidian": 10, "glow_lichen": 7, "beacon": 15, "conduit": 15,
    "ochre_froglight": 15, "verdant_froglight": 15, "pearlescent_froglight": 15, "amethyst_cluster": 5, "large_amethyst_bud": 4, "medium_amethyst_bud": 2, "enchanting_table": 7,
    "copper_lantern": 15, "waxed_copper_lantern": 15, "copper_torch": 14, "copper_wall_torch": 14, "end_portal": 15, "nether_portal": 11, "end_gateway": 15, "lava_cauldron": 15, "brewing_stand": 1, "ender_chest": 7, "sculk_catalyst": 6,
    "redstone_torch": 7, "respawn_anchor": 0, "light": 15, "crimson_fungus": 0, "spore_blossom": 0, "firefly_bush": 2,
    "mmorpg:lanterne_celeste": 15, "mmorpg:voile_donjon": 11, "mmorpg:cristal_azur": 12, "mmorpg:cristal_arcane": 12, "mmorpg:cristal_ambre": 12,
}


def rd(ns, kind, name, ext="json"):
    if ns == "minecraft":
        try:
            return ZIP.read(f"assets/minecraft/{kind}/{name}.{ext}")
        except KeyError:
            return None
    p = os.path.join(MOD, kind, name + "." + ext)
    return open(p, "rb").read() if os.path.exists(p) else None


def split(i):
    return i.split(":", 1) if ":" in i else ["minecraft", i]


@functools.lru_cache(None)
def model(ident):
    raw = rd(split(ident)[0], "models", split(ident)[1])
    if raw is None:
        return {}, None
    j = json.loads(raw)
    tex, el = ({}, None)
    if "parent" in j and not j["parent"].startswith("builtin"):
        tex, el = model(j["parent"])
    tex = {**tex, **{k: (v if isinstance(v, str) else v.get("sprite", "")) for k, v in j.get("textures", {}).items()}}
    return tex, j.get("elements", el)


ATLAS, AIDX = [], {}


def texture(ident, tint=None):
    k = (ident, tint)
    if k in AIDX:
        return AIDX[k]
    ns, n = split(ident)
    raw = rd(ns, "textures", n, "png")
    if raw is None:
        a = np.full((16, 16, 4), (200, 60, 200, 255), np.uint8)
    else:
        im = Image.open(io.BytesIO(raw)).convert("RGBA")
        w, h = im.size
        if h > w:
            im = im.crop((0, 0, w, w))
        if im.size != (16, 16):
            im = im.resize((16, 16), Image.BOX)
        a = np.asarray(im).copy()
        if tint:
            a[..., :3] = (a[..., :3].astype(np.float32) * np.array(tint) / 255).astype(np.uint8)
    AIDX[k] = len(ATLAS)
    ATLAS.append(a)
    return AIDX[k]


FACES = ["west", "east", "down", "up", "north", "south"]       # -x +x -y +y -z +z


def rot(axis, deg):
    a = math.radians(deg)
    c, s = math.cos(a), math.sin(a)
    return {"x": np.array([[1, 0, 0], [0, c, -s], [0, s, c]]), "y": np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]]), "z": np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])}[axis]


def elements(name, mdl, xr, yr, zr=0):
    tex, els = model(mdl)
    if not els:
        return None
    base = rot("y", -yr) @ rot("x", -xr) @ (rot("z", -zr) if zr else np.eye(3))

    def res(t):
        for _ in range(9):
            if t.startswith("#"):
                t = tex.get(t[1:], "missing")
            elif t in tex and "/" not in t:
                t = tex[t]
            else:
                break
        return t

    tint = GREEN if any(k in name for k in ("leaves", "vine", "grass", "fern", "lily", "bush")) and "cherry" not in name and "azalea" not in name and "pale" not in name else None
    out = []
    for e in els:
        f, t = e["from"], e["to"]
        m, off = base.copy(), np.zeros(3)
        r = e.get("rotation")
        c8 = np.array([8.0, 8, 8])
        o = np.array(r["origin"], float) if r and "origin" in r else c8
        q = np.eye(3)
        if r and r.get("angle"):
            q = rot(r["axis"], r["angle"])
        # monde = base*(q*(p-o)+o-8)+8
        M = base @ q
        T = base @ (o - q @ o - c8) + c8
        faces = []
        for i, fn in enumerate(FACES):
            fc = e.get("faces", {}).get(fn)
            if not fc:
                faces.append((-1, 0, 0, 0, 0, 0))
                continue
            uv = fc.get("uv")
            if uv is None:
                uv = {"west": [f[2], 16 - t[1], t[2], 16 - f[1]], "east": [16 - t[2], 16 - t[1], 16 - f[2], 16 - f[1]], "down": [f[0], 16 - t[2], t[0], 16 - f[2]], "up": [f[0], f[2], t[0], t[2]],
                      "north": [16 - t[0], 16 - t[1], 16 - f[0], 16 - f[1]], "south": [f[0], 16 - t[1], t[0], 16 - f[1]]}[fn]
            tid = texture(res(fc["texture"]), tint if fc.get("tintindex", -1) >= 0 or (tint and "vine" in name) else None)
            faces.append((tid, *uv, fc.get("rotation", 0) // 90))
        out.append((list(map(float, f)), list(map(float, t)), M.T, T, faces, 1 if e.get("shade", True) else 0))
    return out


def box(f, t, tid):
    return (list(map(float, f)), list(map(float, t)), np.eye(3), np.zeros(3), [(tid, 0, 0, 16, 16, 0)] * 6, 1)


def cond(w, props):
    if "OR" in w:
        return any(cond(k, props) for k in w["OR"])
    if "AND" in w:
        return all(cond(k, props) for k in w["AND"])
    return all(str(props.get(k, DEFAULT.get(k, "false"))) in str(v).lower().split("|") for k, v in w.items())


DEFAULT = {"facing": "north", "half": "bottom", "shape": "straight", "axis": "y", "type": "bottom", "waterlogged": "false", "lit": "false", "face": "wall", "up": "true", "north": "false", "east": "false",
           "south": "false", "west": "false", "layers": "1", "age": "0", "vertical_direction": "up", "thickness": "tip", "rotation": "0", "hanging": "false", "open": "false", "powered": "false", "orientation": "north_up", "candles": "1", "part": "foot"}


def state(s):
    """-> (elements, lumiere, plein, liquide)"""
    name = s.split("[")[0]
    props = dict(kv.split("=") for kv in s[s.index("[") + 1:-1].split(",")) if "[" in s else {}
    ns, n = split(name)
    lum = LIGHT.get(name, LIGHT.get(n, 0) if ns == "minecraft" else 0)
    if n == "light":
        return [], int(props.get("level", 15)), False
    if "campfire" in n or "candle" in n or "copper_bulb" in n or n in ("furnace", "blast_furnace", "smoker", "redstone_lamp", "redstone_ore"):
        lit = props.get("lit", "true" if "campfire" in n else "false") == "true"
        lum = 0 if not lit else 3 * int(props.get("candles", 1)) if "candle" in n else 10 if "soul" in n else {"": 15, "exposed": 12, "weathered": 8, "oxidized": 4}[next((w for w in ("exposed", "weathered", "oxidized") if w in n), "")]
    if n == "respawn_anchor":
        lum = [0, 3, 7, 11, 15][int(props.get("charges", 0))]
    if "cave_vines" in n:
        lum = 14 if props.get("berries") == "true" else 0
    if n == "sea_pickle":
        lum = 3 + 3 * int(props.get("pickles", 1))
    if n == "glow_lichen":
        lum = 7
    if n in ("water", "lava", "bubble_column"):
        t = texture("block/lava_still" if n == "lava" else "block/water_still", None if n == "lava" else WATER)
        if n != "lava":
            ATLAS[t][..., 3] = 150
        return [box((0, 0, 0), (16, 14.2, 16), t)], lum, False
    if n.endswith("_banner"):
        col = n.replace("_wall_banner", "").replace("_banner", "")
        t = texture(f"block/{col}_wool")
        if "wall" in n:
            f = props.get("facing", "north")
            b = {"south": ((1, -14, 0), (15, 14, 1.5)), "north": ((1, -14, 14.5), (15, 14, 16)), "east": ((0, -14, 1), (1.5, 14, 15)), "west": ((14.5, -14, 1), (16, 14, 15))}[f]
        else:
            b = ((1, 0, 7), (15, 28, 8.5))
        return [box(*b, t)], 0, False
    if n.endswith("_bed") or n in ("chest", "trapped_chest", "ender_chest") or "coffre" in n or n.endswith("copper_chest"):
        t = texture("block/red_wool" if n.endswith("_bed") else "block/spruce_planks")
        return [box((1, 0, 1), (15, 9 if n.endswith("_bed") else 14, 15), t)], lum, False
    if n.endswith(("_skull", "_head")):
        t = texture("block/bone_block_side" if "wither" not in n else "block/coal_block")
        f = props.get("facing", "north")
        b = ((4, 0, 4), (12, 8, 12)) if "wall" not in n else {"south": ((4, 4, 0), (12, 12, 8)), "north": ((4, 4, 8), (12, 12, 16)), "east": ((0, 4, 4), (8, 12, 12)), "west": ((8, 4, 4), (16, 12, 12))}[f]
        return [box(*b, t)], 0, False
    raw = rd(ns, "blockstates", n)
    if raw is None:
        print("INCONNU", name)
        return [box((0, 0, 0), (16, 16, 16), texture("missing"))], 0, True
    j = json.loads(raw)
    out = []
    if "variants" in j:
        best, sc = None, -1
        for k, v in j["variants"].items():
            kv = dict(p.split("=") for p in k.split(",")) if k else {}
            score = sum(1 if props.get(a, DEFAULT.get(a)) == b else -100 if a in props else 0 for a, b in kv.items()) + 1
            if score > sc:
                best, sc = v, score
        best = best or next(iter(j["variants"].values()))
        ap = [best[0] if isinstance(best, list) else best]
    else:
        ap = []
        for p in j.get("multipart", []):
            if "when" not in p or cond(p["when"], props):
                a = p["apply"]
                ap.append(a[0] if isinstance(a, list) else a)
    for a in ap:
        e = elements(n, a["model"], a.get("x", 0), a.get("y", 0), a.get("z", 0))
        if e:
            out += e
    if not out:
        tex = model(ap[0]["model"])[0] if ap else {}
        t = tex.get("particle") or next(iter(tex.values()), "missing")
        out = [box((2, 0, 2), (14, 14, 14), texture(t))]
    full = len(out) == 1 and out[0][0] == [0, 0, 0] and out[0][1] == [16, 16, 16] and all(f[0] >= 0 and ATLAS[f[0]][..., 3].min() == 255 for f in out[0][4])
    return out, lum, full


def main():
    src, dst = sys.argv[1:3]
    j = json.load(open(src))
    x0, y0, z0, w, h, d = j["dim"]
    ids = np.frombuffer(open(j["ids"], "rb").read(), np.uint16)
    with open(dst, "wb") as f:
        ms = [state(s) if s not in ("void", "air", "barrier") else ([], 0, False) for s in j["palette"]]
        f.write(struct.pack("<8i", x0, y0, z0, w, h, d, len(ms), len(ATLAS)))
        f.write(ids.tobytes())
        for a in ATLAS:
            f.write(a.tobytes())
        for el, lum, full in ms:
            f.write(struct.pack("<3i", len(el), int(lum), int(full)))
            for fr, to, mi, t, faces, sh in el:
                f.write(struct.pack("<6f", *fr, *to))
                f.write(struct.pack("<9f", *mi.flatten()))
                f.write(struct.pack("<3f", *t))
                for fc in faces:
                    f.write(struct.pack("<i4fi", fc[0], *fc[1:5], fc[5]))
                f.write(struct.pack("<i", sh))


main()
