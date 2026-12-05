#!/usr/bin/env python3
"""Les neuf panoplies Guerrier (ItemDefs.SETS, classe Guerrier), du niveau 1 au niveau 100, dans le style Guerrier (kit_guerrier) :
asymetriques et agressives, casques ouverts ou a machoire, cornes, cranes et fourrures ; joyaux lumineux a partir du rang rare."""
from kit_armure_skin import PAL
from kit_panoplie import palette, cadre
from kit_guerrier import guerrier, motif, CRANE, HACHES, AIGLE, GRIFFES, EPEES


def pal(*a, **k):
    return {**PAL, **palette(*a, **k)}


def M(peintre, rampe, **o):
    return (peintre, rampe, o) if o else (peintre, rampe)


def acier_soldat():
    return guerrier('panoplie_acier_soldat', 1011, 'Acier du Soldat (Guerrier, niveau 1) : casque a nasal, haubert de mailles, grosse spalliere d\'acier au bras de l\'arme, tabard rouge.', dict(
        P=M('plaque_ornee', 'acier', liseret='fer'), S=M('plaque_ornee', 'acier', liseret='fer'), G=('metal', 'fer'), M=('mailles', 'fer'), K=('cuir', 'cuir'),
        C=M('tissu', 'rouge', liseret='fer'), pal=pal('argent', 'rouge'),
        casque='nasal', torse='haubert', epaules='acier', manches='mailles', cuisses='mailles', tabard=True, emb_tabard=motif(HACHES, '5', 'k'),
        genou_pointe=False, dague=True))


def veteran():
    return guerrier('panoplie_veteran', 1023, 'Veteran (Guerrier, niveau 15) : barbute en T, broigne d\'ecailles d\'acier, spalliere a pointes, jupe de lanieres.', dict(
        P=M('plaque_ornee', 'fer', liseret='cuivre'), S=M('plaque_ornee', 'fer_noir', liseret='cuivre'), G=('metal', 'cuivre'), E=('ecailles', 'acier'),
        M=('mailles', 'fer_noir'), K=('cuir', 'cuir'), C=M('tissu', 'tissu_brun', liseret='cuivre'), pal=pal('cuivre', 'rouge'),
        casque='barbute', torse='ecailles', epaules='pointes', corne=('metal', 'fer'), manches='cuir', cuisses='cuir', dague=True,
        emb_torse=motif(EPEES, '5', '2'), medaillon='cuivre'))


def berserker():
    return guerrier('panoplie_berserker', 1037, 'Berserker (Guerrier, niveau 25) : casque cornu, pelisse d\'ours, spalliere au crane, brassards a pointes, griffes peintes.', dict(
        P=M('plaque_ornee', 'fer_noir', liseret='rouille'), S=M('plaque_ornee', 'fer', liseret='rouille'), G=('metal', 'fer'), K=('cuir', 'cuir'),
        F=('fourrure', 'fourrure_brune'), L=('uni', 'lueur_rouge'), M=('mailles', 'fer_noir'), C=('tissu', 'tissu_brun'), pal=pal('fer', 'rouge', 'lueur_rouge'),
        casque='viking', corne=('corne', 'os'), torse='cuir', manteau=True, manteau_dos=True, epaules='crane', manches='cuir', cuisses='cuir',
        brassard_pointes=True, brassard_lueur=True, revers_fourrure=True, boucle_crane=True, baudrier=True,
        emb_torse=motif(GRIFFES, 'R', 'r'), medaillon='fer'))


def croise():
    return guerrier('panoplie_croise', 1049, 'Croise (Guerrier, niveau 35) : heaume a crete de lames, surcot rouge aux epees d\'or, spalliere a pointes, mailles.', dict(
        P=M('plaque_ornee', 'acier', liseret='or'), S=M('plaque_ornee', 'acier'), G=('metal', 'or'), L=('uni', 'lueur_or'), M=('mailles', 'fer'),
        K=('cuir', 'cuir'), C=M('tissu', 'rouge', liseret='or'), pal=pal('or', 'rouge', 'lueur_or'),
        casque='heaume_lames', torse='plates', epaules='pointes', corne=('metal', 'acier'), manches='mailles', cuisses='plaques', jupe='tassettes',
        tabard=True, emb_tabard=motif(EPEES, '5', '2'), cape=True, cape_C=M('tissu', 'rouge', liseret='or'), emb_cape=cadre(motif(EPEES, '5', '2'), '.'),
        emb_torse=motif(EPEES, '5', '2'), medaillon='fer'))


def seigneur_guerre():
    return guerrier('panoplie_seigneur_guerre', 1063, 'Seigneur de Guerre (Guerrier, niveau 50) : heaume cornu a crocs, col de fourrure noire, spalliere au crane, cape dechiree.', dict(
        P=M('plaque_ornee', 'fer_noir', liseret='rouge'), S=M('plaque_ornee', 'acier', liseret='rouge'), G=('metal', 'cuivre_sombre'), L=('uni', 'lueur_rouge'),
        K=('cuir', 'cuir'), F=('fourrure', 'fourrure_nuit'), M=('mailles', 'fer_noir'), C=M('tissu', 'rouge', liseret='rouille'), pal=pal('fer', 'rouge', 'lueur_rouge'),
        casque='cornu_ferme', corne=('corne', 'obsidienne'), pics='rouille', torse='plates', manteau=True, epaules='crane', manches='plaques', cuisses='plaques',
        jupe='tassettes', cape=True, emb_cape=motif(CRANE, 'w', 'k'), emb_torse=motif(CRANE, 'w', 'k'), medaillon='fer', boucle_crane=True, brassard=('plaque_ornee', 'fer_noir', {'liseret': 'rouge'})))


