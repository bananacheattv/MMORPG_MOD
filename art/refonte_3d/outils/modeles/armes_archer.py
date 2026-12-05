#!/usr/bin/env python3
"""Les onze arcs de l'Archer (ItemDefs.WEAPONS, BOW), du niveau 1 au niveau 95 (kit_armes.arc).
Chaque entree prend le tirage (None = au repos, 0..2 = corde tiree) : construire_armes.py ecrit aussi _pulling_0..2."""
from kit_armes import arc, orn_lames, orn_ailes, orn_feuilles, orn_lunes


def _a(key, seed, desc, **c):
    f = lambda tirage=None: arc(key, seed, desc, c, tirage)
    f.arc = True
    return f


BOIS = ('bois', 'bois')
BOIS_C = ('bois', 'bois_clair')
BOIS_S = ('bois', 'bois_sombre')


def alterne(a, b, n=6):
    return [a if k % 2 == 0 else b for k in range(n)]


def orn_dragon(p, c, v_of, U):
    orn_lames(p, c, v_of, U)
    orn_ailes(p, {**c, 'aile': c.get('aile', 'membrane_braise')}, v_of, U)


def orn_aube(p, c, v_of, U):
    orn_ailes(p, c, v_of, U)
    orn_lames(p, c, v_of, U)


TOUS = {
    'arc_chasseur': _a('arc_chasseur', 5011, 'Arc de chasseur : bois souple, poignee de cuir, corde de chanvre.',
                       W=BOIS, G=('metal', 'fer'), K=('cuir', 'cuir')),
    'arc_court': _a('arc_court', 5023, 'Arc court : branches recourbees de bois clair, bouts de cuivre.',
                    W=BOIS_C, G=('metal', 'cuivre'), K=('cuir', 'cuir'), demi=8.5, profil='recourbe'),
    'arc_elfique': _a('arc_elfique', 5037, 'Arc elfique : bois clair recourbe orne de feuilles, ferrures d\'argent.',
                      W=BOIS_C, G=('metal', 'argent'), K=('cuir', 'cuir_vert'), profil='recourbe', ornement=orn_feuilles, corde='argent'),
    'arc_composite': _a('arc_composite', 5049, 'Arc composite : lamelles de bois et de corne, tendon, double courbure.',
                        W=BOIS, G=('metal', 'cuivre'), K=('cuir', 'cuir_rouge'), profil='double', branche_mats=alterne(BOIS, ('corne', 'or_corne')),
                        noix=('os', 'os')),
    'arc_tempete': _a('arc_tempete', 5061, 'Arc de la tempete : bois sombre, lames d\'acier bleu, corde d\'eclair.',
                      W=BOIS_S, G=('metal', 'acier_bleu'), K=('cuir', 'cuir_nuit'), L=('uni', 'lueur_bleue'), profil='recourbe', ornement=orn_lames,
                      lame=('metal', 'acier_bleu'), corde_lueur='lueur_bleue', gemme_poignee=True),
    'arc_sylvain': _a('arc_sylvain', 5073, 'Arc sylvain : ecorce vivante et feuillage, coeur de seve lumineuse.',
                      W=('bois', 'ecorce'), G=('metal', 'cuivre_vert'), K=('cuir', 'cuir_vert'), L=('uni', 'lueur_verte'), ornement=orn_feuilles, gemme_poignee=True,
                      fleche_lueur=True, pointe=('uni', 'lueur_verte'), plume='plume_fauve'),
    'arc_faucon': _a('arc_faucon', 5089, 'Arc du faucon : ailes de plumes fauves, bois sombre, oeil d\'ambre.',
                     W=BOIS_S, G=('metal', 'or'), K=('cuir', 'cuir'), profil='recourbe', ornement=orn_ailes, aile='plume_fauve', gemme_poignee=True, gemme='ambre',
                     plume='plume_fauve'),
    'arc_lune_argent': _a('arc_lune_argent', 5101, 'Arc de lune d\'argent : branches d\'argent, croissants de lune, corde lumineuse.',
                          W=('metal', 'argent'), G=('metal', 'acier_bleu'), K=('cuir', 'cuir_nuit'), L=('uni', 'lueur_bleue'), profil='recourbe', ornement=orn_lunes,
                          lune='argent', corde_lueur='lueur_bleue', gemme_poignee=True),
    'arc_spectral': _a('arc_spectral', 5113, 'Arc spectral : bois de givre, lames de glace, corde d\'ame glacee.',
                       W=('metal', 'givre_sombre'), G=('metal', 'argent'), K=('cuir', 'cuir_nuit'), L=('uni', 'lueur_bleue'), profil='double', ornement=orn_lames,
                       lame=('cristal', 'glace'), corde_lueur='lueur_bleue', gemme_poignee=True, fleche_lueur=True, pointe=('uni', 'lueur_bleue'), plume='plume_nuit'),
    'arc_dragon': _a('arc_dragon', 5127, 'Arc du dragon : branches d\'ecailles rouges, ailes de membrane, griffes, nerf de dragon ardent.',
                     W=('ecailles', 'dragon_rouge'), G=('metal', 'dragon_or'), K=('cuir', 'cuir_noir'), L=('uni', 'lueur_rouge'), profil='recourbe', ornement=orn_dragon,
                     lame=('corne', 'obsidienne'), aile='membrane_braise', corde_lueur='lueur_rouge', gemme_poignee=True, fleche_lueur=True,
                     pointe=('uni', 'lueur_rouge'), plume='plume_nuit'),
    'arc_aube_divine': _a('arc_aube_divine', 5143, 'Arc de l\'aube divine : branches d\'or, ailes blanches, lames solaires, corde de lumiere.',
                          W=('metal', 'or'), G=('metal', 'argent'), K=('tissu', 'tissu_bleu'), L=('uni', 'lueur_or'), profil='recourbe', ornement=orn_aube,
                          aile='plume_blanche', lame=('metal', 'argent'), corde_lueur='lueur_or', gemme_poignee=True, fleche_lueur=True, pointe=('uni', 'lueur_or')),
}
