"""Outils communs aux constructions de biome : clôtures raccordées, arcs, cercles, squelettes, enregistrement du repère."""
import math
import numpy as np
from architecture import Local, sign, lamp, crystal, tower, THEMES
from world import REGIONS

DIRS = {'north': (0, -1), 'south': (0, 1), 'east': (1, 0), 'west': (-1, 0)}

def fence_state(block, links, wall=False):
    """Clôture / muret / vitre fine avec les raccords explicites : les blocs posés par l'import n'ont pas de mise à jour de voisinage."""
    if wall:
        d = {k: ('low' if k in links else 'none') for k in DIRS}
        return block + '[' + ','.join(f'{k}={v}' for k, v in d.items()) + (',up=true' if len(links) != 2 or links in ({'north', 'east'}, {'north', 'west'}, {'south', 'east'}, {'south', 'west'}) else ',up=false') + ']'
    d = {k: ('true' if k in links else 'false') for k in DIRS}
    return block + '[' + ','.join(f'{k}={v}' for k, v in d.items()) + ']'

def rail_line(w, block, x1, z1, x2, z2, y, wall=False, gaps=()):
    """Clôture droite alignée sur un axe, de (x1,z1) à (x2,z2), raccords compris ; `gaps` = positions laissées libres (portail)."""
    if x1 == x2:
        for z in range(min(z1, z2), max(z1, z2) + 1):
            if z in gaps: continue
            links = set()
            if z > min(z1, z2) and (z - 1) not in gaps: links.add('north')
            if z < max(z1, z2) and (z + 1) not in gaps: links.add('south')
            w.put(x1, y, z, fence_state(block, links, wall))
    else:
        for x in range(min(x1, x2), max(x1, x2) + 1):
            if x in gaps: continue
            links = set()
            if x > min(x1, x2) and (x - 1) not in gaps: links.add('west')
            if x < max(x1, x2) and (x + 1) not in gaps: links.add('east')
            w.put(x, y, z1, fence_state(block, links, wall))

def ring(w, x, y, z, r, block, count=None, h=1, step=1):
    """Pose `block` sur un cercle (colonne de hauteur h)."""
    n = count or max(8, int(math.tau * r / step))
    for i in range(n):
        a = i * math.tau / n
        w.box(x + round(r * math.cos(a)), y, z + round(r * math.sin(a)), x + round(r * math.cos(a)), y + h - 1, z + round(r * math.sin(a)), block)

def arch(w, cx, y, cz, half, h, thick, block, axis='x', depth=1):
    """Arche en demi-ellipse dans le plan (axis) : base à y, sommet à y+h, demi-largeur `half`."""
    for i in range(-half, half + 1):
        top = round(h * math.sqrt(max(0, 1 - (i / half) ** 2)))
        for t in range(thick):
            for d in range(depth):
                if axis == 'x': w.box(cx + i, y + max(0, top - t), cz + d, cx + i, y + top, cz + d, block)
                else: w.box(cx + d, y + max(0, top - t), cz + i, cx + d, y + top, cz + i, block)

def clear_air(w, x1, y1, z1, x2, y2, z2):
    w.box(x1, y1, z1, x2, y2, z2, 'air')

def bones(w, loc, a, b, r=1, block='bone_block'):
    """Os : segment épais entre deux points locaux (os long, côte, vertèbre)."""
    loc.line(a, b, block, r)

def finish(w, st, name_lines, sx=0, sz=None, kind=None, rot=0, y=None):
    """Panneau d'entrée + repère (poi) du site, au bord sud de son socle."""
    yy = w.site_y[st['id']] if y is None else y
    sz = st['r'] + 2 if sz is None else sz
    sign(w, st['x'] + sx, yy + 1, st['z'] + sz, name_lines, rot)
    w.poi(st['name'], kind or st['kind'], st['x'], st['z'], yy + 1, REGIONS[st['rid']], site=st['id'], radius=st['r'])
