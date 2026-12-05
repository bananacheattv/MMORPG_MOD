#!/usr/bin/env python3
"""Les neuf panoplies Tank (ItemDefs.SETS, classe Tank), du niveau 1 au niveau 100, dans le style Tank (kit_tank) :
chacune a son casque, ses spallieres, ses matieres et ses emblemes ; les joyaux lumineux apparaissent a partir du rang rare."""
from kit_armure_skin import PAL
from kit_panoplie import palette, ecu, croix, etoile, tour, flamme, runes, cadre, lys
from kit_tank import tank
from armure_paladin_solaire import soleil


def pal(*a, **k):
    return {**PAL, **palette(*a, **k)}


def M(peintre, rampe, **o):
    """Matiere avec reglages propres au set (liseret...), appliques a tous les cubes qui l'utilisent."""
    return (peintre, rampe, o) if o else (peintre, rampe)


def garde():
    pa = pal('argent', 'tissu_bleu')
    P = M('plaque_ornee', 'acier', liseret='fer')
    return tank('panoplie_garde', 811, 'Garde (Tank, niveau 1) : chapel de fer, coiffe de mailles, plates d\'acier rivetees, tabard bleu a la tour.', dict(
        P=P, S=P, G=('metal', 'fer'), L=None, C=M('tissu', 'tissu_bleu', liseret='argent'), M=('mailles', 'fer'), K=('cuir', 'cuir'), pal=pa,
        casque='chapel', epaules='rond', manches_mailles=True, cuisses_mailles=True, tabard=True,
        emb_tabard=tour('5', 'f'), emb_dos=ecu(13, 16, '2', 'R', croix(5, 1, False), '5')))


def sentinelle_fer():
    pa = pal('cuivre', 'tissu_vert')
    return tank('panoplie_sentinelle_fer', 823, 'Sentinelle de Fer (Tank, niveau 15) : bassinet a bec, camail, fer sombre clouté de cuivre, tabard vert.', dict(
        P=M('plaque_ornee', 'fer', liseret='cuivre'), S=M('plaque_ornee', 'fer_noir', liseret='cuivre'), G=('metal', 'cuivre'), L=None, C=M('tissu', 'tissu_vert', liseret='cuivre'), M=('mailles', 'fer_noir'), pal=pa,
        casque='bascinet', epaules='rond', tabard=True, emb_tabard=etoile(11, 4, .3, '5', '6'),
        emb_dos=ecu(13, 16, '2', 'R', etoile(7, 4, .3, '5', '6'), '5')))


def gardien():
    pa = pal('argent', 'turquoise', 'lueur_bleue')
    return tank('panoplie_gardien', 837, 'Gardien (Tank, niveau 25) : armet a visiere en T, spallieres-boucliers, acier bleu et argent, cape turquoise.', dict(
        P=M('plaque_ornee', 'acier_bleu', liseret='argent'), S=M('plaque_ornee', 'argent', liseret='acier_bleu'), G=('metal', 'argent'), L=('uni', 'lueur_bleue'),
        C=M('tissu', 'turquoise', liseret='argent'), pal=pa,
        casque='armet', cimier='crete', epaules='bouclier', ecu=M('plaque_ornee', 'acier_bleu', liseret='argent'), emb_epaule=croix(13, 2, True, '5', '2'),
        emb_torse=ecu(13, 16, '2', 'R', croix(7, 1, False), '6'), cape=True, emb_cape=cadre(ecu(19, 23, '3', 'R', croix(11, 2, True, '6'), '6'), '.')))


def rempart():
    pa = pal('cuivre', 'rouge', 'lueur_or')
    return tank('panoplie_rempart', 853, 'Rempart (Tank, niveau 35) : grand heaume couronne de creneaux, spallieres-tours, ardoise et bronze, tabard rouge a la tour.', dict(
        P=M('plaque_ornee', 'ardoise', liseret='cuivre'), S=M('plaque_ornee', 'acier', liseret='cuivre'), G=('metal', 'cuivre'), L=('uni', 'lueur_or'),
        C=M('tissu', 'rouge', liseret='cuivre'), pal=pa,
        casque='grand_heaume', cimier='creneaux', epaules='creneau', medaillon='cuivre', croix_face=False,
        emb_torse=tour('6', 'k'), tabard=True, emb_tabard=tour('5', 'k'), emb_dos=cadre(tour('4', 'k'), '2')))


