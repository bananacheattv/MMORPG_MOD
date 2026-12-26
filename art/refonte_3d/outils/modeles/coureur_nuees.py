#!/usr/bin/env python3
"""Coureur des nuees : grand oiseau coureur au plumage blanc, ailes courtes a pointes bleu ciel, huppe en eventail,
bec d'or crochu, plastron peint bleu et argent, greves d'acier sur de longues pattes ecailleuses. Deux pattes. Siege 1,76. Au sol."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from aeloria3d import Project
from animations import add_all, ajoute_chaine, quadrupede
from kit import CF, CR, PAL, patte, selle, selle_y, tuiles_rig
from materiaux import stamp


def build():
    p = Project('coureur_nuees', density=4, kind='mounts', seed=653, description='Coureur des nuees Aeloria : grand oiseau coureur epique.')
    p.meta['y_corps'] = (14, 36)
    PB = ('fourrure', 'plume_blanche')
    PBK = dict(base=3.6, taches=.5, traits=.6)
    PL = ('plumes', 'plume_blanche')
    BEC = ('uni', 'bec')
    AR = ('metal', 'argent')
    SEAT = selle_y(1.76)                                  # 29
    p.bone('body', (0, 22, 0))
    p.cube('body', 'poitrail', (-5.5, 17, -10), (5.5, 27.5, -3), PB, ton=.4, **PBK)
    p.cube('body', 'ventre', (-6, 16.5, -3), (6, 27.5, 6), PB, **PBK)
    p.cube('body', 'croupion', (-5, 18, 6), (5, 27, 10.5), PB, ton=.2, **PBK)
    p.cube('body', 'croupion_bout', (-3.5, 19.5, 10.5), (3.5, 26, 12), PB, ton=.1, **PBK)
    p.cube('body', 'duvet_bas', (-4.5, 15, -8), (4.5, 16, 5), ('plumes', 'plume_blanche'), base=3.4, l=8, h=6)
    # plastron peint : plaque blanche et argent a motif bleu
    p.cube('body', 'plastron', (-4.5, 17.5, -10.5), (4.5, 26.5, -10), ('plan', 'argent'), base=4,
           masque=['##################', '##################', '##################', '.################.', '.################.', '.################.', '..##############..',
                   '..##############..', '...############...', '...############...', '....##########....', '.....########.....', '......######......', '.......####.......', '........##........'], **CF)
    p.decal('plastron', 'north', stamp(['....BBBB....', '..BBCCCCBB..', '.BCC.BB.CCB.', 'BC..BCCB..CB', 'BC.BC..CB.CB', '.BCCB..BCCB.', '..BBC..CBB..', '....BCCB....', '.....BB.....'], PAL, 3, 25.5))
    p.cube('body', 'collier', (-4, 25.5, -11), (4, 27, -7), AR, ton=.2)
    # ailes courtes repliees, pointes bleu ciel
    PA = ('aile_plumes', 'plume_blanche')
    for w, s in (('wing_l', 1), ('wing_r', -1)):
        p.bone(w, (s * 7, 25.5, 1), 'body')
    p.sym('wing_l|wing_r', 'aile', (7, 19, .5), (8, 26.5, 12), PL, base=3.6, l=10, h=6)
    p.sym('wing_l|wing_r', 'aile_pointes', (7.5, 15, 7), (8, 22, 17), ('crete', 'givre_bleu'), base=3.8, ecart=1.8, bas=True, pas=8, dent=12, rot=(-24, 0, 0), pivot=(7.75, 22, 7), **CR)
    p.sym('wing_l|wing_r', 'aile_plume', (8, 20, 1), (8.5, 26, 11), ('crete', 'plume_blanche'), base=4.2, ecart=1.4, bas=True, pas=6, dent=8, **CR)
    # long cou, tete, huppe en eventail, bec d'or
    p.bone('cou', (0, 26, -8), 'body')
    N = dict(rot=(-10, 0, 0), pivot=(0, 26, -8))
    p.cube('cou', 'cou_bas', (-3.5, 24, -11), (3.5, 36, -5), PB, ton=.6, **PBK, **N)
    p.cube('cou', 'cou_gorge', (-2.5, 25, -11.5), (2.5, 35, -11), ('plumes', 'plume_blanche'), ton=1, l=6, h=6, **N)
    p.bone('head', (0, 35, -8.5), 'cou')
    p.cube('head', 'crane', (-3.5, 34.5, -14.5), (3.5, 41, -6.5), PB, ton=.9, **PBK)
    p.cube('head', 'joue', (-4, 35, -12), (4, 38.5, -8), PB, ton=.7, **PBK)
    p.cube('head', 'bec_haut', (-2.5, 36.5, -21), (2.5, 40, -14.5), BEC, base=3.6)
    p.cube('head', 'bec_crochet', (-1.5, 34, -23), (1.5, 39.5, -21), BEC, base=2.8, rot=(-14, 0, 0), pivot=(0, 39.5, -21.5))
    p.cube('head', 'bec_arete', (-1, 40, -20), (1, 40.5, -14.5), BEC, base=4.4)
    p.bone('machoire', (0, 36.5, -14), 'head')
    p.cube('machoire', 'bec_bas', (-2, 35, -20), (2, 36.5, -14.5), BEC, base=2.2)
    p.decal('crane', 'east', stamp(['kkkk', 'kBCk', 'kkkk'], PAL, -9.5, 39.5))
    p.decal('crane', 'west', stamp(['kkkk', 'kBCk', 'kkkk'], PAL, -13.5, 39.5, flip_on=('west',)))
    p.cube('head', 'diademe', (-4, 40.5, -15), (4, 41.5, -13.5), AR, ton=.4)
    p.cube('head', 'joyau', (-1, 40.5, -15.5), (1, 42.5, -15), ('uni', 'lueur_bleue'), base=4)
    p.bone('ear_l', (0, 41, -10), 'head')
    p.cube('ear_l', 'huppe', (-.5, 40.5, -13), (.5, 47.5, -4), ('plan', 'plume_blanche'), base=4.2,
           masque=['......#...#.....#..#....', '.....##..##...###.##....', '....###.###..###.###....', '...####.###.####.###.##.', '..##############.#####..', '..####################..',
                   '.######################.', '########################', '.#######################', '..######################', '...#####################', '....####################',
                   '.....###################', '.......#################', '.........###############', '...........#############', '.............###########', '...............#########',
                   '.................#######', '..................######'], rot=(12, 0, 0), pivot=(0, 41, -10), **CR)
    p.cube('ear_l', 'huppe_bleue', (-.5, 45, -10), (.5, 48, -4), ('plan', 'givre_bleu'), base=4.4,
           masque=['..#..#..#..#..#.', '.##.##.##.##.##.', '################', '.###############', '..##############', '....############', '......##########', '........########'], rot=(12, 0, 0), pivot=(0, 41, -10), **CR)
    # queue en eventail
    p.bone('tail', (0, 24, 11.5), 'body')
    p.cube('tail', 'queue', (-5, 23.5, 11), (5, 24, 23), ('aile_plumes', 'plume_blanche'), pas=8, dent=14, rot=(-18, 0, 0), pivot=(0, 24, 11.5), hide={'north', 'south', 'east', 'west'}, no_shadow=True)
    p.bone('tail_bout', (0, 25, 11.5), 'tail')
    p.cube('tail_bout', 'queue_haut', (-3.5, 25, 11), (3.5, 25.5, 21), ('aile_plumes', 'givre_bleu'), pas=8, dent=12, rot=(-30, 0, 0), pivot=(0, 25, 11.5), hide={'north', 'south', 'east', 'west'}, no_shadow=True)
    # deux longues pattes : cuisse de plumes, tarse ecailleux, greve d'acier, serres
    SC = ('ecailles', 'bec')
    patte(p, 'leg_l', 'leg_r', 'patte', 1.5, 5, -1, 3, 18, 9, SC, pied=SC, pied_h=1.5, avance=3, ton=-.6, ton_bas=-.6, griffes=('griffe', 'ardoise'), large_bas=1, base=3, bas=0)
    p.sym('leg_l|leg_r', 'cuisse', (1, 11.5, -2), (5.5, 20, 4.5), ('plumes', 'plume_blanche'), ton=.2, l=8, h=6)
    p.sym('leg_l_bas|leg_r_bas', 'greve', (2, 4, -1.5), (4.5, 8.5, 1), AR, ton=.3)
    p.sym('leg_l_bas|leg_r_bas', 'greve_rivet', (2.5, 7.5, -2), (4, 8.5, -1.5), ('uni', 'lueur_bleue'), base=3.6)
    p.sym('leg_l_bas|leg_r_bas', 'ergot', (2.5, .5, 3), (4, 1.5, 5), ('griffe', 'ardoise'))

    # --- v2 (26/12) : collerette de plumes autour du cou, pointes bleues, rubans de nuages
    p.sym('cou', 'collerette', (3.5, 23, -11.5), (4, 30, -4.5), ('crete', 'plume_blanche'), base=3.4, ecart=1.6, bas=True, pas=6, dent=6, **CR, **N)
    p.cube('cou', 'collerette_devant', (-3.5, 22, -12), (3.5, 28, -11.5), ('aile_plumes', 'givre_bleu'), base=3.2, pas=6, dent=8, hide={'east', 'west', 'up', 'down'}, no_shadow=True, **N)
    p.cube('tail', 'queue_bleue', (-4, 24, 11), (4, 24.5, 19), ('aile_plumes', 'givre_bleu'), base=3.0, pas=8, dent=10, rot=(-24, 0, 0), pivot=(0, 24, 11.5), hide={'north', 'south', 'east', 'west'}, no_shadow=True)
    selle(p, SEAT, 27.5, 6, 16.5, 'epique', av=-4.5, ar=6, bas=19)
    rig = tuiles_rig(head='cou', ears=('ear_l',), jaw='machoire', tail_tip='tail_bout', legs=[('leg_l', 'leg_l_bas', 0.0), ('leg_r', 'leg_r_bas', .5)],
                     walk=.7, walk_amp=34, walk_knee=56, run=.42, idle=2.8, leg_len=18.0)
    clips = quadrupede(rig, poids=.8)
    ajoute_chaine(clips, ['head'], ax=(3, 4, 5), az=(2, 3, 4), retard=.15)
    ajoute_chaine(clips, ['wing_l', 'wing_r'], ax=(0, 0, 0), az=(2, 4, 6), retard=.25)
    add_all(p, clips)
    return p
