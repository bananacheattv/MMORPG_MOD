#!/usr/bin/env python3
"""Griffon du crepuscule : plumes bleu nuit, arriere-train de fauve sombre, masque d'or a cornes en croissant sur la tete,
yeux bleus lumineux, ailes immenses ornees de lames d'or, longue queue de plumes. Siege 1,7. Vole : clip fly, ailes pliees au sol."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from aeloria3d import Project
from animations import add_all, ajoute_vol, quadrupede
from kit import CF, CR, PAL, patte, selle, selle_y, tuiles_rig
from materiaux import stamp


def build():
    p = Project('griffon_crepuscule', density=4, kind='mounts', seed=637, description='Griffon du crepuscule Aeloria : monture volante mythique.')
    p.meta['y_corps'] = (10, 36)
    PB = ('plumes', 'plume_nuit')
    FUR = ('fourrure', 'fourrure_nuit')
    OR = ('metal', 'or')
    SEAT = selle_y(1.76)                                  # 29
    p.bone('body', (0, 21, 0))
    p.cube('body', 'poitrail', (-6, 15.5, -13), (6, 28, -5), PB, l=12, h=8, ton=.3)
    p.cube('body', 'ventre', (-5.5, 17, -5), (5.5, 27, 7.5), FUR)
    p.cube('body', 'croupe', (-6, 16.5, 7.5), (6, 27.5, 14.5), FUR, ton=.2)
    p.cube('body', 'croupe_bout', (-4, 18, 14.5), (4, 26, 16), FUR)
    p.sym('body', 'jabot', (6, 16, -12.5), (6.5, 26, -6), ('crete', 'plume_nuit'), base=3.2, ecart=1.6, bas=True, pas=10, dent=10, **CR)
    p.cube('body', 'jabot_devant', (-5, 10.5, -14), (5, 17, -13.5), ('plan', 'plume_nuit'), base=3.8, masque=['##########', '##########', '.########.', '.########.', '..######..', '..##..##..', '...#..#...'], **CF)
    # harnais d'or : plastron, chaine
    p.cube('body', 'plastron_or', (-3.5, 17, -14), (3.5, 25, -13.5), ('plan', 'or'), base=3.4, masque=['##############', '##############', '##############', '.############.', '.############.', '.############.', '..##########..', '..##########..', '...########...', '...########...', '....######....', '.....####.....', '......##......'], **CF)
    p.decal('plastron_or', 'north', stamp(['..kk..', '.kBBk.', 'kBCCBk', '.kBBk.', '..kk..'], PAL, 1.5, 23))
    # cou et tete d'aigle, masque d'or a cornes en croissant
    p.bone('head', (0, 27, -11), 'body')
    N = dict(rot=(-24, 0, 0), pivot=(0, 27, -11))
    p.cube('head', 'cou', (-4, 25, -15), (4, 36.5, -8.5), PB, l=10, h=6, ton=.5, **N)
    p.cube('head', 'crane', (-4, 34, -23), (4, 41, -15.5), PB, l=10, h=6, ton=.8)
    p.cube('head', 'bec_haut', (-2.5, 35, -27), (2.5, 39, -23), ('uni', 'ardoise'), base=3.6)
    p.cube('head', 'bec_crochet', (-1.5, 33, -28.5), (1.5, 38.5, -26.5), ('uni', 'ardoise'), base=2.8, rot=(-12, 0, 0), pivot=(0, 38.5, -27))
    p.cube('head', 'bec_bas', (-2, 33.5, -26.5), (2, 35, -23), ('uni', 'ardoise'), base=2)
    p.cube('head', 'masque', (-4.5, 38, -24.5), (4.5, 41.5, -16), OR, ton=.1)
    p.cube('head', 'masque_nasal', (-1.5, 38.5, -28), (1.5, 39.5, -24.5), OR, ton=.3)
    p.cube('head', 'oeil_lueur', (-5, 36.5, -21), (5, 37.5, -19), ('uni', 'lueur_bleue'), base=4.4, hide={'up', 'down', 'north', 'south'})
    p.cube('head', 'joyau_lueur', (-1, 40.5, -25), (1, 42.5, -24.5), ('uni', 'lueur_bleue'), base=4, rot=(0, 0, 45), pivot=(0, 41.5, -24.75))
    CRO = ['..........##', '........###.', '......###...', '.....##.....', '....##......', '...##.......', '..##........', '.##.........', '.##.........', '##..........', '##..........', '#...........']
    p.sym('head', 'croissant', (3, 40, -21), (9, 46, -20.5), ('plan', 'or'), base=3.6, masque=[r[::-1] for r in CRO], rot=(0, 0, -8), pivot=(3, 40, -20.75), **CF)
    p.cube('head', 'cimier', (-.5, 41.5, -24), (.5, 47, -16), ('plan', 'or'), base=3.4, masque=['...#############', '..##############', '.###############', '########....####', '######......###.', '####.........##.', '###...........#.', '##..............', '#...............', '#...............', '................'], **CR)
    p.bone('ear_l', (3, 40, -16), 'head')
    p.bone('ear_r', (-3, 40, -16), 'head')
    p.sym('ear_l|ear_r', 'aigrette', (1.5, 39.5, -16.5), (5.5, 45, -16), ('plan', 'plume_nuit'), base=4.2, masque=['....##..', '...###..', '..####..', '.#####..', '.####...', '.###....', '.##.....'], rot=(30, 0, -10), pivot=(3, 40, -16), **CF)
    # ailes : plumes bleu nuit, lames d'or le long du bras
    PA = ('aile_plumes', 'plume_nuit')
    for w, t, s in (('wing_l', 'wing_l_bout', 1), ('wing_r', 'wing_r_bout', -1)):
        p.bone(w, (s * 6, 28.5, -8), 'body')
        p.bone(t, (s * 19, 29, -8), w)
    p.sym('wing_l|wing_r', 'aile_bras', (6, 28, -9.5), (19, 30, -5.5), PB, l=10, h=6, ton=.6)
    p.sym('wing_l|wing_r', 'aile_plan', (6, 29, -5.5), (19, 29.5, 15), PA, pas=12, dent=16, hide={'north', 'south', 'east', 'west'}, no_shadow=True)
    p.sym('wing_l|wing_r', 'aile_lame', (8, 30, -9), (18, 30.5, -6), OR, ton=.2)
    p.sym('wing_l_bout|wing_r_bout', 'bout_bras', (19, 28, -9), (34, 29.5, -6), PB, l=10, h=6, ton=.8)
    p.sym('wing_l_bout|wing_r_bout', 'bout_plan', (19, 29, -6), (38, 29.5, 10), PA, pas=12, dent=20, ton=-.2, hide={'north', 'south', 'east', 'west'}, no_shadow=True)
    p.sym('wing_l_bout|wing_r_bout', 'bout_lame', (20, 29.5, -9.5), (36, 30, -7.5), OR, ton=.3)
    p.sym('wing_l_bout|wing_r_bout', 'bout_pointe', (34, 28.5, -9.5), (38, 29, -8), OR, ton=.4)
    # longue queue de plumes
    p.bone('tail', (0, 24, 16), 'body')
    p.cube('tail', 'queue', (-2, 22, 15.5), (2, 26, 22), FUR, rot=(22, 0, 0), pivot=(0, 24, 16), ton=.2)
    p.bone('tail_bout', (0, 21.5, 21.5), 'tail')
    p.cube('tail_bout', 'queue_plan', (-4, 19, 20.5), (4, 19.5, 36), ('aile_plumes', 'plume_nuit'), pas=8, dent=14, rot=(34, 0, 0), pivot=(0, 21.5, 21.5), hide={'north', 'south', 'east', 'west'}, no_shadow=True)
    p.cube('tail_bout', 'queue_anneau', (-2, 20.5, 21), (2, 23, 23), OR, ton=.2, rot=(34, 0, 0), pivot=(0, 21.5, 21.5))
    # serres d'aigle devant, pattes de fauve derriere, greves d'or
    SE = ('uni', 'or_corne')
    patte(p, 'leg_fl', 'leg_fr', 'av', 2.5, 5.5, -12, -7.5, 20, 10.5, PB, pied=SE, pied_h=2, avance=1.5, ton=.2, ton_bas=-.2, griffes=('griffe', 'chitine_sombre'))
    patte(p, 'leg_bl', 'leg_br', 'ar', 2, 5.5, 8.5, 13.5, 21, 11, FUR, pied=('fourrure', 'fourrure_nuit'), pied_h=2, avance=1, ton=-.1, ton_bas=-.4, griffes=('griffe', 'chitine_sombre'))
    p.sym('leg_fl_bas|leg_fr_bas', 'greve', (2.5, 5, -12.5), (5.5, 9, -12), OR, ton=.2)

    # --- v2 (26/12) : couvertures d'ailes pourpres du crepuscule, etoiles d'or, gemmes lumineuses aux epaules
    PAP = ('aile_plumes', 'pourpre')
    p.sym('wing_l|wing_r', 'aile_couverture', (6, 29.5, -5.5), (19, 30, 4.5), PAP, base=3.0, pas=10, dent=10, hide={'north', 'south', 'east', 'west'}, no_shadow=True)
    p.sym('wing_l_bout|wing_r_bout', 'bout_couverture', (19, 29.5, -6), (35, 30, 1.5), PAP, base=3.2, pas=10, dent=10, hide={'north', 'south', 'east', 'west'}, no_shadow=True)
    p.sym('wing_l|wing_r', 'aile_gemme', (7, 30, -8.5), (8.5, 31, -6.5), ('uni', 'lueur_bleue'), base=4.0)
    p.sym('body', 'epauliere', (6, 22, -12.5), (7, 27.5, -6.5), ('plaque_ornee', 'or'), base=3.2)
    p.sym('leg_bl_bas|leg_br_bas', 'greve_ar', (2, 5, 8), (5.5, 7, 8.5), OR, ton=.2)
    selle(p, SEAT, 27.5, 5.5, 17, 'mythique', av=-5, ar=7, bas=19.5)
    rig = tuiles_rig(ears=('ear_l', 'ear_r'), tail_tip='tail_bout', wings=('wing_l', 'wing_r'), wing_tips=('wing_l_bout', 'wing_r_bout'), wing_fold=(-78, -4, 66), tip_fold=(-6, 0),
                     idle=3.0, walk=.8, walk_amp=26, walk_knee=50, run=.46, leg_len=20.0)
    clips = quadrupede(rig, poids=.9)
    ajoute_vol(clips, rig, .72)
    add_all(p, clips)
    return p
