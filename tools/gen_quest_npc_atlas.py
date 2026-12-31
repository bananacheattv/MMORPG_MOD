#!/usr/bin/env python3
"""Atlas 8x8 des matieres des 20 PNJ de quete (1 texel = 2 px, tuiles de 128 px)."""
import os, random
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
# (nom, couleur, motif) : l'ordre est l'index de matiere utilise par generate-quest-npcs.cjs
M = [
 ("skin_light", "e8b48c", "skin"), ("skin_tan", "c98d63", "skin"), ("skin_dark", "8a5636", "skin"), ("skin_old", "d9b39a", "skin"),
 ("hair_brown", "6b3f22", "hair"), ("hair_black", "2a201d", "hair"), ("hair_blond", "d9ac52", "hair"), ("hair_red", "a8461f", "hair"),
 ("hair_grey", "9a9a98", "hair"), ("hair_white", "e6e4dc", "hair"), ("linen", "ddd2b4", "cloth"), ("cream", "efe6cd", "cloth"),
 ("red", "a32a2c", "cloth"), ("burgundy", "6e1f34", "cloth"), ("orange", "c4702a", "cloth"), ("ochre", "b98f2e", "cloth"),
 ("green", "3f6b34", "cloth"), ("olive", "6c6b33", "cloth"), ("sage", "7f9a72", "cloth"), ("teal", "1f6b6e", "cloth"),
 ("sky", "4f86b8", "cloth"), ("blue", "2b4a86", "cloth"), ("navy", "1d2647", "cloth"), ("purple", "54307a", "cloth"),
 ("plum", "7a3b6b", "cloth"), ("brown", "6e4a2c", "cloth"), ("tan", "a5815a", "cloth"), ("charcoal", "33353c", "cloth"),
 ("grey", "6f727a", "cloth"), ("rose", "c0706f", "cloth"), ("leather", "6a3d22", "leather"), ("leather_dark", "43281a", "leather"),
 ("leather_tan", "9a673a", "leather"), ("iron", "62666e", "metal"), ("steel", "aeb6c0", "metal"), ("gold", "d8a730", "metal"),
 ("bronze", "a06a35", "metal"), ("copper", "c2673f", "metal"), ("wood", "7d5531", "wood"), ("wood_dark", "4e331e", "wood"),
 ("wood_light", "b3895a", "wood"), ("straw", "d9bc62", "straw"), ("parchment", "e7d6ab", "cloth"), ("fur_brown", "7a5b40", "fur"),
 ("fur_grey", "8d8a86", "fur"), ("leaf", "4f8c2f", "leaf"), ("bread", "c78a3d", "skin"), ("carrot", "dd6b1f", "skin"),
 ("fish", "8fa9b8", "metal"), ("gem_cyan", "4fe0dc", "gem"), ("gem_violet", "b36bff", "gem"), ("gem_green", "74e65a", "gem"),
 ("gem_amber", "ffc84a", "gem"), ("gem_red", "ff5a4a", "gem"), ("black", "17151a", "flat"), ("white", "f7f5ee", "flat"),
 ("lip", "a85a4e", "flat"), ("iris_blue", "2f6fb0", "flat"), ("iris_green", "3c8a4c", "flat"), ("iris_brown", "5a3417", "flat"),
]

def shade(c, f):
    return tuple(max(0, min(255, int(c[i] * f))) for i in range(3))

img = Image.new("RGBA", (1024, 1024), (0, 0, 0, 255))
for n, (name, hexa, kind) in enumerate(M):
    rng = random.Random(name)
    c = tuple(int(hexa[i:i + 2], 16) for i in (0, 2, 4))
    tile = Image.new("RGBA", (64, 64))
    col = [rng.random() for _ in range(64)]
    for y in range(64):
        for x in range(64):
            f = 1.0 + (rng.random() - .5) * .08
            if kind == "cloth": f *= 1.05 if (x + y) % 2 else .95
            elif kind == "hair": f *= .82 + col[x] * .36 + (.1 if y % 7 == 0 else 0)
            elif kind == "leather": f *= .9 if rng.random() < .12 else 1.0; f *= .8 if y % 11 == 10 else 1.0
            elif kind == "metal": f *= 1.25 if (x + y) % 17 < 2 else (.9 + (x % 9) * .022)
            elif kind == "wood": f *= .8 + col[y % 64] * .35
            elif kind == "straw": f *= .78 if (x // 2 + y) % 4 == 0 else 1.05
            elif kind == "fur": f *= .75 + rng.random() * .5
            elif kind == "leaf": f *= .75 if (x + 2 * y) % 5 == 0 else 1.0 + rng.random() * .2
            elif kind == "gem": f *= .85 + ((x // 3 + y // 3) % 4) * .14
            elif kind == "flat": f = 1.0
            tile.putpixel((x, y), shade(c, f) + (255,))
    img.paste(tile.resize((128, 128), Image.NEAREST), (n % 8 * 128, n // 8 * 128))

out = os.path.join(ROOT, "src/main/resources/assets/mmorpg/textures/entity/quest_npcs")
os.makedirs(out, exist_ok=True)
img.save(os.path.join(out, "atlas.png"), optimize=True)
os.makedirs(os.path.join(ROOT, "art/quest-npcs/models"), exist_ok=True)
img.save(os.path.join(ROOT, "art/quest-npcs/atlas.png"), optimize=True)
with open(os.path.join(ROOT, "art/quest-npcs/materials.json"), "w") as f:
    f.write("[" + ",".join('"%s"' % m[0] for m in M) + "]\n")
