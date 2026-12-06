#!/usr/bin/env python3
"""Apparences d'arme (cosmetiques, categorie Armes) : modeles d'objet Java (models/item/skin_<id>.json + textures/item/skins/skin_<id>.png).

Arme debout le long de y (0 = pommeau, 32 = pointe), lame dans le plan x-y, centree sur x et z ; meme cadrage et memes 'display'
que l'arme sculptee de reference de la meme famille, pour se tenir en main exactement comme elle. Ecrit directement dans le depot.
    python construire_skins_armes.py"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from aeloria3d import Project
from construire_java import vers_json
from kit import CF, CR
from materiaux import PEINTRES, RAMPS, post_process, stamp

REPO = HERE.parents[2]
ASSETS = REPO / 'src/main/resources/assets/mmorpg'
CUIR = ('cuir', 'cuir')


def lame_braise():
    """Epee / hache : lame d'obsidienne a cœur de braise, garde en ailes de dragon, pommeau a joyau."""
    p = Project('skin_lame_braise', density=4, kind='java', seed=811)
    p.meta['y_corps'] = (0, 32)
    OB = ('metal', 'obsidienne')
    OR = ('metal', 'or')
    p.bone('arme', (0, 0, 0))
    p.cube('arme', 'pommeau', (-1.25, 0, -1.25), (1.25, 1.75, 1.25), OR, ton=.2)
    p.cube('arme', 'pommeau_lueur', (-.75, .25, -1.5), (.75, 1.5, -1.25), ('uni', 'lueur_rouge'), base=4.4)
    p.cube('arme', 'poignee', (-.75, 1.75, -.75), (.75, 8, .75), CUIR, ton=-.3)
    for i, y in enumerate((3, 5, 7)):
        p.cube('arme', f'bague{i}', (-1, y, -1), (1, y + .5, 1), OR, ton=.3)
    p.cube('arme', 'garde', (-3, 8, -1.25), (3, 10, 1.25), OB, base=3.2)
    p.cube('arme', 'garde_lueur', (-.75, 8.5, -1.5), (.75, 9.5, -1.25), ('uni', 'lueur_rouge'), base=4.4)
    p.cube('arme', 'aile_g', (2.5, 8.5, -.75), (7, 10, .75), OR, ton=.2, rot=(0, 0, 22.5), pivot=(2.5, 9, 0))
    p.cube('arme', 'aile_d', (-7, 8.5, -.75), (-2.5, 10, .75), OR, ton=.2, rot=(0, 0, -22.5), pivot=(-2.5, 9, 0))
    p.cube('arme', 'aile_g_pic', (6, 10, -.5), (7, 12.5, .5), ('corne', 'or_corne'), base=2.8, rot=(0, 0, 22.5), pivot=(6.5, 10, 0))
    p.cube('arme', 'aile_d_pic', (-7, 10, -.5), (-6, 12.5, .5), ('corne', 'or_corne'), base=2.8, rot=(0, 0, -22.5), pivot=(-6.5, 10, 0))
    p.cube('arme', 'lame', (-2, 10, -.5), (2, 25, .5), OB, base=3)
    p.cube('arme', 'lame_coeur_lueur', (-.5, 10.5, -.75), (.5, 24, .75), ('uni', 'lueur_rouge'), base=3.8)
    p.cube('arme', 'lame_haut', (-1.5, 25, -.5), (1.5, 28, .5), OB, base=3.2)
    p.cube('arme', 'lame_haut2', (-1, 28, -.5), (1, 30.5, .5), OB, base=3.4)
    p.cube('arme', 'pointe', (-.5, 30.5, -.5), (.5, 32, .5), OB, base=3.8)
    for i, y in enumerate((12, 16, 20)):
        p.cube('arme', f'dent_g{i}', (2, y, -.25), (3, y + 2, .25), ('metal', 'dragon_rouge'), base=3.4)
        p.cube('arme', f'dent_d{i}', (-3, y + 1, -.25), (-2, y + 3, .25), ('metal', 'dragon_rouge'), base=3.4)
    return p, 'sculpted_epee_recrue'


