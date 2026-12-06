#!/usr/bin/env python3
"""Cosmetiques portes, lot 3 (06/12) : modeles originaux inspires des themes de packs fournis par l'utilisateur
(ailes voltaiques, ailes de forge, ailes devoreuses, ailes et carquois des coeurs, ombrelles, capuche devoreuse, couronne des coeurs).
Aucune geometrie ni texture n'est reprise des packs. Construits par construire_cosmetiques.py.

Reperes (coordonnees Blockbench, y vers le haut, avant = -z) :
- DOS : origine 4 px sous la nuque, contre la surface du dos ; z > 0 = derriere le joueur.
- COIFFE : y = 0 au sommet du crane, tete de y -8 a 0, x et z de -4 a 4, visage en z = -4."""
import math

from aeloria3d import Project
from kit import CF, CR
from kit_panoplie import anneau
from kit_armes import plume_masque, feuille_masque
from poses import R, cycle
from animations import sin
from skins_lot2 import coeur_masque, dans_poly

CY = dict(hide={'north', 'south', 'east', 'west'}, no_shadow=True)      # plan horizontal decoupe

NOIR = ('metal', 'fer_noir')
ACIER = ('metal', 'acier')
ARGENT = ('metal', 'argent')
OR = ('metal', 'or')
L_CYAN = ('uni', 'lueur_cyan')
L_VIOLET = ('uni', 'lueur_violette')
L_OR = ('uni', 'lueur_or')
L_ROUGE = ('uni', 'lueur_rouge')
L_ROSE = ('uni', 'lueur_rose')
L_VERT = ('uni', 'lueur_verte')


def g(v):
    return round(v * 4) / 4


def projet(name, seed, description):
    p = Project(name, density=4, kind='cosmetics', seed=seed, description=description)
    p.bone('racine', (0, 0, 0))
    return p


def mettre(p, bone, name, fr, to, mat, **o):
    if '|' in bone:
        return p.sym(bone, name, fr, to, mat, **o)
    return p.cube(bone, name, fr, to, mat, **o)


def seg(p, bone, name, a, b, w, d, mat, z=0.0, **o):
    """Troncon de a vers b dans le plan x-y (largeur w, epaisseur d en z) : le +y local du cube va de a vers b (le haut d'un masque est en b)."""
    (ax, ay), (bx, by) = a, b
    cx, cy = (ax + bx) / 2, (ay + by) / 2
    L = math.hypot(bx - ax, by - ay)
    ang = math.degrees(math.atan2(-(bx - ax), by - ay))
    fr = [g(cx - w / 2), g(cy - L / 2), g(z - d / 2)]
    to = [g(cx + w / 2), g(cy + L / 2), g(z + d / 2)]
    for i in range(3):
        if to[i] - fr[i] < .25:
            to[i] = fr[i] + .25
    o = dict(o)
    if abs(ang) > .01:
        o.update(rot=(0, 0, round(ang, 3)), pivot=((fr[0] + to[0]) / 2, (fr[1] + to[1]) / 2, z))
    return mettre(p, bone, name, tuple(fr), tuple(to), mat, **o)


def lame(p, bone, name, a, b, w, rampe, z, base=3.6, biais=1):
    """Plume-lame : plan fin de a vers b, bout coupe en biais (biais = 1 : vers le bord exterieur)."""
    L = math.hypot(b[0] - a[0], b[1] - a[1])
    W, H = max(1, int(g(w) * 4)), max(1, int(g(L) * 4))
    rows = []
    for r in range(H):
        if r < W * 1.5:
            k = int(r / 1.5)
            rows.append(''.join('#' if (c >= W - 1 - k if biais > 0 else c <= k) else '.' for c in range(W)))
        else:
            rows.append('#' * W)
    seg(p, bone, name, a, b, w, .5, ('plan', rampe), z=z, base=base, masque=rows, no_ao=True, **CF)


