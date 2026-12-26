"""Ecriture directe de fichiers de region Minecraft Java 26.3 (format verifie sur une sauvegarde du serveur
NeoForge 26.3.0.39-beta : DataVersion 5023, palettes "id"/"properties", listes heterogenes enveloppees).

Le monde Aeloria utilise la dimension overworld du mod (min_y -304, hauteur 1312). On n'ecrit que les sections
non vides ; la lumiere est recalculee par le jeu (isLightOn = 0).
"""
from __future__ import annotations

import io
import os
import struct
import zlib

import nbtlib
import numpy as np
from nbtlib import Byte, Compound, Int, List, Long, LongArray, String

DATA_VERSION = 5023
MIN_SECTION = -19          # min_y -304 / 16


def parse_state(s: str):
    """'minecraft:oak_stairs[facing=east,half=top]' -> (id, {props})"""
    if "[" in s:
        name, rest = s.split("[", 1)
        props = dict(kv.split("=", 1) for kv in rest.rstrip("]").split(",") if kv)
        return name, props
    return s, {}


class Palette:
    """Table globale des etats de blocs -> indice uint16."""

    def __init__(self):
        self.states = ["minecraft:air"]
        self.index = {"minecraft:air": 0}

    def __call__(self, s: str) -> int:
        i = self.index.get(s)
        if i is None:
            i = len(self.states)
            self.states.append(s)
            self.index[s] = i
        return i


def _pack(indices: np.ndarray, bits: int) -> list[int]:
    per = 64 // bits
    n = indices.size
    longs = (n + per - 1) // per
    pad = np.zeros(longs * per, dtype=np.uint64)
    pad[:n] = indices.astype(np.uint64)
    pad = pad.reshape(longs, per)
    shifts = (np.arange(per, dtype=np.uint64) * np.uint64(bits))
    vals = np.bitwise_or.reduce(pad << shifts[None, :], axis=1)
    return vals.view(np.int64).tolist()


def _state_nbt(s: str):
    name, props = parse_state(s)
    if not props:
        return Compound({"": String(name)})
    return Compound({"id": String(name), "properties": Compound({k: String(v) for k, v in props.items()})})


def chunk_nbt(cx: int, cz: int, blocks: np.ndarray, y0: int, palette: Palette, biomes: np.ndarray,
              biome_names: list[str], block_entities=None) -> Compound:
    """blocks : uint16[H,16,16] (y, z, x) a partir de y0 (multiple de 16) ; biomes : uint8[4,4] (z, x) par colonne de 4."""
    sections = []
    H = blocks.shape[0]
    for sy in range(H // 16):
        sec = blocks[sy * 16:(sy + 1) * 16]
        if not sec.any():
            continue
        uniq, inv = np.unique(sec.reshape(-1), return_inverse=True)
        bs = Compound({"palette": List[Compound]([_state_nbt(palette.states[u]) for u in uniq])})
        if len(uniq) > 1:
            bits = max(4, int(np.ceil(np.log2(len(uniq)))))
            bs["data"] = LongArray([Long(v) for v in _pack(inv, bits)])
        b3 = np.broadcast_to(biomes[None], (4, 4, 4)).reshape(-1)
        bu, binv = np.unique(b3, return_inverse=True)
        bio = Compound({"palette": List[String]([String(biome_names[b]) for b in bu])})
        if len(bu) > 1:
            bio["data"] = LongArray([Long(v) for v in _pack(binv, max(1, int(np.ceil(np.log2(len(bu))))))])
        sections.append(Compound({"Y": Byte(y0 // 16 + sy), "block_states": bs, "biomes": bio}))
    return Compound({
        "DataVersion": Int(DATA_VERSION), "xPos": Int(cx), "zPos": Int(cz), "yPos": Int(MIN_SECTION),
        "Status": String("minecraft:full"), "LastUpdate": Long(0), "InhabitedTime": Long(0), "isLightOn": Byte(0),
        "sections": List[Compound](sections),
        "block_entities": List[Compound](block_entities or []),
        "structures": Compound({"References": Compound(), "starts": Compound()}),
        "block_ticks": List[Compound](), "fluid_ticks": List[Compound](), "PostProcessing": List[List]([]),
    })


def write_region(path: str, chunks: dict[tuple[int, int], Compound]):
    """chunks : {(cx, cz) absolus : nbt} appartenant tous a la meme region."""
    os.makedirs(os.path.dirname(path), exist_ok=True)
    header = bytearray(8192)
    body = bytearray()
    sector = 2
    for (cx, cz), tag in chunks.items():
        buf = io.BytesIO()
        nbtlib.File(tag).write(buf)
        data = zlib.compress(buf.getvalue(), 6)
        payload = struct.pack(">IB", len(data) + 1, 2) + data
        n = (len(payload) + 4095) // 4096
        payload += b"\0" * (n * 4096 - len(payload))
        i = 4 * ((cx & 31) + (cz & 31) * 32)
        header[i:i + 4] = (sector << 8 | n).to_bytes(4, "big")
        header[4096 + i:4096 + i + 4] = (0).to_bytes(4, "big")
        body += payload
        sector += n
    with open(path, "wb") as f:
        f.write(header)
        f.write(body)
