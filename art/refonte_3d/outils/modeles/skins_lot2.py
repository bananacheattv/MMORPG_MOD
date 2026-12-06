#!/usr/bin/env python3
"""Apparences d'arme, lot 2 (06/12) : modeles originaux, inspires des themes de packs fournis par l'utilisateur
(plante carnivore, Saint-Valentin, lame fourchue a coeur cyan). Aucune geometrie ni texture n'est reprise des packs.
Chaque fonction rend (projet, modele sculpte de reference pour les reglages d'affichage). Construit par construire_skins_armes.py."""
import math

from kit import CF, CR
from kit_armes import projet, seg, g, paire, deux_faces, feuille_masque, plume_masque, B
from kit_panoplie import grille, texte, anneau

# ---------------------------------------------------------------------- materiaux communs
ARG = ('metal', 'acier')
ARG_C = ('metal', 'argent')
VERT = ('metal', 'feuillage_sombre')
VERT_C = ('metal', 'feuillage')
CUIR_V = ('cuir', 'cuir_vert')
AMBRE = ('cristal', 'ambre')
L_OR = ('uni', 'lueur_or')
DENT = ('os', 'ivoire')

BLANC = ('metal', 'marbre')
OR = ('metal', 'or')
ROSE = ('cristal', 'rose_chaos')
ROSE_M = ('metal', 'orchidee')
RUBAN = ('tissu', 'rouge')
RUBIS = ('cristal', 'rouge')
L_ROSE = ('uni', 'lueur_rose')

NOIR = ('metal', 'fer_noir')
CUIVRE = ('metal', 'cuivre')
L_CYAN = ('uni', 'lueur_cyan')
L_BRAISE = ('uni', 'lueur_rouge')

EPEE, BATON, MARTEAU = 'sculpted_epee_recrue', 'sculpted_baton_archimage', 'sculpted_marteau_titan'


def coeur_masque(w, h=None, c='#'):
    """Coeur plein : (x^2 + y^2 - 1)^3 - x^2 y^3 <= 0, pointe en bas."""
    h = h or w
    g_ = grille(w, h)
    for y in range(h):
        for x in range(w):
            X = ((x + .5) / w * 2 - 1) * 1.2
            Y = (1 - (y + .5) / h * 2) * 1.18 + .1
            if (X * X + Y * Y - 1) ** 3 - X * X * Y ** 3 <= 0:
                g_[y][x] = c
    return texte(g_)


def coeur_plan(p, nom, cx, cy, taille, mat, z=0.0, base=4.0, rot=None):
    t = g(taille)
    n = int(t * 4)
    o = dict(rot=rot, pivot=(cx, cy, z)) if rot else {}
    p.cube(B, nom, (g(cx - t / 2), g(cy - t / 2), g(z - .25)), (g(cx - t / 2) + t, g(cy - t / 2) + t, g(z + .25)), ('plan', mat[1]) if mat[0] != 'plan' else mat,
           base=base, masque=coeur_masque(n), no_ao=True, **o, **CF)


def feuille(p, nom, x, y, l, h, rampe, rz=0.0, z=0.0, base=3.5, croisee=False):
    """Feuille (plan) dont la base est en (x, y), orientee vers le haut puis tournee de rz degres autour de z."""
    l, h = g(l), g(h)
    p.cube(B, nom, (g(x - l / 2), g(y), g(z - .25)), (g(x - l / 2) + l, g(y) + h, g(z + .25)), ('plan', rampe), base=base,
           masque=feuille_masque(int(l * 4), int(h * 4)), no_ao=True, rot=(0, 0, rz) if rz else None, pivot=(x, y, z) if rz else None, **CF)
    if croisee:
        p.cube(B, nom + '_x', (g(-.25 + x * 0), g(y), g(z - l / 2)), (g(.25), g(y) + h, g(z - l / 2) + l), ('plan', rampe), base=base - .2,
               masque=feuille_masque(int(l * 4), int(h * 4)), no_ao=True, **CR)


