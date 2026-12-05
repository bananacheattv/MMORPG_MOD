#!/usr/bin/env python3
"""Les neuf panoplies Archer (ItemDefs.SETS, classe Archer), du niveau 1 au niveau 100, dans le style Archer (kit_archer) :
cuirs, capuches et chapeaux a plume, carquois garnis, brassards laces ; loup, lune, foret et etoiles aux rangs eleves."""
from kit_armure_skin import PAL
from kit_panoplie import palette, etoile, runes
from kit_mage import croissant, ciel
from kit_archer import archer, feuille, fleches, motif, PATTE, LOUP


def pal(*a, **k):
    return {**PAL, **palette(*a, **k)}


def M(peintre, rampe, **o):
    return (peintre, rampe, o) if o else (peintre, rampe)


def chasseur():
    return archer('panoplie_chasseur', 1301, 'Chasseur (Archer, niveau 1) : capuche verte a pointe, collerette dentelee, justaucorps de daim lace, cor de chasse.', dict(
        K=('cuir', 'daim'), K2=('cuir', 'cuir'), C=M('tissu', 'tissu_vert', liseret='daim'), C2=M('tissu', 'tissu_brun', liseret='daim'), G=('metal', 'cuivre'),
        pal=pal('cuivre', 'tissu_vert'), tete=['capuche'], torse='lace', lacet='2', col='collerette', hanche='cor', plume='plume_fauve',
        emb_carquois=feuille(7, 16, '5', '3')))


def eclaireur():
    return archer('panoplie_eclaireur', 1313, 'Eclaireur (Archer, niveau 15) : chapeau de feutre a longue plume, echarpe rouge, cuir fauve, fleches croisees.', dict(
        K=('cuir', 'fauve'), K2=('cuir', 'cuir'), C=M('tissu', 'tissu_vert', liseret='or'), C2=M('tissu', 'tissu_brun', liseret='cuir'), G=('metal', 'cuivre'),
        pal=pal('cuivre', 'rouge'), tete=['chapeau_plume'], plume_chapeau='plume_blanche', plume_chapeau2='rouge', bande=('cuir', 'cuir'),
        torse='lace', lacet='2', col='echarpe', echarpe=M('tissu', 'rouge', liseret='or'), epauliere='cuir', plume='plume_blanche',
        emb_carquois=fleches(7, '5', 'R', '6'), emb_torse=fleches(11, '5', 'R', '6'), emb_mat=('cuir', 'cuir')))


def rodeur():
    return archer('panoplie_rodeur', 1327, 'Rodeur (Archer, niveau 25) : capuche et cape vert sombre, foulard sur le visage, brigandine rivetee, col de fourrure, couteaux de lancer.', dict(
        K=('cuir', 'cuir_vert'), K2=('cuir', 'cuir'), C=M('tissu', 'feuillage_sombre', liseret='daim'), C2=M('tissu', 'tissu_brun', liseret='daim'), G=('metal', 'fer'),
        F='fourrure_brune', pal=pal('fer', 'feuillage_sombre'), tete=['capuche', 'masque_bas'], torse='brigandine', col='fourrure', cape=True, couteaux=True,
        lacet='2', plume='plume_fauve', emb_carquois=feuille(7, 16, '5', '3'), basque=('cuir', 'cuir')))


def traqueur():
    return archer('panoplie_traqueur', 1339, 'Traqueur (Archer, niveau 35) : peau de loup en capuche, pattes et collier de crocs, lamelles de cuir bouilli, fourrures.', dict(
        K=('cuir', 'sable_sombre'), K2=('cuir', 'cuir_noir'), C=M('tissu', 'tissu_brun', liseret='os'), C2=M('tissu', 'tissu_brun', liseret='os'), G=('metal', 'fer'),
        F='gris_peau', pal=pal('os', 'cuir'), tete=['loup'], torse='ecailles', ecailles='laine_mammouth', col='fourrure', pattes=True, crocs=True, epauliere='fourrure',
        revers='fourrure', manchette_fourrure=True, plume='plume_nuit', lacet='3', emb_carquois=motif(PATTE, '5', 'k'), emb_garde=motif(LOUP, '5', 'k')))


def tireur_elite():
    return archer('panoplie_tireur_elite', 1351, 'Tireur d\'Elite (Archer, niveau 50) : capuche ecarlate et loup de cuir, plastron moule a arete d\'or, haut col, epauliere et greves d\'acier noir.', dict(
        K=('cuir', 'cuir_noir'), K2=('cuir', 'cuir_rouge'), C=M('tissu', 'rouge', liseret='or'), C2=M('tissu', 'nuit', liseret='or'), G=('metal', 'or'),
        P=M('plaque_ornee', 'fer_noir', liseret='or'), L=('uni', 'lueur_rouge'), pal=pal('or', 'rouge', 'lueur_rouge'), tete=['capuche', 'demi_masque'],
        demi_masque=('cuir', 'cuir_noir'), torse='plastron', col='montant', epauliere='metal', greve=M('plaque_ornee', 'fer_noir', liseret='or'),
        garde=M('plaque_ornee', 'fer_noir', liseret='or'), brassard=('cuir', 'cuir_noir'), broche=True, gemme='rouge', lacet='5',
        emb_torse=fleches(13, '5', 'R', '6'), emb_garde=fleches(11, '5', 'R', '6'), emb_carquois=fleches(7, '5', 'R', '6'), plume='plume_blanche',
        chausses=('cuir', 'cuir_noir')))