def plume(p, bone, name, a, b, w, rampe, z, base=3.4):
    L = math.hypot(b[0] - a[0], b[1] - a[1])
    seg(p, bone, name, a, b, w, .5, ('plan', rampe), z=z, base=base, masque=plume_masque(max(2, int(g(w) * 4)), max(2, int(g(L) * 4))), no_ao=True, **CF)


def coeur(p, bone, name, cx, cy, t, rampe, z=0.0, base=4.0, rot=None):
    t = g(t)
    n = int(t * 4)
    fr = (g(cx - t / 2), g(cy - t / 2), g(z - .25))
    to = (fr[0] + t, fr[1] + t, fr[2] + .5)
    o = dict(rot=rot, pivot=(cx, cy, z)) if rot else {}
    mettre(p, bone, name, fr, to, ('plan', rampe), base=base, masque=coeur_masque(n), no_ao=True, **o, **CF)


def poly(p, bone, name, pts, rampe, z=0.0, base=3.4, **o):
    """Plan fin (x-y) decoupe selon un polygone (masque lu depuis le nord : colonne 0 = x max, rangee 0 = y max)."""
    x0, x1 = math.floor(min(q[0] for q in pts) * 4) / 4, math.ceil(max(q[0] for q in pts) * 4) / 4
    y0, y1 = math.floor(min(q[1] for q in pts) * 4) / 4, math.ceil(max(q[1] for q in pts) * 4) / 4
    W, H = int(round((x1 - x0) * 4)), int(round((y1 - y0) * 4))
    rows = [''.join('#' if dans_poly(x1 - (c + .5) / 4, y1 - (r + .5) / 4, pts) else '.' for c in range(W)) for r in range(H)]
    mettre(p, bone, name, (x0, y0, g(z - .25)), (x1, y1, g(z + .25)), ('plan', rampe), base=base, masque=rows, no_ao=True, **o, **CF)


def cercle(p, bone, name, r, y0, y1, mat, e=.75, **o):
    """Anneau carre evide autour de la tete (quatre barres) : ne couvre ni le dessus ni le visage."""
    p.cube(bone, name + '_av', (-r, y0, -r), (r, y1, -r + e), mat, **o)
    p.cube(bone, name + '_ar', (-r, y0, r - e), (r, y1, r), mat, **o)
    p.sym(bone, name + '_cote', (r - e, y0, -r + e), (r, y1, r - e), mat, **o)


def battement(p, T=2.6, a=9, os_=('aile_g', 'aile_d')):
    """Battement lent des deux ailes (vers l'arriere puis retour), en miroir."""
    cycle(p, 'idle', T, {os_[0]: R(T, y=sin(a, 1, 0), z=sin(3, 1, .25)), os_[1]: R(T, y=sin(-a, 1, 0), z=sin(-3, 1, .25))})


def le_long(pts, u):
    """Point a la fraction u (0..1) d'une ligne brisee."""
    ls = [math.hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(pts, pts[1:])]
    d = u * sum(ls)
    for (a, b), l in zip(zip(pts, pts[1:]), ls):
        if d <= l or l == ls[-1]:
            t = min(1, d / l)
            return (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)
        d -= l
    return pts[-1]