def paladin():
    pa = pal('or', 'saphir', 'lueur_or')
    return tank('panoplie_paladin', 877, 'Paladin (Tank, niveau 50) : armet au soleil et panache blanc, argent cisele d\'or, rinceaux, cape et tabard azur au soleil.', dict(
        P=M('plaque_ornee', 'argent'), S=M('plaque_ornee', 'argent', filet=False), G=('metal', 'or'), L=('uni', 'lueur_or'), C=('tissu', 'saphir'), pal=pa,
        casque='armet', cimier='panache', fronteau=soleil(9, 2.2, 8), epaules='rond', rinceaux=True,
        emb_torse=soleil(16, 4.2), cape=True, emb_cape=soleil(22, 5), tabard=True, emb_tabard=soleil(13, 3)))


def croise_sacre():
    pa = pal('or', 'rouge', 'lueur_or')
    return tank('panoplie_croise_sacre', 881, 'Croise Sacre (Tank, niveau 65) : grand heaume a croix d\'or, surcot blanc a croix rouge, cape pourpre.', dict(
        P=M('plaque_ornee', 'argent'), S=M('plaque_ornee', 'acier'), G=('metal', 'or'), L=('uni', 'lueur_or'), C=('tissu', 'marbre'), pal=pa,
        casque='grand_heaume', cimier='crete', epaules='rond', surcot=True, emb_torse=croix(17, 3, True, 'R', 'r'),
        cape=True, cape_C=('tissu', 'rouge'), emb_cape=croix(21, 4, True, 'w', '4'), emb_spalliere=croix(7, 1, True, 'R', 'r')))


def bastion_eternel():
    pa = pal('or', 'nuit', 'rune')
    return tank('panoplie_bastion_eternel', 893, 'Bastion Eternel (Tank, niveau 75) : grand heaume a grille, spallieres massives aux runes luisantes, acier noir et or.', dict(
        P=M('plaque_ornee', 'fer_noir'), S=M('plaque_ornee', 'acier'), G=('metal', 'or'), L=('uni', 'rune'), C=('tissu', 'nuit'), pal=pa,
        casque='grand_heaume', grille=True, cimier='crete', epaules='massif', runes=runes(24, 6, 'L', 7), L_runes=('uni', 'rune'),
        medaillon='or', emb_torse=cadre(tour('2', 'l'), '1'), cape=True, emb_cape=ecu(21, 26, '4', 'F', tour('5', 'l'), '5'), genou_rivet=True))


def titan():
    pa = pal('cuivre_sombre', 'braise', 'lueur_rouge')
    def veines(p):
        p.slot = 'chest'
        p.cube('body', 'faille_lueur', (-.25, 17.25, -3.25), (.25, 23.25, -3), ('uni', 'lueur_rouge'), base=3.6)
        p.cube('body', 'faille_dos_lueur', (-.25, 14.25, 3.25), (.25, 22.75, 3.5), ('uni', 'lueur_rouge'), base=3.6)
        p.slot = 'feet'
        p.sym('right_leg|left_leg', 'greve_lueur', (2, 2.5, -3.25), (2.5, 5.25, -3), ('uni', 'lueur_rouge'), base=3.6)
    return tank('panoplie_titan', 907, 'Titan Immortel (Tank, niveau 85) : heaume cornu aux yeux de braise, spallieres a pointes, obsidienne veinee de lave.', dict(
        P=M('plaque_ornee', 'obsidienne', liseret='braise'), S=M('plaque_ornee', 'fer_noir', liseret='braise'), G=('metal', 'cuivre_sombre'), L=('uni', 'lueur_rouge'), C=None, pal=pa,
        casque='cornu', epaules='pointes', corne=('corne', 'obsidienne'), corne_bout=('uni', 'lueur_rouge'), genou_pointe=True,
        emb_torse=None, sans_arete=True, extra=veines))


def egide_divine():
    pa = pal('or', 'saphir', 'lueur_bleue')
    return tank('panoplie_egide_divine', 919, 'Egide Divine (Tank, niveau 100) : heaume couronne et aureole, spallieres ailees, marbre blanc et or, joyaux celestes.', dict(
        P=M('plaque_ornee', 'marbre'), S=M('plaque_ornee', 'or', liseret='argent'), G=('metal', 'or'), L=('uni', 'lueur_bleue'), C=('tissu', 'marbre'), pal=pa,
        casque='couronne', cimier='aureole', aureole='lueur_or', epaules='ailes', aile='or', rinceaux=True, medaillon='saphir',
        emb_torse=etoile(16, 8, .4, '4', 'l'), cape=True, emb_cape=etoile(23, 8, .38, '4', 'l'), tabard=True, emb_tabard=etoile(13, 8, .4, '4', 'l')))


TOUS = {'garde': garde, 'sentinelle_fer': sentinelle_fer, 'gardien': gardien, 'rempart': rempart, 'paladin': paladin,
        'croise_sacre': croise_sacre, 'bastion_eternel': bastion_eternel, 'titan': titan, 'egide_divine': egide_divine}
