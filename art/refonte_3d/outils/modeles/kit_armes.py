#!/usr/bin/env python3
"""Armes detaillees (modeles d'objet Java, models/item/sculpted_<id>.json) : epees (Guerrier), batons (Mage), arcs (Archer), masses et marteaux (Tank).

Repere du Project : arme debout le long de y (0 = pommeau / talon, ~31 = pointe), plat dans le plan x-y, centree sur x = 0 et z = 0
(le JSON ajoute 8 a x et z). La main tient l'arme entre y 2 et 8, comme les anciens modeles : leurs reglages d'affichage sont conserves.
Arcs : meme cadrage que les anciens (bouts en bas-gauche / haut-droite, poignee vers le haut-gauche, corde en bas-droite) ;
arc(c, tirage) donne aussi les trois etats tendus (corde tiree et fleche encochee).
Les cubes dont le nom contient « lueur » emettent de la lumiere (light_emission 15)."""
import math

from aeloria3d import Project
from kit import CF, CR
from materiaux import stamp
from kit_panoplie import grille, texte, anneau, etoile, runes
from kit_mage import croissant
from armure_paladin_solaire import aile

B = 'arme'
R2 = math.sqrt(.5)


def g(v):
    return round(v * 4) / 4


def projet(name, seed, description=''):
    p = Project(name, density=4, kind='java', seed=seed, description=description)
    p.meta['y_corps'] = (0, 32)
    p.bone(B, (0, 0, 0))
    return p


def boite(p, name, frm, to, mat, **o):
    return p.cube(B, name, tuple(g(v) for v in frm), tuple(g(v) for v in to), mat, **o)


def paire(p, name, frm, to, mat, **o):
    return p.sym(B, name, tuple(g(v) for v in frm), tuple(g(v) for v in to), mat, **o)


def seg(p, name, a, b, w, d, mat, z=0.0, sym=False, **o):
    """Troncon de a vers b (points du plan x-y), largeur w dans le plan, epaisseur d en z : cube allonge en y tourne autour de z."""
    (ax, ay), (bx, by) = a, b
    cx, cy = (ax + bx) / 2, (ay + by) / 2
    L = math.hypot(bx - ax, by - ay)
    ang = math.degrees(math.atan2(-(bx - ax), by - ay))
    if ang > 90:
        ang -= 180
    if ang <= -90:
        ang += 180
    fr = [g(cx - w / 2), g(cy - L / 2), g(z - d / 2)]
    to = [g(cx + w / 2), g(cy + L / 2), g(z + d / 2)]
    for i in range(3):
        if to[i] - fr[i] < .25:
            to[i] = fr[i] + .25
    rot = None
    piv = None
    if abs(ang) > .01:
        rot = (0, 0, round(ang, 3))
        piv = ((fr[0] + to[0]) / 2, (fr[1] + to[1]) / 2, z)
    if sym:
        return p.sym(B, name, tuple(fr), tuple(to), mat, rot=rot, pivot=piv, **o)
    return p.cube(B, name, tuple(fr), tuple(to), mat, rot=rot, pivot=piv, **o)


def embleme(p, cube, face, rows, pal, cx, cy):
    w, h = max(len(r) for r in rows) / p.density, len(rows) / p.density
    along = {'north': cx + w / 2, 'south': cx - w / 2, 'east': cx + w / 2, 'west': cx - w / 2}[face]
    p.decal(cube, face, stamp(rows, pal, along, cy + h / 2))


def deux_faces(p, cube, rows, pal, cx, cy):
    embleme(p, cube, 'north', rows, pal, cx, cy)
    embleme(p, cube, 'south', rows, pal, cx, cy)


# ---------------------------------------------------------------------- masques
def flamme_masque(w, h, langues=((.5, 1.0, .22), (.24, .66, .16), (.78, .72, .16), (.37, .5, .1), (.64, .55, .1))):
    g_ = grille(w, h)
    for x in range(w):
        u = (x + .5) / w
        top = 0
        for p_, hh, la in langues:
            k = 1 - ((u - p_) / la) ** 2
            if k > 0:
                top = max(top, hh * k ** .6)
        for y in range(h):
            v = 1 - (y + .5) / h                  # 0 en bas, 1 en haut
            base = .28 * (1 - (2 * u - 1) ** 2) ** .5
            if v <= top and (v >= .0 and (v > .12 or base > .12 - v)):
                g_[y][x] = '#'
    return texte(g_)


def eclair_masque(w, h, epais=1.6):
    g_ = grille(w, h)
    pts = [(.55, 0), (.25, .38), (.6, .45), (.3, .8), (.7, .52), (.4, .45), (.75, 0)]
    pts = [(.62, 0), (.3, .42), (.58, .46), (.36, 1.0), (.74, .5), (.48, .46), (.82, 0)]
    for y in range(h):
        for x in range(w):
            px, py = (x + .5) / w, (y + .5) / h
            for (ax, ay), (bx, by) in zip(pts, pts[1:]):
                dx, dy = bx - ax, by - ay
                t = max(0, min(1, ((px - ax) * dx + (py - ay) * dy) / (dx * dx + dy * dy)))
                if math.hypot((px - ax - t * dx) * w, (py - ay - t * dy) * h) <= epais:
                    g_[y][x] = '#'
    return texte(g_)


