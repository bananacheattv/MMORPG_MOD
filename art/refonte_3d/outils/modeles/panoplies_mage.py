#!/usr/bin/env python3
"""Les neuf panoplies Mage (ItemDefs.SETS, classe Mage), du niveau 1 au niveau 100, dans le style Mage (kit_mage) :
robes brodees, capuches, chapeaux, mitres et diademes ; cristaux, orbes et runes lumineux aux rangs eleves."""
from kit_armure_skin import PAL
from kit_panoplie import palette, etoile, runes
from kit_mage import mage, croissant, oeil, ciel


def pal(*a, **k):
    return {**PAL, **palette(*a, **k)}


def M(peintre, rampe, **o):
    return (peintre, rampe, o) if o else (peintre, rampe)


def colonne_runes(w, h, c='L', graine=1):
    rows, i = [], graine
    while len(rows) + 7 <= h:
        rows += runes(w, 6, c, i) + ['.' * w]
        i += 1
    return rows


def apprenti():
    return mage('panoplie_apprenti', 1211, 'Apprenti (Mage, niveau 1) : capuche et robe de bure, pan bleu a l\'etoile, ceinture de corde, sacoche.', dict(
        C=M('tissu', 'tissu_brun', liseret='corde'), C2=M('tissu', 'tissu_bleu', liseret='corde'), G=('metal', 'cuivre'), pal=pal('argent', 'tissu_bleu'),
        tete=['capuche'], ceinture='corde', hanche='sacoche', mantelet=False, amulette=False, emb_pan=etoile(11, 4, .3, '5', '6')))


def acolyte():
    return mage('panoplie_acolyte', 1223, 'Acolyte (Mage, niveau 15) : robe ivoire, etole et mantelet pourpres brodes d\'or, diademe au saphir, grimoire.', dict(
        C=M('tissu', 'creme', liseret='or'), C2=M('tissu', 'rouge', liseret='or'), G=('metal', 'or'), pal=pal('or', 'rouge'),
        tete=['cercle'], gemme='saphir', hanche='grimoire', reliure='rouge', emb_pan=etoile(11, 8, .42, '5', '6'), emb_pan_y=18))


def sorcier():
    return mage('panoplie_sorcier', 1237, 'Sorcier (Mage, niveau 25) : grand chapeau pointu, robe pourpre semee d\'etoiles, fioles, amulette d\'amethyste lumineuse.', dict(
        C=M('tissu', 'pourpre', liseret='or'), C2=M('tissu', 'nuit_violet', liseret='or'), G=('metal', 'or'), L=('uni', 'lueur_violette'),
        pal=pal('or', 'pourpre', 'lueur_violette'), tete=['chapeau'], emb_chapeau=etoile(11, 5, .32, '5', 'L'), hanche='fioles', gemme='amethyste',
        emb_pan=ciel(16, 46, 3, '5', '4'), emb_jupe=ciel(19, 39, 4, '5', '4')))


def enchanteur():
    return mage('panoplie_enchanteur', 1249, 'Enchanteur (Mage, niveau 35) : capuche et diademe, robe turquoise aux runes, cristaux flottants lumineux.', dict(
        C=M('tissu', 'turquoise', liseret='argent'), C2=M('tissu', 'nuit', liseret='argent'), G=('metal', 'argent'), L=('uni', 'rune'),
        pal=pal('argent', 'turquoise', 'rune'), tete=['capuche', 'cercle'], flottants='cristaux', cristal='turquoise', gemme='turquoise', hanche='grimoire',
        reliure='nuit', emb_pan=colonne_runes(14, 44, 'l', 2), emb_pan_y=17.75, emb_jupe=colonne_runes(17, 34, 'l', 5)))


def archimage():
    return mage('panoplie_archimage', 1263, 'Archimage (Mage, niveau 50) : mitre etoilee, col montant, robe saphir et ivoire brodee d\'or, cape a l\'etoile.', dict(
        C=M('tissu', 'saphir', liseret='or'), C2=M('tissu', 'creme', liseret='or'), G=('metal', 'or'), L=('uni', 'lueur_bleue'), pal=pal('or', 'saphir', 'lueur_bleue'),
        tete=['mitre'], emb_mitre=etoile(9, 8, .42, '4', 'l'), col='montant', cape=True, cape_C=M('tissu', 'saphir', liseret='or'),
        emb_cape=etoile(23, 8, .38, '5', 'l'), emb_pan=etoile(13, 8, .4, '3', 'l'), hanche='grimoire', reliure='saphir', gemme='saphir'))