# ====================================================================== DOS
def ailes_voltaiques():
    p = projet('ailes_voltaiques', 1201, 'Ailes voltaiques : armature noire, plumes-lames cyan et violettes chargees d\'eclairs, coeur cyan.')
    p.bone('aile_g', (2, 1, 1.5), 'racine')
    p.bone('aile_d', (-2, 1, 1.5), 'racine')
    A = 'aile_g|aile_d'
    p.cube('racine', 'noyau', (-2, -3.5, 0), (2, 3.5, 1.5), NOIR, base=3.2)
    p.cube('racine', 'noyau_cadre', (-1.75, -1.75, 1.5), (1.75, 1.75, 2), ('metal', 'acier_bleu'), base=3.6, rot=(0, 0, 45), pivot=(0, 0, 1.75))
    p.cube('racine', 'noyau_lueur', (-1, -1, 1.75), (1, 1, 2.25), L_CYAN, base=4.4, rot=(0, 0, 45), pivot=(0, 0, 2))
    p.cube('racine', 'noyau_pic_haut', (-.5, 3.5, .25), (.5, 5.5, 1.25), NOIR, base=3.5)
    p.cube('racine', 'noyau_pic_bas', (-.5, -5.5, .25), (.5, -3.5, 1.25), NOIR, base=3.5)
    bras = [(1.5, .5), (8, 6), (14.5, 8.5)]
    seg(p, A, 'bras0', bras[0], bras[1], 1.5, 1, NOIR, z=1.5, base=3.3)
    seg(p, A, 'bras1', (7.5, 6), bras[2], 1.25, 1, NOIR, z=1.5, base=3.4)
    seg(p, A, 'bras_arete0', (2, 1.5), (8, 6.75), .5, .5, ('metal', 'acier_bleu'), z=2.25, base=3.9)
    seg(p, A, 'bras_arete1', (8, 6.75), (14.5, 9.25), .5, .5, ('metal', 'acier_bleu'), z=2.25, base=3.9)
    mettre(p, A, 'jointure', (7.25, 5.25, 1.75), (8.75, 6.75, 2.5), L_CYAN, base=4.3, rot=(0, 0, 45), pivot=(8, 6, 2))
    mettre(p, A, 'bout', (14, 8, 1.25), (15.5, 9.5, 2), NOIR, base=3.6, rot=(0, 0, 45), pivot=(14.75, 8.75, 1.5))
    n = 8
    for i in range(n):
        t = i / (n - 1)
        r = le_long(bras, .95 - .8 * t)
        ang = math.radians(28 - 108 * t)
        L = 13 - 5 * t
        b = (r[0] + L * math.cos(ang), r[1] + L * math.sin(ang))
        rampe = 'turquoise' if t < .45 else 'saphir' if t < .75 else 'amethyste'
        z = 2.25 + .5 * (i % 2)
        lame(p, A, f'lame{i}', r, b, 2, rampe, z, base=3.8 - .3 * t)
        m = (r[0] + (b[0] - r[0]) * .15, r[1] + (b[1] - r[1]) * .15)
        q = (r[0] + (b[0] - r[0]) * .7, r[1] + (b[1] - r[1]) * .7)
        seg(p, A, f'lame{i}_eclair_lueur', m, q, .5, .5, L_CYAN if t < .6 else L_VIOLET, z=z + .25, base=4.2)
    for i in range(5):
        t = i / 4
        r = le_long(bras, .85 - .7 * t)
        ang = math.radians(10 - 80 * t)
        L = 6 - t
        lame(p, A, f'couverte{i}', r, (r[0] + L * math.cos(ang), r[1] + L * math.sin(ang)), 1.5, 'givre_bleu', 3.75, base=3.6)
    battement(p)
    return p


