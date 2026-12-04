"""Carte d'ensemble du monde ouvert pour la carte en jeu : 1 pixel par bloc, vue de dessus, lue dans les .schem.
Usage : python world_overview.py maps/openworld-1600 src/main/resources/assets/mmorpg/map
Produit openworld.png + openworld.json (minX, minZ, taille). A relancer a chaque changement de la carte."""
import csv, gzip, json, sys
from pathlib import Path
import numpy as np
import nbtlib
from PIL import Image

WATER = (51, 76, 178)
RULES = [  # (mot-cle, couleur) : premier trouve gagne
    ('water', WATER), ('lava', (244, 102, 22)), ('snow', (240, 245, 250)), ('ice', (160, 160, 255)),
    ('grass_block', (102, 143, 60)), ('leaves', (60, 105, 40)), ('moss', (90, 120, 40)), ('podzol', (91, 63, 24)), ('mud', (60, 57, 61)),
    ('red_sand', (178, 99, 53)), ('terracotta', (150, 92, 66)), ('sand', (219, 207, 163)), ('gravel', (131, 127, 126)),
    ('dirt_path', (153, 127, 76)), ('dirt', (134, 96, 67)), ('end_stone', (219, 222, 158)), ('purpur', (169, 125, 169)),
    ('amethyst', (140, 100, 190)), ('crystal', (140, 100, 190)), ('blackstone', (40, 36, 44)), ('deepslate', (80, 80, 84)),
    ('basalt', (70, 70, 74)), ('obsidian', (20, 18, 30)), ('stone_brick', (125, 125, 125)), ('cobble', (115, 115, 115)),
    ('stone', (125, 125, 125)), ('andesite', (136, 136, 136)), ('diorite', (190, 190, 190)), ('granite', (150, 103, 85)),
    ('spruce', (104, 78, 47)), ('dark_oak', (66, 43, 20)), ('birch', (196, 176, 118)), ('oak', (143, 119, 72)),
    ('jungle', (160, 115, 80)), ('acacia', (186, 99, 54)), ('log', (110, 85, 50)), ('plank', (143, 119, 72)),
    ('brick', (150, 97, 83)), ('quartz', (235, 229, 222)), ('copper', (192, 107, 79)), ('iron', (167, 167, 167)),
    ('gold', (246, 208, 61)), ('glass', (170, 200, 220)), ('wool', (220, 220, 220)), ('concrete', (130, 130, 130)),
    ('sandstone', (216, 200, 150)), ('bone', (225, 220, 200)), ('cobweb', (220, 220, 220)),
]
SKIP = ('air', '_sign', 'carpet', 'bud', 'end_rod', 'fern', 'grass[', 'short_grass', 'tall_grass', 'flower', 'lantern', 'wheat', 'carrots',
        'beetroot', 'dandelion', 'poppy', 'dead_bush', 'mushroom', 'torch', 'chain', 'vine', 'button', 'ladder', 'rail', 'candle',
        'azure', 'oxeye', 'cornflower', 'lily', 'sapling', 'bamboo', 'sweet_berry', 'pumpkin_stem', 'potatoes', 'banner', 'barrier')

def color_of(name):
    n = name.split(':')[-1]
    for k, c in RULES:
        if k in n: return c
    return (119, 109, 104)

def varints(data, n):
    b = np.frombuffer(bytes(data), np.uint8).astype(np.uint32)
    if (b < 128).all(): return b[:n]
    out, cur, shift = [], 0, 0
    for v in b.tolist():
        cur |= (v & 127) << shift
        if v & 128: shift += 7
        else: out.append(cur); cur = shift = 0
    return np.array(out[:n], np.uint32)

def main():
    src, dst = Path(sys.argv[1]), Path(sys.argv[2])
    rows = list(csv.DictReader((src / 'schematics' / 'importation.csv').open(encoding='utf-8')))
    xs = [int(r['collage_x']) for r in rows]; zs = [int(r['collage_z']) for r in rows]
    minx, minz = min(xs), min(zs)
    size = max(max(int(r['collage_x']) + int(r['largeur_x']) for r in rows) - minx, max(int(r['collage_z']) + int(r['longueur_z']) for r in rows) - minz)
    rgb = np.zeros((size, size, 3), np.uint8); height = np.zeros((size, size), np.float32)
    for r in rows:
        sc = nbtlib.load(src / 'schematics' / r['fichier'])['Schematic']
        w, h, l = int(sc['Width']), int(sc['Height']), int(sc['Length'])
        pal = {int(v): k for k, v in sc['Blocks']['Palette'].items()}
        skip = np.array([any(s in pal[i] for s in SKIP) for i in range(len(pal))])
        col = np.array([color_of(pal[i]) for i in range(len(pal))], np.uint8)
        a = varints(sc['Blocks']['Data'], w * h * l).reshape(h, l, w)
        top = np.zeros((l, w), np.int32) - 1; ids = np.zeros((l, w), np.int64)
        for y in range(h - 1, -1, -1):
            m = (top < 0) & ~skip[a[y]]
            top[m] = y; ids[m] = a[y][m]
        x0, z0 = int(r['collage_x']) - minx, int(r['collage_z']) - minz
        rgb[z0:z0 + l, x0:x0 + w] = col[ids]; height[z0:z0 + l, x0:x0 + w] = top
        print(r['fichier'], flush=True)
    dz = np.diff(height, axis=0, prepend=height[:1]); shade = np.clip(1 + dz * 0.12, 0.7, 1.25)
    water = (rgb == np.array(WATER, np.uint8)).all(axis=2); shade[water] = 1
    out = np.clip(rgb * shade[:, :, None], 0, 255).astype(np.uint8)
    dst.mkdir(parents=True, exist_ok=True)
    Image.fromarray(out).save(dst / 'openworld.png', optimize=True)
    (dst / 'openworld.json').write_text(json.dumps({'minX': minx, 'minZ': minz, 'size': size}))
    print('OK', size, (dst / 'openworld.png').stat().st_size)

main()
