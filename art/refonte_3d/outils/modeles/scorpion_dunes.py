#!/usr/bin/env python3
"""Scorpion des dunes (v2, 26/12 : plaques dorsales en relief, yeux lumineux, pinces dentelees, piques de queue, sacoches de caravane, incrustations turquoise) : carapace en plaques de sable, huit pattes articulees, grandes pinces, queue arquee au-dessus du cavalier, dard rouge. Siege 0,9. Os historiques : claw_l, claw_r, tail, leg0l a leg3r."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from aeloria3d import Project
from animations import add_all, octopode
from kit import CF, CR, FER, OR, PAL, selle, selle_y
from materiaux import stamp


def build():
    p = Project('scorpion_dunes', density=4, kind='mounts', seed=101, description='Scorpion des dunes Aeloria : monture epique du desert.')
    p.meta['y_corps'] = (4, 18)
    PL = ('segments', 'chitine')
    U = ('segments', 'sable_sombre')
    SEAT = selle_y(.9)                                    # 15,5
    p.bone('body', (0, 9, 0))
    p.cube('body', 'thorax', (-7, 6.5, -9), (7, 14, 8), PL, pas=16)
    p.cube('body', 'tete_plaque', (-5.5, 6, -15), (5.5, 11.5, -9), PL, pas=12, ton=.3)
    p.cube('body', 'abdomen_a', (-6, 7, 8), (6, 13, 12.5), PL, pas=12, ton=.1)
    p.cube('body', 'abdomen_b', (-5, 7.5, 12.5), (5, 12.5, 16), PL, pas=14, ton=.3)
    p.cube('body', 'dessous', (-5.5, 5.5, -8), (5.5, 6.5, 12), ('nacre', 'chitine'), base=2)
    # yeux et mandibules
    p.decal('tete_plaque', 'north', stamp(['..kk....kk..', '..kR....Rk..'], PAL, 5.5, 11))
    p.sym('body', 'mandibule', (1, 6, -18), (3, 8, -15), U, base=2.2, rot=(0, -10, 0), pivot=(2, 7, -15))
    # pinces : bras en deux segments puis deux doigts
    for bone, s, c in (('claw_l', 1, 'g'), ('claw_r', -1, 'd')):
        p.bone(bone, (s * 5.5, 8.5, -12), 'body')
    p.sym('claw_l|claw_r', 'bras', (5, 7.5, -21), (7.5, 10, -11), PL, pas=12, axe='z', ton=.2, rot=(0, -30, 0), pivot=(5.5, 8.5, -12))
    p.sym('claw_l|claw_r', 'avantbras', (8.5, 7.5, -29), (11, 10, -19.5), PL, pas=12, ton=.3, rot=(0, 6, 0), pivot=(9.75, 8.5, -20))
    p.sym('claw_l|claw_r', 'paume', (7, 7, -34), (12, 11, -28), PL, pas=12, ton=.5)
    p.sym('claw_l|claw_r', 'doigt_haut', (8, 9.5, -41), (11, 11, -34), U, base=3.4, rot=(-14, 0, 0), pivot=(9.5, 10.5, -34))
    p.sym('claw_l|claw_r', 'doigt_bas', (8, 7, -40), (11, 8.5, -34), U, base=3, rot=(12, 0, 0), pivot=(9.5, 7.5, -34))
    p.sym('claw_l|claw_r', 'pique_haut', (9, 7, -44.5), (10, 9, -41), ('griffe', 'chitine'), base=3, rot=(-40, 0, 0), pivot=(9.5, 8.5, -41))
    # queue : segments enchaines, chacun sur son os, jusqu'au dard
    p.bone('tail', (0, 10, 16), 'body')
    p.bone('queue2', (0, 13, 21), 'tail')
    p.bone('queue3', (0, 19, 24), 'queue2')
    p.bone('queue4', (0, 26, 24), 'queue3')
    p.bone('dard', (0, 31, 21), 'queue4')
    p.cube('tail', 'seg1', (-3, 8.5, 15.5), (3, 13, 22), PL, pas=12, ton=.3, rot=(-30, 0, 0), pivot=(0, 10, 16))
    p.cube('queue2', 'seg2', (-2.5, 12, 19.5), (2.5, 20, 24), PL, pas=12, axe='y', ton=.3, rot=(22, 0, 0), pivot=(0, 13, 21))
    p.cube('queue3', 'seg3', (-2, 18, 22), (2, 27, 26), PL, pas=12, axe='y', ton=.4, rot=(-4, 0, 0), pivot=(0, 19, 24))
    p.cube('queue4', 'seg4', (-2, 25.5, 22), (2, 32.5, 26), PL, pas=12, axe='y', ton=.4, rot=(-26, 0, 0), pivot=(0, 26, 24))
    p.cube('dard', 'bulbe', (-2.5, 28.5, 16.5), (2.5, 32.5, 22), ('segments', 'chitine'), pas=8, ton=-.6, rot=(-8, 0, 0), pivot=(0, 31, 21))
    p.cube('dard', 'bulbe_venin', (-1.5, 28, 17), (1.5, 28.5, 21), ('uni', 'venin'), base=2.6, rot=(-8, 0, 0), pivot=(0, 31, 21))
    p.cube('dard', 'aiguillon', (-1, 27, 14.5), (1, 31, 17), ('griffe', 'chitine_sombre'), base=3, rot=(48, 0, 0), pivot=(0, 31, 17))
    p.cube('dard', 'aiguillon_bout', (-.5, 25, 13), (.5, 28.5, 14.5), ('griffe', 'chitine_sombre'), base=1.6, rot=(25, 0, 0), pivot=(0, 28.5, 14.25))
    # huit pattes : hanche levee, tibia vers le sol
    jambes = []
    for i, (z, fan) in enumerate(((-7, 22), (-2.5, 6), (2, -8), (6.5, -24))):
        g, d = f'leg{i}l', f'leg{i}r'
        p.bone(g, (6.5, 10, z))
        p.bone(d, (-6.5, 10, z))
        zb = round((z - fan * .1) * 2) / 2
        p.bone(g + '_bas', (13.5, 13, zb), g)
        p.bone(d + '_bas', (-13.5, 13, zb), d)
        p.sym(f'{g}|{d}', f'hanche{i}', (6, 9, z - 1), (14.5, 11.5, z + 1), PL, pas=12, axe='x', ton=.2, rot=(0, fan, 22), pivot=(6.5, 10, z))
        p.sym(f'{g}_bas|{d}_bas', f'tibia{i}', (12.5, 1.5, zb - 1), (14.5, 13.5, zb + 1), U, base=2.6, pas=8, axe='y', rot=(0, 0, 12), pivot=(13.5, 13, zb))
        p.sym(f'{g}_bas|{d}_bas', f'griffe{i}', (15, 0, zb - 1), (16.5, 2, zb + 1), ('griffe', 'chitine'), base=2.2, hide={'down'})
        jambes += [(g, g + '_bas', 1), (d, d + '_bas', -1)]

    # --- v2 : plaques dorsales imbriquees en relief, incrustations turquoise
    TQ = ('uni', 'turquoise')
    for i, (z0, z1, w) in enumerate(((-9, -4, 6.5), (-4.5, 1, 7), (.5, 5.5, 7), (5, 9, 6.5), (8.5, 12.5, 5.5), (12, 15.5, 4.5))):
        y = 14 if i < 4 else 13
        p.cube('body', f'tergite{i}', (-w, y - .5, z0), (w, y + .5, z1), ('segments', 'sable_sombre'), pas=6, ton=.2 + .1 * (i % 2))
        if i in (0, 3):
            p.sym('body', f'gemme{i}', (w - 2, y + .5, z0 + 1.5), (w - 1, y + 1, z0 + 2.5), TQ, base=3.6)
    p.cube('body', 'arete', (-.5, 14.5, -8), (.5, 16, 11), ('pics', 'chitine_sombre'), base=2.4, pas=6, dent=4, **CR)
    # yeux : deux gros yeux lumineux sur le dessus de la tete, quatre petits sur les cotes
    p.sym('body', 'oeil', (1, 11.5, -14), (2.5, 12.5, -12.5), ('uni', 'lueur_rouge'), base=4.2)
    p.sym('body', 'oeil_petit', (5.5, 10, -14.5), (5.75, 10.75, -13.75), ('uni', 'lueur_rouge'), base=3.8)
    # pinces dentelees
    p.sym('claw_l|claw_r', 'dents_haut', (9, 8.5, -40), (10, 9.5, -34.5), ('pics', 'chitine_sombre'), base=3.0, pas=4, dent=3, bas=True, **CR)
    p.sym('claw_l|claw_r', 'paume_plaque', (7.5, 11, -33.5), (11.5, 11.5, -28.5), ('segments', 'sable_sombre'), pas=6, ton=.4)
    p.sym('claw_l|claw_r', 'paume_gemme', (12, 8.5, -32), (12.25, 9.5, -30), TQ, base=3.6)
    # piques sur la queue
    for b, (y, z, a) in (('tail', (13, 18.5, -30)), ('queue2', (20, 22, 10)), ('queue3', (26, 24, -6)), ('queue4', (32, 24, -26))):
        p.cube(b, f'pique_{b}', (-.5, y - .5, z - .5), (.5, y + 2.5, z + .5), ('griffe', 'chitine_sombre'), base=2.6, rot=(a + 40, 0, 0), pivot=(0, y, z))
    p.cube('dard', 'venin_lueur', (-.75, 27.5, 15.5), (.75, 28, 17), ('uni', 'lueur_verte'), base=4.0, rot=(48, 0, 0), pivot=(0, 31, 17))
    selle(p, SEAT, 15, 7, 6.5, 'epique', av=-6, ar=6, bas=None, strap=False, etriers=False)
    # sacoches de caravane de part et d'autre de la selle
    p.sym('selle', 'sacoche', (7.5, 9.5, 2), (9.5, 14, 7), ('cuir', 'cuir_rouge'), ton=.2)
    p.sym('selle', 'sacoche_rabat', (7.25, 12.5, 1.75), (9.75, 14.25, 7.25), ('cuir', 'cuir'), ton=-.2, couture=False)
    p.sym('selle', 'sacoche_boucle', (9.75, 12, 4), (10, 13, 5), OR)
    p.sym('selle', 'sacoche_courroie', (7, 14, 3.5), (7.5, 15.5, 5.5), ('cuir', 'cuir'), ton=-.4, couture=False)
    rig = {'body': 'body', 'tail': 'tail', 'stinger': 'dard', 'claws': (('claw_l', 1), ('claw_r', -1)), 'legs': jambes, 'walk': .6, 'idle': 3.0}
    add_all(p, octopode(rig))
    return p