def ailes_de_forge():
    p = projet('ailes_de_forge', 1207, 'Ailes de forge : armature d\'acier noir articulee, lames de braise orange et or, joyaux ardents.')
    p.bone('aile_g', (2, 0, 1.5), 'racine')
    p.bone('aile_d', (-2, 0, 1.5), 'racine')
    A = 'aile_g|aile_d'
    p.cube('racine', 'noyau', (-2.5, -3, 0), (2.5, 2, 1.5), NOIR, base=3.1)
    p.cube('racine', 'noyau_plaque', (-1.5, -2.5, 1.5), (1.5, 1.5, 2), ('metal', 'fer'), base=3.5)
    p.cube('racine', 'noyau_lueur', (-.75, -1.25, 1.75), (.75, .25, 2.25), L_OR, base=4.4, rot=(0, 0, 45), pivot=(0, -.5, 2))
    bras = [(2, -.5), (6.5, -1.5), (10.5, 0), (14, 3.5), (16.5, 7.5)]
    for k, (a, b) in enumerate(zip(bras, bras[1:])):
        seg(p, A, f'bras{k}', a, b, 2 - .25 * k, 1.25, NOIR, z=1.5, base=3.2 + .1 * k)
        seg(p, A, f'bras_plaque{k}', a, b, 1, .5, ('metal', 'fer'), z=2.25, base=3.6)
        if k:
            mettre(p, A, f'joyau{k}_lueur', (g(a[0]) - .5, g(a[1]) - .5, 2.25), (g(a[0]) + .5, g(a[1]) + .5, 2.75), L_OR, base=4.3, rot=(0, 0, 45), pivot=(g(a[0]), g(a[1]), 2.5))
    # grande lame d'extremite (vers le haut et l'exterieur)
    poly(p, A, 'lame_cime', [(14.5, 6), (17, 7), (21, 12.5), (16.5, 10), (15, 8.5)], 'braise', z=2, base=3.8)
    poly(p, A, 'lame_cime_coeur', [(15.5, 7.5), (17, 8), (19.5, 11.25), (16.75, 9.5)], 'lueur_or', z=2.5, base=4.3)
    # lames pendantes sous le bras
    for i, (u, L, w) in enumerate(((.12, 5, 1.5), (.3, 7, 1.75), (.5, 8.5, 2), (.68, 7.5, 1.75), (.84, 5.5, 1.5))):
        r = le_long(bras, u)
        r = (r[0], r[1] - .5)
        b = (r[0] + .15 * L, r[1] - L)
        lame(p, A, f'lame{i}', r, b, w, 'braise', 1.75 + .5 * (i % 2), base=3.6)
        seg(p, A, f'lame{i}_fil_lueur', (r[0], r[1] - .75), (r[0] + .15 * (L - 2), r[1] - L + 2), .5, .5, L_OR, z=2.25 + .5 * (i % 2), base=4.2)
    battement(p, T=2.8, a=7)
    return p


def ailes_devoreuses():
    p = projet('ailes_devoreuses', 1213, 'Ailes devoreuses : armature d\'acier, membranes de feuilles carnivores a nervures claires, ambre au centre.')
    p.bone('aile_g', (2, 1, 1.5), 'racine')
    p.bone('aile_d', (-2, 1, 1.5), 'racine')
    A = 'aile_g|aile_d'
    p.cube('racine', 'noyau', (-2, -2.5, 0), (2, 3, 1.5), ('metal', 'feuillage_sombre'), base=3.2)
    p.cube('racine', 'noyau_lueur', (-.75, -.25, 1.25), (.75, 1.25, 2), L_OR, base=4.4, rot=(0, 0, 45), pivot=(0, .5, 1.75))
    p.cube('racine', 'noyau_ambre', (-1.25, -.75, 1.25), (1.25, 1.75, 1.75), ('cristal', 'ambre'), base=3.6, rot=(0, 0, 45), pivot=(0, .5, 1.5))
    epaule = (2, 1.5)
    coude = (8, 7)
    doigts = [(16, 8), (15.5, 2.5), (12.5, -3.5), (8, -5.5)]
    seg(p, A, 'humerus', epaule, coude, 1.5, 1, ACIER, z=1.5, base=3.4)
    mettre(p, A, 'coude', (7.25, 6.25, 1), (8.75, 7.75, 2.25), ('metal', 'feuillage_sombre'), base=3.3)
    pts_membrane = [coude] + doigts + [(4, -1.5), epaule]
    poly(p, A, 'membrane', pts_membrane, 'feuillage', z=1.5, base=3.0)
    for k, d in enumerate(doigts):
        seg(p, A, f'doigt{k}', coude, d, .75, .75, ARGENT, z=2, base=3.8 - .1 * k)
        seg(p, A, f'griffe{k}', d, (d[0] + (d[0] - coude[0]) * .12, d[1] + (d[1] - coude[1]) * .12), .5, .5, ('os', 'ivoire'), z=2, base=4.0)
    for k, (a, b) in enumerate(zip(doigts, doigts[1:])):
        m = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
        c = ((m[0] + coude[0]) / 2, (m[1] + coude[1]) / 2)
        seg(p, A, f'nervure{k}', c, m, .5, .5, ('metal', 'feuillage'), z=2, base=3.6)
    for k, (x, y, rz) in enumerate(((10.5, 8, -35), (13, 7.5, -55), (5, 4.5, 20))):
        mettre(p, A, f'feuille{k}', (g(x - 1), g(y), 1.75), (g(x + 1), g(y + 3.5), 2.25), ('plan', 'feuillage_sombre'), base=3.5,
               masque=feuille_masque(8, 14), no_ao=True, rot=(0, 0, rz), pivot=(x, y, 2), **CF)
    battement(p, T=2.4, a=10)
    return p