def feuille_masque(w, h):
    g_ = grille(w, h)
    for y in range(h):
        t = 1 - (y + .5) / h
        half = (math.sin(math.pi * t) ** .75) * (w / 2)
        for x in range(w):
            if abs(x + .5 - w / 2) <= half:
                g_[y][x] = '#'
    return texte(g_)


def plume_masque(w, h):
    """Plume verticale : tuyau en bas, vexille en amande, pointe en haut."""
    g_ = grille(w, h)
    for y in range(h):
        t = 1 - (y + .5) / h
        half = .5 if t < .15 else (w / 2) * (math.sin(math.pi * (t - .15) / .85) ** .6)
        for x in range(w):
            if abs(x + .5 - w / 2) <= max(.5, half):
                g_[y][x] = '#'
    return texte(g_)


# ====================================================================== poignees communes
def poignee(p, c, y0=1.75, y1=8, larg=1.5):
    """Fusee gainee de cuir (ou de corde), bagues de metal."""
    K, G = c.get('K', ('cuir', 'cuir')), c['G']
    p.cube(B, 'fusee', (-larg / 2, y0, -larg / 2), (larg / 2, y1, larg / 2), K, base=2.6, couture=False)
    n = c.get('bagues', 3)
    if n:
        pas = (y1 - y0) / (n + 1)
        for i in range(n):
            y = g(y0 + pas * (i + 1) - .25)
            p.cube(B, f'bague{i}', (-larg / 2 - .25, y, -larg / 2 - .25), (larg / 2 + .25, y + .5, larg / 2 + .25), G, base=3.4)


def pommeau(p, c, y1=1.75):
    G, L = c['G'], c.get('L')
    f = c.get('pommeau', 'disque')
    if f == 'disque':
        p.cube(B, 'pommeau', (-1.25, 0, -1), (1.25, y1, 1), G, base=3.3)
        p.cube(B, 'pommeau_bouton', (-.5, -.5, -.5), (.5, 0, .5), G, base=3.8)
    elif f == 'joyau':
        p.cube(B, 'pommeau', (-1.25, 0, -1.25), (1.25, y1, 1.25), G, base=3.3)
        n = 'pommeau_lueur' if L else 'pommeau_gemme'
        p.cube(B, n, (-.75, .25, -1.5), (.75, 1.5, 1.5), L or ('cristal', c.get('gemme', 'saphir')), base=4.2)
        p.cube(B, 'pommeau_bouton', (-.5, -.75, -.5), (.5, 0, .5), G, base=3.8)
    elif f == 'pointe':
        p.cube(B, 'pommeau', (-1, .75, -1), (1, y1, 1), G, base=3.3)
        p.cube(B, 'pommeau_pointe', (-.5, -1, -.5), (.5, .75, .5), G, base=3.9)
    elif f == 'crane':
        p.cube(B, 'pommeau', (-1.25, -.5, -1.25), (1.25, y1, 1.25), ('os', 'os'), base=3.4)
        p.decal('pommeau', 'north', stamp(['k.k', '...', '.k.'], {'k': '#120b08'}, .75, 1.25))
        p.decal('pommeau', 'south', stamp(['k.k', '...', '.k.'], {'k': '#120b08'}, -.75, 1.25))
        if L:
            p.cube(B, 'pommeau_yeux_lueur', (-.75, .75, -1.5), (.75, 1.25, 1.5), L, base=4.3)
    elif f == 'anneau':
        p.cube(B, 'pommeau', (-1, .75, -.75), (1, y1, .75), G, base=3.3)
        for i, (a, b) in enumerate((((-1.25, -1.25), (-.75, .75)), ((.75, -1.25), (1.25, .75)), ((-1.25, -1.75), (1.25, -1.25)))):
            p.cube(B, f'pommeau_anneau{i}', (a[0], a[1], -.25), (b[0], b[1], .25), G, base=3.6)


