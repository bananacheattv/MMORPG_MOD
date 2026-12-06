#!/usr/bin/env python3
"""PNJ marchand ambulant (modele original, 06/12) : lunettes rondes, casquette de feutre, chemise blanche aux manches retroussees,
gilet bordeaux a boutons d'or, ceinture a bourses, pantalon vert sombre, bottes ; dans le dos, une caisse de marchandises,
un tapis roule et une casserole de cuivre. Rig humanoide des guides (pieds a y = 0, os head / body / arm_-1 / arm_1 / leg_-1 / leg_1)."""
from kit_mob import CF, M
from kit_panoplie import anneau
from materiaux import stamp
from poses import R, cycle
from animations import sin

PEAU = ('peau', 'humain')
PEAU_B = 3.7
CHEMISE = ('tissu', 'creme')
GILET = ('tissu', 'rouge')
PANTALON = ('tissu', 'tissu_vert')
CUIR = ('cuir', 'cuir')
OR = ('metal', 'or')
CHEVEUX = ('fourrure', 'fourrure_brune')
FEUTRE = ('tissu', 'tissu_brun')
VISAGE = ['..bbbb....bbbb..',
          '.b..........b...',
          '..wwk......kww..',
          '..wkk......kkw..',
          '................',
          '................',
          '.....mmmmmm.....',
          '....mm.rr.mm....',
          '................',
          '......cccc......']
PAL = {'b': '#3a2014', 'w': '#f0ece0', 'k': '#1a1410', 'm': '#5a3420', 'r': '#8a3a30', 'c': '#b88468'}


