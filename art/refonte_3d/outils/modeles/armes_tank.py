#!/usr/bin/env python3
"""Les onze masses et marteaux du Tank (ItemDefs.WEAPONS, HAMMER), du niveau 1 au niveau 95 (kit_armes.marteau)."""
from kit_armure_skin import PAL
from kit_panoplie import palette, tour, croix, etoile, runes, lys, superpose
from kit_armes import marteau, tete_ailettes, tete_cloutee, tete_bloc, seg, paire, deux_faces, B, g
from armure_paladin_solaire import aile
from kit import CF


def pal(*a, **k):
    return {**PAL, **palette(*a, **k)}


def _m(key, seed, desc, **c):
    return lambda: marteau(key, seed, desc, c)


BOIS = ('bois', 'bois')
BOIS_S = ('bois', 'bois_sombre')


def rivets(p, nom, x0, x1, y, z, G, n=3):
    """Rangee de rivets sur une face avant et arriere (z = demi-epaisseur)."""
    for i in range(n):
        x = g(x0 + (x1 - x0) * (i + .5) / n)
        for k, s in enumerate((-1, 1)):
            zz = s * z
            p.cube(B, f'{nom}{i}_{k}', (x - .25, y - .25, min(zz, zz + s * .25)), (x + .25, y + .25, max(zz, zz + s * .25)), G, base=3.9)


# ---------------------------------------------------------------------- tetes
def t_garde(p, c, y):
    tete_ailettes(p, c, y, h=5, r=2.5, diag=False)


def t_cloutee(p, c, y):
    tete_cloutee(p, c, y, r=2.25)


def t_bastion(p, c, y):
    tete_bloc(p, c, y, l=8, h=5, e=4, nom='masse')
    G = c['G']
    for i, x in enumerate((-3.5, -1.25, 1.25, 3.5)):      # creneaux de forteresse sur le dessus
        p.cube(B, f'creneau{i}', (x - .75, y + 5, -1.5), (x + .75, y + 6.25, 1.5), c['P'], base=3.4)
    p.cube(B, 'masse_assise', (-4.25, y + 1.5, -2.25), (4.25, y + 2, 2.25), G, base=3.6)


def t_forgeron(p, c, y):
    P, S, G = c['P'], c['S'], c['G']
    p.cube(B, 'masse', (-3, y, -1.75), (3, y + 4, 1.75), P, base=3.3)
    p.cube(B, 'masse_table', (3, y - .25, -2), (4.5, y + 4.25, 2), S, base=3.7)          # table de frappe
    p.cube(B, 'masse_panne', (-5, y + .75, -1.25), (-3, y + 3.25, 1.25), P, base=3.4)    # panne effilee
    p.cube(B, 'masse_panne_fil', (-5.75, y + 1.5, -.75), (-5, y + 2.5, .75), S, base=3.9)
    paire(p, 'masse_cercle', (2, y - .25, -2), (2.5, y + 4.25, 2), G, base=3.6)
    rivets(p, 'rivet', -2, 2, y + 3.25, 1.75, G, n=3)
    p.cube(B, 'masse_coin', (-.5, y + 4, -.5), (.5, y + 4.75, .5), G, base=3.8)        # coin de fixation


def t_colosse(p, c, y):
    tete_bloc(p, c, y, l=10, h=6, e=5, nom='masse')
    G = c['G']
    p.cube(B, 'masse_ceinture', (-1.25, y - .25, -2.75), (1.25, y + 6.25, 2.75), G, base=3.5)
    rivets(p, 'rivet', -2.5, 2.5, y + 1, 2.75, ('metal', 'acier'), n=3)
    rivets(p, 'rivet_h', -2.5, 2.5, y + 5, 2.75, ('metal', 'acier'), n=3)
    paire(p, 'masse_pic', (5.75, y + 2.5, -.75), (7, y + 3.5, .75), ('metal', 'acier'), base=3.9)


def t_templier(p, c, y):
    tete_ailettes(p, c, y, h=6, r=3, diag=True)
    G = c['G']
    # croix patee au sommet
    p.cube(B, 'croix_pied', (-.5, y + 6.75, -.5), (.5, y + 10, .5), G, base=3.8)
    p.cube(B, 'croix_bras', (-1.75, y + 8.25, -.5), (1.75, y + 9.25, .5), G, base=3.8)