# ====================================================================== epees (Guerrier)
def epee(name, seed, desc, c):
    p = projet(name, seed, desc)
    A, F, G, L = c['A'], c.get('F', c['A']), c['G'], c.get('L')
    pal = c['pal']
    yg = c.get('fusee_haut', 7.5)
    pommeau(p, c)
    poignee(p, c, 1.75, yg)
    # garde
    gh = c.get('garde_h', 1.25)
    y0 = yg + gh                                     # base de la lame
    gw = c.get('garde_l', 7)
    gs = c.get('garde', 'droite')
    Gd = c.get('Gd', G)
    p.cube(B, 'garde', (-gw / 2, yg, -.75), (gw / 2, y0, .75), Gd, base=3.4)
    if gs in ('droite', 'courbe', 'ailes', 'dragon', 'croix', 'crocs'):
        ang = {'droite': 0, 'courbe': 30, 'ailes': 0, 'dragon': -25, 'croix': 0, 'crocs': -35}[gs]
        ex = c.get('quillon', 2)
        seg(p, 'quillon', (gw / 2 - .25, yg + gh / 2), (gw / 2 - .25 + ex * math.cos(math.radians(ang)), yg + gh / 2 + ex * math.sin(math.radians(ang))), gh * .8,
            1.25, Gd, sym=True, base=3.6)
        tip = (gw / 2 - .25 + ex * math.cos(math.radians(ang)), yg + gh / 2 + ex * math.sin(math.radians(ang)))
        p.sym(B, 'quillon_bout', (g(tip[0]) - .5, g(tip[1]) - .5, -.75), (g(tip[0]) + .5, g(tip[1]) + .5, .75), G, base=3.9)
    if gs == 'ailes':
        p.sym(B, 'garde_aile', (1, yg - 1, -.25), (gw / 2 + 2.5, yg + 5, .25), ('plan', c.get('aile', 'or')), base=4.0, masque=aile(24, 24), fil=1, no_ao=True, **CF)
    if gs == 'dragon':
        Mc = c.get('corne', ('corne', 'dragon_or'))
        for i, (x, h, a) in enumerate(((1.75, 2.5, -15), (gw / 2 - .5, 3, -35))):
            seg(p, f'garde_griffe{i}', (x, y0), (x + h * math.sin(math.radians(-a)), y0 + h * math.cos(math.radians(a))), .75, .75, Mc, sym=True, base=3.2, anneaux=5)
    if gs == 'crocs':
        for i, x in enumerate((1.25, 2.5)):
            seg(p, f'garde_croc{i}', (x, y0), (x + .75, y0 + 2.25 - .5 * i), .75, .75, c.get('corne', ('os', 'os')), sym=True, base=3.6)
    # ecusson au centre de la garde
    ec = c.get('ecusson', True)
    if ec:
        p.cube(B, 'ecusson', (-1.25, yg - .5, -1), (1.25, y0 + 1.25, 1), Gd, base=3.6)
        n = 'ecusson_lueur' if L else 'ecusson_gemme'
        p.cube(B, n, (-.5, yg + .25, -1.25), (.5, y0 + .5, 1.25), L or ('cristal', c.get('gemme', 'rouge')), base=4.2)
    # lame
    yt = c.get('pointe', 30.5)
    lw = c.get('lame_l', 3)
    prof = c.get('profil', 'droite')
    corps = yt - y0 - 2.75                          # longueur avant la pointe
    n = c.get('sections', 4)
    larg = []
    for i in range(n):
        t = i / max(1, n - 1)
        if prof == 'large':                          # glaive : la lame s'evase puis se resserre
            w = lw * (1 + .25 * math.sin(math.pi * t * .9))
        elif prof == 'effilee':
            w = lw * (1 - .35 * t)
        elif prof == 'couperet':
            w = lw * (.85 + .35 * t)
        else:
            w = lw * (1 - .12 * t)
        larg.append(max(1, round(w * 2) / 2))
    hs = corps / n
    gorge = c.get('gorge', True)
    gl = c.get('gorge_lueur')
    for i, w in enumerate(larg):
        ya, yb = g(y0 + i * hs), g(y0 + (i + 1) * hs)
        if gl and i < n - 1:
            fw = .5 if w < 2.5 else 1
            paire(p, f'lame{i}', (fw / 2, ya, -.5), (w / 2 - .25, yb, .5), A, base=3.3)
            p.cube(B, f'gorge{i}_lueur', (-fw / 2, ya, -.25), (fw / 2, yb, .25), gl, base=3.8)
        else:
            p.cube(B, f'lame{i}', (-(w / 2 - .25), ya, -.5), (w / 2 - .25, yb, .5), A, base=3.3)
            if gorge and i < n - 1 and w >= 2:
                deux_faces(p, f'lame{i}', ['5' + '21' * (1 if w < 3 else 2) + '5' for k in range(int((yb - ya) * 4))], pal, 0, (ya + yb) / 2)
        paire(p, f'fil{i}', (w / 2 - .25, ya, -.25), (w / 2, yb, .25), F, base=4.0)
        if prof == 'dentelee' and i < n - 1:
            for k in range(2):
                yy = g(ya + (k + .5) * (yb - ya) / 2)
                paire(p, f'dent{i}_{k}', (w / 2, yy - .25, -.25), (w / 2 + .75, yy + .5, .25), F, base=3.8)
        if prof == 'flamboyante' and i < n - 1:
            paire(p, f'onde{i}', (w / 2 - .25, g((ya + yb) / 2) - .5, -.25), (w / 2 + .5, g((ya + yb) / 2) + .5, .25), F, base=3.9)
    # pointe en losange (carre tourne de 45 degres) : elle prolonge exactement la largeur de la derniere section
    w = larg[-1]
    yb = g(y0 + n * hs)
    if prof == 'couperet':                            # couperet : pointe coupee en biais
        p.cube(B, 'pointe', (-(w / 2 - .25), yb, -.5), (w / 2 - .25, g(yb + w * .6), .5), A, base=3.5, rot=(0, 0, -30), pivot=(w / 2 - .25, yb, 0))
        p.cube(B, 'pointe_fil', (w / 2 - .5, yb, -.25), (w / 2, g(yb + w * .4), .25), F, base=4.0)
    else:
        cote = max(1.0, round((w / math.sqrt(2)) * 2) / 2)
        p.cube(B, 'pointe', (-cote / 2, yb - cote / 2, -.5), (cote / 2, yb + cote / 2, .5), A, base=3.6, rot=(0, 0, 45), pivot=(0, yb, 0))
        cf = max(.5, round(cote * .55 * 2) / 2)
        yc = g(yb + cote * .4)
        p.cube(B, 'pointe_fil', (-cf / 2, yc - cf / 2, -.25), (cf / 2, yc + cf / 2, .25), F, base=4.1, rot=(0, 0, 45), pivot=(0, yc, 0))
    # talon de lame : plaque ornee a la base, embleme
    if c.get('talon'):
        Tm = c.get('talon_mat', G)
        p.cube(B, 'talon', (-(larg[0] / 2 + .25), y0, -.75), (larg[0] / 2 + .25, g(y0 + 2), .75), Tm, base=3.5)
        if c.get('emb_talon'):
            deux_faces(p, 'talon', c['emb_talon'], pal, 0, y0 + 1)
    # pics sur le dos de la lame (lames demoniaques)
    if c.get('pics'):
        for i in range(n - 1):
            ya = g(y0 + (i + .6) * hs)
            seg(p, f'pic{i}', (larg[i] / 2 - .25, ya), (larg[i] / 2 + 1, ya + 1.25), .5, .5, F, sym=True, base=3.8)
    if c.get('extra'):
        c['extra'](p, dict(y0=y0, yt=yt, larg=larg, hs=hs))
    return p