def baton_givre():
    """Baton : hampe de givre sombre baguee d'argent, couronne de quatre griffes de glace autour d'un cristal lumineux."""
    p = Project('skin_baton_givre', density=4, kind='java', seed=823)
    p.meta['y_corps'] = (0, 32)
    AR = ('metal', 'argent')
    GL = ('glace', 'glace')
    p.bone('arme', (0, 0, 0))
    p.cube('arme', 'talon', (-1, 0, -1), (1, 2, 1), AR, ton=.2)
    p.cube('arme', 'hampe', (-.75, 2, -.75), (.75, 22, .75), ('metal', 'givre_sombre'), base=3.4)
    for i, y in enumerate((5, 11, 17)):
        p.cube('arme', f'bague{i}', (-1, y, -1), (1, y + 1, 1), AR, ton=.3)
        p.cube('arme', f'bague_lueur{i}', (-.5, y + .25, -1.25), (.5, y + .75, -1), ('uni', 'lueur_bleue'), base=4)
    p.cube('arme', 'collier', (-2, 21, -2), (2, 23, 2), AR, ton=.2)
    for n, (x, z) in (('a', (1, 0)), ('b', (-1, 0)), ('c', (0, 1)), ('d', (0, -1))):
        cx, cz = 2 * x, 2 * z
        axe = 'z' if x else 'x'
        sign = -x if x else z
        rot = (0, 0, sign * 22.5) if axe == 'z' else (sign * 22.5, 0, 0)
        p.cube('arme', f'griffe_{n}', (cx - .5, 22, cz - .5), (cx + .5, 29, cz + .5), GL, rot=rot, pivot=(cx, 22, cz))
    p.cube('arme', 'cristal_lueur', (-1.5, 24, -1.5), (1.5, 29, 1.5), ('cristal', 'lueur_bleue'), rot=(0, 45, 0), pivot=(0, 26.5, 0))
    p.cube('arme', 'cristal_pointe', (-.75, 29, -.75), (.75, 31.5, .75), GL, rot=(0, 45, 0), pivot=(0, 30, 0))
    p.cube('arme', 'eclat_g', (3, 27, -.5), (4, 29.5, .5), GL, rot=(0, 0, -22.5), pivot=(3.5, 28, 0))
    p.cube('arme', 'eclat_d', (-4, 26, -.5), (-3, 28, .5), GL, rot=(0, 0, 22.5), pivot=(-3.5, 27, 0))
    return p, 'sculpted_baton_archimage'


def marteau_solaire():
    """Marteau : manche sombre bague d'argent, tete d'argent et d'orchidee frappee d'un soleil d'or, pointe sommitale."""
    p = Project('skin_marteau_solaire', density=4, kind='java', seed=829)
    p.meta['y_corps'] = (0, 32)
    AR = ('metal', 'argent')
    OR = ('metal', 'or')
    PAL = {'a': '#dca534', 'b': '#ffdf6e', 'Y': '#ffe16a', 'o': '#ad781d'}
    p.bone('arme', (0, 0, 0))
    p.cube('arme', 'pommeau', (-1.25, 0, -1.25), (1.25, 2, 1.25), OR, ton=.2)
    p.cube('arme', 'manche', (-.75, 2, -.75), (.75, 21, .75), ('bois', 'bois_sombre'), sens='y', planche=3)
    for i, y in enumerate((4, 9, 14, 19)):
        p.cube('arme', f'bague{i}', (-1, y, -1), (1, y + .75, 1), AR, ton=.3)
    p.cube('arme', 'tete', (-5.5, 21, -2.5), (5.5, 27, 2.5), AR, base=3.2)
    p.cube('arme', 'tete_bande', (-3.5, 20.5, -3), (3.5, 27.5, 3), ('metal', 'orchidee'), base=3.2)
    p.decal('tete_bande', 'north', stamp(['...a..a...', '.a.aaaa.a.', '..abYYba..', 'aabYYYYbaa', 'aabYYYYbaa', '..abYYba..', '.a.aaaa.a.', '...a..a...'], PAL, 2.5, 26))
    p.decal('tete_bande', 'south', stamp(['...a..a...', '.a.aaaa.a.', '..abYYba..', 'aabYYYYbaa', 'aabYYYYbaa', '..abYYba..', '.a.aaaa.a.', '...a..a...'], PAL, 2.5, 26))
    for s, n in ((1, 'g'), (-1, 'd')):
        x0, x1 = sorted((s * 5.5, s * 6.5))
        p.cube('arme', f'face_{n}', (x0, 21.5, -2), (x1, 26.5, 2), OR, ton=.3)
        x2, x3 = sorted((s * 6.5, s * 7))
        p.cube('arme', f'face_lueur_{n}', (x2, 23, -.75), (x3, 25, .75), ('uni', 'lueur_or'), base=4.2)
    p.cube('arme', 'pointe', (-1, 27, -1), (1, 30, 1), OR, ton=.4)
    p.cube('arme', 'pointe_haut', (-.5, 30, -.5), (.5, 32, .5), OR, ton=.6)
    for s, n in ((1, 'g'), (-1, 'd')):
        p.cube('arme', f'rayon_{n}', (s * 1 - .5, 27, -.5), (s * 1 + .5, 29.5, .5), ('metal', 'orchidee'), base=3.6, rot=(0, 0, -s * 45), pivot=(s * 1, 27, 0))
    return p, 'sculpted_marteau_titan'


