#!/usr/bin/env python3
"""Les onze batons du Mage (ItemDefs.WEAPONS, STAFF), du niveau 1 au niveau 95 (kit_armes.baton)."""
from kit_armure_skin import PAL
from kit_panoplie import palette
from kit_armes import (baton, tete_cristal, tete_orbe, tete_croissant, tete_flamme, tete_foudre, tete_branches, tete_serpent, tete_ailes,
                       tete_anneaux, seg, paire, B)


def pal(*a, **k):
    return {**PAL, **palette(*a, **k)}


def _b(key, seed, desc, **c):
    return lambda: baton(key, seed, desc, c)


BOIS = ('bois', 'bois')
BOIS_C = ('bois', 'bois_clair')
BOIS_S = ('bois', 'bois_sombre')


def t_apprenti(p, c, y):
    tete_cristal(p, c, y, h=4, griffes=3, large=1)


def t_givre(p, c, y):
    tete_cristal(p, c, y, h=6, griffes=4, large=1.25)
    # eclats de glace autour du cristal principal
    for i, (x, z, rz, rx) in enumerate(((-1.75, 0, 25, 0), (1.75, 0, -25, 0), (0, -1.75, 0, -25), (0, 1.75, 0, 25))):
        p.cube(B, f'eclat{i}', (x - .5, y + 1, z - .5), (x + .5, y + 4, z + .5), ('cristal', 'glace'), base=3.6, rot=(rx, 0, rz), pivot=(x, y + 1, z))


def t_marees(p, c, y):
    G = c['G']
    tete_croissant(p, c, y)
    # vagues de cuivre vert enroulees a la base du croissant, coquillages
    seg(p, 'vague_g', (0, y - .5), (-2.5, y + 1.5), .75, .75, G, base=3.5)
    seg(p, 'vague_d', (0, y - .5), (2.5, y + 1.5), .75, .75, G, base=3.5)
    paire(p, 'goutte_lueur', (2.75, y + 1.25, -.5), (3.75, y + 2.25, .5), ('uni', 'lueur_bleue'), base=4.2)


def t_flammes(p, c, y):
    tete_flamme(p, c, y, h=7.5, w=6)
    G = c['G']
    # cornes de fer noir qui enserrent le brasero
    seg(p, 'corne_g', (-1.75, y), (-3, y + 3.5), .75, .75, G, base=3.6)
    seg(p, 'corne_d', (1.75, y), (3, y + 3.5), .75, .75, G, base=3.6)


def t_arcanique(p, c, y):
    tete_anneaux(p, c, y)


def t_neant(p, c, y):
    tete_orbe(p, c, y, r=3.25)
    G = c['G']
    # epines du vide autour de l'anneau
    for i, (a, b) in enumerate((((-3.75, y + 3.75), (-5.5, y + 5)), ((3.75, y + 3.75), (5.5, y + 5)), ((-3, y + 1), (-4.5, y)), ((3, y + 1), (4.5, y)))):
        seg(p, f'epine{i}', a, b, .5, .5, G, base=3.8)


def t_phenix(p, c, y):
    tete_ailes(p, c, y, plume=True)
    tete_flamme(p, {**c, 'flamme': 'lueur_or'}, y, h=6.5, w=4)


def t_archimage(p, c, y):
    tete_ailes(p, c, y)
    tete_foudre(p, c, y)