# ====================================================================== batons (Mage)
def baton(name, seed, desc, c):
    p = projet(name, seed, desc)
    W, G, L = c['W'], c['G'], c.get('L')
    pal = c['pal']
    yh = c.get('hampe_haut', 22)
    p.cube(B, 'talon', (-1, 0, -1), (1, 1.5, 1), G, base=3.4)
    p.cube(B, 'talon_pointe', (-.5, -1, -.5), (.5, 0, .5), G, base=3.8)
    p.cube(B, 'hampe', (-.75, 1.5, -.75), (.75, yh, .75), W, base=3.0)
    K = c.get('K', ('cuir', 'cuir'))
    p.cube(B, 'gaine', (-1, 3.5, -1), (1, 8.5, 1), K, base=2.6, couture=False)
    for i, y in enumerate((3.25, 8.5)):
        p.cube(B, f'gaine_bague{i}', (-1.25, y, -1.25), (1.25, y + .5, 1.25), G, base=3.5)
    for i, y in enumerate(c.get('bagues', (12, 16.5))):
        p.cube(B, f'bague{i}', (-1, y, -1), (1, y + .75, 1), G, base=3.4)
    if c.get('runes_hampe') and L:
        p.cube(B, 'hampe_runes_lueur', (-.5, 9.5, -1), (.5, 11.75, 1), L, base=3.6)
    p.cube(B, 'collet', (-1.5, yh, -1.5), (1.5, yh + 1, 1.5), G, base=3.5)
    tete = c['tete']
    tete(p, c, yh + 1)
    if c.get('extra'):
        c['extra'](p, yh + 1)
    return p


def tete_cristal(p, c, y, h=5, cr=None, griffes=4, large=1.25):
    """Cristal tenu par des griffes recourbees ; un coeur lumineux."""
    G, L = c['G'], c.get('L')
    cr = cr or c.get('cristal', 'saphir')
    for i in range(griffes):
        a = i * 2 * math.pi / griffes + math.pi / 4
        dx, dz = math.cos(a), math.sin(a)
        x0, z0 = g(dx * 1.25), g(dz * 1.25)
        x1, z1 = g(dx * 2), g(dz * 2)
        p.cube(B, f'griffe{i}', (min(x0, x1) - .25, y, min(z0, z1) - .25), (max(x0, x1) + .25, y + 1.5, max(z0, z1) + .25), G, base=3.5)
        p.cube(B, f'griffe_haut{i}', (x1 - .25, y + 1.5, z1 - .25), (x1 + .25, y + h - .5, z1 + .25), G, base=3.8,
               rot=(0, 0, -dx * 12) if abs(dx) > .1 else None, pivot=(x1, y + 1.5, z1) if abs(dx) > .1 else None)
    p.cube(B, 'cristal', (-large, y + .5, -large), (large, y + h, large), ('cristal', cr), base=2.8, rot=(0, 45, 0), pivot=(0, y, 0))
    lp = g(large / 2)
    p.cube(B, 'cristal_pointe', (-lp, y + h, -lp), (lp, y + h + 1.5, lp), ('cristal', cr), base=3.4, rot=(0, 45, 0), pivot=(0, y, 0))
    if L:
        p.cube(B, 'cristal_coeur_lueur', (-.5, y + 1.25, -1.5), (.5, y + h - .75, 1.5), L, base=4.2)


def tete_orbe(p, c, y, r=3.5, orbe=None):
    """Anneau de metal (plan decoupe) autour d'un orbe lumineux, pointes en croix."""
    G, L = c['G'], c.get('L')
    cy = y + r + .5
    p.cube(B, 'anneau', (-r - .5, y, -.25), (r + .5, y + 2 * r + 1, .25), ('plan', c.get('anneau', 'or')), base=3.8, masque=anneau(32, 32, 1, .78), fil=0,
           no_ao=True, **CF)
    p.cube(B, 'anneau_z', (-.25, y, -r - .5), (.25, y + 2 * r + 1, r + .5), ('plan', c.get('anneau', 'or')), base=3.6, masque=anneau(32, 32, 1, .78), no_ao=True, **CR)
    o = orbe or c.get('orbe', L)
    p.cube(B, 'orbe_lueur' if L else 'orbe', (-1.25, cy - 1.25, -1.25), (1.25, cy + 1.25, 1.25), o or ('cristal', 'saphir'), base=4.0)
    p.cube(B, 'cime', (-.5, y + 2 * r + .75, -.5), (.5, y + 2 * r + 2.25, .5), G, base=3.9)


