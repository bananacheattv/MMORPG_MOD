#!/usr/bin/env python3
"""Bicephale de givre : bete massive a deux tetes, cuir d'ecailles bleu glacier, fourrure givree au cou, cornes sombres recourbees,
eclats de glace sur l'echine, yeux d'or lumineux. Siege 1,6. Au sol."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from aeloria3d import Project
from animations import add_all, ajoute_chaine, quadrupede
from kit import CF, CR, PAL, deux_faces, patte, selle, selle_y, tuiles_rig


def tete(p, bone, s, S, B, K, GL):
    """Une tete de la bete, attachee a l'os bone, decalee de s (+1 / -1) sur x. Les cubes ne sont pas symetriques : nommes par tete."""
    n = bone
    x = s * 4.5
    p.cube(bone, f'{n}_crane', (x - 3.5, 25, -25), (x + 3.5, 32, -17.5), S, ton=.3, **B)
    p.cube(bone, f'{n}_museau', (x - 2.5, 25, -32), (x + 2.5, 29.5, -25), S, ton=.5, **B)
    p.cube(bone, f'{n}_front', (x - 3, 31.5, -26), (x + 3, 33, -19), ('plaques', 'givre_sombre'), base=3.4, l=8, h=6)
    p.cube(bone, f'{n}_truffe', (x - 1.5, 28.5, -32.5), (x + 1.5, 29.5, -32), ('uni', 'givre_sombre'), base=1.6)
    p.cube(bone, f'{n}_oeil_lueur', (x - 4, 29.5, -24), (x + 4, 30.5, -22.5), ('uni', 'lueur_or'), base=4.2, hide={'up', 'down', 'north', 'south'})
    p.bone(f'{n}_machoire', (x, 25.5, -23), bone)
    p.cube(f'{n}_machoire', f'{n}_mandibule', (x - 1.5, 23, -31), (x + 1.5, 25, -22), S, ton=.1, **B)
    p.cube(f'{n}_machoire', f'{n}_croc_g', (x + .5, 25, -30.5), (x + 1, 26.5, -30), ('uni', 'ivoire'), base=4.2)
    p.cube(f'{n}_machoire', f'{n}_croc_d', (x - 1, 25, -30.5), (x - .5, 26.5, -30), ('uni', 'ivoire'), base=4.2)
    p.cube(bone, f'{n}_croc_haut_g', (x + 1.5, 24, -29), (x + 2, 25, -28.5), ('uni', 'ivoire'), base=4.2)
    p.cube(bone, f'{n}_croc_haut_d', (x - 2, 24, -29), (x - 1.5, 25, -28.5), ('uni', 'ivoire'), base=4.2)
    # cornes : deux grandes, recourbees vers l'arriere et l'exterieur
    p.cube(bone, f'{n}_corne_ext', (x + s * 3 - 1, 31, -20.5), (x + s * 3 + 1, 37, -18.5), K, base=2.4, rot=(-24, 0, -s * 28), pivot=(x + s * 3, 31, -19.5))
    p.cube(bone, f'{n}_corne_ext_b', (x + s * 5.5 - .5, 35.5, -17), (x + s * 5.5 + 1, 40, -15.5), K, base=3.2, rot=(-46, 0, -s * 40), pivot=(x + s * 5.75, 35.5, -16.25))
    p.cube(bone, f'{n}_corne_int', (x - s * 1.5 - 1, 32.5, -21), (x - s * 1.5 + 1, 37.5, -19), K, base=2.6, rot=(-34, 0, s * 12), pivot=(x - s * 1.5, 32.5, -20))
    p.cube(bone, f'{n}_eclat', (x - .5, 32.5, -24.5), (x + .5, 35.5, -23), GL, rot=(-20, 45, 0), pivot=(x, 32.5, -23.75))