def faux_infernale():
    """Faux : long manche d'obsidienne bague de pourpre, bulbe ecarlate a joyau violet, volute d'ivoire,
    grande lame courbe d'acier pale au fil d'argent, sillon violet lumineux, barbelures sur le dos, crochet arriere."""
    import math
    sys.path.insert(0, str(HERE / 'modeles'))
    from kit_armes import seg, g
    p = Project('skin_faux_infernale', density=4, kind='java', seed=839)
    p.meta['y_corps'] = (0, 32)
    p.bone('arme', (0, 0, 0))
    OB = ('metal', 'obsidienne')
    RG = ('metal', 'dragon_rouge')
    IV = ('corne', 'ivoire')
    LA = ('metal', 'acier')
    FIL = ('metal', 'argent')
    LV = ('uni', 'lueur_violette')
    # talon, manche, poignee, bagues
    p.cube('arme', 'talon', (-1, 0, -1), (1, 1.5, 1), RG, base=3.4)
    p.cube('arme', 'talon_pointe', (-.5, -1.5, -.5), (.5, 0, .5), RG, base=3.9)
    p.cube('arme', 'manche', (-.75, 1.5, -.75), (.75, 26, .75), OB, base=3.0)
    p.cube('arme', 'poignee', (-1, 4, -1), (1, 9.5, 1), ('cuir', 'cuir_noir'), base=2.6, couture=False)
    for i, y in enumerate((3.5, 9.5, 14, 18.5)):
        p.cube('arme', f'bague{i}', (-1.25, y, -1.25), (1.25, y + .5, 1.25), RG, base=3.5)
    p.cube('arme', 'manche_runes_lueur', (-.5, 15, -1), (.5, 17.5, 1), LV, base=4.2)
    # bulbe ecarlate a joyau violet
    p.cube('arme', 'bulbe', (-1.5, 21.5, -1.5), (1.5, 24, 1.5), RG, base=3.3)
    p.cube('arme', 'bulbe_x', (-1.25, 21.25, -1.25), (1.25, 24.25, 1.25), RG, base=3.6, rot=(0, 45, 0), pivot=(0, 22.75, 0))
    p.cube('arme', 'bulbe_joyau_lueur', (-.5, 22.25, -1.75), (.5, 23.25, 1.75), LV, base=4.4)
    p.cube('arme', 'douille', (-1.25, 25.5, -1), (1.75, 28.5, 1), OB, base=3.4)
    p.cube('arme', 'douille_bague', (-1.5, 25.25, -1.25), (2, 25.75, 1.25), RG, base=3.7)
    # volute d'ivoire enroulee au sommet, cote dos
    vol = [(0, 28.25), (-1.25, 29.75), (-2.75, 30.25), (-3.75, 29.25), (-3.5, 27.75), (-2.5, 27.5)]
    for k, (a, b) in enumerate(zip(vol, vol[1:])):
        seg(p, f'volute{k}', a, b, 1.25 - .1 * k, 1, IV, base=3.2 + .1 * k)
    p.cube('arme', 'volute_coeur_lueur', (-3, 28.25, -.75), (-2.25, 29, .75), LV, base=4.3)
    # crochet arriere
    seg(p, 'crochet', (-1, 26.5), (-3.75, 25), 1, .75, RG, base=3.6)
    seg(p, 'crochet_pointe', (-3.75, 25), (-4.5, 23.75), .5, .5, RG, base=3.9)
    # grande lame courbe : axe, largeurs, fil interieur, sillon lumineux, barbelures du dos
    pts = [(1, 27), (4, 28.25), (7.5, 28.25), (10.75, 27), (13.25, 24.75), (15, 21.75), (15.75, 18.5), (15.75, 16.25)]
    larg = [3.5, 3.5, 3.25, 3, 2.5, 2, 1.25, .5]
    centre = (8, 20)
    for k in range(len(pts) - 1):
        (ax, ay), (bx, by) = pts[k], pts[k + 1]
        L = math.hypot(bx - ax, by - ay)
        ux, uy = (bx - ax) / L, (by - ay) / L
        e = .35                                                    # recouvrement aux jointures
        a, b = (ax - ux * e, ay - uy * e), (bx + ux * e, by + uy * e)
        w = larg[k]
        seg(p, f'lame{k}', a, b, w, .5, LA, base=3.1 + .05 * k)
        nx, ny = -uy, ux                                           # normale vers l'interieur de la courbe
        mx, my = (ax + bx) / 2, (ay + by) / 2
        if (centre[0] - mx) * nx + (centre[1] - my) * ny < 0:
            nx, ny = -nx, -ny
        if w > .75:
            o = w / 2
            seg(p, f'lame_fil{k}', (a[0] + nx * o, a[1] + ny * o), (b[0] + nx * o, b[1] + ny * o), .75, .25, FIL, base=4.0)
        if w >= 2:
            o = -w / 2 + .75
            seg(p, f'lame_sillon_lueur{k}', (ax + nx * o, ay + ny * o), (bx + nx * o, by + ny * o), .5, .75, LV, base=4.2)
        if 1 <= k <= 4:                                            # barbelure sur le dos, vers l'arriere
            o = -w / 2
            q = (mx - nx * o * -1, my - ny * o * -1)
            q = (mx + nx * o, my + ny * o)
            seg(p, f'barbe{k}', q, (q[0] - nx * 1.25 - ux * 1.25, q[1] - ny * 1.25 - uy * 1.25), .5, .5, RG, base=3.8)
    # miroir en x : la lame passe de l'autre cote du manche (tenue en main : lame vers le bas, pas au-dessus de la tete)
    for c in p.cubes:
        c.frm[0], c.to[0] = -c.to[0], -c.frm[0]
        c.pivot = (-c.pivot[0], c.pivot[1], c.pivot[2])
        c.rot = (c.rot[0], -c.rot[1], -c.rot[2])
        c.hide = {{'east': 'west', 'west': 'east'}.get(h, h) for h in c.hide}
    return p, 'sculpted_baton_archimage'