def build():
    m = M('marchand', 1301, 1.0, kind='guides', description='Marchand ambulant Aeloria : modele original (rig des guides).')
    p = m.p
    p.density = 4
    m.humanoide(hanche=12, epaule=22, cou=24, x_bras=5, x_jambe=2)
    T = dict(bord=0, motif=False)

    # ------------------------------------------------------------------ tete
    m.b = 'head'
    m.c('tete', (-4, 24, -4), (4, 32, 4), PEAU, base=PEAU_B)
    p.decal('tete', 'north', stamp([''.join(ch * 2 for ch in r) for r in VISAGE for _ in (0, 1)], PAL, 4, 29.5))
    m.c('nez', (-.5, 26.5, -4.5), (.5, 28, -4), PEAU, base=PEAU_B - .3)
    m.sb('head', 'oreille', (4, 26, -.5), (4.75, 28, .5), PEAU, base=PEAU_B - .2)
    m.c('cheveux_nuque', (-4.25, 25, 1), (4.25, 31.5, 4.25), CHEVEUX, base=2.6)
    m.sb('head', 'cheveux_tempe', (3.5, 27.5, -3.5), (4.25, 31, 1), CHEVEUX, base=2.8)
    m.c('cheveux_meche', (-3.5, 30, -4.25), (1.5, 31, -3.5), CHEVEUX, base=3.2)
    m.sb('head', 'favori', (3.5, 25.5, -3), (4.5, 27.5, -1), CHEVEUX, base=2.6)
    # lunettes rondes
    m.sb('head', 'verre', (1, 26.5, -4.5), (3.5, 29, -4), ('plan', 'or'), base=3.6, masque=anneau(10, 10, 1, .7), no_ao=True, **CF)
    m.c('pont', (-1, 28, -4.5), (1, 28.5, -4), OR, base=3.7)
    m.sb('head', 'branche', (4.5, 28, -4), (4.75, 28.5, 0), OR, base=3.6)
    # casquette de feutre a visiere, plume
    m.c('casquette', (-4.5, 31, -4.5), (4.5, 33, 4.5), FEUTRE, base=2.8, **T)
    m.c('casquette_dessus', (-4, 33, -4), (4, 33.5, 4), FEUTRE, base=3.1, **T)
    m.c('visiere', (-4, 31, -6.5), (4, 31.5, -4.5), FEUTRE, base=2.4, **T)
    m.c('ruban', (-4.75, 31.5, -4.75), (4.75, 32, 4.75), GILET, base=2.8, **T)
    m.c('plume', (-5.25, 31.75, 1), (-4.75, 36, 3), ('plan', 'plume_fauve'), base=3.6, no_ao=True, hide={'north', 'south', 'up', 'down'}, no_shadow=True)

    # ------------------------------------------------------------------ buste
    m.b = 'body'
    m.c('chemise', (-4, 12, -2), (4, 24, 2), CHEMISE, base=3.4, **T)
    m.c('gilet_dos', (-4.5, 13, -1.5), (4.5, 23.5, 2.5), GILET, base=2.8, **T)
    m.sb('body', 'gilet_pan', (1, 13, -2.5), (4.5, 23.5, -1.5), GILET, base=3.0, **T)
    for i, y in enumerate((15.5, 18, 20.5)):
        m.c(f'bouton{i}', (1, y, -3), (1.5, y + .5, -2.5), OR, base=4.0)
    m.sb('body', 'col', (.5, 22.5, -2.75), (2, 24, -2.25), CHEMISE, base=3.8, **T)
    m.c('foulard', (-1, 21, -2.5), (1, 23.5, -2), PANTALON, base=3.2, **T)
    m.c('ceinture', (-4.75, 11.75, -2.75), (4.75, 13.5, 2.75), CUIR, base=2.2, couture=False)
    m.c('boucle', (-1, 12, -3), (1, 13.5, -2.75), OR, base=3.6)
    m.c('bourse', (-4, 9, -3.5), (-1.5, 12.5, -2.5), CUIR, base=2.8, couture=True)
    m.c('bourse_rabat', (-4, 11.5, -3.75), (-1.5, 12.5, -3.5), CUIR, base=3.2, couture=False)
    m.c('bourse_bouton', (-3, 11, -4), (-2.5, 11.5, -3.75), OR, base=3.9)
    m.c('sacoche', (3.25, 8.5, -1.5), (5.5, 12.5, 1.5), CUIR, base=2.4, couture=True)
    m.c('sacoche_rabat', (5.5, 10.5, -1.25), (5.75, 12.5, 1.25), CUIR, base=3.0, couture=False)
    m.c('sac_pieces', (2, 10, -3.5), (3.5, 12, -2.5), ('tissu', 'tissu_brun'), base=3.0, **T)
    # hotte de marchandises
    m.c('caisse', (-3.5, 13, 2.5), (3.5, 21.5, 6.5), ('caisse', 'bois_clair'), base=3.0)
    m.sb('body', 'bretelle', (2, 13.5, -2.75), (3, 24.25, -2.5), CUIR, base=2.6, couture=False)
    m.sb('body', 'bretelle_epaule', (2, 23.5, -2.5), (3, 24.25, 2.5), CUIR, base=2.6, couture=False)
    m.c('tapis', (-5.5, 21.5, 3), (5.5, 24, 5.5), GILET, base=3.2, bord=1, liseret='or', motif=True)
    m.sb('body', 'tapis_bout', (5.5, 21.75, 3.25), (6, 23.75, 5.25), ('tissu', 'tissu_vert'), base=3.0, **T)
    m.c('casserole', (3.5, 15, 3.5), (6, 16.5, 6), ('metal', 'cuivre'), base=3.2)
    m.c('casserole_manche', (4.5, 16.5, 4.5), (5, 19.5, 5), ('bois', 'bois'), base=3.0)
    m.c('lanterne', (-6, 15, 3.5), (-4, 18, 5.5), ('metal', 'fer_noir'), base=3.0)
    m.c('lanterne_lueur', (-5.5, 15.5, 3.25), (-4.5, 17.5, 5.75), ('uni', 'lueur_or'), base=4.2)

    # ------------------------------------------------------------------ bras : manches retroussees
    A = 'arm_-1|arm_1'
    m.sb(A, 'manche', (4, 16.5, -2), (8, 24, 2), CHEMISE, base=3.5, **T)
    m.sb(A, 'revers', (3.75, 15.5, -2.25), (8.25, 17, 2.25), CHEMISE, base=3.8, **T)
    m.sb(A, 'avant_bras', (4.25, 12, -1.75), (7.75, 15.5, 1.75), PEAU, base=PEAU_B - .1)
    m.sb(A, 'epaule_gilet', (3.75, 22, -2.25), (5, 24.25, 2.25), GILET, base=3.0, **T)

    # ------------------------------------------------------------------ jambes
    L = 'leg_-1|leg_1'
    m.sb(L, 'pantalon', (0, 3, -2), (4, 12, 2), PANTALON, base=2.8, **T)
    m.sb(L, 'botte', (0, 0, -2.75), (4.25, 3.5, 2.25), CUIR, base=2.2, couture=False)
    m.sb(L, 'botte_revers', (0, 3, -2.5), (4.5, 4, 2.5), CUIR, base=3.0, couture=False)

    # ------------------------------------------------------------------ repos : respiration, regard qui balaie l'etal, mains qui bougent un peu
    T_ = 4.0
    cycle(p, 'idle', T_, {
        'body': R(T_, x=sin(1.2, 1, 0)),
        'head': R(T_, x=sin(2, 1, .3), y=sin(8, 1, .1)),
        'arm_-1': R(T_, x=sin(3, 1, 0, bias=-2), z=sin(1.5, 1, .2, bias=3)),
        'arm_1': R(T_, x=sin(-3, 1, 0, bias=-2), z=sin(-1.5, 1, .2, bias=-3)),
    })
    return m