def t_gardien(p, c, y):
    tete_ailettes(p, c, y, h=6.5, r=3.25, diag=True)
    G = c['G']
    p.sym(B, 'aile', (1.5, y + 2, -.25), (6, y + 8.5, .25), ('plan', c.get('aile', 'argent')), base=3.9, masque=aile(18, 26), fil=1, no_ao=True, **CF)
    p.cube(B, 'aureole', (-1.5, y + 8.5, -.25), (1.5, y + 9, .25), G, base=3.9)


def t_runique(p, c, y):
    tete_bloc(p, c, y, l=9, h=5.5, e=4, nom='masse')
    L = c['L']
    for i, x in enumerate((-3, 3)):                     # sillons de runes lumineuses
        p.cube(B, f'masse_runes_lueur{i}', (x - .5, y + 1, -2.25), (x + .5, y + 4.5, 2.25), L, base=4.3)
    p.cube(B, 'masse_dessus', (-3.5, y + 5.5, -1.5), (3.5, y + 6, 1.5), c['G'], base=3.7)


def t_titan(p, c, y):
    tete_bloc(p, c, y, l=10, h=6.5, e=5, nom='masse')
    L, G = c['L'], c['G']
    # fissures de lave : bandes lumineuses en retrait sur les flancs et le dessus
    p.cube(B, 'masse_fissure_lueur', (-3.5, y + 3, -2.75), (3.5, y + 3.5, 2.75), L, base=4.3)
    p.cube(B, 'masse_fissure2_lueur', (-.25, y + .5, -2.75), (.25, y + 6, 2.75), L, base=4.3)
    for i, (a, b) in enumerate((((-4.5, y + 6.5), (-5.5, y + 8.25)), ((4.5, y + 6.5), (5.5, y + 8.25)), ((-2, y + 6.5), (-2.25, y + 7.75)), ((2, y + 6.5), (2.25, y + 7.75)))):
        seg(p, f'masse_corne{i}', a, b, .75, 1.5, G, base=3.6)


def t_rois(p, c, y):
    tete_bloc(p, c, y, l=10, h=6, e=4.5, nom='masse')
    G = c['G']
    # couronne a fleurons sur le dessus, joyaux
    p.cube(B, 'couronne', (-3, y + 6, -1.75), (3, y + 6.75, 1.75), G, base=3.6)
    for i, x in enumerate((-2.5, 0, 2.5)):
        p.cube(B, f'fleuron{i}', (x - .5, y + 6.75, -.5), (x + .5, y + 8.25 + (.75 if x == 0 else 0), .5), G, base=3.9)
    paire(p, 'joyau', (3.5, y + 2.5, -.75), (4, y + 3.5, .75), ('cristal', 'rouge'), base=4.2)


def t_egide(p, c, y):
    tete_bloc(p, c, y, l=10, h=6.5, e=5, nom='masse')
    G, L = c['G'], c['L']
    p.sym(B, 'aile', (2, y + 3.5, -.25), (7.25, y + 11, .25), ('plan', c.get('aile', 'or')), base=3.9, masque=aile(20, 30), fil=1, no_ao=True, **CF)
    p.cube(B, 'masse_soleil_lueur', (-1, y + 6.5, -1), (1, y + 8.5, 1), L, base=4.3, rot=(0, 45, 0), pivot=(0, y + 6.5, 0))
    p.cube(B, 'masse_dessus', (-3.75, y + 6.5, -2), (3.75, y + 7, 2), G, base=3.7)


