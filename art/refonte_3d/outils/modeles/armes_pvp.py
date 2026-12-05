#!/usr/bin/env python3
"""Les vingt armes PvP de gladiateur (pvp_<classe>_<0-4>_arme) : glaive, baton, arc, marteau.
Meme echelle de rangs que les panoplies PvP (bronze, fer, acier, acier noir, or) : rouge de l'arene, lauriers au dernier rang."""
from kit_armure_skin import PAL
from kit_panoplie import palette
from kit_armes import epee, baton, marteau, arc, tete_cristal, tete_orbe, tete_anneaux, tete_ailes, tete_ailettes, tete_cloutee, tete_bloc, orn_lames, orn_ailes, \
    seg, paire, B, g
from panoplies_pvp import blason, laurier
from armure_paladin_solaire import aile
from kit import CF


def pal(*a, **k):
    return {**PAL, **palette(*a, **k)}


NOMS = ('bronze', 'fer', 'acier', 'acier noir', 'or')
# lame / tete, ferrures, garde, lueur
RANGS = [
    dict(A=('metal', 'cuivre'), G=('metal', 'cuivre_sombre'), L=None, pal=pal('cuivre', 'rouge')),
    dict(A=('metal', 'fer'), G=('metal', 'cuivre'), L=None, pal=pal('cuivre', 'rouge')),
    dict(A=('metal', 'acier'), G=('metal', 'or'), L=('uni', 'lueur_rouge'), pal=pal('or', 'rouge', 'lueur_rouge')),
    dict(A=('metal', 'fer_noir'), G=('metal', 'or'), L=('uni', 'lueur_rouge'), pal=pal('or', 'rouge', 'lueur_rouge')),
    dict(A=('metal', 'or'), G=('metal', 'or'), L=('uni', 'lueur_rouge'), pal=pal('or', 'rouge', 'lueur_rouge')),
]
K_ROUGE = ('cuir', 'cuir_rouge')


def laurier_plan(p, nom, x, y, rampe='or', taille=3):
    """Couronne de laurier (plan) posee de face."""
    n = int(taille * 4) - (int(taille * 4) % 2) + 1
    rows = laurier(n, '#', '#', .55)
    p.cube(B, nom, (x - taille / 2, y, -.25), (x + taille / 2, y + taille, .25), ('plan', rampe), base=4.0, masque=rows, no_ao=True, **CF)


# ---------------------------------------------------------------------- glaives (Guerrier)
def glaive(i):
    r = RANGS[i]
    key = f'pvp_guerrier_{i}_arme'

    def extra(p, d):
        if i == 4:
            laurier_plan(p, 'talon_laurier', 0, d['y0'] + .25, 'or', 3)

    c = dict(A=r['A'], F=('metal', 'argent') if i >= 2 else r['A'], G=r['G'], K=K_ROUGE, pal=r['pal'], profil='large', lame_l=4 + .5 * (i >= 3), pointe=28.5,
             garde='croix' if i >= 3 else 'droite', garde_l=5.5 + i * .5, pommeau='joyau' if i >= 2 else 'disque', gemme='rouge', sections=4,
             talon=i >= 1, emb_talon=['5...5', '.5.5.', '..R..', '.5.5.', '5...5'] if i in (1, 2, 3) else None, extra=extra)
    if r['L']:
        c.update(L=r['L'], gorge_lueur=r['L'])
    return lambda: epee(key, 6000 + i * 11, f'Glaive de gladiateur ({NOMS[i]}) : lame large a gorge, garde {"en croix" if i >= 3 else "droite"}, fusee de cuir rouge.', c)


# ---------------------------------------------------------------------- batons (Mage)
def t_pvp_mage(i):
    def t(p, c, y):
        if i <= 1:
            tete_cristal(p, c, y, h=5 + i, griffes=3 + i, large=1)
        elif i == 2:
            tete_orbe(p, c, y, r=3)
        elif i == 3:
            tete_anneaux(p, c, y)
        else:
            tete_ailes(p, c, y)
            tete_cristal(p, c, y, h=6, griffes=4, large=1.25)
            laurier_plan(p, 'laurier', 0, y - 1.5, 'or', 4)
    return t