def tete_croissant(p, c, y):
    G, L = c['G'], c.get('L')
    p.cube(B, 'croissant', (-4, y - .5, -.25), (4, y + 7.5, .25), ('plan', c.get('lune', 'argent')), base=3.8, masque=croissant(32, .28, '#'), no_ao=True, **CF)
    p.cube(B, 'perle_lueur' if L else 'perle', (-1, y + 2.5, -1), (1, y + 4.5, 1), L or ('cristal', 'saphir'), base=4.2)


def tete_flamme(p, c, y, h=8, w=6):
    """Brasero de metal et langues de feu lumineuses (deux plans croises)."""
    G, L = c['G'], c.get('L') or ('uni', 'lueur_rouge')
    p.cube(B, 'brasero', (-1.75, y, -1.75), (1.75, y + 1.5, 1.75), G, base=3.4)
    p.cube(B, 'brasero_bord', (-2.25, y + 1.5, -2.25), (2.25, y + 2, 2.25), G, base=3.8)
    paire(p, 'brasero_dent', (1.75, y + 2, -.5), (2.25, y + 3, .5), G, base=3.9)
    m = flamme_masque(int(w * 4), int(h * 4))
    fl = c.get('flamme', 'lueur_or')
    p.cube(B, 'flamme_lueur', (-w / 2, y + 1.5, -.25), (w / 2, y + 1.5 + h, .25), ('plan', fl), base=3.8, masque=m, no_ao=True, **CF)
    p.cube(B, 'flamme_z_lueur', (-.25, y + 1.5, -w / 2 + .5), (.25, y + h, w / 2 - .5), ('plan', fl), base=3.6, masque=flamme_masque(int(w * 4) - 4, int(h * 4) - 6), no_ao=True,
           **CR)
    p.cube(B, 'flamme_coeur_lueur', (-.75, y + 2, -.75), (.75, y + 4.5, .75), ('uni', c.get('coeur', 'lueur_or')), base=4.4)


def tete_foudre(p, c, y):
    """Fourche de metal a trois dents et eclair lumineux."""
    G, L = c['G'], c.get('L') or ('uni', 'lueur_bleue')
    p.cube(B, 'fourche', (-3, y, -.5), (3, y + 1, .5), G, base=3.5)
    paire(p, 'dent', (2.25, y + 1, -.5), (3, y + 5, .5), G, base=3.6)
    paire(p, 'dent_pointe', (2.5, y + 5, -.25), (3, y + 6, .25), G, base=4.0)
    p.cube(B, 'dent_centre', (-.5, y + 1, -.5), (.5, y + 3, .5), G, base=3.6)
    p.cube(B, 'eclair_lueur', (-2, y + 1.5, -.25), (2, y + 9, .25), ('plan', c.get('eclair', 'lueur_bleue')), base=4.0, masque=eclair_masque(16, 30), no_ao=True, **CF)
    p.cube(B, 'orbe_lueur', (-.75, y + 3, -.75), (.75, y + 4.5, .75), L, base=4.3)


def tete_branches(p, c, y):
    """Bois de saule : branches tordues qui enserrent une pierre, feuilles."""
    W, L = c['W'], c.get('L')
    pts = [((0, y - .5), (-1.75, y + 2.5)), ((-1.75, y + 2.5), (-1.25, y + 5.5)), ((0, y - .5), (1.75, y + 2.75)), ((1.75, y + 2.75), (1, y + 5.75)),
           ((-1.25, y + 5.5), (0, y + 6.75)), ((1, y + 5.75), (0, y + 6.75))]
    for i, (a, b) in enumerate(pts):
        seg(p, f'branche{i}', a, b, .75, .75, W, base=3.2)
    p.cube(B, 'pierre_lueur' if L else 'pierre', (-.75, y + 2.75, -.75), (.75, y + 4.25, .75), L or ('cristal', c.get('cristal', 'turquoise')), base=4.1)
    for i, (x, yy, rz) in enumerate(((-2.25, y + 1, 30), (2.25, y + 1.75, -30), (-1.75, y + 5, 45), (1.75, y + 5.25, -40))):
        p.cube(B, f'feuille{i}', (x - .75, yy, -.25), (x + .75, yy + 2.25, .25), ('plan', c.get('feuille', 'feuillage')), base=3.4, masque=feuille_masque(6, 9),
               no_ao=True, rot=(0, 0, rz), pivot=(x, yy, 0), **CF)


