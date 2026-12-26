#!/usr/bin/env python3
"""Felin du vide (v2, 26/12) : grande panthere au pelage de nuit, un manteau etoile court sur l'echine, rayures runiques violettes lumineuses,
epines d'amethyste en couronne sur les epaules et la croupe, tete sculptee (arcades, joues en touffes, crocs), yeux violets lumineux,
collier d'or a gemme, epaulieres d'or ciselees, longue queue en trois os a pointe de cristal. Siege 1,33."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from aeloria3d import Project
from animations import add_all, ajoute_chaine, quadrupede
from kit import CF, CR, OR, PAL, deux_faces, patte, selle, selle_y, tuiles_rig
from materiaux import stamp


def build():
    p = Project('felin_vide', density=4, kind='mounts', seed=91, description='Felin du vide Aeloria : monture legendaire.')
    p.meta['y_corps'] = (8, 30)
    F = ('fourrure', 'fourrure_nuit')
    FK = dict(base=4.0, taches=.5, traits=.7)
    ET = ('etoile', 'vide')
    CRI = ('cristal', 'amethyste')
    LUEUR = ('uni', 'lueur_violette')
    SEAT = selle_y(1.33)                                  # 22
    p.bone('body', (0, 17, 0))
    p.cube('body', 'poitrail', (-5, 11.5, -12.5), (5, 22, -5), F, **FK)
    p.cube('body', 'taille', (-4, 13, -5), (4, 20.5, 6), F, **FK)
    p.cube('body', 'croupe', (-4.75, 12.5, 6), (4.75, 21, 13.5), F, ton=.1, **FK)
    p.cube('body', 'ventre', (-3, 12.5, -4.5), (3, 13, 6), F, ton=-.4, **FK)
    # manteau etoile sur l'echine, de la nuque a la croupe
    p.cube('body', 'manteau_av', (-4, 22, -12), (4, 22.5, -5.5), ET, base=2.6)
    p.cube('body', 'manteau', (-3, 20.5, -5.5), (3, 21, 6.5), ET, base=2.6)
    p.cube('body', 'manteau_ar', (-4, 21, 6.5), (4, 21.5, 13), ET, base=2.6)
    # rayures runiques lumineuses sur les flancs (fines bandes en relief)
    for i, (z0, z1, y0, y1) in enumerate(((-11, -10, 14, 21), (-8.5, -7.5, 15, 21.5), (7.5, 8.5, 14, 20.5), (10, 11, 14.5, 20.5))):
        x = 5 if i < 2 else 4.75
        p.sym('body', f'rayure{i}', (x, y0, z0), (x + .25, y1, z1), LUEUR, base=2.8)
    # epaulieres d'or ciselees, gemme violette
    p.sym('body', 'epauliere', (5, 18, -12), (6.25, 22.5, -6), ('plaque_ornee', 'or'), base=3.4)
    p.sym('body', 'epauliere_gemme', (6.25, 19.5, -10), (6.5, 21, -8.5), LUEUR, base=3.8)
    # couronnes d'epines d'amethyste
    for i, (x, z, y, h, ax, az) in enumerate(((0, -10, 22.5, 5, 14, 0), (2.5, -8, 22.5, 4, 22, -24), (0, 9, 21.5, 4.5, 26, 0), (2.5, 11, 21.5, 3.5, 32, -26), (0, -6.5, 22.5, 3, 30, 0))):
        if x:
            p.sym('body', f'epine{i}', (x - .75, y - .5, z - .75), (x + .75, y + h, z + .75), CRI, rot=(ax, 0, az), pivot=(x, y, z))
        else:
            p.cube('body', f'epine{i}', (-1, y - .5, z - 1), (1, y + h, z + 1), CRI, rot=(ax, 45, 0), pivot=(0, y, z))

    # cou et tete sculptee
    p.bone('head', (0, 19, -12), 'body')
    H = dict(rot=(-10, 0, 0), pivot=(0, 19, -12))
    p.cube('head', 'cou', (-3.5, 15, -17), (3.5, 22.5, -10.5), F, ton=.1, **FK, **H)
    p.cube('head', 'collier', (-4, 15, -15), (4, 16.75, -12.5), ('plaque_ornee', 'or'), base=3.2, **H)
    p.cube('head', 'collier_gemme', (-1, 13.5, -15.5), (1, 15.5, -15), LUEUR, base=4.0, **H)
    p.cube('head', 'crane', (-4, 17, -23), (4, 24, -16.5), F, ton=.3, **FK)
    p.cube('head', 'front', (-3, 24, -22), (3, 24.5, -17.5), ET, base=2.6)
    p.sym('head', 'arcade', (2, 22, -23.5), (4.25, 23.5, -21), F, ton=.6, **FK)
    p.sym('head', 'joue', (4, 17, -21), (5, 21, -17), ('crete', 'fourrure_nuit'), base=3.2, ecart=1.5, pas=2, dent=2, **CR)
    p.cube('head', 'museau', (-2.5, 17, -27.5), (2.5, 20.75, -23), F, ton=.5, **FK)
    p.cube('head', 'chanfrein', (-1.5, 20.75, -27), (1.5, 21.5, -22.5), F, ton=.2, **FK)
    p.cube('head', 'truffe', (-1.25, 19.75, -28), (1.25, 21, -27.5), ('uni', 'amethyste'), base=2.4)
    deux_faces(p, 'crane', ['PPPP', 'WPVk', '.Pkk'], -18, 22)
    p.cube('head', 'oeil_lueur', (-4.25, 20.5, -20.5), (4.25, 21, -19.5), LUEUR, base=4.4, hide={'up', 'down', 'north', 'south'})
    p.bone('machoire', (0, 18, -21), 'head')
    p.cube('machoire', 'mandibule', (-2, 15.5, -27), (2, 17, -20.5), F, ton=-.1, **FK)
    p.sym('machoire', 'croc', (1, 17, -26.75), (1.75, 18.75, -26), ('ivoire', 'ivoire'), base=4)
    p.bone('ear_l', (2.75, 24, -19), 'head')
    p.bone('ear_r', (-2.75, 24, -19), 'head')
    O = ['......##', '.....###', '....####', '...#####', '..######', '.#######', '########']
    p.sym('ear_l|ear_r', 'oreille', (1, 23.5, -19.5), (5.5, 27, -19), ('plan', 'fourrure_nuit'), base=3.4, masque=O, rot=(-8, 0, -10), pivot=(2.75, 24, -19), **CF)

    # queue en trois os, pointe de cristal lumineuse
    p.bone('tail', (0, 19, 13), 'body')
    p.cube('tail', 'queue', (-1.25, 17.75, 12.5), (1.25, 20.25, 21), F, ton=.1, **FK, rot=(18, 0, 0), pivot=(0, 19, 13))
    p.bone('tail_bout', (0, 16.5, 20.5), 'tail')
    p.cube('tail_bout', 'queue_mid', (-1, 15.5, 20), (1, 17.5, 28), F, ton=.2, **FK, rot=(-12, 0, 0), pivot=(0, 16.5, 20.5))
    p.cube('tail_bout', 'queue_anneau', (-1.25, 15.25, 26), (1.25, 17.75, 27), ('metal', 'or'), rot=(-12, 0, 0), pivot=(0, 16.5, 20.5))
    p.bone('queue3', (0, 18, 27.5), 'tail_bout')
    p.cube('queue3', 'queue_haut', (-1, 17, 27), (1, 24, 29), F, ton=.3, **FK, rot=(-24, 0, 0), pivot=(0, 18, 28))
    p.cube('queue3', 'queue_cristal', (-1.25, 23.5, 28.5), (1.25, 29, 31), CRI, base=2.0, rot=(-14, 45, 0), pivot=(0, 23.5, 29.75))

    # pattes puissantes : epaules, cuisses, grandes pattes a griffes de cristal
    G = ('griffe', 'amethyste')
    patte(p, 'leg_fl', 'leg_fr', 'av', 1.5, 4.5, -11, -6.5, 17, 8, F, pied_h=2, avance=1.5, ton=-.2, ton_bas=-.4, griffes=G, **FK)
    patte(p, 'leg_bl', 'leg_br', 'ar', 1, 4.5, 8, 12.5, 17, 8.5, F, pied_h=2, avance=1.5, retrait=.5, ton=-.2, ton_bas=-.4, griffes=G, **FK)
    p.sym('leg_fl|leg_fr', 'epaule', (1, 10.5, -12), (5.25, 19, -5.5), F, ton=.15, **FK)
    p.sym('leg_bl|leg_br', 'cuisse', (.5, 10.5, 7), (5, 19.5, 13.5), F, ton=.2, **FK)
    p.sym('leg_fl_bas|leg_fr_bas', 'bracelet', (1.75, 4.5, -10.75), (4.25, 5.5, -6.75), ('metal', 'or'))
    p.sym('leg_bl_bas|leg_br_bas', 'bracelet_ar', (1.25, 4.5, 8.25), (4.25, 5.5, 12.25), ('metal', 'or'))
    selle(p, SEAT, 21, 4, 13.5, 'legendaire', av=-5, ar=6, bas=14.5)
    rig = tuiles_rig(jaw='machoire', tail_tip='tail_bout', ears=('ear_l', 'ear_r'), idle=3.0, walk=.65, walk_amp=28, walk_knee=52, run=.4, idle2=0, leg_len=17.0)
    clips = quadrupede(rig, poids=.8)
    ajoute_chaine(clips, ['queue3'], ax=(3, 5, 7), az=(10, 14, 18), retard=.4)
    add_all(p, clips)
    return p