def lame_courbe(p, nom, pts, larg, mat, fil, sillon=None, centre=(8, 20), ep=.5, barbes=None):
    """Lame courbe en troncons (faux) : axe pts, largeurs larg ; fil du cote interieur, sillon lumineux, barbelures du dos."""
    for k in range(len(pts) - 1):
        (ax, ay), (bx, by) = pts[k], pts[k + 1]
        L = math.hypot(bx - ax, by - ay)
        ux, uy = (bx - ax) / L, (by - ay) / L
        e = .35
        a, b = (ax - ux * e, ay - uy * e), (bx + ux * e, by + uy * e)
        w = larg[k]
        seg(p, f'{nom}{k}', a, b, w, ep, mat, base=3.1 + .05 * k)
        nx, ny = -uy, ux
        mx, my = (ax + bx) / 2, (ay + by) / 2
        if (centre[0] - mx) * nx + (centre[1] - my) * ny < 0:
            nx, ny = -nx, -ny
        if w > .75:
            o = w / 2
            seg(p, f'{nom}_fil{k}', (a[0] + nx * o, a[1] + ny * o), (b[0] + nx * o, b[1] + ny * o), .75, ep / 2, fil, base=4.0)
        if sillon and w >= 2:
            o = -w / 2 + .75
            seg(p, f'{nom}_sillon_lueur{k}', (ax + nx * o, ay + ny * o), (bx + nx * o, by + ny * o), .5, ep + .25, sillon, base=4.2)
        if barbes and 1 <= k <= 4:
            q = (mx - nx * w / 2, my - ny * w / 2)
            seg(p, f'{nom}_barbe{k}', q, (q[0] - nx * 1.25 - ux * 1.25, q[1] - ny * 1.25 - uy * 1.25), .5, .5, barbes, base=3.8)


def dans_poly(x, y, pts):
    r = False
    for (ax, ay), (bx, by) in zip(pts, pts[1:] + pts[:1]):
        if (ay > y) != (by > y) and x < ax + (y - ay) * (bx - ax) / (by - ay):
            r = not r
    return r


def plan_poly(p, nom, pts, rampe, z=0.0, base=3.4, **o):
    """Plan fin (x-y) decoupe selon le polygone pts (masque lu depuis le nord : colonne 0 = x max, rangee 0 = y max)."""
    x0, x1 = math.floor(min(q[0] for q in pts) * 4) / 4, math.ceil(max(q[0] for q in pts) * 4) / 4
    y0, y1 = math.floor(min(q[1] for q in pts) * 4) / 4, math.ceil(max(q[1] for q in pts) * 4) / 4
    W, H = int(round((x1 - x0) * 4)), int(round((y1 - y0) * 4))
    rows = [''.join('#' if dans_poly(x1 - (c + .5) / 4, y1 - (r + .5) / 4, pts) else '.' for c in range(W)) for r in range(H)]
    p.cube(B, nom, (x0, y0, z - .25), (x1, y1, z + .25), ('plan', rampe), base=base, masque=rows, no_ao=True, **o, **CF)


def miroir_x(p):
    for c in p.cubes:
        c.frm[0], c.to[0] = -c.to[0], -c.frm[0]
        c.pivot = (-c.pivot[0], c.pivot[1], c.pivot[2])
        c.rot = (c.rot[0], -c.rot[1], -c.rot[2])
        c.hide = {{'east': 'west', 'west': 'east'}.get(h, h) for h in c.hide}


# ====================================================================== set « devoreur » (plante carnivore)
def manche_devoreur(p, y1, larg=1.5, crochet=True):
    """Manche d'acier en troncons, bagues vertes, poignee de cuir vert, pommeau en racine crochue."""
    w = larg / 2
    if crochet:
        for k, (a, b) in enumerate((((0, 1.5), (-.75, .25)), ((-.75, .25), (.25, -1)), ((.25, -1), (1.5, -.5)), ((1.5, -.5), (1.75, .5)))):
            seg(p, f'racine{k}', a, b, .75, .75, ARG, base=3.4 + .1 * k)
    p.cube(B, 'pommeau', (-1, 1, -1), (1, 2.25, 1), VERT, base=3.2)
    p.cube(B, 'manche', (-w, 2.25, -w), (w, y1, w), ARG, base=3.0)
    p.cube(B, 'poignee', (-1, 2.75, -1), (1, 8.25, 1), CUIR_V, base=2.6, couture=False)
    for i, y in enumerate((2.5, 5.25, 8.25)):
        p.cube(B, f'poignee_bague{i}', (-1.25, y, -1.25), (1.25, y + .5, 1.25), ARG_C, base=3.6)
    for i, y in enumerate(range(10, int(y1) - 1, 4)):
        p.cube(B, f'bague_verte{i}', (-w - .25, y, -w - .25), (w + .25, y + 1, w + .25), VERT, base=3.3)
        p.cube(B, f'bague_verte_fil{i}', (-w - .5, y + .375 - .125, -w - .5), (w + .5, y + .625 - .125, w + .5), VERT_C, base=3.8)