def mage_bataille():
    return mage('panoplie_mage_bataille', 1279, 'Mage de Bataille (Mage, niveau 65) : capuche et demi-masque, robe rouge sous plastron, spallieres et brassards aux runes ardentes.', dict(
        C=M('tissu', 'rouge', liseret='fer'), C2=M('tissu', 'nuit', liseret='rouge'), P=M('plaque_ornee', 'fer_noir', liseret='rouge'), G=('metal', 'fer'),
        L=('uni', 'lueur_rouge'), lueur_runes='lueur_rouge', pal=pal('fer', 'rouge', 'lueur_rouge'), tete=['capuche', 'masque'], plastron=True, epaulieres=True,
        brassards=True, mantelet=False, amulette=False, hanche='grimoire', reliure='nuit', emb_jupe=colonne_runes(17, 34, 'R', 3)))


def oracle_astral():
    return mage('panoplie_oracle_astral', 1291, 'Oracle Astral (Mage, niveau 75) : capuche et croissant de lune lumineux, robe nocturne etoilee, orbes flottants.', dict(
        C=M('tissu', 'nuit', liseret='argent'), C2=M('tissu', 'saphir', liseret='argent'), G=('metal', 'argent'), L=('uni', 'lueur_bleue'),
        pal=pal('argent', 'saphir', 'lueur_bleue'), tete=['capuche', 'croissant'], lune='lueur_bleue', flottants='orbes', hanche='fioles', gemme='saphir',
        emb_pan=ciel(16, 46, 7, '6', '4'), emb_jupe=ciel(19, 39, 8, '6', '4'), cape=True, cape_C=M('tissu', 'nuit', liseret='argent'),
        emb_cape=croissant(22, .3, '6'), pointe_relevee=True, emb_mantelet=oeil('5', 'l')))


def avatar_arcanique():
    return mage('panoplie_avatar_arcanique', 1303, 'Avatar Arcanique (Mage, niveau 85) : couronne de cristaux lumineux, col montant, robe pourpre aux liserets ardents, oeil arcanique.', dict(
        C=M('tissu', 'pourpre', liseret='lueur_violette'), C2=M('tissu', 'nuit_violet', liseret='lueur_violette'), G=('metal', 'argent'),
        L=('uni', 'lueur_violette'), pal=pal('argent', 'pourpre', 'lueur_violette'), tete=['couronne_cristaux'], cristal='amethyste', flottants='cristaux',
        col='montant', gemme='amethyste', emb_pan=oeil('5', 'L'), cape=True, cape_C=M('tissu', 'nuit_violet', liseret='lueur_violette'),
        emb_cape=oeil('4', 'L'), hanche='grimoire', reliure='pourpre', pointe_relevee=True, emb_jupe=colonne_runes(17, 34, 'l', 9)))


def eternel_arcanes():
    return mage('panoplie_eternel_arcanes', 1319, 'Eternel des Arcanes (Mage, niveau 100) : aureole d\'or aux joyaux, diademe, robe blanche et saphir brodee d\'or, cristaux de givre.', dict(
        C=M('tissu', 'marbre', liseret='or'), C2=M('tissu', 'saphir', liseret='or'), G=('metal', 'or'), L=('uni', 'lueur_bleue'), pal=pal('or', 'saphir', 'lueur_bleue'),
        tete=['cercle', 'aureole'], aureole='lueur_or', flottants='cristaux', cristal='glace', col='montant', gemme='saphir',
        cape=True, cape_C=M('tissu', 'marbre', liseret='or'), emb_cape=etoile(23, 8, .38, '4', 'l'), emb_pan=etoile(13, 8, .4, '4', 'l'),
        hanche='grimoire', reliure='saphir', pointe_relevee=True, emb_jupe=etoile(11, 4, .3, '4', 'l'), emb_jupe_y=5))


TOUS = {'apprenti': apprenti, 'acolyte': acolyte, 'sorcier': sorcier, 'enchanteur': enchanteur, 'archimage': archimage,
        'mage_bataille': mage_bataille, 'oracle_astral': oracle_astral, 'avatar_arcanique': avatar_arcanique, 'eternel_arcanes': eternel_arcanes}