def tete_serpent(p, c, y):
    """Serpent d'ombre enroule autour du sommet, gueule ouverte sur un orbe tenu par des griffes."""
    G, L = c['G'], c.get('L')
    S = c.get('ecailles', ('ecailles', 'nuit_violet'))
    pts = [(1.75, y - 5), (-1.75, y - 3), (1.75, y - .75), (-1.75, y + 1.5), (1, y + 4)]
    for i, (a, b) in enumerate(zip(pts, pts[1:])):
        seg(p, f'serpent{i}', a, b, 1.25, 1.5, S, base=3.0, l=2, h=2)
    p.cube(B, 'serpent_cou', (-.25, y + 3.5, -.75), (1.75, y + 4.75, .75), S, base=3.1, l=2, h=2)
    p.cube(B, 'serpent_tete', (-.5, y + 4.5, -1.25), (3, y + 6.25, 1.25), S, base=3.4, l=2, h=2)
    p.cube(B, 'serpent_machoire', (0, y + 3.75, -1), (3, y + 4.5, 1), S, base=2.8, l=2, h=2)
    paire(p, 'serpent_crochet', (.5, y + 3.75, -.25), (.75, y + 4.5, .25), ('os', 'os'), base=4.0)
    p.cube(B, 'serpent_yeux_lueur' if L else 'serpent_yeux', (1.75, y + 5.5, -1.5), (2.25, y + 6, 1.5), L or ('uni', 'venin'), base=4.4)
    paire(p, 'serpent_corne', (.25, y + 6, -.25), (.75, y + 7.25, .25), G, base=3.9)
    for i, (x, z) in enumerate(((-1.75, 0), (0, -1.75), (0, 1.75))):
        p.cube(B, f'serre{i}', (x - .25, y + 6.25, z - .25), (x + .25, y + 8.25, z + .25), G, base=3.8)
    p.cube(B, 'orbe_lueur' if L else 'orbe', (-1.25, y + 7, -1.25), (1.25, y + 9.5, 1.25), L or ('cristal', 'amethyste'), base=4.0)


def tete_ailes(p, c, y, plume=False):
    """Ailes deployees (plans) autour d'un joyau : phenix ou archimage."""
    G, L = c['G'], c.get('L')
    rp = c.get('aile', 'or')
    p.sym(B, 'aile', (.75, y - 1, -.25), (6.75, y + 6, .25), ('plan', rp), base=3.9, masque=aile(24, 28), fil=1, no_ao=True, **CF)
    p.sym(B, 'aile_lueur' if (L and plume) else 'aile2', (.75, y - 2, -.5), (4.75, y + 3, -.25), ('plan', c.get('aile2', rp)), base=3.5, masque=aile(16, 20),
          no_ao=True, **CF)


def tete_anneaux(p, c, y):
    """Deux anneaux en orbite (inclines) autour d'un cristal : baton arcanique."""
    G, L = c['G'], c.get('L')
    tete_cristal(p, c, y, h=5, griffes=4)
    m = anneau(32, 32, 1, .82)
    p.cube(B, 'orbite', (-4, y - .5, -.25), (4, y + 7.5, .25), ('plan', c.get('anneau', 'or')), base=3.8, masque=m, no_ao=True, rot=(0, 0, 30), pivot=(0, y + 3.5, 0), **CF)
    p.cube(B, 'orbite2', (-.25, y - .5, -4), (.25, y + 7.5, 4), ('plan', c.get('anneau', 'or')), base=3.6, masque=m, no_ao=True, rot=(-30, 0, 0), pivot=(0, y + 3.5, 0), **CR)


# ====================================================================== masses et marteaux (Tank)
def marteau(name, seed, desc, c):
    p = projet(name, seed, desc)
    W, G, L = c['W'], c['G'], c.get('L')
    yh = c.get('hampe_haut', 18)
    pommeau(p, {**c, 'pommeau': c.get('pommeau', 'disque')})
    p.cube(B, 'hampe', (-.75, 1.75, -.75), (.75, yh, .75), W, base=3.0)
    poignee(p, c, 2.25, 9, 2)
    for i, y in enumerate(c.get('bagues_hampe', (12.5,))):
        p.cube(B, f'hampe_bague{i}', (-1, y, -1), (1, y + .75, 1), G, base=3.4)
    if c.get('langes', True):                          # attelles de metal le long du haut de la hampe
        paire(p, 'attelle', (.75, yh - 4.5, -.5), (1, yh, .5), G, base=3.6)
    p.cube(B, 'collet', (-1.25, yh - .5, -1.25), (1.25, yh + .5, 1.25), G, base=3.6)
    c['tete'](p, c, yh + .5)
    if c.get('extra'):
        c['extra'](p, yh + .5)
    return p


def tete_ailettes(p, c, y, h=6, r=2.75, diag=True):
    """Masse d'armes a ailettes : noyau et huit lames rayonnantes."""
    P, G, L = c['P'], c['G'], c.get('L')
    p.cube(B, 'noyau', (-1.25, y, -1.25), (1.25, y + h, 1.25), G, base=3.2)
    paire(p, 'ailette', (1.25, y + .5, -.25), (r, y + h - .5, .25), P, base=3.6)
    p.cube(B, 'ailette_av', (-.25, y + .5, -r), (.25, y + h - .5, -1.25), P, base=3.5)
    p.cube(B, 'ailette_ar', (-.25, y + .5, 1.25), (.25, y + h - .5, r), P, base=3.3)
    if diag:
        for i, ang in enumerate((45, -45)):
            p.cube(B, f'ailette_diag{i}', (1.25, y + 1, -.25), (r - .25, y + h - 1, .25), P, base=3.4, rot=(0, ang, 0), pivot=(0, y, 0))
            p.cube(B, f'ailette_diag{i}b', (-r + .25, y + 1, -.25), (-1.25, y + h - 1, .25), P, base=3.4, rot=(0, ang, 0), pivot=(0, y, 0))
    p.cube(B, 'chapeau', (-1, y + h, -1), (1, y + h + .75, 1), G, base=3.8)
    p.cube(B, 'chapeau_pointe', (-.5, y + h + .75, -.5), (.5, y + h + 2, .5), G, base=4.0)
    if L:
        p.cube(B, 'noyau_lueur', (-1.5, y + h / 2 - .75, -1.5), (1.5, y + h / 2 + .75, 1.5), L, base=4.2)