TOUS = {
    'masse_garde': _m('masse_garde', 4011, 'Masse de la garde : ailettes d\'acier, hampe de bois cerclee de fer.',
                      W=BOIS, G=('metal', 'fer'), P=('metal', 'acier'), pal=pal('acier', 'rouge'), tete=t_garde, bagues=2),
    'masse_cloutee': _m('masse_cloutee', 4023, 'Masse cloutee : boule de fer herissee de clous d\'acier.',
                        W=BOIS, G=('metal', 'fer'), P=('metal', 'fer_noir'), clous=('metal', 'acier'), pal=pal('fer', 'rouge'), tete=t_cloutee),
    'marteau_bastion': _m('marteau_bastion', 4037, 'Marteau bastion : bloc de fer a creneaux, tour gravee sur les flancs.',
                          W=BOIS_S, G=('metal', 'acier'), P=('metal', 'fer'), S=('metal', 'acier'), pal=pal('acier', 'rouge'), tete=t_bastion, emb=tour('5', 'k')),
    'marteau_forgeron': _m('marteau_forgeron', 4049, 'Marteau du forgeron : table de frappe, panne effilee, cercles de cuivre.',
                           W=BOIS, G=('metal', 'cuivre'), P=('metal', 'acier'), S=('metal', 'argent'), K=('cuir', 'cuir'), pal=pal('cuivre', 'rouge'), tete=t_forgeron,
                           hampe_haut=19),
    'marteau_colosse': _m('marteau_colosse', 4061, 'Marteau du colosse : enorme bloc de fer noir riveté, pics de frappe.',
                          W=BOIS_S, G=('metal', 'rouille'), P=('metal', 'fer_noir'), S=('metal', 'fer'), pal=pal('fer', 'rouge'), tete=t_colosse, hampe_haut=19,
                          pommeau='pointe'),
    'masse_templier': _m('masse_templier', 4073, 'Masse du templier : ailettes d\'argent, croix d\'or au sommet, coeur sacre.',
                         W=BOIS_S, G=('metal', 'or'), P=('metal', 'argent'), L=('uni', 'lueur_or'), K=('cuir', 'cuir_rouge'), pal=pal('or', 'rouge'), tete=t_templier,
                         pommeau='joyau', gemme='rouge'),
    'masse_gardien': _m('masse_gardien', 4089, 'Masse du gardien : ailettes d\'argent, ailes sacrees, coeur bleu.',
                        W=('metal', 'argent'), G=('metal', 'or'), P=('metal', 'argent'), L=('uni', 'lueur_bleue'), K=('cuir', 'cuir_nuit'), pal=pal('or', 'saphir'),
                        tete=t_gardien, aile='argent', pommeau='joyau'),
    'marteau_runique': _m('marteau_runique', 4101, 'Marteau runique : acier bleu, sillons de runes lumineuses, faces gravees.',
                          W=BOIS_S, G=('metal', 'argent'), P=('metal', 'acier_bleu'), S=('metal', 'argent'), L=('uni', 'lueur_bleue'), pal=pal('argent', 'saphir', lueur='lueur_bleue'),
                          tete=t_runique, emb=runes(16, 6, 'L', 7), faces_lueur=True, hampe_haut=19, pommeau='joyau'),
    'marteau_titan': _m('marteau_titan', 4113, 'Marteau du titan : obsidienne fendue de lave, cornes de fer noir.',
                        W=('metal', 'fer_noir'), G=('metal', 'fer_noir'), P=('metal', 'obsidienne'), S=('metal', 'cuivre_sombre'), L=('uni', 'lueur_rouge'),
                        K=('cuir', 'cuir_noir'), pal=pal('cuivre_sombre', 'rouge'), tete=t_titan, faces_lueur=True, hampe_haut=19, pommeau='pointe'),
    'marteau_rois_anciens': _m('marteau_rois_anciens', 4127, 'Marteau des rois anciens : bloc d\'or couronne, lys grave, rubis.',
                               W=('metal', 'cuivre_sombre'), G=('metal', 'or'), P=('metal', 'or'), S=('metal', 'argent'), K=('cuir', 'cuir_rouge'), pal=pal('or', 'rouge'),
                               tete=t_rois, emb=lys('R'), hampe_haut=19, pommeau='joyau', gemme='rouge'),
    'marteau_egide': _m('marteau_egide', 4143, 'Marteau de l\'Egide : bloc d\'argent aux ailes d\'or, soleil lumineux, etoile gravee.',
                        W=('metal', 'argent'), G=('metal', 'or'), P=('metal', 'argent'), S=('metal', 'or'), L=('uni', 'lueur_or'), K=('tissu', 'tissu_bleu'),
                        pal=pal('or', 'saphir'), tete=t_egide, emb=etoile(11, c='5'), faces_lueur=True, hampe_haut=19, pommeau='joyau'),
}
