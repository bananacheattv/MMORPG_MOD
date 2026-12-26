#!/usr/bin/env python3
"""Destrier caparaconne : grand cheval noir sous une barde d'argent (chanfrein, criniere, flancois, croupiere),
caparacon bleu royal a franges, yeux et fanons violets lumineux, longue criniere et queue noires. Siege 1,76. Au sol."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from aeloria3d import Project
from animations import add_all, quadrupede
from kit import CF, CR, PAL, feston, patte, selle, selle_y, tuiles_rig
from materiaux import stamp


def build():
    p = Project('destrier_caparacon', density=4, kind='mounts', seed=641, description='Destrier caparaconne Aeloria : monture legendaire.')
    p.meta['y_corps'] = (14, 38)
    FUR = ('fourrure', 'cheval_noir')
    FK = dict(base=3.6, taches=.4, traits=.4)
    AR = ('metal', 'argent')
    PL = ('plaque_ornee', 'argent')
    PLK = dict(base=3.2)
    CAP = ('tissu', 'rar_rare')
    CRIN = ('poils_longs', 'cheval_noir')
    SEAT = selle_y(1.82)                                  # 30
    p.bone('body', (0, 23, 0))
    p.cube('body', 'poitrail', (-5, 18, -12), (5, 28.5, -5), FUR, **FK)
    p.cube('body', 'ventre', (-4.5, 19, -5), (4.5, 27.5, 7), FUR, **FK)
    p.cube('body', 'croupe', (-5, 18.5, 7), (5, 28.5, 13.5), FUR, ton=.2, **FK)
    p.cube('body', 'croupe_bout', (-3.5, 20, 13.5), (3.5, 27.5, 15), FUR, **FK)
    # barde : poitrail d'argent, croupiere d'argent, caparacon a franges sur les flancs
    p.cube('body', 'poitrail_barde', (-5.5, 19, -13), (5.5, 28, -12), PL, **PLK)
    p.decal('poitrail_barde', 'north', stamp(['..oo..', '.oVVo.', 'oVPPVo', 'oVPPVo', '.oVVo.', '..oo..'], PAL, 1.5, 26))
    p.sym('body', 'epauliere', (5, 22.5, -12.5), (6.5, 27.5, -5.5), PL, **PLK)
    p.sym('body', 'epauliere_rivet', (6.5, 23, -12), (7, 27.5, -11), AR, ton=.6)
    p.cube('body', 'croupiere', (-5.5, 28.5, 7.5), (5.5, 29.5, 14.5), PL, **PLK)
    p.sym('body', 'croupiere_flanc', (5, 22, 7.5), (6, 28.5, 14.5), PL, ton=-.2, **PLK)
    p.cube('body', 'croupiere_bout', (-4, 21, 15), (4, 28.5, 16), PL, **PLK)
    p.sym('body', 'caparacon', (5, 13, -5), (5.5, 20.5, 6.5), CAP, bord=2, franges=True)
    p.sym('body', 'caparacon_franges', (5, 11.5, -5), (5.5, 13, 6.5), ('plan', 'or'), base=3.4, masque=['#' * 25, '#.' * 12 + '#', '#.' * 12 + '#'], **CR)
    p.decal('caparacon_g', 'east', stamp(['....oo....', '...oBBo...', '..oBCCBo..', '.oBCooCBo.', 'oBCo..oCBo', '.oBCooCBo.', '..oBCCBo..', '...oBBo...', '....oo....'], PAL, 4, 19.5))
    # cou, criniere, tete avec chanfrein d'argent et plumet
    p.bone('head', (0, 27, -9), 'body')
    N = dict(rot=(-30, 0, 0), pivot=(0, 27, -9))
    p.cube('head', 'cou', (-3.5, 24, -14), (3.5, 39, -7), FUR, ton=.2, **N, **FK)
    for i, (y0, y1) in enumerate(((27, 31), (30.5, 34.5), (34, 38.5))):
        p.cube('head', f'crinet{i}', (-4, y0, -9), (4, y1, -6), PL, ton=.2 - .1 * i, **PLK, **N)
    p.cube('head', 'criniere', (-.5, 25, -6), (.5, 40, -3.5), ('crete', 'cheval_noir'), base=1.4, ecart=2.5, pas=8, dent=8, **CR, **N)
    p.cube('head', 'crane', (-3, 36, -21), (3, 42, -14.5), FUR, ton=.4, **FK)
    p.cube('head', 'museau', (-2.5, 34.5, -28), (2.5, 39.5, -21), FUR, ton=.3, **FK)
    p.cube('head', 'naseaux', (-2, 34.5, -28.5), (2, 37, -28), ('uni', 'cheval_noir'), base=1)
    p.cube('head', 'chanfrein', (-3.5, 39.5, -27.5), (3.5, 42.5, -14), PL, ton=.3, **PLK)
    p.sym('head', 'chanfrein_joue', (3, 36.5, -24), (3.5, 39.5, -20), PL, **PLK)
    p.cube('head', 'chanfrein_crete', (-.5, 42.5, -26), (.5, 44, -16), AR, ton=.5)
    p.cube('head', 'oeil_lueur', (-3.5, 38.5, -19.5), (3.5, 39.5, -17.5), ('uni', 'lueur_violette'), base=4.4, hide={'up', 'down', 'north', 'south'})
    p.cube('head', 'joyau_lueur', (-1, 40.5, -28), (1, 42, -27.5), ('uni', 'lueur_violette'), base=4.2)
    p.cube('head', 'plumet', (-.5, 42, -16), (.5, 50, -11), ('crete', 'saphir'), base=3, ecart=1.6, pas=8, dent=10, rot=(-20, 0, 0), pivot=(0, 42, -14), **CR)
    p.cube('head', 'toupet', (-1.5, 41.5, -15), (1.5, 43, -13.5), ('poils_longs', 'cheval_noir'), ton=.4)
    p.bone('ear_l', (2, 42, -15.5), 'head')
    p.bone('ear_r', (-2, 42, -15.5), 'head')
    p.sym('ear_l|ear_r', 'oreille', (1.5, 42, -16), (3, 45, -15), FUR, ton=.3, rot=(-8, 0, -10), pivot=(2.25, 42, -15.5), **FK)
    # queue longue
    p.bone('tail', (0, 27, 15.5), 'body')
    p.cube('tail', 'queue', (-2, 22, 15.5), (2, 28.5, 18.5), CRIN, rot=(20, 0, 0), pivot=(0, 27, 15.5))
    p.bone('tail_bout', (0, 22.5, 17.5), 'tail')
    p.cube('tail_bout', 'queue_crins', (-2.5, 9, 15.5), (2.5, 23, 19.5), CRIN, ton=.3, rot=(12, 0, 0), pivot=(0, 22.5, 17.5))
    # pattes longues, fanons violets lumineux, sabots ferres d'argent
    S = ('uni', 'sabot')
    patte(p, 'leg_fl', 'leg_fr', 'av', 1, 4.5, -11.5, -6.5, 22, 11.5, FUR, pied=S, pied_h=2, avance=.5, ton=-.1, ton_bas=-.3, **FK)
    patte(p, 'leg_bl', 'leg_br', 'ar', 1, 4.5, 8, 13, 22.5, 12.5, FUR, pied=S, pied_h=2, avance=.5, ton=-.1, ton_bas=-.3, **FK)
    for g, d, z0, z1 in (('leg_fl_bas', 'leg_fr_bas', -11.5, -6.5), ('leg_bl_bas', 'leg_br_bas', 8.5, 13.5)):
        p.sym(f'{g}|{d}', f'fanon_lueur_{g[4]}', (1, 2, z0), (4, 4, z1 - .5), ('poils_longs', 'lueur_violette'), base=3)
        y0 = 9.5 if g[4] == 'f' else 10.5
        za = -11 if g[4] == 'f' else 8.5
        p.sym(f'{g}|{d}', f'genouillere_{g[4]}', (1, y0, za), (4.5, y0 + 1.5, za + 1), AR, ton=.3)

    # --- v2 (26/12) : barde ciselee d'argent a liseret d'or, criniere longue, queue fournie, cuisses musclees, pompons
    p.sym('head', 'criniere_longue', (3.5, 26, -9), (4, 38, -5), ('crete', 'cheval_noir'), base=2.2, ecart=2, bas=True, pas=6, dent=6, **CR, **N)
    p.sym('leg_fl|leg_fr', 'epaule', (.5, 16, -12), (5, 23, -5.5), FUR, ton=.1, **FK)
    p.sym('leg_bl|leg_br', 'cuisse', (.5, 16, 7.5), (5, 23.5, 13.5), FUR, ton=.2, **FK)
    p.cube('body', 'poitrail_gemme', (-1, 22, -13.25), (1, 24, -13), ('uni', 'lueur_violette'), base=4.2)
    p.cube('head', 'chanfrein_or', (-1, 42.5, -27), (1, 43, -15), ('metal', 'or'), ton=.2)
    p.sym('body', 'pompon', (5.25, 10, -4.5), (6.25, 11.5, -3.5), ('tissu', 'rar_rare'), bord=0, motif=False)
    p.sym('body', 'pompon2', (5.25, 10, 5), (6.25, 11.5, 6), ('tissu', 'rar_rare'), bord=0, motif=False)
    selle(p, SEAT, 28.5, 5, 19, 'rare', av=-5, ar=6.5, bas=None, strap=True)
    rig = tuiles_rig(ears=('ear_l', 'ear_r'), tail_tip='tail_bout', walk=.8, walk_amp=26, walk_knee=50, run=.46, idle=3.2, leg_len=22.0)
    add_all(p, quadrupede(rig, poids=.9))
    return p
