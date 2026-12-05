#!/usr/bin/env python3
"""Les vingt panoplies de gladiateur (ItemDefs : pvp_<classe>_<0-4>, niveaux 1, 21, 41, 61, 81).
Chaque classe garde son style (kit_tank, kit_guerrier, kit_mage, kit_archer) ; l'arene leur donne une identite commune :
ecarlate et metal de rang (bronze, fer, acier, acier noir, or), cimiers de crin rouge, glaives croises et couronne de laurier
(le laurier d'or sur le casque est reserve au rang 5, celui des champions). Lueur rouge a partir du rang 3."""
import math

from kit import CF, CR
from kit_armure_skin import PAL
from kit_panoplie import palette, grille, texte, superpose, runes, cadre
from kit_tank import tank
from kit_guerrier import guerrier, motif, EPEES
from kit_mage import mage
from kit_archer import archer, feuille, fleches

H = 'head'


def pal(*a, **k):
    return {**PAL, **palette(*a, **k)}


def M(peintre, rampe, **o):
    return (peintre, rampe, o) if o else (peintre, rampe)


# ---------------------------------------------------------------------- motifs de l'arene
def laurier(n, c='5', d='3', ouvert=.55):
    """Couronne de laurier : deux branches qui se rejoignent en bas, ouvertes en haut ; feuilles en amande couchees le long de la tige, alternees dehors / dedans."""
    g = grille(n, n)
    m = (n - 1) / 2
    R = n / 2 - 2.2
    for y in range(n):
        for x in range(n):
            a = math.atan2(x - m, -(y - m))
            if abs(a) > ouvert + .1 and abs(math.hypot(x - m, y - m) - R) < .5:
                g[y][x] = d
    pas = 2.4 / R
    k, a = 0, ouvert + .2
    while a < math.pi - .15:
        dr = 1.2 if k % 2 == 0 else -1.2
        for s in (1, -1):
            cx, cy = m + s * math.sin(a) * (R + dr), m - math.cos(a) * (R + dr)
            tx, ty = s * math.cos(a), math.sin(a)                 # tangente (vers le haut de la branche)
            for y in range(n):
                for x in range(n):
                    u, v = (x - cx) * tx + (y - cy) * ty, -(x - cx) * ty + (y - cy) * tx
                    if (u / 1.5) ** 2 + (v / .75) ** 2 <= 1:
                        g[y][x] = c
        a += pas
        k += 1
    return texte(g)


def centre(rows, w, h):
    """Place un motif au centre d'une grille w x h (pour le superposer a un autre)."""
    g = grille(w, h)
    mh, mw = len(rows), max(len(r) for r in rows)
    y0, x0 = (h - mh) // 2, (w - mw) // 2
    for y, r in enumerate(rows):
        for x, ch in enumerate(r):
            if ch != '.':
                g[y0 + y][x0 + x] = ch
    return texte(g)


def blason(n=21, epees='5', creux='3', c='5', d='3'):
    """Laurier et glaives croises : l'embleme des gladiateurs."""
    return superpose(laurier(n, c, d), centre(motif(EPEES, epees, creux), n, n))


# ---------------------------------------------------------------------- pieces communes
def crin(p, y0, rampe='rouge', G=('metal', 'or')):
    """Cimier de crin de cheval, d'avant en arriere, qui retombe sur la nuque."""
    p.slot = 'head'
    p.cube(H, 'crin_support', (-.5, y0, -4.25), (.5, y0 + .5, 4.5), G, base=3.5)
    p.cube(H, 'crin', (-.75, y0 + .5, -4.75), (.75, y0 + 3, 5), ('poils_longs', rampe), base=3.4, l=1, h=10)
    p.cube(H, 'crin_queue', (-.5, y0 - 3.5, 5), (.5, y0 + 2.5, 6.25), ('poils_longs', rampe), base=3.0, l=1, h=12)


def couronne_laurier(p, r, y, rampe='or'):
    """Couronne de laurier d'or posee sur le casque (rang des champions)."""
    p.slot = 'head'
    p.cube(H, 'laurier_bande', (-r, y, -r), (r, y + .5, r), ('metal', rampe), base=3.6)
    f = feuille(4, 9)
    for i, x in enumerate((1.25, 2.5, 3.75)):
        p.sym(H, f'laurier_avant{i}', (x - .5, y - .25, -r - .5), (x + .5, y + 2, -r - .25), ('plan', rampe), base=4.0 - .2 * i, masque=f, no_ao=True,
              rot=(0, 0, -20 - 10 * i), pivot=(x, y + .25, -r - .375), **CF)
    for i, z in enumerate((-3, -1.5, 0, 1.5, 3)):
        p.sym(H, f'laurier_cote{i}', (r + .25, y - .25, z - .5), (r + .5, y + 2, z + .5), ('plan', rampe), base=3.8 - .1 * i, masque=f, no_ao=True,
              rot=(25, 0, 0), pivot=(r + .375, y + .25, z), **CR)