ARMES = {'lame_braise': lame_braise, 'baton_givre': baton_givre, 'marteau_solaire': marteau_solaire, 'faux_infernale': faux_infernale}
sys.path.insert(0, str(HERE / 'modeles'))
from skins_lot2 import TOUS as LOT2  # noqa: E402  (sets devoreur / des coeurs, lame bifide)
ARMES.update(LOT2)


def construire(key, fn):
    p, ref = fn()
    p.resoudre_coplanaires()
    p.pack(min_size=32)
    p.paint(PEINTRES, RAMPS)
    post_process(p)
    tex = ASSETS / f'textures/item/skins/skin_{key}.png'
    tex.parent.mkdir(parents=True, exist_ok=True)
    tex.write_bytes(p.png_bytes())
    base = json.loads((ASSETS / f'models/item/{ref}.json').read_text(encoding='utf-8'))
    try:
        j = vers_json(p, f'mmorpg:item/skins/skin_{key}', base)
    except ValueError:                     # angles libres (faux) : format d'objet 26.x, rotation quelconque
        from construire_armes import vers_json as vers_json_libre
        j = vers_json_libre(p, f'mmorpg:item/skins/skin_{key}', base)
    j['credit'] = 'Aeloria : apparence d\'arme (art/refonte_3d/outils/construire_skins_armes.py)'
    j.pop('render_type', None)
    for e in j['elements']:
        if 'lueur' in e['name']:
            e['light_emission'] = 15
    (ASSETS / f'models/item/skin_{key}.json').write_text(json.dumps(j, ensure_ascii=False, indent=1), encoding='utf-8')
    (ASSETS / f'items/skin_{key}.json').write_text(json.dumps({'model': {'type': 'minecraft:model', 'model': f'mmorpg:item/skin_{key}'}}, indent=2), encoding='utf-8')
    print(f'skin_{key}: {len(p.cubes)} cubes, texture {p.res}, coplanaires {p.coplanar_overlaps()[:4]}')


if __name__ == '__main__':
    choix = sys.argv[1:] or list(ARMES)
    for k in choix:
        construire(k, ARMES[k])