def tete_cloutee(p, c, y, r=2):
    """Boule de fer cloutee : noyau, clous sur quatre faces et au sommet."""
    P, G, L = c['P'], c['G'], c.get('L')
    p.cube(B, 'boule', (-r, y, -r), (r, y + 2 * r, r), P, base=3.2)
    p.cube(B, 'boule_bande', (-r - .25, y + r - .5, -r - .25), (r + .25, y + r + .5, r + .25), G, base=3.5)
    cy = y + r
    for i, (a, b) in enumerate((((r, cy - .5, -.5), (r + 1.25, cy + .5, .5)), ((-.5, cy - .5, -r - 1.25), (.5, cy + .5, -r)), ((-.5, cy - .5, r), (.5, cy + .5, r + 1.25)))):
        p.cube(B, f'clou{i}', a, b, c.get('clous', G), base=3.9)
    p.cube(B, 'clou_g', (-r - 1.25, cy - .5, -.5), (-r, cy + .5, .5), c.get('clous', G), base=3.9)
    for i, (x, z) in enumerate(((-1, -1), (1, -1), (-1, 1), (1, 1))):
        p.cube(B, f'clou_haut{i}', (x - .25, y + 2 * r, z - .25), (x + .25, y + 2 * r + .75, z + .25), c.get('clous', G), base=3.9)
    p.cube(B, 'pointe', (-.5, y + 2 * r, -.5), (.5, y + 2 * r + 1.75, .5), c.get('clous', G), base=4.0)


def tete_bloc(p, c, y, l=8, h=4.5, e=3.5, nom='masse'):
    """Tete de marteau : bloc, faces de frappe renforcees, bandes, embleme sur les flancs."""
    P, S, G, L = c['P'], c.get('S', c['P']), c['G'], c.get('L')
    pal = c['pal']
    p.cube(B, nom, (-l / 2, y, -e / 2), (l / 2, y + h, e / 2), P, base=3.3)
    paire(p, nom + '_face', (l / 2, y - .25, -e / 2 - .25), (l / 2 + .75, y + h + .25, e / 2 + .25), S, base=3.7)
    paire(p, nom + '_bande', (l / 2 - 1.5, y - .25, -e / 2 - .25), (l / 2 - 1, y + h + .25, e / 2 + .25), G, base=3.6)
    if c.get('emb'):
        deux_faces(p, nom, c['emb'], pal, 0, y + h / 2)
    if L and c.get('faces_lueur'):
        paire(p, nom + '_face_lueur', (l / 2 + .75, y + h / 2 - .75, -.75), (l / 2 + 1, y + h / 2 + .75, .75), L, base=4.4)


# ====================================================================== arcs (Archer)
C0 = (-.4, 8.2)
D_ = (R2, R2)            # le long de l'arc (bout bas-gauche -> bout haut-droit)
N_ = (-R2, R2)           # vers la poignee (le dos de l'arc), la corde est de l'autre cote


def W(u, v):
    return (C0[0] + u * D_[0] + v * N_[0], C0[1] + u * D_[1] + v * N_[1])