def gemme_ambre(p, nom, x, y, t=1.25, z=0.0):
    t2 = g(t / 2)
    p.cube(B, nom, (x - t2, y - t2, z - .5), (x + t2, y + t2, z + .5), AMBRE, base=3.6, rot=(0, 0, 45), pivot=(x, y, z))
    c = g(t / 4) or .25
    p.cube(B, nom + '_lueur', (x - c, y - c, z - .75), (x + c, y + c, z + .75), L_OR, base=4.4)


def machoire(p, nom, y, l=3, h=2.5, ouvert=25):
    """Machoires de plante carnivore (deux lobes verts dentes, interieur rouge) qui s'ouvrent vers le haut."""
    for s, cote in ((1, 'g'), (-1, 'd')):
        x0, x1 = sorted((0, s * l))
        n = f'{nom}_{cote}'
        p.cube(B, n, (x0, y, -1), (x1, y + h, 1), VERT, base=3.2, rot=(0, 0, -s * ouvert), pivot=(0, y, 0))
        p.cube(B, n + '_gorge', (min(x0, x1) + (.25 if s > 0 else 0), y + .25, -.75), (max(x0, x1) - (0 if s > 0 else .25), y + h - .25, -.5 + 1.25),
               ('uni', 'rouge'), base=2.6, rot=(0, 0, -s * ouvert), pivot=(0, y, 0))
        for k in range(3):
            x = s * g(.75 + k * (l - 1) / 2)
            p.cube(B, f'{n}_dent{k}', (x - .25, y + h, -.25), (x + .25, y + h + .75, .25), DENT, base=3.9, rot=(0, 0, -s * ouvert), pivot=(0, y, 0))


def lame_devoreuse():
    p = projet('skin_lame_devoreuse', 911, 'Lame devoreuse : acier et feuilles carnivores, machoires a la garde, coeur d\'ambre.')
    manche_devoreur(p, 9)
    p.cube(B, 'garde', (-2, 8.75, -1.25), (2, 10.25, 1.25), VERT, base=3.2)
    machoire(p, 'garde_machoire', 9.5, l=3.25, h=2, ouvert=55)
    gemme_ambre(p, 'garde_gemme', 0, 9.5, 1.5, z=-.5)
    p.cube(B, 'lame', (-1, 10.25, -.5), (1, 27, .5), ARG, base=3.2)
    p.cube(B, 'lame_nervure', (-.25, 10.5, -.75), (.25, 26, .75), VERT_C, base=3.6)
    for i, y in enumerate((11, 15, 19, 23)):
        for s, c in ((1, 'g'), (-1, 'd')):
            feuille(p, f'lame_feuille{i}_{c}', s * .75, y, 2.5 - .25 * i, 5 - .5 * i, 'feuillage_sombre', rz=-s * 28, base=3.4 + .05 * i)
    seg(p, 'pointe', (0, 26.5), (0, 30.5), 1.5, .5, ARG, base=3.4)
    seg(p, 'pointe_haut', (0, 30.5), (0, 31.75), .75, .5, ARG_C, base=3.9)
    feuille(p, 'pointe_feuille', 0, 25, 3, 6, 'feuillage', base=3.8)
    return p, EPEE


