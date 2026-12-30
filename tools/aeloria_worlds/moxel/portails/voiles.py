"""Voiles des portails de donjon : une texture animee (16x16, 32 images, boucle) par donjon + modeles + etat du bloc mmorpg:voile_donjon.
python3 voiles.py      (ordre et couleurs = DungeonType)"""
import json, math, os
import numpy as np
from PIL import Image

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), *[".."] * 4))
A = os.path.join(ROOT, "src/main/resources/assets/mmorpg")
DONJONS = [("mine_amethyste", 0xB57BFF), ("crypte_gobeline", 0x7FBF5A), ("galion_brumes", 0x5FA8C8), ("grotte_mycelienne", 0x5FE0C0),
           ("jardins_suspendus", 0x8FD86A), ("tombeau_sables", 0xE8C060), ("catacombes", 0xA070E0), ("forge_naine", 0xFF9A40),
           ("manoir_hante", 0x9A6BB0), ("temple_jade", 0x55C98A), ("laboratoire_acide", 0xA8E030), ("forteresse_infernale", 0xFF6A30),
           ("temple_englouti", 0x40C0D0), ("bibliotheque_arcanique", 0x7080FF), ("colisee_marbre", 0xFFD890), ("sanctuaire_glace", 0x8FD8FF),
           ("tour_horloge", 0xE0A050), ("temple_tempetes", 0xB0C8FF), ("cite_silence", 0x30A0A0), ("citadelle_neant", 0xC080FF)]
N, F = 16, 32


def frames(color, seed):
    rgb = np.array([(color >> 16) & 255, (color >> 8) & 255, color & 255], np.float32) / 255
    rng = np.random.default_rng(seed)
    y, x = np.mgrid[0:N, 0:N].astype(np.float32)
    waves = [(int(rng.integers(-3, 4)), int(rng.integers(1, 4)), rng.uniform(0, 6.28), int(rng.integers(1, 3)) * (1 if rng.random() < .5 else -1), rng.uniform(.5, 1)) for _ in range(7)]
    out = []
    for t in range(F):
        v = np.zeros((N, N), np.float32)
        for kx, ky, ph, w, amp in waves:     # nombres entiers : la texture se raccorde d'un bloc a l'autre et boucle en 32 images
            v += amp * np.sin(2 * math.pi * (kx * x / N + ky * y / N + w * t / F) + ph)
        v = (v - v.min()) / (np.ptp(v) + 1e-6)
        rise = 0.5 + 0.5 * np.sin(2 * math.pi * (y / N * 2 + t / F * 2))   # fil d'energie qui monte
        g = np.clip(v * .8 + rise * .25, 0, 1)
        dark, light = rgb * .22, np.clip(rgb * 1.35 + .22, 0, 1)
        col = dark[None, None] * (1 - g[..., None]) + light[None, None] * g[..., None]
        hot = np.clip((g - .72) / .2, 0, 1)[..., None] ** 1.5
        col = col * (1 - hot) + np.array([1, 1, 1]) * hot * .95 + col * hot * .05
        a = np.clip(125 + g * 115, 0, 240)
        out.append(np.dstack([np.clip(col * 255, 0, 255), a]).astype(np.uint8))
    return np.concatenate(out, 0)


def main():
    os.makedirs(f"{A}/textures/block", exist_ok=True)
    variants = {}
    for i, (d, c) in enumerate(DONJONS):
        Image.fromarray(frames(c, i * 31 + 7), "RGBA").save(f"{A}/textures/block/voile_{d}.png")
        json.dump({"animation": {"frametime": 2, "interpolate": True}}, open(f"{A}/textures/block/voile_{d}.png.mcmeta", "w"))
        tex = f"mmorpg:block/voile_{d}"
        for ax, (fr, to, faces) in {"x": ([0, 0, 7], [16, 16, 9], ("north", "south")), "z": ([7, 0, 0], [9, 16, 16], ("east", "west"))}.items():
            m = {"render_type": "minecraft:translucent", "ambientocclusion": False, "textures": {"particle": tex, "voile": tex},
                 "elements": [{"from": fr, "to": to, "shade": False, "light_emission": 12, "faces": {f: {"uv": [0, 0, 16, 16], "texture": "#voile"} for f in faces}}]}
            json.dump(m, open(f"{A}/models/block/voile_{d}_{ax}.json", "w"), indent=1)
            variants[f"axis={ax},teinte={i}"] = {"model": f"mmorpg:block/voile_{d}_{ax}"}
    json.dump({"variants": variants}, open(f"{A}/blockstates/voile_donjon.json", "w"), indent=1)
    print(len(DONJONS), "voiles")


main()