def avec(*fns):
    def extra(p):
        for f in fns:
            f(p)
    return extra


# ---------------------------------------------------------------------- les cinq rangs de l'arene
RANGS = [
    dict(nom='bronze', P=M('plaque_ornee', 'cuivre', liseret='cuivre_sombre'), S=M('plaque_ornee', 'cuivre_sombre', liseret='cuivre'), G=('metal', 'cuivre'),
         L=None, C=M('tissu', 'rouge', liseret='cuivre'), pal=pal('cuivre', 'rouge')),
    dict(nom='fer', P=M('plaque_ornee', 'fer', liseret='cuivre'), S=M('plaque_ornee', 'acier', liseret='cuivre'), G=('metal', 'cuivre'),
         L=None, C=M('tissu', 'rouge', liseret='cuivre'), pal=pal('cuivre', 'rouge')),
    dict(nom='acier', P=M('plaque_ornee', 'acier', liseret='or'), S=M('plaque_ornee', 'argent', liseret='or'), G=('metal', 'or'),
         L=('uni', 'lueur_rouge'), C=M('tissu', 'rouge', liseret='or'), pal=pal('or', 'rouge', 'lueur_rouge')),
    dict(nom='acier noir', P=M('plaque_ornee', 'fer_noir', liseret='or'), S=M('plaque_ornee', 'acier', liseret='or'), G=('metal', 'or'),
         L=('uni', 'lueur_rouge'), C=M('tissu', 'rouge', liseret='or'), pal=pal('or', 'rouge', 'lueur_rouge')),
    dict(nom='or', P=M('plaque_ornee', 'or', liseret='rouge'), S=M('plaque_ornee', 'obsidienne', liseret='or'), G=('metal', 'or'),
         L=('uni', 'lueur_rouge'), C=M('tissu', 'rouge', liseret='or'), pal=pal('or', 'rouge', 'lueur_rouge')),
]
NIV = (1, 21, 41, 61, 81)


def desc(cls, i, texte_):
    return f'Gladiateur {cls} {i + 1} (PvP, niveau {NIV[i]}, {RANGS[i]["nom"]}) : {texte_}'


# ====================================================================== Tank
def tank_pvp(i):
    R = RANGS[i]
    P, S, G, L, C, pa = R['P'], R['S'], R['G'], R['L'], R['C'], R['pal']
    base = dict(P=P, S=S, G=G, L=L, C=C, pal=pa, K=('cuir', 'cuir'), M=('mailles', 'fer' if i < 3 else 'fer_noir'))
    cfg = [
        dict(casque='armet', epaules='rond', tabard=True, emb_tabard=laurier(13), manches_mailles=True, cuisses_mailles=True,
             extra=lambda p: crin(p, 33.75), texte='armet au crin rouge, plates de bronze, tabard ecarlate au laurier.'),
        dict(casque='grand_heaume', grille=True, croix_face=False, epaules='bouclier', ecu=S, emb_epaule=motif(EPEES, '5', 'k'), tabard=True,
             emb_tabard=laurier(13), emb_dos=blason(19), extra=lambda p: crin(p, 33.25),
             texte='grand heaume grille au crin rouge, spallieres-boucliers aux glaives, fer et cuivre.'),
        dict(casque='armet', epaules='massif', medaillon='or', emb_torse=blason(17), cape=True, emb_cape=blason(23), rinceaux=True,
             extra=lambda p: crin(p, 33.75), texte='armet au crin rouge, spallieres massives, acier cisele d\'or, cape ecarlate aux glaives.'),
        dict(casque='grand_heaume', grille=True, croix_face=False, epaules='pointes', corne=('metal', 'or'), runes=runes(24, 6, 'L', 11),
             L_runes=('uni', 'lueur_rouge'), emb_torse=blason(17, 'R'), cape=True, emb_cape=blason(23, 'R'), genou_pointe=True,
             extra=lambda p: crin(p, 33.25, 'rouge'), texte='grand heaume grille, spallieres a pointes, runes ardentes, acier noir et or.'),
        dict(casque='armet', epaules='massif', medaillon='rouge', rinceaux=True, emb_torse=blason(17, 'R'), cape=True, emb_cape=blason(23, 'R'),
             tabard=True, emb_tabard=laurier(13), extra=avec(lambda p: crin(p, 33.75), lambda p: couronne_laurier(p, 5.25, 30.75)),
             texte='armet a la couronne de laurier d\'or et au crin rouge, plates d\'or et d\'obsidienne, cape des champions.'),
    ][i]
    t = cfg.pop('texte')
    return tank(f'panoplie_pvp_tank_{i}', 1501 + i * 7, desc('Tank', i, t), {**base, **cfg})