def ailes_des_coeurs():
    p = projet('ailes_des_coeurs', 1217, 'Ailes des coeurs : bras d\'or et de ruban rose, plumes roses et blanches, petits coeurs lumineux.')
    p.bone('aile_g', (2, 1, 1.5), 'racine')
    p.bone('aile_d', (-2, 1, 1.5), 'racine')
    A = 'aile_g|aile_d'
    p.cube('racine', 'noeud', (-1.5, -1, .25), (1.5, 2, 2), ('tissu', 'rouge'), base=3.0, bord=0, motif=False)
    coeur(p, 'racine', 'coeur_lueur', 0, .5, 3, 'lueur_rose', z=2.25, base=4.2)
    bras = [(1.5, 1), (7, 6.5), (13, 9.5)]
    seg(p, A, 'bras0', bras[0], bras[1], 2, 1.25, ('metal', 'orchidee'), z=1.5, base=3.3)
    seg(p, A, 'bras1', (6.5, 6.5), bras[2], 1.75, 1.25, ('metal', 'orchidee'), z=1.5, base=3.4)
    seg(p, A, 'bras_ruban0', (2, 1.25), (7, 6.25), .75, .5, ('tissu', 'rouge'), z=2.25, base=3.2, bord=0, motif=False)
    seg(p, A, 'bras_ruban1', (7, 6.5), (12.5, 9.25), .75, .5, ('tissu', 'rouge'), z=2.25, base=3.2, bord=0, motif=False)
    for k, (x, y) in enumerate(((4, 3.25), (7, 6.5), (10, 8))):
        mettre(p, A, f'bague{k}', (g(x) - .5, g(y) - 1.25, 1), (g(x) + .5, g(y) + 1.25, 2.25), OR, base=3.8, rot=(0, 0, -45 + 15 * k), pivot=(g(x), g(y), 1.5))
    mettre(p, A, 'bout', (12.5, 9, 1), (14, 10.5, 2), OR, base=3.8, rot=(0, 0, 45), pivot=(13.25, 9.75, 1.5))
    n = 7
    for i in range(n):
        t = i / (n - 1)
        r = le_long(bras, .95 - .8 * t)
        ang = math.radians(-20 - 70 * t)
        L = 11 - 4 * t
        plume(p, A, f'plume{i}', r, (r[0] + L * math.cos(ang), r[1] + L * math.sin(ang)), 2.5, 'rose_chaos' if i % 2 == 0 else 'orchidee', 1.75 + .5 * (i % 2), base=3.7)
    for i in range(4):
        t = i / 3
        r = le_long(bras, .8 - .6 * t)
        ang = math.radians(-40 - 50 * t)
        plume(p, A, f'duvet{i}', r, (r[0] + 5 * math.cos(ang), r[1] + 5 * math.sin(ang)), 2, 'creme', 2.75, base=3.8)
    for k, (x, y, t) in enumerate(((10, -5, 1.5), (5.5, -7.5, 1.25), (15, 2.5, 1.25))):
        coeur(p, A, f'petit_coeur{k}_lueur', x, y, t, 'lueur_rose', z=2, base=4.0)
    battement(p, T=2.2, a=10)
    return p