def hache_devoreuse():
    p = projet('skin_hache_devoreuse', 913, 'Hache devoreuse : fer en forme de grande feuille dentee, ergot arriere, ambre.')
    manche_devoreur(p, 27)
    p.cube(B, 'douille', (-1.25, 19.5, -1.25), (1.25, 26.5, 1.25), VERT, base=3.3)
    # fer : grande feuille de metal vert decoupee (deux couches), bordee d'un fil d'argent dente, nervures claires
    pts = [(1.25, 27.75), (4.5, 28.5), (7.5, 26.5), (8.75, 23), (8, 19.5), (5.5, 17.25), (2, 18.25)]
    plan_poly(p, 'fer', pts + [(1, 18.5), (1, 27.5)], 'feuillage_sombre', z=.25, base=3.2)
    plan_poly(p, 'fer_dos', pts + [(1, 18.5), (1, 27.5)], 'feuillage_sombre', z=-.25, base=3.0)
    seg(p, 'fer_nervure', (1.25, 23), (7.75, 23), .5, 1.25, VERT_C, base=3.9)
    for k, (a, b) in enumerate((((3, 23), (6, 26.75)), ((3, 23), (6, 19.25)), ((5, 23), (7.25, 25)), ((5, 23), (7, 20.75)))):
        seg(p, f'fer_veine{k}', a, b, .5, 1.25, VERT_C, base=3.7)
    for k, (a, b) in enumerate(zip(pts, pts[1:])):
        seg(p, f'fer_fil{k}', a, b, .75, .75, ARG_C, base=3.9)
    for k in range(4):
        q = pts[k + 1]
        seg(p, f'fer_dent{k}', q, (q[0] + (q[0] - 4.5) * .2, q[1] + (q[1] - 23) * .2), .5, .5, DENT, base=4.0)
    feuille(p, 'ergot', -1, 22.5, 2.5, 5, 'feuillage_sombre', rz=70, base=3.5)
    seg(p, 'ergot_pointe', (-1.25, 23), (-4.75, 21.5), .75, .75, ARG_C, base=3.8)
    gemme_ambre(p, 'gemme', 0, 23, 1.5, z=-1.25)
    seg(p, 'cime', (0, 26.5), (0, 29.5), 1, 1, ARG, base=3.6)
    feuille(p, 'cime_feuille', 0, 27, 2, 4.5, 'feuillage', base=3.7, croisee=True)
    return p, EPEE


def marteau_devoreur():
    p = projet('skin_marteau_devoreur', 917, 'Marteau devoreur : gousse de metal vert cerclee d\'acier, machoire dentee, feuilles.')
    manche_devoreur(p, 21)
    p.cube(B, 'tete', (-4.5, 20.5, -2.5), (4.5, 26, 2.5), VERT, base=3.2)
    for s, c in ((1, 'g'), (-1, 'd')):
        x0, x1 = sorted((s * 4.5, s * 5.5))
        p.cube(B, f'tete_face_{c}', (x0, 20.25, -2.25), (x1, 26.25, 2.25), ARG_C, base=3.6)
        x2, x3 = sorted((s * 5.5, s * 6))
        p.cube(B, f'tete_face_gemme_lueur_{c}', (x2, 22.5, -.75), (x3, 24, .75), L_OR, base=4.3)
        x4, x5 = sorted((s * 2.25, s * 3))
        p.cube(B, f'tete_cercle_{c}', (x4, 20.25, -2.75), (x5, 26.25, 2.75), ARG, base=3.5)
    gemme_ambre(p, 'tete_gemme', 0, 23.25, 2, z=-2.5)
    gemme_ambre(p, 'tete_gemme_dos', 0, 23.25, 2, z=2.5)
    for k in range(5):
        x = -3.5 + k * 1.75
        p.cube(B, f'dent{k}', (g(x) - .25, 19.75, -.25), (g(x) + .25, 20.5, .25), DENT, base=3.9)
    for i, (x, rz) in enumerate(((-2.5, 25), (0, 0), (2.5, -25))):
        feuille(p, f'feuille{i}', x, 25.75, 2.25, 5 - abs(x) * .4, 'feuillage', rz=rz, base=3.5, croisee=(i == 1))
    return p, MARTEAU