TOUS = {
    'baton_apprenti': _b('baton_apprenti', 3011, 'Baton d\'apprenti : bois clair, ferrures de cuivre, petite amethyste.',
                         W=BOIS_C, G=('metal', 'cuivre'), pal=pal('cuivre', 'amethyste'), tete=t_apprenti, cristal='amethyste', bagues=(13,)),
    'baton_saule': _b('baton_saule', 3023, 'Baton de saule : branches tordues qui enserrent une pierre verte, feuilles.',
                      W=('bois', 'ecorce'), G=('metal', 'cuivre'), L=('uni', 'lueur_verte'), K=('cuir', 'cuir_vert'), pal=pal('cuivre', 'feuillage'), tete=tete_branches,
                      feuille='feuillage', bagues=(12,)),
    'sceptre_givre': _b('sceptre_givre', 3037, 'Sceptre de givre : cristal de glace tenu par quatre griffes d\'argent, eclats.',
                        W=BOIS_S, G=('metal', 'argent'), L=('uni', 'lueur_bleue'), pal=pal('argent', 'saphir'), tete=t_givre, cristal='glace', runes_hampe=True),
    'sceptre_marees': _b('sceptre_marees', 3049, 'Sceptre des marees : croissant de lune et perle des marais, vagues de cuivre vert.',
                         W=BOIS_S, G=('metal', 'cuivre_vert'), L=('uni', 'lueur_bleue'), K=('cuir', 'cuir_vert'), pal=pal('cuivre_vert', 'turquoise'), tete=t_marees,
                         lune='turquoise'),
    'baton_flammes': _b('baton_flammes', 3061, 'Baton des flammes : brasero de fer noir a cornes, langues de feu.',
                        W=BOIS_S, G=('metal', 'fer_noir'), L=('uni', 'lueur_rouge'), K=('cuir', 'cuir_rouge'), pal=pal('fer', 'rouge'), tete=t_flammes, flamme='flamme',
                        coeur='lueur_or', runes_hampe=True),
    'baton_foudre': _b('baton_foudre', 3073, 'Baton de foudre : fourche d\'acier bleu a trois dents, eclair captif.',
                       W=BOIS, G=('metal', 'acier_bleu'), L=('uni', 'lueur_bleue'), pal=pal('argent', 'saphir'), tete=tete_foudre, runes_hampe=True, bagues=(11, 14.5, 18)),
    'baton_arcanique': _b('baton_arcanique', 3089, 'Baton arcanique : cristal d\'amethyste et deux anneaux d\'or en orbite.',
                          W=BOIS_S, G=('metal', 'or'), L=('uni', 'lueur_violette'), K=('cuir', 'cuir_nuit'), pal=pal('or', 'amethyste'), tete=t_arcanique, cristal='amethyste',
                          runes_hampe=True),
    'sceptre_ombre': _b('sceptre_ombre', 3101, 'Sceptre d\'ombre : serpent d\'ecailles nuit enroule, orbe violet.',
                        W=('metal', 'obsidienne'), G=('metal', 'cuivre_sombre'), L=('uni', 'lueur_violette'), K=('cuir', 'cuir_noir'), pal=pal('cuivre_sombre', 'amethyste'),
                        tete=tete_serpent, hampe_haut=21),
    'sceptre_neant': _b('sceptre_neant', 3113, 'Sceptre du neant : anneau d\'ombre autour d\'un orbe du vide, epines.',
                        W=('metal', 'obsidienne'), G=('metal', 'pourpre'), L=('uni', 'lueur_violette'), K=('cuir', 'cuir_nuit'), pal=pal('cuivre_sombre', 'amethyste'),
                        tete=t_neant, anneau='nuit_violet', hampe_haut=21, runes_hampe=True),
    'baton_phenix': _b('baton_phenix', 3127, 'Baton du phenix : ailes de braise deployees autour d\'une flamme d\'or.',
                       W=('bois', 'bois_sombre'), G=('metal', 'dragon_or'), L=('uni', 'lueur_or'), K=('cuir', 'cuir_rouge'), pal=pal('or', 'rouge'), tete=t_phenix,
                       aile='braise', aile2='lueur_or', hampe_haut=21, runes_hampe=True),
    'baton_archimage': _b('baton_archimage', 3143, 'Baton des archimages : ailes d\'argent, fourche d\'or et eclair eternel.',
                          W=('metal', 'argent'), G=('metal', 'or'), L=('uni', 'lueur_bleue'), K=('tissu', 'tissu_bleu'), pal=pal('or', 'saphir'), tete=t_archimage,
                          aile='argent', aile2='or', hampe_haut=21, runes_hampe=True, bagues=(11, 14.5, 18)),
}