def baton_pvp(i):
    r = RANGS[i]
    key = f'pvp_mage_{i}_arme'
    c = dict(W=('bois', 'bois_sombre') if i < 3 else ('metal', 'fer_noir'), G=r['G'], K=K_ROUGE, pal=r['pal'], tete=t_pvp_mage(i), cristal='rouge',
             anneau='or' if i >= 2 else 'cuivre', aile='or', hampe_haut=21 if i >= 2 else 22, runes_hampe=bool(r['L']))
    if r['L']:
        c['L'] = r['L']
    return lambda: baton(key, 6100 + i * 11, f'Baton de gladiateur ({NOMS[i]}) : cristal rouge de l\'arene, ferrures de {NOMS[i]}.', c)


# ---------------------------------------------------------------------- arcs (Archer)
def arc_pvp(i):
    r = RANGS[i]
    key = f'pvp_archer_{i}_arme'
    mats = [r['A'] if k % 2 == 0 else ('bois', 'bois_sombre') for k in range(6)]

    def orn(p, c, v_of, U):
        if i >= 2:
            orn_lames(p, c, v_of, U)
        if i == 4:
            orn_ailes(p, c, v_of, U)

    c = dict(W=('bois', 'bois_sombre'), G=r['G'], K=K_ROUGE, branche_mats=mats, profil='recourbe' if i >= 1 else 'long', lame=r['A'], aile='or',
             ornement=orn, gemme_poignee=i >= 2, plume='rouge' if False else 'plume_blanche')
    if r['L']:
        c.update(L=r['L'], corde_lueur='lueur_rouge' if i >= 3 else None, fleche_lueur=i >= 3, pointe=r['L'] if i >= 3 else ('metal', 'acier'))
    f = lambda tirage=None: arc(key, 6200 + i * 11, f'Arc de gladiateur ({NOMS[i]}) : branches cerclees de {NOMS[i]}, poignee de cuir rouge.', c, tirage)
    f.arc = True
    return f


# ---------------------------------------------------------------------- marteaux (Tank)
def t_pvp_tank(i):
    def t(p, c, y):
        if i == 0:
            tete_ailettes(p, c, y, h=5, r=2.5, diag=False)
        elif i == 1:
            tete_cloutee(p, c, y, r=2.25)
        else:
            tete_bloc(p, c, y, l=8 + i, h=5 + .5 * (i - 2), e=4, nom='masse')
            if i >= 3:
                paire(p, 'masse_pic', (g((8 + i) / 2 + .75), y + 2, -.5), (g((8 + i) / 2 + 2), y + 3, .5), c['G'], base=3.9)
            if i == 4:
                laurier_plan(p, 'laurier', 0, y + 6, 'or', 4)
    return t


def marteau_pvp(i):
    r = RANGS[i]
    key = f'pvp_tank_{i}_arme'
    c = dict(W=('bois', 'bois_sombre'), G=r['G'], P=r['A'], S=r['G'], K=K_ROUGE, pal=r['pal'], tete=t_pvp_tank(i), emb=blason(11) if i >= 2 else None,
             faces_lueur=i >= 3, hampe_haut=19 if i >= 2 else 18, pommeau='joyau' if i >= 2 else 'disque', gemme='rouge')
    if r['L']:
        c['L'] = r['L']
    return lambda: marteau(key, 6300 + i * 11, f'Marteau de gladiateur ({NOMS[i]}) : tete de {NOMS[i]}, blason aux glaives croises.', c)


TOUS = {}
for _i in range(5):
    TOUS[f'pvp_guerrier_{_i}_arme'] = glaive(_i)
    TOUS[f'pvp_mage_{_i}_arme'] = baton_pvp(_i)
    TOUS[f'pvp_archer_{_i}_arme'] = arc_pvp(_i)
    TOUS[f'pvp_tank_{_i}_arme'] = marteau_pvp(_i)
