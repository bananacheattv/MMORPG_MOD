#!/usr/bin/env python3
"""Genere les icones originales des Nucleus (objets 64x64 + icones d'effet 32x32), modeles, items et lang."""
import json, math, os
from PIL import Image, ImageDraw, ImageFilter
R = 'src/main/resources/assets/mmorpg/'
STATS = {  # id, nom, abreviation, couleur
 'force': ('Force', 'FOR', (230, 70, 60)),
 'agilite': ('Agilité', 'AGI', (80, 210, 100)),
 'vitalite': ('Vitalité', 'VIT', (240, 170, 50)),
 'intelligence': ('Intelligence', 'INT', (80, 150, 255)),
}
# suffixe, titre, pct, vitesse, minutes
TIERS = [('', '', 4, 0, 60), ('eclatant', 'Éclatant', 6, 0, 60), ('colore', 'Coloré', 8, 0, 60),
         ('radieux', 'Radieux', 12, 0, 60), ('salem', 'du Culte de Salem', 10, 10, 1440)]
S = 256
def shade(c, f): return tuple(max(0, min(255, int(v * f))) for v in c)
def mix(c, d, t): return tuple(int(a + (b - a) * t) for a, b in zip(c, d))
def star(d, cx, cy, r, col):
    d.polygon([(cx, cy - r), (cx + r * .18, cy - r * .18), (cx + r, cy), (cx + r * .18, cy + r * .18), (cx, cy + r),
               (cx - r * .18, cy + r * .18), (cx - r, cy), (cx - r * .18, cy - r * .18)], fill=col)