def faux_devoreuse():
    p = projet('skin_faux_devoreuse', 919, 'Faux devoreuse : longue lame-feuille courbe, nervure claire, crochet de racine.')
    manche_devoreur(p, 26)
    p.cube(B, 'douille', (-1.25, 24.5, -1.25), (1.5, 28, 1.25), VERT, base=3.4)
    gemme_ambre(p, 'gemme', .25, 26, 1.5, z=-1.25)
    pts = [(1, 27), (4, 28.5), (7.5, 28.5), (10.75, 27.25), (13.25, 25), (14.75, 22), (15.25, 18.75), (15, 16.5)]
    lame_courbe(p, 'lame', pts, [3.25, 3.25, 3, 2.75, 2.25, 1.75, 1.25, .5], VERT, ARG_C, sillon=('uni', 'lueur_verte'), barbes=DENT)
    feuille(p, 'feuille_dos', -.5, 27.5, 2, 4.5, 'feuillage', rz=35, base=3.6)
    seg(p, 'crochet', (-1, 26), (-3.5, 24.25), .75, .75, ARG, base=3.6)
    miroir_x(p)
    return p, BATON


def lance_devoreuse():
    p = projet('skin_lance_devoreuse', 923, 'Lance devoreuse : pointe-feuille d\'acier et de metal vert, glands de feuilles, ambre.')
    manche_devoreur(p, 23)
    p.cube(B, 'douille', (-1.25, 22, -1.25), (1.25, 24.5, 1.25), VERT, base=3.3)
    gemme_ambre(p, 'gemme', 0, 23.25, 1.25, z=-1.25)
    feuille(p, 'pointe', 0, 24, 4, 8, 'feuillage_sombre', base=3.4, croisee=True)
    p.cube(B, 'pointe_nervure', (-.25, 24, -.25), (.25, 31.5, .25), ARG_C, base=3.9)
    seg(p, 'pointe_bout', (0, 31), (0, 32), .5, .5, ARG_C, base=4.0)
    for s, c in ((1, 'g'), (-1, 'd')):
        feuille(p, f'gland_{c}', s * 1.25, 22.5, 1.5, 3.5, 'feuillage', rz=180 - s * 20, base=3.5)
    return p, BATON


def baton_devoreur():
    p = projet('skin_baton_devoreur', 929, 'Baton devoreur : plante carnivore ouverte au sommet, graine d\'ambre lumineuse.')
    manche_devoreur(p, 22)
    p.cube(B, 'collet', (-1.5, 21.5, -1.5), (1.5, 23, 1.5), VERT, base=3.3)
    for s, c in ((1, 'g'), (-1, 'd')):
        feuille(p, f'feuille_base_{c}', s * 1, 21.75, 2, 4, 'feuillage', rz=-s * 60, base=3.5)
    machoire(p, 'piege', 23, l=3.5, h=4, ouvert=22)
    gemme_ambre(p, 'graine', 0, 25.5, 2.5, z=0)
    return p, BATON


# ====================================================================== set « des coeurs » (Saint-Valentin)
def manche_coeurs(p, y1, larg=1.5, pommeau=True):
    w = larg / 2
    if pommeau:
        p.cube(B, 'pommeau', (-1, -.5, -1), (1, 1.5, 1), RUBIS, base=3.4, rot=(0, 0, 45), pivot=(0, .5, 0))
        p.cube(B, 'pommeau_monture', (-1.25, 1.5, -1.25), (1.25, 2.5, 1.25), OR, base=3.5)
    p.cube(B, 'manche', (-w, 2.5, -w), (w, y1, w), BLANC, base=3.2)
    p.cube(B, 'poignee', (-1, 2.75, -1), (1, 8.5, 1), RUBAN, base=2.8, bord=1, liseret='or', motif=False)
    for i, y in enumerate((2.5, 5.5, 8.5)):
        p.cube(B, f'bague{i}', (-1.25, y, -1.25), (1.25, y + .5, 1.25), OR, base=3.7)
    for i, y in enumerate(range(11, int(y1) - 1, 5)):
        p.cube(B, f'bague_or{i}', (-w - .25, y, -w - .25), (w + .25, y + .75, w + .25), OR, base=3.6)


def noeud(p, nom, y, x=0.0):
    """Noeud de ruban rouge a deux boucles."""
    p.cube(B, nom, (x - .75, y - .75, -1.25), (x + .75, y + .75, 1.25), RUBAN, base=3.0, bord=0, motif=False)
    for s, c in ((1, 'g'), (-1, 'd')):
        x0, x1 = sorted((x + s * .75, x + s * 2.5))
        p.cube(B, f'{nom}_boucle_{c}', (x0, y - 1, -.75), (x1, y + 1, .75), RUBAN, base=3.2, bord=0, motif=False, rot=(0, 0, s * 15), pivot=(x + s * .75, y, 0))