# ====================================================================== Guerrier
def guerrier_pvp(i):
    R = RANGS[i]
    P, S, G, L, C, pa = R['P'], R['S'], R['G'], R['L'], R['C'], R['pal']
    base = dict(P=P, S=S, G=G, L=L, C=C, pal=pa, K=('cuir', 'cuir'), M=('mailles', 'cuivre' if i == 0 else 'fer'))
    cfg = [
        dict(casque='galea', crin='rouge', torse='cuir', epaules='acier', manches='cuir', cuisses='cuir', tabard=True, emb_tabard=laurier(13),
             genou_pointe=False, dague=True, texte='galea au crin rouge, cuir et bronze, manica de bronze, jupe de lanieres.'),
        dict(casque='barbute', torse='lorica', epaules='lames', manches='plaques', cuisses='cuir', baudrier=False, emb_torse=blason(17), medaillon='cuivre',
             genou_pointe=False, extra=lambda p: crin(p, 34.5), texte='barbute au crin rouge, lorica segmentee de fer, epaules en lames.'),
        dict(casque='galea', crin='rouge', torse='plates', epaules='pointes', corne=('metal', 'acier'), manches='plaques', cuisses='plaques', jupe='tassettes',
             cape=True, emb_cape=blason(23), emb_torse=blason(17), medaillon='fer', brassard_lueur=True,
             texte='galea au crin rouge, plates d\'acier ciselees d\'or, spalliere a pointes, cape aux glaives.'),
        dict(casque='heaume_lames', pics='or_corne', torse='lorica', epaules='lames', manches='plaques', cuisses='plaques', jupe='tassettes', baudrier=False,
             cape=True, emb_cape=blason(23, 'R'), emb_torse=blason(17, 'R'), medaillon='fer', brassard_lueur=True, emb_lueur=True,
             brassard=M('plaque_ornee', 'fer_noir', liseret='or'), texte='heaume a crete de lames, lorica d\'acier noir et or, brassards ardents.'),
        dict(casque='galea', crin='rouge', torse='plates', epaules='pointes', corne=('metal', 'or'), manches='plaques', cuisses='plaques', jupe='tassettes',
             cape=True, emb_cape=blason(23, 'R'), emb_torse=blason(17, 'R'), medaillon='rouge', emb_lueur=True, brassard_lueur=True,
             brassard=M('plaque_ornee', 'or', liseret='rouge'), revers_fourrure=False, extra=lambda p: couronne_laurier(p, 5.25, 30.25),
             texte='galea a la couronne de laurier d\'or, plates d\'or et d\'obsidienne, cape des champions.'),
    ][i]
    t = cfg.pop('texte')
    return guerrier(f'panoplie_pvp_guerrier_{i}', 1601 + i * 7, desc('Guerrier', i, t), {**base, **cfg})


# ====================================================================== Mage
def mage_pvp(i):
    R = RANGS[i]
    P, G, L, pa = R['P'], R['G'], R['L'], R['pal']
    li = G[1]
    base = dict(C=M('tissu', 'rouge', liseret=li), C2=M('tissu', 'nuit', liseret=li), G=G, P=P, L=L, pal=pa, lueur_runes='lueur_rouge')
    cfg = [
        dict(tete=['capuche'], hanche='sacoche', amulette=False, emb_pan=laurier(13), texte='capuche et robe ecarlates, pan nuit au laurier, cuivre.'),
        dict(tete=['capuche', 'masque'], plastron=True, brassards=True, mantelet=False, amulette=False, hanche='grimoire', reliure='rouge',
             emb_jupe=laurier(15), texte='capuche et demi-masque de fer, plastron et brassards sur la robe ecarlate.'),
        dict(tete=['cercle', 'masque'], gemme='rouge', epaulieres=True, plastron=True, mantelet=False, hanche='fioles', cape=True, cape_C=M('tissu', 'nuit', liseret='or'),
             emb_cape=blason(23, '5', 'k'), emb_pan=laurier(13, '5', '3'), texte='diademe au rubis et masque d\'acier, plastron et spallieres d\'acier, runes ardentes, cape nuit aux glaives.'),
        dict(tete=['capuche', 'masque'], epaulieres=True, plastron=True, brassards=True, mantelet=False, amulette=False, hanche='grimoire', reliure='nuit',
             cape=True, cape_C=M('tissu', 'nuit', liseret='or'), emb_cape=blason(23, 'R'), emb_jupe=laurier(15, 'R', 'r'),
             texte='capuche et masque d\'acier noir, spallieres et brassards aux runes ardentes, cape aux glaives.'),
        dict(tete=['capuche'], epaulieres=True, plastron=True, mantelet=False, flottants='orbes', hanche='grimoire', reliure='rouge', cape=True,
             cape_C=M('tissu', 'nuit', liseret='or'), emb_cape=blason(23, 'R'), emb_pan=laurier(13, '5', '3'), emb_jupe=laurier(15, '5', '3'),
             extra=lambda p: couronne_laurier(p, 5.75, 30.5), texte='capuche a la couronne de laurier d\'or, plastron d\'or, orbes ardents, cape des champions.'),
    ][i]
    t = cfg.pop('texte')
    return mage(f'panoplie_pvp_mage_{i}', 1701 + i * 7, desc('Mage', i, t), {**base, **cfg})