def gem(tier, col):
    im = Image.new('RGBA', (S, S), (0, 0, 0, 0)); d = ImageDraw.Draw(im); c = S // 2
    if tier == 0:  # perle ronde
        d.ellipse([c - 70, c - 70, c + 70, c + 70], fill=shade(col, .55))
        d.ellipse([c - 62, c - 62, c + 62, c + 62], fill=col)
        d.ellipse([c - 40, c - 48, c + 4, c - 8], fill=mix(col, (255, 255, 255), .6))
    elif tier == 1:  # perle + anneau orbital
        d.ellipse([c - 52, c - 52, c + 52, c + 52], fill=shade(col, .55))
        d.ellipse([c - 45, c - 45, c + 45, c + 45], fill=col)
        d.ellipse([c - 30, c - 36, c - 4, c - 12], fill=mix(col, (255, 255, 255), .65))
        ring = Image.new('RGBA', (S, S), (0, 0, 0, 0)); rd = ImageDraw.Draw(ring)
        rd.ellipse([c - 100, c - 40, c + 100, c + 40], outline=mix(col, (255, 255, 255), .5), width=9)
        im.alpha_composite(ring.rotate(30, resample=Image.BICUBIC))
    elif tier == 2:  # cristal facette
        pts = [(c, c - 100), (c + 62, c - 30), (c + 48, c + 80), (c, c + 100), (c - 48, c + 80), (c - 62, c - 30)]
        d.polygon(pts, fill=shade(col, .55))
        d.polygon([(c, c - 100), (c + 62, c - 30), (c, c + 10)], fill=mix(col, (255, 255, 255), .35))
        d.polygon([(c, c - 100), (c - 62, c - 30), (c, c + 10)], fill=col)
        d.polygon([(c, c + 10), (c + 62, c - 30), (c + 48, c + 80), (c, c + 100)], fill=shade(col, .75))
        d.polygon([(c, c + 10), (c - 62, c - 30), (c - 48, c + 80), (c, c + 100)], fill=shade(col, .9))
    elif tier == 3:  # cristal radieux + etoiles
        pts = [(c, c - 86), (c + 54, c - 26), (c + 42, c + 70), (c, c + 86), (c - 42, c + 70), (c - 54, c - 26)]
        d.polygon(pts, fill=shade(col, .5))
        d.polygon([(c, c - 86), (c + 54, c - 26), (c, c + 8)], fill=mix(col, (255, 255, 255), .55))
        d.polygon([(c, c - 86), (c - 54, c - 26), (c, c + 8)], fill=mix(col, (255, 255, 255), .15))
        d.polygon([(c, c + 8), (c + 54, c - 26), (c + 42, c + 70), (c, c + 86)], fill=col)
        d.polygon([(c, c + 8), (c - 54, c - 26), (c - 42, c + 70), (c, c + 86)], fill=shade(col, .8))
        for x, y, r in [(c + 86, c - 80, 34), (c - 90, c + 60, 26), (c + 74, c + 74, 20)]: star(d, x, y, r, (255, 255, 235))
    else:  # Salem : cristal sombre dans un croissant d'or
        d.ellipse([c - 100, c - 100, c + 100, c + 100], outline=(235, 190, 70), width=14)
        d.ellipse([c - 62, c - 100, c + 138, c + 100], fill=(0, 0, 0, 0))
        cres = Image.new('RGBA', (S, S), (0, 0, 0, 0)); cd = ImageDraw.Draw(cres)
        cd.ellipse([c - 100, c - 100, c + 100, c + 100], fill=(235, 190, 70)); cd.ellipse([c - 52, c - 112, c + 148, c + 88], fill=(0, 0, 0, 0))
        im = Image.new('RGBA', (S, S), (0, 0, 0, 0)); im.alpha_composite(cres); d = ImageDraw.Draw(im)
        pts = [(c + 8, c - 70), (c + 56, c - 20), (c + 44, c + 56), (c + 8, c + 72), (c - 28, c + 56), (c - 40, c - 20)]
        d.polygon(pts, fill=shade(col, .45))
        d.polygon([(c + 8, c - 70), (c + 56, c - 20), (c + 8, c + 4)], fill=mix(col, (255, 255, 255), .45))
        d.polygon([(c + 8, c + 4), (c + 56, c - 20), (c + 44, c + 56), (c + 8, c + 72)], fill=col)
        d.polygon([(c + 8, c + 4), (c - 40, c - 20), (c - 28, c + 56), (c + 8, c + 72)], fill=shade(col, .75))
        star(d, c + 90, c - 84, 28, (255, 255, 235)); star(d, c - 70, c + 80, 20, (255, 255, 235))
    # contour sombre
    a = im.split()[3]; edge = a.filter(ImageFilter.MaxFilter(9))
    out = Image.new('RGBA', (S, S), (20, 14, 24, 255)); out.putalpha(edge)
    out.alpha_composite(im); return out
os.makedirs(R + 'textures/item', exist_ok=True); os.makedirs(R + 'textures/gui/skills', exist_ok=True)
fr = {}; ids = []
for sid, (name, abbr, col) in STATS.items():
    for ti, (suf, title, pct, spd, mins) in enumerate(TIERS):
        iid = 'nucleus_' + sid + ('_' + suf if suf else '')
        img = gem(ti, col)
        img.resize((64, 64), Image.LANCZOS).save(R + f'textures/item/{iid}.png')
        json.dump({'parent': 'minecraft:item/generated', 'textures': {'layer0': f'mmorpg:item/{iid}'}}, open(R + f'models/item/{iid}.json', 'w'), indent=2)
        json.dump({'model': {'type': 'minecraft:model', 'model': f'mmorpg:item/{iid}'}}, open(R + f'items/{iid}.json', 'w'), indent=2)
        fr[f'item.mmorpg.{iid}'] = f'Nucléus de {name}' + (' ' + title if title else ''); ids.append(iid)
    gem(3, col).resize((32, 32), Image.LANCZOS).save(R + f'textures/gui/skills/nucleus_{sid}.png')
for fn in ('fr_fr', 'en_us'):
    p = R + f'lang/{fn}.json'; data = json.load(open(p, encoding='utf-8')); data.update(fr)
    json.dump(data, open(p, 'w', encoding='utf-8'), ensure_ascii=False, indent=2); open(p, 'a').write('\n')
print(len(ids), 'objets')