COEUR_EMB = ['.rr.rr.', 'rRRrRRr', 'rRwRRRr', 'rRRRRRr', '.rRRRr.', '..rRr..', '...r...']
PAL_COEUR = {'r': '#a0185e', 'R': '#e0388c', 'w': '#ffc0de'}


def lame_des_coeurs():
    p = projet('skin_lame_des_coeurs', 931, 'Lame des coeurs : lame de cristal rose, garde ronde de marbre cerclee d\'or, coeur, ruban rouge.')
    manche_coeurs(p, 9)
    p.cube(B, 'garde', (-2, 8.75, -1), (2, 11.25, 1), BLANC, base=3.3, rot=(0, 0, 45), pivot=(0, 10, 0))
    p.cube(B, 'garde_cercle', (-2.25, 9, -.75), (2.25, 11, .75), OR, base=3.6)
    deux_faces(p, 'garde', COEUR_EMB, PAL_COEUR, 0, 10)
    for s, c in ((1, 'g'), (-1, 'd')):
        seg(p, f'garde_aile_{c}', (s * 1.75, 10), (s * 4.25, 11.5), 1, .75, OR, base=3.6)
        seg(p, f'garde_aile_bout_{c}', (s * 4.25, 11.5), (s * 4.75, 12.75), .75, .5, OR, base=3.9)
    p.cube(B, 'lame', (-1.5, 11.25, -.5), (1.5, 25.5, .5), ROSE, base=3.0)
    p.cube(B, 'lame_dos', (-1.75, 11.25, -.25), (-1.25, 25, .25), BLANC, base=3.8)
    p.cube(B, 'lame_fil', (1.25, 11.75, -.25), (1.75, 25, .25), ('metal', 'argent'), base=4.0)
    p.cube(B, 'lame_gorge_lueur', (-.25, 12, -.75), (.25, 24, .75), L_ROSE, base=4.3)
    for i, y in enumerate((13, 17.5, 22)):
        p.cube(B, f'lame_cran{i}', (-2.25, y, -.25), (-1.75, y + 1, .25), OR, base=3.9)
    seg(p, 'pointe', (0, 25.25), (.75, 29.5), 2.5, 1, ROSE, base=3.2)
    seg(p, 'pointe_haut', (.75, 29.25), (1.25, 31.5), 1.25, .75, ROSE, base=3.5)
    coeur_plan(p, 'coeur_lueur', -2.75, 27, 2, L_ROSE, base=4.2)
    return p, EPEE


def hache_des_coeurs():
    p = projet('skin_hache_des_coeurs', 937, 'Hache des coeurs : double fer en coeur de metal rose, coeur de marbre, ruban rouge.')
    manche_coeurs(p, 27)
    p.cube(B, 'coeur_fer', (-1.75, 20.5, -1.25), (1.75, 25.5, 1.25), BLANC, base=3.3)
    p.cube(B, 'coeur_fer_cercle', (-2, 22.25, -1.5), (2, 23.75, 1.5), OR, base=3.6)
    for s, c in ((1, 'g'), (-1, 'd')):
        # fer en coeur couche (pointe vers le manche), double epaisseur
        coeur_plan(p, f'fer_{c}', s * 4.75, 23, 7, ROSE_M, base=3.4, rot=(0, 0, s * 90))
        coeur_plan(p, f'fer_arriere_{c}', s * 4.75, 23, 7, ROSE_M, z=-.5, base=3.2, rot=(0, 0, s * 90))
        x0, x1 = sorted((s * 8, s * 8.5))
        p.cube(B, f'fer_fil_{c}', (x0, 20, -.5), (x1, 26, .25), ('metal', 'argent'), base=4.0)
    noeud(p, 'noeud', 19.5)
    coeur_plan(p, 'cime_lueur', 0, 27.25, 2.5, L_ROSE, base=4.2)
    return p, EPEE


