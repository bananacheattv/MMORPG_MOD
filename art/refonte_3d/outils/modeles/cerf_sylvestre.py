#!/usr/bin/env python3
"""Cerf sylvestre (v2, 26/12) : grand cerf de foret au poitrail puissant, collerette de poils cremes, manteau de mousse fleurie sur l'echine,
plaques d'ecorce aux epaules et aux cuisses, grands bois ramifies portant des touffes de feuilles et des fleurs-lanternes lumineuses,
yeux verts, bride de cuir a anneaux d'or, sabots cercles d'or. Siege 1,76."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from aeloria3d import Project
from animations import add_all, ajoute_chaine, quadrupede
from kit import CF, CR, OR, PAL, deux_faces, patte, selle, selle_y, tuiles_rig
from materiaux import stamp

FLEUR = ['.t.', 'tYt', '.t.']


def build():
    p = Project('cerf_sylvestre', density=4, kind='mounts', seed=31, description='Cerf sylvestre Aeloria : monture rare des forets.')
    p.meta['y_corps'] = (16, 36)
    FUR = ('fourrure', 'daim')
    FK = dict(base=3.5, taches=.5, traits=.5)
    CREME = ('fourrure', 'creme')
    ECORCE = ('ecorce', 'ecorce')
    MOUSSE = ('fourrure', 'mousse')
    FEU = ('feuilles', 'feuillage_sombre')
    CUIR = ('cuir', 'cuir')
    SEAT = selle_y(1.76)                                  # 29
    p.bone('body', (0, 24, 0))
    p.cube('body', 'poitrail', (-5, 18, -12), (5, 29.5, -4), FUR, **FK)
    p.cube('body', 'ventre', (-4.5, 19.5, -4), (4.5, 28, 7), FUR, **FK)
    p.cube('body', 'croupe', (-5, 19, 7), (5, 29, 13.5), FUR, ton=.2, **FK)
    p.cube('body', 'croupe_bout', (-3.5, 20.5, 13.5), (3.5, 28, 15), CREME, ton=.6)
    p.cube('body', 'ventre_creme', (-3.5, 19, -6), (3.5, 19.5, 8), CREME, ton=.2)
    # collerette de poils longs sous la gorge et devant le poitrail
    p.cube('body', 'collerette', (-4.5, 16.5, -13), (4.5, 26, -11), ('poils_longs', 'creme'), base=3.6, l=2, h=8)
    p.cube('body', 'collerette_bas', (-3.5, 14.5, -12.5), (3.5, 16.5, -10.5), ('crete', 'creme'), base=2.6, ecart=2.5, bas=True, pas=3, dent=3, hide={'up'})
    # manteau de mousse sur le garrot et la croupe, bord dentele, petites fleurs
    p.cube('body', 'mousse_garrot', (-5.5, 28.5, -12.5), (5.5, 30.5, -6), MOUSSE, base=3.2, ton=.2)
    p.sym('body', 'mousse_bord', (5, 25, -12.5), (5.5, 28.5, -6), ('crete', 'mousse'), base=2.8, bas=True, pas=3, dent=3, **CR)
    p.cube('body', 'mousse_croupe', (-5.5, 28.5, 7.5), (5.5, 30, 13.5), MOUSSE, base=3.2)
    p.sym('body', 'mousse_bord_ar', (5, 26, 7.5), (5.5, 28.5, 13.5), ('crete', 'mousse'), base=2.8, bas=True, pas=3, dent=3, **CR)
    for nom, z in (('mousse_garrot', -9), ('mousse_croupe', 10.5)):
        p.decal(nom, 'up', stamp(FLEUR, PAL, -2.5, z))
        p.decal(nom, 'up', stamp(FLEUR, PAL, 2.5, z + 1.5))
    # plaques d'ecorce aux epaules et aux cuisses, rune verte gravee
    p.sym('body', 'ecorce_epaule', (5, 23.5, -11), (5.5, 27.5, -6), ECORCE, base=3.2)
    p.sym('body', 'ecorce_cuisse', (5, 23, 8), (5.5, 27.5, 12.5), ECORCE, base=3.0)
    RUNE = ['.E.', 'EEE', '.E.', '.E.']
    p.decal('ecorce_cuisse_g', 'east', stamp(RUNE, PAL, 11, 25.5))

    # cou puissant, criniere de feuilles
    p.bone('cou', (0, 27, -9), 'body')
    N = dict(rot=(-28, 0, 0), pivot=(0, 27, -9))
    p.cube('cou', 'cou_base', (-3, 25, -12.5), (3, 39, -6.5), FUR, ton=.1, **N)
    p.cube('cou', 'cou_creme', (-2.5, 25.5, -13), (2.5, 37, -12.5), CREME, ton=.4, **N)
    p.cube('cou', 'cou_mousse', (-3.5, 31, -9), (3.5, 37, -6), MOUSSE, base=3.2, **N)
    p.cube('cou', 'criniere', (-.5, 36, -9), (.5, 41, -5.5), ('crete', 'feuillage'), base=2.2, ecart=3, pas=3, dent=3, **CR, **N)

    # tete fine : crane, museau, truffe, menton creme, yeux verts
    p.bone('head', (0, 37, -16), 'cou')
    p.cube('head', 'crane', (-3.5, 36, -21), (3.5, 41.5, -14.5), FUR, ton=.5)
    p.cube('head', 'front', (-2.5, 41.5, -19.5), (2.5, 42, -15.5), FUR, ton=.2)
    p.cube('head', 'museau', (-2.5, 36, -27), (2.5, 39, -21), FUR, ton=.3)
    p.cube('head', 'chanfrein', (-1.5, 39, -26), (1.5, 39.5, -21), FUR, ton=-.2)
    p.cube('head', 'truffe', (-2, 37, -27.5), (2, 39, -27), ('uni', 'gris_peau'), base=.8)
    p.cube('head', 'menton', (-2, 35, -26), (2, 36, -18), CREME, ton=.6)
    p.cube('head', 'joue', (-3, 35.5, -20), (3, 36, -15.5), CREME, ton=.4)
    deux_faces(p, 'crane', ['dddd', 'dCEk', '.dkk'], -16.5, 39.5)
    p.cube('head', 'oeil_lueur', (-3.75, 38.5, -18.5), (3.75, 39, -17.5), ('uni', 'lueur_verte'), base=4.2, hide={'up', 'down', 'north', 'south'})
    # bride : muserolle et frontal de cuir, anneaux d'or
    p.cube('head', 'muserolle', (-2.75, 37.5, -24), (2.75, 39.75, -23), CUIR, ton=-.3, couture=False)
    p.cube('head', 'frontal', (-3.75, 40.5, -16.5), (3.75, 41.75, -15.5), CUIR, ton=-.3, couture=False)
    p.sym('head', 'anneau', (2.75, 37.5, -24.5), (3.25, 39.5, -22.5), OR)
    p.bone('ear_l', (3.5, 40.5, -15.5), 'head')
    p.bone('ear_r', (-3.5, 40.5, -15.5), 'head')
    O = ['..####..', '.######.', '########', '########', '.######.', '...##...']
    p.sym('ear_l|ear_r', 'oreille', (3.5, 39, -16), (8, 42, -15.5), ('plan', 'daim'), base=3.4, masque=O, rot=(0, -15, 20), pivot=(3.5, 40.5, -15.5), **CF)

    # grands bois ramifies : perche epaisse, cinq andouillers, touffes de feuilles en volume, fleurs-lanternes
    B = ('corne', 'ecorce')
    p.bone('bois', (0, 41.5, -17), 'head')
    p.sym('bois', 'bois_base', (2, 41, -18), (3.5, 46, -16.5), B, base=1.8, rot=(10, 0, -16), pivot=(2.75, 41, -17.25))
    p.sym('bois', 'bois_perche', (3.5, 45, -17.5), (5, 53, -16), B, base=2.2, rot=(18, 0, -26), pivot=(4.25, 45, -16.75))
    p.sym('bois', 'bois_haut', (7.5, 52, -15.5), (8.5, 60, -14.5), B, base=2.6, rot=(-8, 0, 12), pivot=(8, 52, -15))
    p.sym('bois', 'andouiller_a', (3, 43, -18.5), (4, 49, -17.5), B, base=2.0, rot=(-52, 0, -18), pivot=(3.5, 43, -18))
    p.sym('bois', 'andouiller_b', (5.5, 48, -17.5), (6.5, 54, -16.5), B, base=2.2, rot=(-36, 0, -50), pivot=(6, 48, -17))
    p.sym('bois', 'andouiller_c', (7.5, 54, -15.5), (8.5, 59, -14.5), B, base=2.6, rot=(34, 0, -48), pivot=(8, 54, -15))
    p.sym('bois', 'andouiller_d', (7.5, 51, -16), (8.5, 56, -15), B, base=2.4, rot=(48, 0, 10), pivot=(8, 51, -15.5))
    p.sym('bois', 'andouiller_e', (3.5, 47, -16.5), (4.5, 52, -15.5), B, base=2.2, rot=(40, 0, -34), pivot=(4, 47, -16))
    for i, (x, y, z, s) in enumerate(((11, 57, -15, 2.5), (8, 61, -15, 2), (11, 52, -21, 2), (5.5, 51, -11, 2), (12.5, 51, -12, 1.5))):
        p.sym('bois', f'feuilles{i}', (x - s, y - s / 2, z - s), (x + s, y + s / 2, z + s), FEU, base=3.0 + .15 * i)
    for i, (x, y, z) in enumerate(((10, 55, -19), (6.5, 59, -13), (12, 49.5, -13))):
        p.sym('bois', f'fleur{i}', (x - .75, y - 2, z - .75), (x + .75, y - .5, z + .75), ('uni', 'lueur_rose'), base=4.4)
        p.sym('bois', f'fleur_tige{i}', (x - .25, y - .5, z - .25), (x + .25, y + .5, z + .25), ('uni', 'feuillage'), base=1.6)

    # queue : fanion blanc et petite feuille
    p.bone('tail', (0, 27, 14.5), 'body')
    p.cube('tail', 'queue', (-2, 24.5, 14.5), (2, 29, 16.5), CREME, ton=1.2, rot=(30, 0, 0), pivot=(0, 27, 15))
    p.cube('tail', 'queue_dessus', (-1.5, 27.5, 14.5), (1.5, 29.5, 16), FUR, ton=.2, rot=(30, 0, 0), pivot=(0, 27, 15))

    # pattes longues, brassards d'ecorce aux genoux, sabots cercles d'or
    S = ('sabot', 'sabot')
    patte(p, 'leg_fl', 'leg_fr', 'av', 1.5, 4, -10.5, -6.5, 20, 10.5, FUR, pied=S, pied_h=2.5, avance=.5, ton=-.1, ton_bas=-.4, bande=OR)
    patte(p, 'leg_bl', 'leg_br', 'ar', 1.5, 4, 8, 12, 21, 11.5, FUR, pied=S, pied_h=2.5, avance=.5, retrait=.5, ton=-.1, ton_bas=-.4, bande=OR)
    p.sym('leg_fl|leg_fr', 'epaule', (1, 15, -11.5), (4.5, 22, -5.5), FUR, ton=.1)
    p.sym('leg_bl|leg_br', 'cuisse', (1, 15.5, 7), (4.5, 22.5, 13), FUR, ton=.2)
    p.sym('leg_fl_bas|leg_fr_bas', 'brassard', (1.25, 9, -10.75), (4.25, 11.5, -6.25), ECORCE, base=3.0)
    p.sym('leg_bl_bas|leg_br_bas', 'jarret', (1.25, 10, 8.25), (4.25, 12.5, 12.25), ECORCE, base=3.0)
    selle(p, SEAT, 28.5, 5, 19.5, 'rare', av=-5, ar=6.5, bas=21)
    rig = tuiles_rig(head='cou', ears=('ear_l', 'ear_r'), walk=.85, walk_amp=24, walk_knee=48, run=.5, idle=3.2, leg_len=20.0)
    clips = quadrupede(rig, poids=.8)
    ajoute_chaine(clips, ['head'], ax=(2, 3, 4), az=(1.5, 2, 2.5), retard=.15)
    add_all(p, clips)
    return p