def build():
    p = Project('bicephale_givre', density=2, kind='mounts', seed=623, description='Bicephale de givre Aeloria : monture legendaire a deux tetes.')
    p.meta['y_corps'] = (8, 30)
    S = ('ecailles', 'givre_bleu')
    B = dict(base=3.4, bas=-.8, l=5, h=5)
    FUR = ('poils_longs', 'fourrure_givre')
    K = ('corne', 'givre_sombre')
    GL = ('glace', 'glace')
    SEAT = selle_y(1.6)                                   # 26,5
    p.bone('body', (0, 18, 0))
    p.cube('body', 'poitrail', (-7.5, 12, -14), (7.5, 25, -5), S, **B)
    p.cube('body', 'ventre', (-7, 13, -5), (7, 24.5, 7), S, **B)
    p.cube('body', 'croupe', (-6.5, 13, 7), (6.5, 24, 14.5), S, ton=.2, **B)
    p.cube('body', 'croupe_bout', (-4.5, 14.5, 14.5), (4.5, 22.5, 16), S, **B)
    p.cube('body', 'ventre_clair', (-5, 12, -4), (5, 13, 7), ('ecailles', 'fourrure_givre'), base=3.6, l=4, h=4)
    # collerette de fourrure givree qui unit les deux cous
    p.cube('body', 'collerette', (-8.5, 15, -17), (8.5, 27, -12.5), FUR, ton=.6, y=(8, 30))
    p.sym('body', 'collerette_cote', (8.5, 12, -18), (9, 26, -9), ('crete', 'fourrure_givre'), base=3.6, ecart=2.2, bas=True, pas=5, dent=5, **CR)
    p.cube('body', 'collerette_devant', (-8, 9, -17.5), (8, 15, -17), ('plan', 'fourrure_givre'), base=4.2,
           masque=['################', '################', '.##############.', '.#####.###.####.', '..###...#...###.', '..##.........##.', '...#..........#.'], **CF)
    # eclats de glace sur l'echine et les epaules
    for i, (z, y, h, a) in enumerate(((-11, 25, 6, 14), (-8, 24.5, 7, 20), (8.5, 24, 6, 26), (12, 23.5, 4, 34))):
        p.cube('body', f'eclat_dos{i}', (-1.5, y - .5, z - 1.5), (1.5, y + h, z + 1.5), GL, rot=(a, 45, 0), pivot=(0, y, z))
    p.sym('body', 'eclat_epaule', (6, 22, -12), (7.5, 28, -10.5), GL, rot=(6, 0, -26), pivot=(6.75, 22, -11.25))
    p.sym('body', 'eclat_epaule2', (6.5, 21, -8.5), (8, 25.5, -7), GL, rot=(14, 0, -34), pivot=(7.25, 21, -7.75))
    p.sym('body', 'eclat_hanche', (5.5, 21, 9), (7, 25, 10.5), GL, rot=(24, 0, -30), pivot=(6.25, 21, 9.75))
    # deux cous et deux tetes
    for bone, s in (('head', 1), ('head2', -1)):
        x = s * 4.5
        p.bone(bone, (x, 23, -14), 'body', rot=(0, s * 8, 0))
        p.cube(bone, f'{bone}_cou', (x - 3.5, 19, -20), (x + 3.5, 28, -13), FUR, ton=.4, rot=(18, 0, 0), pivot=(x, 23, -14), y=(8, 30))
        tete(p, bone, s, S, B, K, GL)
    deux_faces(p, 'head_crane', ['kkkk', 'kYak', '.kkk'], -22.5, 30.5)
    deux_faces(p, 'head2_crane', ['kkkk', 'kYak', '.kkk'], -22.5, 30.5)
    # queue epaisse a pointe de glace
    p.bone('tail', (0, 20, 15.5), 'body')
    p.cube('tail', 'queue', (-2.5, 17.5, 15), (2.5, 22.5, 24), S, rot=(28, 0, 0), pivot=(0, 20, 15.5), **B)
    p.bone('tail_bout', (0, 16, 23), 'tail')
    p.cube('tail_bout', 'queue_b', (-1.5, 14.5, 22.5), (1.5, 18, 30), S, ton=.2, rot=(40, 0, 0), pivot=(0, 16, 23), **B)
    p.cube('tail_bout', 'queue_eclat', (-1, 12, 28), (1, 15, 30), GL, rot=(40, 45, 0), pivot=(0, 13.5, 29))
    # pattes massives a griffes sombres
    G = ('griffe', 'givre_sombre')
    patte(p, 'leg_fl', 'leg_fr', 'av', 3, 7, -12.5, -7, 18, 9, S, pied_h=2.5, avance=1.5, ton=-.1, ton_bas=-.3, griffes=G, base=3.2, bas=-.6)
    patte(p, 'leg_bl', 'leg_br', 'ar', 2.5, 6, 8.5, 13.5, 18.5, 9.5, S, pied_h=2.5, avance=1, retrait=1, ton=-.1, ton_bas=-.3, griffes=G, base=3.2, bas=-.6)
    p.sym('leg_fl|leg_fr', 'epaule', (2.5, 11, -13.5), (8, 20, -6.5), FUR, ton=.3, y=(8, 30))
    p.sym('leg_fl_bas|leg_fr_bas', 'manchon', (2.5, 2.5, -13), (7.5, 5, -6.5), FUR, ton=.8, y=(8, 30))
    p.sym('leg_bl_bas|leg_br_bas', 'manchon_ar', (2, 2.5, 8.5), (7, 5, 14.5), FUR, ton=.8, y=(8, 30))
    selle(p, SEAT, 25, 7.5, 13, 'legendaire', av=-5, ar=6.5, bas=17.5)
    rig = tuiles_rig(tail_tip='tail_bout', idle=3.4, walk=.9, walk_amp=22, walk_knee=40, run=.5, leg_len=18.0)
    clips = quadrupede(rig, poids=1.2)
    ajoute_chaine(clips, ['head2'], ax=(1.8, 2.6, 3.5), az=(3, 4, 5), retard=.35)
    ajoute_chaine(clips, ['head_machoire', 'head2_machoire'], ax=(4, 4, 5), az=(0, 0, 0), retard=.5)
    add_all(p, clips)
    return p