def marteau_des_coeurs():
    p = projet('skin_marteau_des_coeurs', 941, 'Marteau des coeurs : masse de marbre cerclee d\'or, embouts roses, coeurs graves, noeud rouge.')
    manche_coeurs(p, 21)
    p.cube(B, 'tete', (-4.5, 20.5, -2.75), (4.5, 26, 2.75), BLANC, base=3.2)
    deux_faces(p, 'tete', COEUR_EMB, PAL_COEUR, 0, 23.25)
    for s, c in ((1, 'g'), (-1, 'd')):
        x0, x1 = sorted((s * 4.5, s * 6))
        p.cube(B, f'embout_{c}', (x0, 20, -3), (x1, 26.5, 3), ROSE_M, base=3.3)
        x2, x3 = sorted((s * 6, s * 6.5))
        p.cube(B, f'embout_face_{c}', (x2, 21.5, -1.5), (x3, 25, 1.5), OR, base=3.7)
        x4, x5 = sorted((s * 3, s * 3.75))
        p.cube(B, f'cercle_{c}', (x4, 20.25, -3), (x5, 26.25, 3), OR, base=3.6)
    coeur_plan(p, 'cime_lueur', 0, 27.75, 2.5, L_ROSE, base=4.2)
    noeud(p, 'noeud', 19.5)
    return p, MARTEAU


def lance_des_coeurs():
    p = projet('skin_lance_des_coeurs', 943, 'Lance des coeurs : longue pointe de cristal rose, collier d\'or au coeur, rubans rouges.')
    manche_coeurs(p, 23)
    p.cube(B, 'collier', (-1.5, 22.5, -1.5), (1.5, 24, 1.5), OR, base=3.5)
    coeur_plan(p, 'collier_coeur', 0, 23.25, 2, ROSE_M, z=-1.75, base=3.8)
    seg(p, 'pointe', (0, 23.75), (0, 30), 2.5, 1, ROSE, base=3.1)
    seg(p, 'pointe_haut', (0, 29.75), (0, 32), 1.25, .75, ROSE, base=3.5)
    p.cube(B, 'pointe_gorge_lueur', (-.25, 24.5, -.75), (.25, 29.5, .75), L_ROSE, base=4.3)
    for s, c in ((1, 'g'), (-1, 'd')):
        seg(p, f'ruban_{c}', (s * .75, 22.5), (s * 2.25, 16.5), .75, .25, RUBAN, base=3.2, bord=0, motif=False)
        seg(p, f'ruban_bas_{c}', (s * 2.25, 16.5), (s * 1.75, 13.5), .75, .25, RUBAN, base=3.0, bord=0, motif=False)
    noeud(p, 'noeud', 22)
    return p, BATON


def baton_des_coeurs():
    p = projet('skin_baton_des_coeurs', 947, 'Baton des coeurs : grand coeur rose lumineux dans un anneau d\'or, petits coeurs en orbite.')
    manche_coeurs(p, 21)
    p.cube(B, 'collet', (-1.5, 20.5, -1.5), (1.5, 22, 1.5), OR, base=3.5)
    p.cube(B, 'anneau', (-4.25, 21.5, -.25), (4.25, 30, .25), ('plan', 'or'), base=3.8, masque=anneau(34, 34, 1, .8), fil=0, no_ao=True, **CF)
    p.cube(B, 'anneau_z', (-.25, 21.5, -4.25), (.25, 30, 4.25), ('plan', 'or'), base=3.6, masque=anneau(34, 34, 1, .8), no_ao=True, **CR)
    coeur_plan(p, 'coeur_lueur', 0, 25.75, 5, L_ROSE, base=4.2)
    coeur_plan(p, 'coeur_dos', 0, 25.75, 5, ROSE, z=-.5, base=3.4)
    for i, (x, y, t) in enumerate(((-5.25, 28.5, 1.5), (5, 23, 1.5), (4.5, 30.25, 1))):
        coeur_plan(p, f'petit_coeur_lueur{i}', x, y, t, L_ROSE, base=4.0)
    p.cube(B, 'cime', (-.5, 29.75, -.5), (.5, 31.5, .5), OR, base=3.9)
    return p, BATON