def arc(name, seed, desc, c, tirage=None):
    """tirage : None (au repos) ou 0, 1, 2 (corde tiree de plus en plus, fleche encochee)."""
    p = projet(name if tirage is None else f'{name}_pulling_{tirage}', seed, desc)
    Wd, G, L = c['W'], c['G'], c.get('L')
    U = c.get('demi', 9.5)
    vg = c.get('cambrure', 2.75)
    prof = c.get('profil', 'long')

    def v_of(u):
        t = abs(u) / U
        v = vg * (1 - t ** 2)
        if prof == 'recourbe':
            v += -1.2 * max(0, t - .45) * 2 + 2.2 * max(0, t - .8) ** 1.5 * 5
        elif prof == 'double':
            v = vg * (1 - t ** 2) - .9 * math.sin(math.pi * min(1, t / .45)) * (t < .45)
        return v
    # branches : troncons de la poignee vers chaque bout
    ug = 1.5
    K = c.get('troncons', 6)
    ep0, ep1 = c.get('epaisseur', (1.25, .75))
    mats = c.get('branche_mats') or [Wd] * K
    for s, side in ((1, 'h'), (-1, 'b')):
        us = [s * (ug + (U - ug) * k / K) for k in range(K + 1)]
        for k in range(K):
            a, b = W(us[k], v_of(us[k])), W(us[k + 1], v_of(us[k + 1]))
            w = ep0 + (ep1 - ep0) * k / (K - 1)
            seg(p, f'branche_{side}{k}', a, b, round(w * 4) / 4 + .25, c.get('profondeur', 1), mats[k], base=3.0 + .1 * k)
    # poignee
    a, b = W(-ug - .25, v_of(0)), W(ug + .25, v_of(0))
    seg(p, 'poignee', a, b, 1.75, 1.25, c.get('K', ('cuir', 'cuir')), base=2.8, couture=False)
    for i, u in enumerate((-ug - .25, ug + .25)):
        seg(p, f'poignee_bague{i}', W(u - .25, v_of(0)), W(u + .25, v_of(0)), 2, 1.5, G, base=3.6)
    p_ = W(0, v_of(0) + 1)
    p.cube(B, 'repose', (g(p_[0]) - .25, g(p_[1]) - .25, -.75), (g(p_[0]) + .5, g(p_[1]) + .5, .75), G, base=3.8)
    if c.get('gemme_poignee'):
        q = W(0, v_of(0) + .25)
        p.cube(B, 'poignee_lueur' if L else 'poignee_gemme', (g(q[0]) - .5, g(q[1]) - .5, -1), (g(q[0]) + .5, g(q[1]) + .5, 1), L or ('cristal', c.get('gemme', 'rouge')),
               base=4.3)
    # bouts (poupees) et ornements des branches
    tips = {}
    for s, side in ((1, 'h'), (-1, 'b')):
        u = s * U
        tp = W(u, v_of(u))
        tips[side] = tp
        p.cube(B, f'noix_{side}', (g(tp[0]) - .5, g(tp[1]) - .5, -.5), (g(tp[0]) + .5, g(tp[1]) + .5, .5), c.get('noix', G), base=3.8)
    orn = c.get('ornement')
    if orn:
        orn(p, c, v_of, U)
    # corde
    vc = min(v_of(U), v_of(-U))
    corde = ('uni', c.get('corde', 'creme')) if not c.get('corde_lueur') else ('uni', c['corde_lueur'])
    cn = 'corde_lueur' if c.get('corde_lueur') else 'corde'
    if tirage is None:
        seg(p, cn, tips['b'], tips['h'], .25, .25, corde, base=3.4)
    else:
        t = (1.25, 2.25, 3.25)[tirage]
        nk = W(0, vc - t)
        seg(p, cn, tips['b'], nk, .25, .25, corde, base=3.4)
        seg(p, cn + '2', nk, tips['h'], .25, .25, corde, base=3.4)
        # fleche encochee
        av = W(0, vc - t + 13.5)
        seg(p, 'fleche', nk, av, .5, .5, ('bois', 'bois_clair'), base=3.2)
        pt = W(0, vc - t + 13.5 + 1.25)
        seg(p, 'fleche_pointe_lueur' if c.get('fleche_lueur') else 'fleche_pointe', av, pt, 1, .5, c.get('pointe', ('metal', 'acier')), base=3.8)
        e1, e2 = W(0, vc - t + .5), W(0, vc - t + 3)
        seg(p, 'empenne', e1, e2, 1.25, .25, ('plumes', c.get('plume', 'plume_blanche')), base=3.4, l=2, h=3)
        seg(p, 'empenne2', e1, e2, .5, 1.25, ('plumes', c.get('plume', 'plume_blanche')), base=3.0, l=2, h=3)
    return p


# -------------------------------------------------------------- ornements d'arc
def orn_lames(p, c, v_of, U):
    """Lames recourbees sur le dos des branches (arc de dragon, de tempete)."""
    M = c.get('lame', ('metal', 'acier'))
    for s, side in ((1, 'h'), (-1, 'b')):
        for k, u in enumerate((s * 4.5, s * 7.5)):
            a = W(u, v_of(u) + .5)
            b = W(u - s * 1.75, v_of(u) + 2.25)
            seg(p, f'lame_{side}{k}', a, b, .75, .5, M, base=3.8)


def orn_ailes(p, c, v_of, U):
    """Ailes de plumes de part et d'autre de la poignee (arc de l'aube, du faucon)."""
    rp = c.get('aile', 'plume_blanche')
    for s, side in ((1, 'h'), (-1, 'b')):
        u = s * 3.25
        q = W(u, v_of(u) + 1.25)
        rot = (0, 0, -45 + (0 if s > 0 else 180) + 45)
        # plan carre tourne : on decoupe une aile dont la pointe suit la branche
        p.cube(B, f'aile_{side}', (g(q[0]) - 2.5, g(q[1]) - 2.5, -.25), (g(q[0]) + 2.5, g(q[1]) + 2.5, .25), ('plan', rp), base=3.8,
               masque=aile(20, 20) if s > 0 else [r[::-1] for r in aile(20, 20)][::-1], fil=1, no_ao=True, rot=(0, 0, -45 if s > 0 else -45), pivot=(q[0], q[1], 0),
               **CF)


def orn_feuilles(p, c, v_of, U):
    for s, side in ((1, 'h'), (-1, 'b')):
        for k, u in enumerate((s * 3, s * 5.5, s * 8)):
            q = W(u, v_of(u) + .75)
            p.cube(B, f'feuille_{side}{k}', (g(q[0]) - .75, g(q[1]) - .25, -.25), (g(q[0]) + .75, g(q[1]) + 2, .25), ('plan', c.get('feuille', 'feuillage')),
                   base=3.4 + .2 * k, masque=feuille_masque(6, 9), no_ao=True, rot=(0, 0, 20 * s), pivot=(q[0], q[1], 0), **CF)


def orn_lunes(p, c, v_of, U):
    for s, side in ((1, 'h'), (-1, 'b')):
        u = s * (U - .75)
        q = W(u, v_of(u) + 1.25)
        p.cube(B, f'lune_{side}', (g(q[0]) - 1.5, g(q[1]) - 1.5, -.25), (g(q[0]) + 1.5, g(q[1]) + 1.5, .25), ('plan', c.get('lune', 'argent')), base=4.0,
               masque=croissant(12, .3, '#'), no_ao=True, **CF)