def lame_ombre():
    return archer('panoplie_lame_ombre', 1363, 'Lame d\'Ombre (Archer, niveau 65) : capuche et foulard noirs, cape en lambeaux violette, brigandine d\'argent, couteaux, runes et fleches lumineuses.', dict(
        K=('cuir', 'cuir_noir'), K2=('cuir', 'nuit_violet'), C=M('tissu', 'nuit_violet', liseret='argent'), C2=M('tissu', 'nuit', liseret='argent'),
        G=('metal', 'argent'), P=M('plaque_ornee', 'fer_noir', liseret='argent'), L=('uni', 'lueur_violette'), pal=pal('argent', 'pourpre', 'lueur_violette'),
        tete=['capuche', 'masque_bas'], capuche=M('tissu', 'nuit', liseret='argent'), torse='brigandine', col='echarpe', echarpe=M('tissu', 'nuit_violet', liseret='argent'),
        cape=True, cape_C=M('tissu', 'nuit_violet', liseret='argent'), couteaux=True, lame='argent', epauliere='metal', greve=M('plaque_ornee', 'fer_noir', liseret='argent'),
        brassard_lueur=True, fleches_lueur=True, plume='plume_nuit', lacet='5', emb_garde=runes(16, 8, 'L', 5), emb_capuche=runes(36, 6, 'l', 8),
        emb_carquois=runes(8, 16, 'L', 2), chausses=('cuir', 'cuir_noir')))


def chasseur_lunaire():
    return archer('panoplie_chasseur_lunaire', 1377, 'Chasseur Lunaire (Archer, niveau 75) : capuche de nuit au cercle d\'argent et croissant lumineux, cuir bleu nuit, fourrure blanche, cape etoilee.', dict(
        K=('cuir', 'cuir_nuit'), K2=('cuir', 'nuit'), C=M('tissu', 'tissu_bleu', liseret='argent'), C2=M('tissu', 'nuit', liseret='argent'), G=('metal', 'argent'),
        P=M('plaque_ornee', 'argent', liseret='saphir'), F='fourrure_givre', L=('uni', 'lueur_bleue'), pal=pal('argent', 'tissu_bleu', 'lueur_bleue'),
        tete=['capuche', 'cercle_lune'], capuche=M('tissu', 'nuit', liseret='argent'), lune='argent', torse='lace', lacet='5', col='fourrure',
        cape=True, cape_C=M('tissu', 'nuit', liseret='argent'), emb_cape=ciel(36, 76, 9, '5', '3'), epauliere='metal', revers='fourrure', broche=True,
        brassard_lueur=True, fleches_lueur=True, plume='plume_blanche', emb_torse=croissant(12, .3, '5'), emb_carquois=croissant(8, .3, '5'),
        emb_garde=croissant(10, .3, '5'), garde=M('plaque_ornee', 'argent', liseret='saphir')))


def sylvestre():
    return archer('panoplie_sylvestre', 1381, 'Sylvestre Divine (Archer, niveau 85) : bois de cerf et couronne de feuilles, lamelles vertes, mantelet et epauliere de feuillage, feuilles d\'or, lueurs vertes.', dict(
        K=('cuir', 'cuir_vert'), K2=('cuir', 'bois'), C=M('tissu', 'feuillage_sombre', liseret='or'), C2=M('tissu', 'mousse', liseret='or'), G=('metal', 'or'),
        L=('uni', 'lueur_verte'), pal=pal('or', 'feuillage', 'lueur_verte'), tete=['bois_cerf'], torse='ecailles', ecailles='feuillage_sombre', col='feuilles',
        epauliere='feuilles', cape=True, cape_C=M('tissu', 'feuillage_sombre', liseret='or'), emb_cape=feuille(20, 34, '4', '5'), emb_cape_y=9,
        emb_torse=feuille(9, 14, '5', '3'), emb_carquois=feuille(7, 16, '5', '3'), emb_garde=feuille(6, 11, '5'), brassard_lueur=True, fleches_lueur=True,
        plume='feuillage', lacet='4', carquois=('cuir', 'bois'), chausses=('cuir', 'cuir_vert')))


def sentinelle_astrale():
    return archer('panoplie_sentinelle_astrale', 1399, 'Sentinelle Astrale (Archer, niveau 100) : diademe d\'or a l\'etoile et ailerons, plastron d\'argent, cuir de nuit et ivoire, cape de constellations, fleches de lumiere.', dict(
        K=('cuir', 'cuir_nuit'), K2=('cuir', 'creme'), C=M('tissu', 'nuit', liseret='or'), C2=M('tissu', 'creme', liseret='or'), G=('metal', 'or'),
        P=M('plaque_ornee', 'argent', liseret='or'), L=('uni', 'lueur_bleue'), pal=pal('or', 'nuit', 'lueur_bleue'), tete=['diademe_astral'], aileron='or',
        torse='plastron', plastron=M('plaque_ornee', 'argent', liseret='or'), col='montant', cape=True, cape_C=M('tissu', 'nuit', liseret='or'),
        emb_cape=ciel(36, 76, 4, 'L', '5'), emb_torse=etoile(13, 8, .4, '5', 'L'), emb_carquois=etoile(7, 4, .35, '5', '6'), emb_garde=etoile(11, 4, .32, '5', 'L'),
        epauliere='metal', greve=M('plaque_ornee', 'argent', liseret='or'), garde=M('plaque_ornee', 'argent', liseret='or'), broche=True,
        brassard_lueur=True, fleches_lueur=True, plume='plume_blanche', lacet='5', carquois=('cuir', 'creme')))


TOUS = {'chasseur': chasseur, 'eclaireur': eclaireur, 'rodeur': rodeur, 'traqueur': traqueur, 'tireur_elite': tireur_elite, 'lame_ombre': lame_ombre,
        'chasseur_lunaire': chasseur_lunaire, 'sylvestre': sylvestre, 'sentinelle_astrale': sentinelle_astrale}