# ====================================================================== lame fourchue (acier noir, coeur cyan, cuivre)
def lame_bifide():
    p = projet('skin_lame_bifide', 953, 'Lame bifide : acier noir fendu en deux pointes, coeur cyan lumineux, garde de cuivre en ailerons, pointes de braise.')
    p.cube(B, 'pommeau', (-1, 0, -1), (1, 1.75, 1), CUIVRE, base=3.3)
    for s, c in ((1, 'g'), (-1, 'd')):
        seg(p, f'pommeau_griffe_{c}', (s * .75, .5), (s * 1.5, -1), .5, .5, CUIVRE, base=3.8)
    p.cube(B, 'poignee', (-.75, 1.75, -.75), (.75, 8.25, .75), ('cuir', 'cuir_noir'), base=2.6, couture=False)
    for i, y in enumerate((3, 5, 7)):
        p.cube(B, f'bague{i}', (-1, y, -1), (1, y + .5, 1), CUIVRE, base=3.6)
    p.cube(B, 'garde', (-2.5, 8.25, -1.25), (2.5, 10, 1.25), NOIR, base=3.2)
    p.cube(B, 'garde_gemme_lueur', (-.75, 8.5, -1.5), (.75, 9.75, 1.5), L_CYAN, base=4.4)
    for s, c in ((1, 'g'), (-1, 'd')):
        for k, (a, b, w) in enumerate((((2.25, 9), (5, 10.75), 1), ((2, 8.5), (4.25, 7), .75), ((2.5, 9.75), (4.25, 12.5), .75))):
            seg(p, f'aileron{k}_{c}', (s * a[0], a[1]), (s * b[0], b[1]), w, .75, CUIVRE, base=3.5 + .1 * k)
        seg(p, f'aileron_braise_{c}', (s * 5, 10.75), (s * 5.75, 11.25), .75, .5, L_BRAISE, base=4.2)
    # lame large qui se fend en deux pointes, sillon cyan
    p.cube(B, 'lame', (-2, 10, -.5), (2, 20, .5), NOIR, base=3.1)
    p.cube(B, 'lame_sillon_lueur', (-.5, 10.5, -.75), (.5, 21.5, .75), L_CYAN, base=4.3)
    for s, c in ((1, 'g'), (-1, 'd')):
        x0, x1 = sorted((s * 2, s * 2.5))
        p.cube(B, f'lame_fil_{c}', (x0, 10.25, -.25), (x1, 19.75, .25), ('metal', 'acier'), base=3.9)
        seg(p, f'branche_{c}', (s * 1.25, 19.5), (s * 1.75, 28.5), 1.75, 1, NOIR, base=3.2)
        seg(p, f'branche_fil_lueur_{c}', (s * 2.25, 19.75), (s * 2.75, 28.25), .5, .75, L_BRAISE, base=4.0)
        seg(p, f'branche_pointe_{c}', (s * 1.75, 28.25), (s * 1.5, 31.5), 1, .75, OR, base=3.6)
        seg(p, f'branche_braise_{c}', (s * 1.5, 30.5), (s * 1.375, 31.75), .5, .5, L_BRAISE, base=4.3)
    p.cube(B, 'coeur_lueur', (-.75, 21, -.5), (.75, 24.5, .5), L_CYAN, base=4.4, rot=(0, 0, 45), pivot=(0, 22.75, 0))
    p.cube(B, 'coeur_cadre', (-1.25, 20.5, -.25), (1.25, 25, .25), CUIVRE, base=3.6, rot=(0, 0, 45), pivot=(0, 22.75, 0))
    return p, EPEE


TOUS = {
    'lame_devoreuse': lame_devoreuse, 'hache_devoreuse': hache_devoreuse, 'marteau_devoreur': marteau_devoreur, 'faux_devoreuse': faux_devoreuse,
    'lance_devoreuse': lance_devoreuse, 'baton_devoreur': baton_devoreur,
    'lame_des_coeurs': lame_des_coeurs, 'hache_des_coeurs': hache_des_coeurs, 'marteau_des_coeurs': marteau_des_coeurs,
    'lance_des_coeurs': lance_des_coeurs, 'baton_des_coeurs': baton_des_coeurs,
    'lame_bifide': lame_bifide,
}
