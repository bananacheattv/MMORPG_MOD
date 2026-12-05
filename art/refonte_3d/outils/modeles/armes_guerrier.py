#!/usr/bin/env python3
"""Les onze epees du Guerrier (ItemDefs.WEAPONS, SWORD), du niveau 1 au niveau 95 (kit_armes.epee)."""
from kit_armure_skin import PAL
from kit_panoplie import palette
from kit_armes import epee


def pal(*a, **k):
    return {**PAL, **palette(*a, **k)}


def _e(key, seed, desc, **c):
    return lambda: epee(key, seed, desc, c)


TOUS = {
    'epee_recrue': _e('epee_recrue', 2011, 'Epee de recrue : lame d\'acier a gorge, garde droite, fusee de cuir.',
                      A=('metal', 'acier'), F=('metal', 'argent'), G=('metal', 'fer'), pal=pal('acier', 'cuir'), garde_l=6, lame_l=3.5, ecusson=False),
    'epee_milicien': _e('epee_milicien', 2023, 'Epee de milicien : quillons releves, ecusson de cuivre a l\'ambre, lame large.',
                        A=('metal', 'acier'), F=('metal', 'argent'), G=('metal', 'cuivre'), pal=pal('acier', 'cuir'), garde='courbe', garde_l=6, lame_l=4, gemme='ambre'),
    'lame_runique': _e('lame_runique', 2037, 'Lame runique : acier bleu, gorge de runes lumineuses, pommeau a joyau.',
                       A=('metal', 'acier_bleu'), F=('metal', 'argent'), G=('metal', 'argent'), L=('uni', 'lueur_bleue'), gorge_lueur=('uni', 'lueur_bleue'),
                       pal=pal('argent', 'saphir'), pommeau='joyau', garde_l=6.5, lame_l=4),
    'lame_acier_trempe': _e('lame_acier_trempe', 2049, 'Lame d\'acier trempe : lame effilee, garde de cuivre vert recourbee, turquoise.',
                            A=('metal', 'acier'), F=('metal', 'argent'), G=('metal', 'cuivre_vert'), K=('cuir', 'cuir_vert'), pal=pal('acier', 'turquoise'),
                            garde='courbe', profil='effilee', lame_l=4, gemme='turquoise', pommeau='anneau'),
    'epee_berserker': _e('epee_berserker', 2063, 'Epee du berserker : large lame dentelee de fer noir, garde de crocs, pommeau-crane aux yeux de braise.',
                         A=('metal', 'fer_noir'), F=('metal', 'acier'), G=('metal', 'rouille'), L=('uni', 'lueur_rouge'), corne=('os', 'os'), pal=pal('fer', 'rouge'),
                         garde='crocs', profil='dentelee', lame_l=5, pommeau='crane', garde_l=6),
    'epee_croise': _e('epee_croise', 2077, 'Epee du croise : lame d\'argent, garde en croix d\'or, rubis.',
                      A=('metal', 'argent'), F=('metal', 'argent'), G=('metal', 'or'), pal=pal('or', 'rouge'), garde='croix', garde_l=8, lame_l=4, pommeau='joyau', gemme='rouge'),
    'epee_seigneur_guerre': _e('epee_seigneur_guerre', 2089, 'Epee du seigneur de guerre : grande lame de fer noir a gorge ardente, garde de crocs d\'or.',
                               A=('metal', 'fer_noir'), F=('metal', 'argent'), G=('metal', 'or'), L=('uni', 'lueur_rouge'), gorge_lueur=('uni', 'lueur_rouge'),
                               corne=('metal', 'or'), pal=pal('or', 'rouge'), garde='crocs', garde_l=7.5, lame_l=5, pommeau='pointe', talon=True),
    'lame_tempetes': _e('lame_tempetes', 2101, 'Lame des tempetes : lame flamboyante de givre, gorge d\'eclairs, garde d\'argent.',
                        A=('metal', 'givre_bleu'), F=('metal', 'argent'), G=('metal', 'argent'), L=('uni', 'lueur_bleue'), gorge_lueur=('uni', 'lueur_bleue'),
                        pal=pal('argent', 'saphir'), garde='courbe', profil='flamboyante', lame_l=4, pommeau='joyau'),
    'lame_demoniaque': _e('lame_demoniaque', 2113, 'Lame demoniaque : obsidienne dentelee aux fils de sang, gorge de braise, cornes et crane.',
                          A=('metal', 'obsidienne'), F=('metal', 'dragon_rouge'), G=('metal', 'cuivre_sombre'), L=('uni', 'lueur_rouge'), gorge_lueur=('uni', 'lueur_rouge'),
                          corne=('corne', 'obsidienne'), pal=pal('cuivre_sombre', 'rouge'), garde='crocs', profil='dentelee', lame_l=4.5, pommeau='crane', pics=True),
    'epee_roi_dragon': _e('epee_roi_dragon', 2129, 'Epee du roi dragon : lame de givre boreal, garde en griffes d\'or, joyau lumineux.',
                          A=('metal', 'givre_bleu'), F=('metal', 'argent'), G=('metal', 'dragon_or'), L=('uni', 'lueur_bleue'), corne=('corne', 'dragon_or'),
                          pal=pal('dragon_or', 'givre_bleu'), garde='dragon', garde_l=7, lame_l=4.5, profil='large', pommeau='joyau'),
    'excalibur_celeste': _e('excalibur_celeste', 2143, 'Excalibur celeste : lame d\'argent a gorge d\'or lumineuse, garde ailee d\'or, joyau solaire.',
                            A=('metal', 'argent'), F=('metal', 'argent'), G=('metal', 'or'), L=('uni', 'lueur_or'), gorge_lueur=('uni', 'lueur_or'), aile='or',
                            pal=pal('or', 'saphir'), garde='ailes', garde_l=6, lame_l=4, pommeau='joyau', talon=True, emb_talon=['.3.', '343', '.3.']),
}
