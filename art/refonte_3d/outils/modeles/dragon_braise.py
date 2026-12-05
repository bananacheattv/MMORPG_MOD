#!/usr/bin/env python3
"""Dragon de braise : dragon massif d'ecailles ecarlates sous une cuirasse d'obsidienne, pics d'or sur l'echine et les epaules,
tete cornue a mufle court, yeux de braise lumineux, grandes ailes de membrane rouge. Siege 1,7. Vole : clip fly, ailes repliees au sol."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from aeloria3d import Project
from animations import add_all, ajoute_chaine, ajoute_vol, quadrupede, rot, sin
from kit import CF, CR, PAL, deux_faces, patte, selle, selle_y, tuiles_rig


def build():
    p = Project('dragon_braise', density=2, kind='mounts', seed=611, description='Dragon de braise Aeloria : monture volante mythique.')
    p.meta['y_corps'] = (12, 36)
    S = ('ecailles', 'dragon_rouge')
    B = dict(base=3.2, bas=-.6)
    OB = ('plaques', 'obsidienne')
    OBK = dict(base=3.2, l=10, h=7)
    OR = ('metal', 'or')
    N = ('nacre', 'dragon_ventre')
    PIC = ('corne', 'or_corne')
    SEAT = selle_y(1.76)                                   # 29
    p.bone('body', (0, 20, 0))
    p.cube('body', 'poitrail', (-6.5, 15, -14), (6.5, 27, -5), S, **B)
    p.cube('body', 'ventre', (-6, 16, -5), (6, 26.5, 8), S, **B)
    p.cube('body', 'hanches', (-6, 15.5, 8), (6, 26, 15), S, **B)
    p.cube('body', 'croupe', (-4.5, 17, 15), (4.5, 25, 17.5), S, ton=.2, **B)
    p.cube('body', 'ventre_nacre', (-4, 14.5, -13), (4, 15, 15), N, base=3.4, h=6)
    p.cube('body', 'plastron', (-4.5, 15.5, -14.5), (4.5, 25.5, -14), N, base=3.6, axe='y', h=4)
    # cuirasse d'obsidienne : plaques d'epaules, de flancs et de croupe, bordees d'or
    p.sym('body', 'epauliere', (5.5, 21, -13), (7.5, 26.5, -5.5), OB, **OBK)
    p.sym('body', 'epauliere_or', (7.5, 21, -13), (8, 22, -5.5), OR, ton=.2)
    p.sym('body', 'cuissard', (6, 18.5, 9), (7, 25.5, 14), OB, **OBK)
    p.cube('body', 'dossiere', (-5, 26.5, 9), (5, 27.5, 16.5), OB, ton=.3, **OBK)
    p.cube('body', 'garrot', (-5.5, 27, -14), (5.5, 28, -6.5), OB, ton=.3, **OBK)
    # pics d'or des epaules et de l'echine
    for i, (x, y, z, h, a) in enumerate(((7, 26, -12, 6, -30), (7, 25, -8.5, 5, -38))):
        p.sym('body', f'pic_epaule{i}', (x - .5, y, z - 1), (x + 1, y + h, z + 1), PIC, base=2.6, rot=(0, 0, a), pivot=(x, y, z))
    for i, (z, y, h, a) in enumerate(((-12, 28, 6, 24), (-8.5, 28, 7, 28), (10, 27.5, 6, 32), (13.5, 27, 5, 38))):
        p.cube('body', f'pic_dos{i}', (-1, y - .5, z - 1), (1, y + h, z + 1), PIC, base=2.6, rot=(a, 0, 0), pivot=(0, y, z))
    p.cube('body', 'crete_dos', (-.5, 26.5, -5), (.5, 29.5, 8.5), ('pics', 'or_corne'), base=2.4, pas=6, dent=5, **CR)

    # cou court et puissant, cuirasse
    p.bone('cou1', (0, 24, -12), 'body')
    C1 = dict(rot=(-38, 0, 0), pivot=(0, 24, -12))
    p.cube('cou1', 'cou_a', (-4.5, 22, -17), (4.5, 34, -9), S, ton=.1, **B, **C1)
    p.cube('cou1', 'gorge_a', (-3, 23, -17.5), (3, 33, -17), N, base=3.6, axe='y', h=4, **C1)
    p.cube('cou1', 'gorgerin', (-5, 27, -13), (5, 33, -8.5), OB, ton=.2, **OBK, **C1)
    p.cube('cou1', 'crete_cou', (-.5, 33, -11), (.5, 36, -8), ('pics', 'or_corne'), base=2.4, axe='y', pas=6, dent=4, **CR, **C1)
    # tete lourde : crane large, mufle court, machoire, quatre cornes, masque d'obsidienne
    p.bone('head', (0, 33.5, -20), 'cou1')
    p.cube('head', 'crane', (-4.5, 32, -28), (4.5, 39, -19), S, ton=.3, **B)
    p.cube('head', 'museau', (-3.5, 32.5, -35), (3.5, 37, -28), S, ton=.4, **B)
    p.cube('head', 'naseaux', (-2.5, 37, -34.5), (2.5, 37.5, -31), S, ton=.7, **B)
    p.cube('head', 'masque', (-4, 37, -31), (4, 40, -21), OB, ton=.4, **OBK)
    p.cube('head', 'masque_or', (-1, 39.5, -32), (1, 40.5, -22), OR, ton=.3)
    p.sym('head', 'arcade', (3.5, 38, -27), (5, 40, -22.5), OB, ton=.5, base=3.4, rot=(-10, 0, 0), pivot=(4, 39, -25))
    deux_faces(p, 'crane', ['kkkk', 'kRYk', '.kkk'], -23.5, 37.5)
    p.cube('head', 'oeil_lueur', (-5, 36.5, -25), (5, 37, -24), ('uni', 'lueur_rouge'), base=4.4, hide={'up', 'down', 'north', 'south'})
    p.bone('machoire', (0, 33, -24), 'head')
    p.cube('machoire', 'mandibule', (-3, 30, -34), (3, 32.5, -23), S, ton=-.1, **B)
    p.cube('machoire', 'menton_nacre', (-2, 29.5, -33), (2, 30, -24), N, base=3)
    p.sym('machoire', 'barbillon', (2.5, 27, -26), (3, 30, -24), PIC, base=2.4, rot=(-20, 0, 0), pivot=(2.75, 30, -25))
    K = ('corne', 'obsidienne')
    p.sym('head', 'corne_a', (2.5, 38, -22), (4.5, 41, -14), K, base=3, rot=(-22, 18, 0), pivot=(3.5, 39.5, -22))
    p.sym('head', 'corne_a_bout', (3.5, 40.5, -15), (4.5, 42, -9), PIC, base=2.6, rot=(-38, 22, 0), pivot=(4, 41.25, -15))
    p.sym('head', 'corne_b', (4, 35, -22), (5.5, 37, -15), K, base=3.2, rot=(-6, 30, 0), pivot=(4.75, 36, -22))
    p.cube('head', 'corne_nez', (-.5, 37.5, -33.5), (.5, 40.5, -32), PIC, base=2.8, rot=(-18, 0, 0), pivot=(0, 37.5, -33))
    p.sym('head', 'frange', (4.5, 33, -22), (5, 38, -18), ('crete', 'obsidienne'), base=2.8, ecart=1.6, bas=True, pas=4, dent=4, **CR)

    # ailes de membrane rouge, bras d'obsidienne griffes d'or
    AP = ('aile_membrane', 'membrane_braise')
    A = ('ecailles', 'obsidienne')
    for w, t, s in (('wing_l', 'wing_l_bout', 1), ('wing_r', 'wing_r_bout', -1)):
        p.bone(w, (s * 6, 28, -8), 'body')
        p.bone(t, (s * 19, 28.5, -8), w)
    p.sym('wing_l|wing_r', 'aile_bras', (6, 27.5, -10), (19, 29.5, -6), A, base=3.2)
    p.sym('wing_l|wing_r', 'aile_pic', (17.5, 29.5, -9.5), (18.5, 32.5, -8.5), PIC, base=2.6)
    p.sym('wing_l|wing_r', 'aile_plan', (6, 28.5, -6), (19, 29, 17), AP, base=3, doigts=3, os_nom='obsidienne', hide={'north', 'south', 'east', 'west'}, no_shadow=True)
    p.sym('wing_l_bout|wing_r_bout', 'bout_bras', (19, 27.5, -9.5), (38, 29, -6.5), A, base=3.4)
    p.sym('wing_l_bout|wing_r_bout', 'bout_griffe', (38, 28, -9.5), (41, 28.5, -7.5), PIC, base=2.8)
    p.sym('wing_l_bout|wing_r_bout', 'bout_plan', (19, 28.5, -6.5), (41, 29, 16), AP, base=3.2, doigts=4, os_nom='obsidienne', hide={'north', 'south', 'east', 'west'}, no_shadow=True)

    # queue : trois os, pics d'or, masse cloutee au bout
    p.bone('tail', (0, 21.5, 17), 'body')
    T1 = dict(rot=(10, 0, 0), pivot=(0, 21.5, 17))
    p.cube('tail', 'queue_a', (-3.5, 18, 16.5), (3.5, 25, 28), S, **B, **T1)
    p.cube('tail', 'queue_plaque', (-3, 25, 17.5), (3, 26, 27.5), OB, ton=.3, **OBK, **T1)
    p.bone('tail_bout', (0, 19.5, 28), 'tail')
    T2 = dict(rot=(6, 0, 0), pivot=(0, 19.5, 28))
    p.cube('tail_bout', 'queue_b', (-2.5, 17.5, 27.5), (2.5, 22.5, 38), S, ton=.1, **B, **T2)
    p.cube('tail_bout', 'crete_qb', (-.5, 22.5, 28), (.5, 25, 38), ('pics', 'or_corne'), base=2.4, pas=6, dent=4, **CR, **T2)
    p.bone('queue3', (0, 18.5, 38), 'tail_bout')
    p.cube('queue3', 'queue_c', (-1.5, 17, 37.5), (1.5, 20.5, 46), S, ton=.2, **B)
    p.cube('queue3', 'masse', (-2.5, 16, 45), (2.5, 21.5, 50), OB, ton=.2, **OBK)
    for i, (x, y, z, r) in enumerate(((2.5, 18.5, 47.5, (0, 0, -90)), (0, 21.5, 47.5, (0, 0, 0)), (0, 16, 47.5, (180, 0, 0)))):
        p.cube('queue3', f'masse_pic{i}', (x - .5, y, z - .5), (x + .5, y + 3, z + .5), PIC, base=2.8, rot=r, pivot=(x, y, z))
    p.cube('queue3', 'masse_pic_g', (-3.5, 18.5, 47), (-2.5, 19.5, 48), PIC, base=2.8)

    # pattes epaisses, genouilleres d'obsidienne, griffes d'or
    G = ('griffe', 'or_corne')
    patte(p, 'leg_fl', 'leg_fr', 'av', 2.5, 6, -12.5, -7.5, 20, 10, S, pied_h=2.5, avance=1.5, ton=-.1, ton_bas=-.2, griffes=G, base=3.2, bas=-.4)
    patte(p, 'leg_bl', 'leg_br', 'ar', 2, 5.5, 9, 14, 21, 10.5, S, pied_h=2.5, avance=1.5, retrait=1, ton=-.1, ton_bas=-.2, griffes=G, base=3.2, bas=-.4)
    p.sym('leg_fl|leg_fr', 'epaule', (2, 14, -13.5), (7, 23, -6.5), S, ton=.2, **B)
    p.sym('leg_bl|leg_br', 'cuisse', (1.5, 13.5, 8.5), (6.5, 23, 14.5), S, ton=.2, **B)
    p.sym('leg_fl_bas|leg_fr_bas', 'genouillere', (2, 9, -13), (6.5, 12, -11.5), OB, ton=.3, **OBK)
    p.sym('leg_bl_bas|leg_br_bas', 'jarret', (1.5, 9.5, 8.5), (6.5, 12.5, 10), OB, ton=.3, **OBK)
    selle(p, SEAT, 27.5, 6, 16, 'mythique', av=-5, ar=7, bas=19.5)
    rig = tuiles_rig(jaw='machoire', tail_tip='tail_bout', wings=('wing_l', 'wing_r'), wing_tips=('wing_l_bout', 'wing_r_bout'), wing_fold=(-78, -4, 66), tip_fold=(-6, 0),
                     idle=3.2, walk=.85, walk_amp=24, walk_knee=46, run=.48, leg_len=20.0)
    clips = quadrupede(rig, poids=1.0)
    ajoute_vol(clips, rig, .75)
    T = clips['fly'][0]
    clips['fly'][2]['cou1'] = {'rotation': rot(T, x=sin(2, 1, .1, bias=-12))}
    clips['fly'][2]['head'] = {'rotation': rot(T, x=sin(2, 1, .3, bias=14))}
    ajoute_chaine(clips, ['cou1'], ax=(1.4, 2.5, 3.5), az=(1.5, 2.5, 3), retard=.1)
    ajoute_chaine(clips, ['queue3'], ax=(1.5, 3, 5), az=(9, 14, 18), retard=.5)
    add_all(p, clips)
    return p