# ====================================================================== Archer
def archer_pvp(i):
    R = RANGS[i]
    P, G, L, pa = R['P'], R['G'], R['L'], R['pal']
    li = G[1]
    base = dict(K=('cuir', 'cuir_noir' if i >= 3 else 'cuir'), K2=('cuir', 'cuir_rouge'), C=M('tissu', 'rouge', liseret=li), C2=M('tissu', 'nuit', liseret=li),
                G=G, P=P, L=L, pal=pa, plume='plume_blanche' if i < 3 else 'rouge', lacet='5')
    cfg = [
        dict(tete=['calotte'], torse='lace', col='echarpe', hanche='dague', emb_carquois=fleches(7, '5', 'R', '6'),
             texte='calotte de cuir rivetee, echarpe ecarlate, justaucorps lace, bronze.'),
        dict(tete=['capuche', 'masque_bas'], masque=M('tissu', 'nuit', liseret=li), torse='brigandine', col='collerette', collerette=M('tissu', 'rouge', liseret=li),
             couteaux=True, emb_carquois=fleches(7, '5', 'R', '6'), texte='capuche et foulard, brigandine rivetee de fer, couteaux de lancer.'),
        dict(tete=['capuche', 'demi_masque'], torse='plastron', col='montant', epauliere='metal', greve=P, garde=P, broche=True, gemme='rouge',
             emb_torse=blason(13), emb_garde=fleches(11, '5', 'R', '6'), emb_carquois=fleches(7, '5', 'R', '6'), brassard_lueur=True,
             texte='capuche ecarlate et loup de cuir, plastron moule a arete d\'or, epauliere et greves d\'acier.'),
        dict(tete=['calotte', 'demi_masque'], torse='brigandine', col='echarpe', cape=True, cape_C=M('tissu', 'rouge', liseret='or'), emb_cape=blason(23, 'R'),
             epauliere='metal', greve=P, garde=P, couteaux=True, lame='or', brassard_lueur=True, fleches_lueur=True, emb_garde=runes(16, 8, 'L', 3),
             texte='calotte et loup d\'acier noir, brigandine d\'or, cape aux glaives, fleches ardentes.'),
        dict(tete=['capuche'], capuche=M('tissu', 'rouge', liseret='or'), torse='plastron', plastron=P, col='montant', cape=True,
             cape_C=M('tissu', 'nuit', liseret='or'), emb_cape=blason(23, 'R'), epauliere='metal', greve=P, garde=P, broche=True, gemme='rouge',
             emb_torse=blason(13), emb_garde=fleches(11, '5', 'R', '6'), brassard_lueur=True, fleches_lueur=True,
             extra=lambda p: couronne_laurier(p, 5.75, 30.5), texte='capuche a la couronne de laurier d\'or, plastron d\'or, cape des champions, fleches ardentes.'),
    ][i]
    t = cfg.pop('texte')
    return archer(f'panoplie_pvp_archer_{i}', 1801 + i * 7, desc('Archer', i, t), {**base, **cfg})


TOUS = {}
for _cls, _fn in (('tank', tank_pvp), ('guerrier', guerrier_pvp), ('mage', mage_pvp), ('archer', archer_pvp)):
    for _i in range(5):
        TOUS[f'pvp_{_cls}_{_i}'] = (lambda f, i: (lambda: f(i)))(_fn, _i)
