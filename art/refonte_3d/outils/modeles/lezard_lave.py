#!/usr/bin/env python3
"""Lezard de lave (v2, 26/12) : grand varan de basalte, corps bas et large, plaques dorsales soulevees dont les joints rougeoient,
ventre de magma, tete en coin couronnee de cornes, gueule incandescente, yeux de braise, queue en trois os terminee par une flamme,
pattes ecartees a coudieres de basalte et griffes chauffees au rouge. Siege 0,95."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from aeloria3d import Project
from animations import add_all, ajoute_chaine, quadrupede
from kit import CF, CR, PAL, deux_faces, selle, selle_y, tuiles_rig


def build():
    p = Project('lezard_lave', density=4, kind='mounts', seed=71, description='Lezard de lave Aeloria : monture epique des volcans.')
    p.meta['y_corps'] = (4, 18)
    B = ('lave', 'basalte')
    BK = dict(base=1.5, large=.035)
    PL = ('plaques', 'basalte')
    MAG = ('lave', 'braise')
    CD = dict(hide={'north', 'south', 'up', 'down'}, no_shadow=True)
    FL = ('flamme', 'flamme')
    SEAT = selle_y(.95)                                   # 16
    p.bone('body', (0, 10, 0))
    p.cube('body', 'epaules', (-7, 5, -12.5), (7, 14, -5), B, **BK)
    p.cube('body', 'dos', (-6.5, 5.5, -5), (6.5, 14, 7), B, **BK)
    p.cube('body', 'hanches', (-7, 5.5, 7), (7, 13.5, 13.5), B, **BK)
    p.cube('body', 'ventre', (-5.5, 4.5, -11.5), (5.5, 5.5, 12.5), MAG, base=3.4, large=.08)
    # plaques dorsales soulevees, joints rougeoyants dessous
    p.cube('body', 'lueur_dos', (-5.5, 14, -12), (5.5, 14.5, 13), ('uni', 'flamme'), base=4.0)
    for i, (z0, z1, w, a) in enumerate(((-12, -7.5, 5, -8), (-7.5, -3, 5.5, -6), (-3, 1.5, 5.5, -4), (7.5, 12, 5, 6), (12, 15.5, 4, 8))):
        y = 14 if i < 4 else 13.5
        p.cube('body', f'plaque{i}', (-w, y, z0), (w, y + 1.5, z1), PL, base=2.4, l=12, h=8, ton=.2 * (i % 2), rot=(a, 0, 0), pivot=(0, y, z0))
    p.sym('body', 'plaque_flanc', (6.5, 9, -11), (7.5, 13.5, -6), PL, base=2.2, l=10, h=8)
    p.sym('body', 'plaque_hanche', (6.5, 9, 8), (7.5, 13, 12.5), PL, base=2.2, l=10, h=8)
    # epines de basalte a pointe incandescente le long de l'echine
    for i, (z, y, h, a) in enumerate(((-10, 15.5, 4, 20), (-5.5, 15.5, 4.5, 24), (-1, 15.5, 3.5, 28), (9.5, 15, 4, 30), (13.5, 14.5, 3, 34))):
        p.cube('body', f'epine{i}', (-.75, y - .5, z - .75), (.75, y + h, z + .75), ('corne', 'basalte'), base=2.0, rot=(a, 45, 0), pivot=(0, y, z))
        p.cube('body', f'epine_pointe{i}', (-.5, y + h - 1, z - .5), (.5, y + h + .5, z + .5), ('uni', 'flamme'), base=4.6, rot=(a, 45, 0), pivot=(0, y, z))

    # tete en coin : cou court, crane large, museau, cornes en couronne, gueule de magma
    p.bone('head', (0, 9.5, -12), 'body')
    p.cube('head', 'cou', (-5, 5.5, -16.5), (5, 13, -11), B, **BK)
    p.cube('head', 'crane', (-5.5, 6.5, -22.5), (5.5, 12.5, -15.5), B, ton=.2, **BK)
    p.cube('head', 'museau', (-4, 6.5, -29), (4, 10.5, -22.5), B, ton=.3, **BK)
    p.cube('head', 'naseaux', (-3, 10.5, -28.5), (3, 11, -25), ('plaques', 'basalte'), base=2.6, l=6, h=4)
    p.cube('head', 'arcades', (-5.5, 12, -21.5), (5.5, 13, -17), PL, base=2.8, l=8, h=6)
    deux_faces(p, 'crane', ['kkkk', 'kRYk', '.kkk'], -17, 11.5)
    p.cube('head', 'oeil_lueur', (-5.75, 10, -19.5), (5.75, 10.5, -18.5), ('uni', 'lueur_rouge'), base=4.4, hide={'up', 'down', 'north', 'south'})
    p.cube('head', 'gueule', (-3.5, 6, -28), (3.5, 6.5, -18), ('uni', 'flamme'), base=5.0)
    p.sym('head', 'dent', (2.5, 5, -28), (3.25, 6, -27.25), ('ivoire', 'os'), base=3.6)
    p.bone('machoire', (0, 7, -18), 'head')
    p.cube('machoire', 'mandibule', (-4, 4, -28.5), (4, 6.5, -17), B, ton=-.1, **BK)
    p.cube('machoire', 'gorge_magma', (-3, 3.5, -26), (3, 4, -18), MAG, base=3.6, large=.08)
    K = ('corne', 'basalte')
    p.sym('head', 'corne', (3.5, 11.5, -18), (5.25, 17, -16.25), K, base=2.2, rot=(36, 0, -18), pivot=(4.4, 11.5, -17.1))
    p.sym('head', 'corne_b', (4.5, 9, -17), (6, 13, -15.5), K, base=2.4, rot=(50, 0, -42), pivot=(5.25, 9, -16.25))
    p.sym('head', 'corne_pointe', (4.75, 16, -16.25), (5.5, 18, -15.5), ('uni', 'flamme'), base=4.4, rot=(36, 0, -18), pivot=(4.4, 11.5, -17.1))
    p.cube('head', 'crete_tete', (-.5, 13, -22), (.5, 16, -15), ('crete', 'basalte'), base=1.2, ecart=3.6, pas=8, dent=4, **CD)

    # queue en trois os, flamme au bout
    p.bone('tail', (0, 10, 13), 'body')
    p.cube('tail', 'queue', (-4.5, 6.5, 13), (4.5, 12.5, 22), B, **BK)
    p.cube('tail', 'queue_plaque', (-3.5, 12.5, 13.5), (3.5, 13.5, 21.5), PL, base=2.4, l=10, h=8)
    p.bone('tail_bout', (0, 9.5, 22), 'tail')
    p.cube('tail_bout', 'queue_mid', (-3, 7, 22), (3, 11.5, 31), B, ton=.2, **BK)
    p.cube('tail_bout', 'crete_queue', (-.5, 11.5, 22), (.5, 14, 31), ('crete', 'basalte'), base=1.2, ecart=3.6, pas=8, dent=4, **CD)
    p.bone('queue3', (0, 9, 31), 'tail_bout')
    p.cube('queue3', 'queue_bout', (-1.75, 7.5, 31), (1.75, 10.5, 39), B, ton=.4, **BK)
    p.cube('queue3', 'queue_braise', (-1.25, 7.75, 39), (1.25, 10.25, 41), MAG, base=3.8, large=.1)
    p.cube('queue3', 'flamme_a', (-2.5, 9, 39.5), (2.5, 16, 40), FL, base=1.6, hide={'east', 'west', 'up', 'down'}, no_shadow=True)
    p.cube('queue3', 'flamme_b', (-.25, 9, 37.5), (.25, 15, 42), FL, base=1.4, **CD)

    # pattes ecartees : bras, avant-bras, coudieres, pieds a griffes rougeoyantes
    for g, d, n, z0, z1 in (('leg_fl', 'leg_fr', 'av', -11.5, -6), ('leg_bl', 'leg_br', 'ar', 7.5, 13)):
        zc = (z0 + z1) / 2
        p.bone(g, (6.5, 9, zc))
        p.bone(d, (-6.5, 9, zc))
        p.bone(g + '_bas', (11.5, 8, zc), g)
        p.bone(d + '_bas', (-11.5, 8, zc), d)
        p.sym(f'{g}|{d}', n + '_bras', (6, 6, z0), (13, 11, z1), B, hide={'west'}, **BK)
        p.sym(f'{g}|{d}', n + '_coudiere', (10, 10.5, z0 + .5), (13.5, 12, z1 - .5), PL, base=2.6, l=8, h=6)
        p.sym(f'{g}_bas|{d}_bas', n + '_avantbras', (9.5, 1.5, z0 + .5), (13, 8, z1 - .5), B, ton=.2, **BK)
        p.sym(f'{g}_bas|{d}_bas', n + '_pied', (9, 0, z0 - 1.5), (13.5, 1.5, z1), B, ton=.4, hide={'down'}, **BK)
        for i, xx in enumerate((9, 10.75, 12.5)):
            p.sym(f'{g}_bas|{d}_bas', f'{n}_griffe{i}', (xx, 0, z0 - 2.75), (xx + 1, 1, z0 - 1.5), ('uni', 'flamme'), base=4.2, hide={'down', 'south'})
    selle(p, SEAT, 15.5, 6.5, 5.5, 'epique', av=-5, ar=6.5, bas=7.5, etriers=False)
    rig = tuiles_rig(jaw='machoire', tail_tip='tail_bout', ears=(), swing=(), idle=3.4, walk=.7, walk_amp=18, walk_knee=26, run=.42, run_amp=26, run_knee=34, leg_len=8.0)
    clips = quadrupede(rig, poids=.6)
    ajoute_chaine(clips, ['queue3'], ax=(1, 2, 3), az=(10, 16, 20), retard=.45)
    add_all(p, clips)
    return p