def conquerant():
    return guerrier('panoplie_conquerant', 1079, 'Conquerant (Guerrier, niveau 65) : galea a crete rouge, lorica segmentee de bronze, pteruges, aigle d\'or, cape pourpre.', dict(
        P=M('plaque_ornee', 'cuivre', liseret='or'), S=M('plaque_ornee', 'or', liseret='cuivre'), G=('metal', 'or'), L=('uni', 'lueur_or'), K=('cuir', 'cuir'),
        M=('mailles', 'cuivre'), C=M('tissu', 'rouge', liseret='or'), pal=pal('or', 'rouge', 'lueur_or'),
        casque='galea', crin='rouge', torse='lorica', epaules='lames', manches='plaques', cuisses='cuir', lanieres=('cuir', 'cuir'), baudrier=False,
        cape=True, franges=False, emb_cape=motif(AIGLE, '5', 'k'), emb_torse=motif(AIGLE, '5', 'k'), medaillon='rouge', emb_y=20.25, emb_lueur=False,
        brassard=('plaque_ornee', 'cuivre', {'liseret': 'or'}), genou_pointe=False))


def seigneur_dragon():
    return guerrier('panoplie_seigneur_dragon', 1091, 'Seigneur Dragon (Guerrier, niveau 75) : heaume en tete de dragon, ecailles rouges, spalliere a griffes et membrane, yeux de braise.', dict(
        P=M('plaque_ornee', 'dragon_rouge', liseret='dragon_or'), S=M('plaque_ornee', 'dragon_rouge', liseret='dragon_or', filet=False), G=('metal', 'dragon_or'),
        E=('ecailles', 'dragon_rouge'), L=('uni', 'lueur_rouge'), K=('cuir', 'cuir'), M=('mailles', 'fer_noir'), C=M('tissu', 'dragon_rouge', liseret='dragon_or'),
        pal=pal('dragon_or', 'dragon_rouge', 'lueur_rouge'),
        casque='dragon', torse='ecailles', epaules='dragon', manches='plaques', cuisses='plaques', jupe='tassettes', brassard=('ecailles', 'dragon_rouge'),
        botte=('ecailles', 'dragon_rouge'), emb_torse=motif(GRIFFES, 'l', 'r'), medaillon='dragon_or', brassard_lueur=True, emb_lueur=True))


def dieu_guerre():
    return guerrier('panoplie_dieu_guerre', 1103, 'Dieu de la Guerre (Guerrier, niveau 85) : heaume couronne de pointes aux yeux ardents, plaques pourpres et or, crane et cornes, cape au crane.', dict(
        P=M('plaque_ornee', 'rouge', liseret='or'), S=M('plaque_ornee', 'fer_noir', liseret='or'), G=('metal', 'or'), L=('uni', 'lueur_rouge'), K=('cuir', 'cuir'),
        F=('fourrure', 'fourrure_nuit'), M=('mailles', 'fer_noir'), C=M('tissu', 'nuit', liseret='or'), pal=pal('or', 'rouge', 'lueur_rouge'),
        casque='couronne_pointes', torse='plates', manteau=True, epaules='dieu', corne=('corne', 'obsidienne'), manches='plaques', cuisses='plaques',
        jupe='tassettes', cape=True, cape_C=M('tissu', 'rouge', liseret='or'), emb_cape=motif(CRANE, '5', 'k'), emb_torse=motif(CRANE, '5', 'k'), medaillon='fer',
        emb_lueur=False, boucle_crane=True, brassard=('plaque_ornee', 'fer_noir', {'liseret': 'or'}), brassard_pointes=True, brassard_lueur=True, revers_fourrure=True))


def valkyrie():
    return guerrier('panoplie_valkyrie', 1117, 'Valkyrie Celeste (Guerrier, niveau 100) : casque aile au diademe, spallieres a plumes, argent et or, cape celeste, aigle d\'or.', dict(
        P=M('plaque_ornee', 'argent', liseret='or'), S=M('plaque_ornee', 'givre_bleu', liseret='or'), G=('metal', 'or'), L=('uni', 'lueur_bleue'), K=('cuir', 'cuir'),
        M=('mailles', 'argent'), C=M('tissu', 'givre_bleu', liseret='or'), pal=pal('or', 'givre_bleu', 'lueur_bleue'),
        casque='aile', aile='argent', torse='plates', epaules='aile', manches='plaques', cuisses='plaques', jupe='tassettes', baudrier=False,
        cape=True, franges=False, emb_cape=motif(AIGLE, '5', 'k'), emb_torse=motif(AIGLE, '5', 'k'), medaillon='givre_bleu', emb_lueur=True,
        brassard=('plaque_ornee', 'argent', {'liseret': 'or'}), genou_pointe=False))


TOUS = {'acier_soldat': acier_soldat, 'veteran': veteran, 'berserker': berserker, 'croise': croise, 'seigneur_guerre': seigneur_guerre,
        'conquerant': conquerant, 'seigneur_dragon': seigneur_dragon, 'dieu_guerre': dieu_guerre, 'valkyrie': valkyrie}