def carquois_des_coeurs():
    p = projet('carquois_des_coeurs', 1223, 'Carquois des coeurs : etui rose cercle d\'or, ruban rouge, fleches a pointe en coeur.')
    p.bone('carquois', (0, 0, 2), 'racine', rot=(0, 0, -28))
    C = 'carquois'
    p.cube(C, 'etui', (-2, -8, .5), (2, 4, 3.5), ('cuir', 'cuir_rouge'), base=3.0)
    p.cube(C, 'etui_face', (-1.5, -7, 3.5), (1.5, 3, 3.75), ('metal', 'orchidee'), base=3.4)
    coeur(p, C, 'etui_coeur_lueur', 0, -2, 2.5, 'lueur_rose', z=4, base=4.2)
    for k, y in enumerate((-8.5, -4.5, 2.5)):
        p.cube(C, f'cercle{k}', (-2.25, y, .25), (2.25, y + 1, 4), OR, base=3.8)
    p.cube(C, 'fond', (-1.75, -9.5, .75), (1.75, -8.5, 3.25), OR, base=3.5)
    p.cube(C, 'col', (-2.25, 4, .25), (2.25, 5, 3.75), ('metal', 'marbre'), base=3.6)
    for k, (x, z, h) in enumerate(((-1, 1.25, 6), (.75, 2.75, 7.5), (0, 1.75, 5))):
        p.cube(C, f'fleche{k}', (x - .25, 4, z - .5), (x + .25, 4 + h, z + .5), ('bois', 'bois_clair'), base=3.4)
        coeur(p, C, f'fleche{k}_pointe_lueur', x, 4 + h + .75, 1.75, 'lueur_rose', z=z, base=4.1)
        for s, c in ((1, 'a'), (-1, 'b')):
            x0, x1 = sorted((x, x + s * 1))
            p.cube(C, f'fleche{k}_empenne_{c}', (x0, 4.5, z - .25), (x1, 7, z + .25), ('plan', 'creme'), base=3.8, masque=plume_masque(4, 10), no_ao=True, **CF)
    p.cube('racine', 'sangle', (-6, -.5, -.25), (6, .5, .25), ('tissu', 'rouge'), base=2.8, bord=0, motif=False, rot=(0, 0, 32), pivot=(0, 0, 0))
    return p


PARAPLUIES = {'rouge': ('rouge', 'creme'), 'rose': ('rose_chaos', 'creme'), 'cyan': ('turquoise', 'creme'), 'jaune': ('or', 'creme')}


def ombrelle(couleur):
    rampe, blanc = PARAPLUIES[couleur]
    p = projet(f'ombrelle_{couleur}', 1229 + len(couleur), f'Ombrelle {couleur} : toile a pans alternes, baleines d\'argent, manche de bois a crosse, portee dans le dos.')
    p.bone('ombrelle', (-3, -8, 3), 'racine', rot=(8, 0, -12))
    O = 'ombrelle'
    x0, y0, z0 = -3, -8, 3
    p.cube(O, 'manche', (x0 - .5, y0, z0 - .5), (x0 + .5, y0 + 25, z0 + .5), ('bois', 'bois'), base=3.2)
    p.cube(O, 'crosse0', (x0 - .5, y0 - 1, z0 - .5), (x0 + 2.5, y0, z0 + .5), ('bois', 'bois'), base=3.0)
    p.cube(O, 'crosse1', (x0 + 2, y0, z0 - .5), (x0 + 3, y0 + 1.5, z0 + .5), ('bois', 'bois'), base=3.1)
    p.cube(O, 'bague', (x0 - .75, y0 + 6, z0 - .75), (x0 + .75, y0 + 7, z0 + .75), OR, base=3.8)
    cy = y0 + 22
    # toile : quatre pans triangulaires inclines (pyramide basse), couleurs alternees, baleines d'argent sous les aretes
    r, pente = 9, 20
    h = r * math.tan(math.radians(pente))
    n = int(2 * r * 4)
    tri = [''.join('#' if abs(c + .5 - n / 2) <= rr + 1 else '.' for c in range(n)) for rr in range(n // 2)]
    for j in range(4):
        os_ = f'pan{j}'
        p.bone(os_, (x0, cy + h, z0), O, rot=(0, 90 * j, 0))
        p.cube(os_, f'toile{j}', (x0 - r, g(cy + h) - .25, z0), (x0 + r, g(cy + h), z0 + r), ('plan', rampe if j % 2 == 0 else blanc), base=3.2 if j % 2 == 0 else 3.6,
               masque=tri, no_ao=True, rot=(pente, 0, 0), pivot=(x0, g(cy + h), z0), hide={'north', 'south', 'east', 'west'}, no_shadow=True)
        os_b = f'baleine_os{j}'
        p.bone(os_b, (x0, cy + h, z0), O, rot=(0, 45 + 90 * j, 0))
        pb = math.degrees(math.atan(math.tan(math.radians(pente)) / math.sqrt(2)))
        p.cube(os_b, f'baleine{j}', (x0 - .25, g(cy + h) - .75, z0), (x0 + .25, g(cy + h) - .25, z0 + 12.5), ARGENT, base=3.8, rot=(pb, 0, 0), pivot=(x0, g(cy + h), z0))
        p.cube(os_b, f'embout{j}', (x0 - .5, g(cy + h) - 1, z0 + 12.25), (x0 + .5, g(cy + h), z0 + 13.25), OR, base=3.9, rot=(pb, 0, 0), pivot=(x0, g(cy + h), z0))
    p.cube(O, 'pointe', (x0 - .75, g(cy + h) - .5, z0 - .75), (x0 + .75, g(cy + h) + 1.5, z0 + .75), OR, base=3.9)
    return p


# ====================================================================== COIFFE
def capuche_devoreuse():
    p = projet('capuche_devoreuse', 1237, 'Capuche devoreuse : machoire de plante carnivore posee sur la tete, crocs d\'ivoire, gros yeux, feuilles.')
    p.bone('machoire', (0, -3, 4.5), 'racine')
    M = 'machoire'
    V = ('ecailles', 'feuillage')
    p.cube(M, 'dome', (-5, -3, -5.5), (5, 2.5, 5.25), V, base=3.0)
    p.cube(M, 'dome_haut', (-4, 2.5, -4.5), (4, 3.5, 4.5), V, base=3.3)
    p.cube(M, 'nuque', (-5, -8.5, 4.25), (5, -3, 5.5), V, base=2.6)
    p.sym(M, 'joue', (4.25, -6.5, -3.5), (5.5, -3, 5), V, base=2.8)
    p.cube(M, 'levre', (-5.25, -3.5, -6), (5.25, -2.5, -4.75), ('uni', 'rouge'), base=2.6)
    for k in range(7):
        x = -4.25 + k * 1.375
        h = 1.25 if k % 2 == 0 else .75
        p.cube(M, f'croc{k}', (g(x) - .25, -3.5 - h, -5.75), (g(x) + .25, -3.5, -5.25), ('os', 'ivoire'), base=3.9)
    p.sym(M, 'croc_cote', (4.75, -5, -4.75), (5.25, -3.5, -4.25), ('os', 'ivoire'), base=3.9)
    for s, c in ((1, 'g'), (-1, 'd')):
        x = s * 2.5
        p.cube(M, f'oeil_{c}', (x - 1.25, 3.5, -4), (x + 1.25, 5.5, -1.75), ('uni', 'creme'), base=3.8)
        p.cube(M, f'pupille_{c}', (x - .5, 4, -4.25), (x + .5, 5.25, -4), ('uni', 'nuit'), base=1.5)
        p.cube(M, f'paupiere_{c}', (x - 1.5, 5.25, -4.25), (x + 1.5, 5.75, -1.5), V, base=3.4)
    for k, (x, z, rz, rx, h) in enumerate(((3.5, 3, -40, 25, 6), (-3.5, 3, 40, 25, 6), (0, 4, 0, 40, 7), (5, -1, -70, 0, 5), (-5, -1, 70, 0, 5), (2, 4.5, -15, 55, 5), (-2, 4.5, 15, 55, 5))):
        p.cube(M, f'feuille{k}', (g(x) - 1.25, 2, g(z) - .25), (g(x) + 1.25, 2 + h, g(z) + .25), ('plan', 'feuillage_sombre' if k % 2 else 'feuillage'), base=3.4,
               masque=feuille_masque(10, h * 4), no_ao=True, rot=(rx, 0, rz), pivot=(g(x), 2, g(z)), **CF)
    return p


def couronne_des_coeurs():
    p = projet('couronne_des_coeurs', 1241, 'Couronne des coeurs : bandeau de ruban rouge cercle d\'or, coeur lumineux, petites ailes, fleche qui le traverse.')
    C = 'racine'
    cercle(p, C, 'bandeau', 4.5, -2.5, -.5, ('tissu', 'rouge'), base=3.0, bord=0, motif=False)
    cercle(p, C, 'cercle_bas', 4.75, -2.75, -2.25, OR, base=3.7)
    cercle(p, C, 'cercle_haut', 4.75, -.75, -.25, OR, base=3.8)
    for k in range(5):
        x = -3 + k * 1.5
        p.cube(C, f'fleuron{k}', (g(x) - .5, -.25, -4.75), (g(x) + .5, 1 + (.75 if k == 2 else 0), -4.25), OR, base=3.8, rot=(0, 0, 45), pivot=(g(x), .25, -4.5))
    coeur(p, C, 'coeur_lueur', 0, -1.25, 3, 'lueur_rose', z=-5.25, base=4.2)
    coeur(p, C, 'coeur_monture', 0, -1.25, 4, 'or', z=-4.75, base=3.6)
    for s, c in ((1, 'g'), (-1, 'd')):
        for k, (dy, L, w) in enumerate(((0, 4.5, 2), (-1, 3.5, 1.75), (-2, 2.5, 1.5))):
            a = (s * 4.75, -1.25 + dy * .5)
            ang = math.radians(35 - 20 * k)
            b = (a[0] + s * L * math.cos(ang), a[1] + L * math.sin(ang))
            plume(p, 'racine', f'aile_{c}{k}', a, b, w, 'creme' if k else 'rose_chaos', z=1.25 - .5 * k, base=3.8)
    # fleche plantee de part en part
    p.cube(C, 'fleche', (-.25, -.25, -7), (.25, .25, 7), ('bois', 'bois_clair'), base=3.5, rot=(25, 0, 0), pivot=(0, 0, 0))
    p.cube(C, 'fleche_pointe', (-.75, -.75, -8.5), (.75, .75, -7), OR, base=3.9, rot=(25, 0, 0), pivot=(0, 0, 0))
    for j, rz in enumerate((0, 90)):
        p.cube(C, f'fleche_empenne{j}', (-1, -.25 if rz else -1, 5), (1, .25 if rz else 1, 7.5), ('plan', 'rose_chaos'), base=3.6,
               no_ao=True, rot=(25, 0, 0), pivot=(0, 0, 0), **(CR if rz else dict(hide={'north', 'south', 'east', 'west'}, no_shadow=True)))
    return p


TOUS = {
    'ailes_voltaiques': ailes_voltaiques, 'ailes_de_forge': ailes_de_forge, 'ailes_devoreuses': ailes_devoreuses, 'ailes_des_coeurs': ailes_des_coeurs,
    'carquois_des_coeurs': carquois_des_coeurs,
    **{f'ombrelle_{c}': (lambda c=c: ombrelle(c)) for c in PARAPLUIES},
    'capuche_devoreuse': capuche_devoreuse, 'couronne_des_coeurs': couronne_des_coeurs,
}
