# -*- coding: utf-8 -*-
"""Cristalope : cloporte geant de la Mine d'Amethyste. Il broute la poudre de geode au fond des galeries, et la calcite a
fini par remplacer sa carapace : sept plaques de cristal laiteux qui se chevauchent, une lueur d'amethyste entre chaque,
des grappes de cristaux qui lui poussent sur le dos. Quatorze pattes de quartz, deux longues antennes aux pointes
lumineuses, des mandibules. Menace, il se roule en boule (une sphere de cristal parfaite) et fonce.

Attaques : morsure (se cabre et pince), roulade (se roule en boule et charge en ligne droite ; contre un mur, il
rebondit et reste etourdi), herisson (roule en boule sur place, ses cristaux grandissent, puis eclatent tout autour)."""
import math

import entity_kit as ek
from entity_kit import stamp
from style import (C, GLOW, AME, QUARTZ, CARAPACE, CARAPACE_SOMBRE, PLEURE, VENTRE, PATTE, PATTE_BOUT, OEIL, LISERE, glow_tip)

KEY = 'cristalope'
TITLE = 'Cristalope'
CLS = 'Cristalope'
ENTITY_CLASS = 'CristalopeEntity'
VISIBLE_BOX = (1.2, 0.8, 0)
VIEW_SCALE = 6.0
SHEET_SCALE = 4.0
GIF_SCALE = 4.0
NOMS = ('Cristalope', 'Crystalouse')
SONS = {
    'pas': (4, 'Des pattes de cristal crépitent', 'Crystal legs skitter'),
    'morsure': (2, 'Le Cristalope pince', 'Crystalouse snaps'),
    'enroule': (2, 'Le Cristalope se roule en boule', 'Crystalouse curls up'),
    'roule': (1, 'Une boule de cristal roule', 'A crystal ball rolls'),
    'choc': (2, 'La boule de cristal percute', 'The crystal ball crashes'),
    'herisse': (1, 'Les cristaux se hérissent', 'Crystals bristle'),
    'eclats': (2, 'Des cristaux éclatent', 'Crystals burst'),
    'cri': (2, 'Le Cristalope crisse', 'Crystalouse screeches'),
    'mort': (1, 'Le Cristalope se brise', 'Crystalouse shatters'),
    'ambiance': (2, 'Des pattes de cristal cliquettent', 'Crystal legs click'),
}
FRAPPES = {'morsure': 0.42, 'roulade': 0.5, 'herisson': 1.0, 'choc': 0.0}

# plaques d'avant en arriere : (largeur, z de l'avant) ; la 4e est le centre du corps
LARGEURS = [20, 24, 28, 28, 28, 24, 20]
CHUTE = [4, 2, 1, 0, 1, 2, 4]                                  # le dome descend vers l'avant et l'arriere
Z0 = [-17.5 + 5 * k for k in range(7)]
PLAQUES = [f'plaque_{k + 1}' for k in range(7)]
AVANT = ['plaque_3', 'plaque_2', 'plaque_1', 'tete']          # chaine avant (s'enroule vers le bas)
ARRIERE = ['plaque_5', 'plaque_6', 'plaque_7', 'queue']        # chaine arriere
PATTES = [f'patte_{k + 1}_{s}' for k in range(7) for s in ('droite', 'gauche')]
ANTENNES = ['antenne_droite', 'antenne_droite_bout', 'antenne_gauche', 'antenne_gauche_bout']
CRISTAUX = []
YEUX = stamp(['A.', '..'], C, glow=GLOW, ax='l', ay='t')


def crystal(m, name, parent, x, y, z, h, w, rx=0, rz=0):
    """Prisme d'amethyste pose sur (x, y, z), incline (rx, rz) ; un eclat de quartz a sa base."""
    b = m.bone(name, (x, y, z), parent, rot=(rx, 0, rz))
    m.cube(b, f'{name}_c', (x - w / 2, y, z - w / 2), (w, h, w), AME, deco={'up': [glow_tip]}, share=f'cr_{h}_{w}')
    if w >= 3:
        m.cube(b, f'{name}_p', (x + w / 2 - 0.5, y, z - 1), (2, max(2, h // 2), 2), AME, deco={'up': [glow_tip]}, share=f'cr_{max(2, h // 2)}_2')
    CRISTAUX.append(name)
    return b


def build():
    CRISTAUX.clear()
    m = ek.Model(KEY, TITLE)
    m.bone('racine', (0, 0, 0))
    m.bone('boule', (0, 6, 0), 'racine')                       # centre de la boule quand il est enroule : la roulade le fait tourner
    parents = {'plaque_4': 'boule', 'plaque_3': 'plaque_4', 'plaque_2': 'plaque_3', 'plaque_1': 'plaque_2',
               'plaque_5': 'plaque_4', 'plaque_6': 'plaque_5', 'plaque_7': 'plaque_6'}
    pivots = {'plaque_4': 0, 'plaque_3': -2.5, 'plaque_2': -7.5, 'plaque_1': -12.5, 'plaque_5': 2.5, 'plaque_6': 7.5, 'plaque_7': 12.5}
    for k in (3, 2, 1, 0, 4, 5, 6):
        name, w, z0 = PLAQUES[k], LARGEURS[k], Z0[k]
        b = m.bone(name, (0, 12, pivots[name]), parents[name])
        h, dk = w // 2, CHUTE[k]
        top = 18 - dk
        # dos de cristal en dome (quatre etages, plus bas vers l'avant et l'arriere), pleurites de roche, ventre sombre
        m.cube(b, f'{name}_flanc', (-h - 1, 3, z0 + 0.5), (w + 2, 4, 4), PLEURE, share=f'flanc_{w}')
        m.cube(b, f'{name}_milieu', (-h, 7, z0), (w, 5, 5), CARAPACE_SOMBRE, share=f'milieu_{w}')
        m.cube(b, f'{name}_haut', (-h + 2, 12, z0), (w - 4, 3 - (1 if dk >= 3 else 0), 5), CARAPACE, share=f'haut_{w}_{dk}')
        if top - 15 + (1 if dk >= 3 else 0) > 0:
            m.cube(b, f'{name}_dos', (-h + 5, 15 - (1 if dk >= 3 else 0), z0), (w - 10, top - 15 + (1 if dk >= 3 else 0), 5), CARAPACE, share=f'dos_{w}_{dk}')
        m.cube(b, f'{name}_ventre', (-h + 3, 2, z0 + 0.5), (w - 6, 1, 4), VENTRE, share=f'ventre_{w}')
        m.cube(b, f'{name}_lueur', (-h + 1, 10, z0 + 4.5 if k >= 3 else z0 - 0.5), (w - 2, 1, 1), LISERE, share=f'lueur_{w}')
        # rebord : la plaque la plus haute recouvre le bord de sa voisine (et l'ecart quand il s'enroule) ; la lueur passe dessous
        for nb, front in ((k + 1, False), (k - 1, True)):
            if not 0 <= nb < 7 or CHUTE[nb] <= dk:
                continue
            lw = min(w, LARGEURS[nb]) - 10
            zl = z0 - 2 if front else z0 + 4
            m.cube(b, f'{name}_rebord_{"avant" if front else "arriere"}', (-lw / 2, top - 1, zl), (lw, 1, 3), CARAPACE, share=f'rebord_{lw}')
        # pattes : une paire par plaque, sous les pleurites
        for side, sx in (('droite', 1), ('gauche', -1)):
            px = sx * (h - 4)
            pa = m.bone(f'patte_{k + 1}_{side}', (px, 4.5, z0 + 2.5), b)
            m.cube(pa, f'patte_{k + 1}_{side}_haut', (px if sx > 0 else px - 5, 3.5, z0 + 1.5), (5, 2, 2), PATTE, share='patte_haut', mirror=sx < 0)
            m.cube(pa, f'patte_{k + 1}_{side}_bas', (px + 3.5 if sx > 0 else px - 5.5, 1, z0 + 1.5), (2, 3, 2), PATTE, share='patte_bas', mirror=sx < 0)
            m.cube(pa, f'patte_{k + 1}_{side}_pointe', (px + 4 if sx > 0 else px - 5, 0, z0 + 2), (1, 1, 1), PATTE_BOUT, share='patte_pointe')
    # cristaux du dos : grande grappe au centre, plus petites devant et derriere, eclats sur les bords
    for args in (('cristal_centre', 'plaque_4', 0, 18, 0, 10, 4, 12, 0), ('cristal_centre_d', 'plaque_4', 6, 17, 1, 7, 3, 10, -24),
                 ('cristal_centre_g', 'plaque_4', -6, 17, -1, 6, 3, 14, 26), ('cristal_avant_g', 'plaque_2', -4, 16, -10, 6, 3, -8, 16),
                 ('cristal_avant_d', 'plaque_2', 5, 15, -9, 4, 2, -4, -20), ('cristal_arriere_d', 'plaque_6', 4, 16, 10, 7, 3, 20, -14),
                 ('cristal_arriere_g', 'plaque_6', -5, 15, 9, 4, 2, 16, 22), ('cristal_bord_3', 'plaque_3', -12, 10, -5, 4, 2, 0, 60),
                 ('cristal_bord_5', 'plaque_5', 12, 10, 5, 4, 2, 0, -60), ('cristal_queue', 'plaque_7', 2, 14, 15, 4, 2, 30, -10)):
        n, par, x, y, z, hh, ww, rx, rz = args
        crystal(m, n, par, x, y, z, hh, ww, rx, rz)
    # tete : petite, plus basse que les plaques ; yeux composes, antennes de quartz aux pointes lumineuses, mandibules
    te = m.bone('tete', (0, 12, -17.5), 'plaque_1')
    m.cube(te, 'tete_dos', (-8, 7, -22.5), (16, 5, 5), CARAPACE)
    m.cube(te, 'tete_dome', (-5, 12, -22), (10, 1, 4), CARAPACE)
    m.cube(te, 'tete_front', (-6, 4, -23.5), (12, 6, 2), PLEURE)
    m.cube(te, 'tete_lueur', (-7, 10, -18.5), (14, 1, 1), LISERE)
    for side, sx in (('droit', 1), ('gauche', -1)):
        m.cube(te, f'oeil_{side}', (sx * 7 - 1, 7, -22.5), (2, 3, 3), OEIL, share='oeil')
    for side, sx in (('droite', 1), ('gauche', -1)):
        an = m.bone(f'antenne_{side}', (sx * 3.5, 9.5, -23.5), te, rot=(14, sx * 24, 0))
        m.cube(an, f'antenne_{side}_base', (sx * 3.5 - 0.5, 9, -30.5), (1, 1, 7), PATTE, share='antenne_base')
        ab = m.bone(f'antenne_{side}_bout', (sx * 3.5, 9.5, -30.5), an, rot=(-22, sx * 10, 0))
        m.cube(ab, f'antenne_{side}_tige', (sx * 3.5 - 0.5, 9, -36.5), (1, 1, 6), PATTE_BOUT, share='antenne_tige')
        m.cube(ab, f'antenne_{side}_cristal', (sx * 3.5 - 1, 8.5, -38.5), (2, 2, 2), AME, deco={'*': [glow_tip]}, share='antenne_cristal')
        ma = m.bone(f'mandibule_{side}', (sx * 2.5, 6, -23.5), te)
        m.cube(ma, f'mandibule_{side}_pince', (sx * 2.5 - 1, 5, -26.5), (2, 2, 3), PATTE, share='mandibule')
    # queue : telson et deux uropodes en pointe de cristal
    qu = m.bone('queue', (0, 12, 17.5), 'plaque_7')
    m.cube(qu, 'queue_dos', (-7, 8, 17.5), (14, 4, 5), CARAPACE)
    m.cube(qu, 'queue_flanc', (-8, 4, 18), (16, 4, 4), PLEURE)
    m.cube(qu, 'queue_pointe', (-4, 8, 22.5), (8, 3, 2), CARAPACE_SOMBRE)
    for side, sx in (('droit', 1), ('gauche', -1)):
        ur = m.bone(f'uropode_{side}', (sx * 5, 7, 21), qu, rot=(0, -sx * 14, 0))
        m.cube(ur, f'uropode_{side}_tige', (sx * 5 - 1, 6, 21), (2, 2, 5), PATTE, share='uropode')
        m.cube(ur, f'uropode_{side}_cristal', (sx * 5 - 1, 6, 26), (2, 2, 2), AME, deco={'*': [glow_tip]}, share='uropode_cristal')
    return m


COLORS = {'racine': 0, 'boule': 0, 'plaque_4': 1, 'tete': 2, 'queue': 2, 'cristal_centre': 5, 'patte_1_droite': 4}


# ------------------------------------------------------------------------------------------------ animations

def curl(f=1.0, ang=40.0):
    """Enroulement : chaque plaque plie vers le bas, les pattes se replient sous le ventre, les antennes se rabattent."""
    d = {}
    for b in AVANT:
        d[b] = (-ang * f, 0, 0)
    for b in ARRIERE:
        d[b] = (ang * f, 0, 0)
    for k in range(7):
        d[f'patte_{k + 1}_droite'] = (0, 0, 80 * f)
        d[f'patte_{k + 1}_gauche'] = (0, 0, -80 * f)
    d['antenne_droite'] = (-30 * f, -20 * f, 0)
    d['antenne_gauche'] = (-30 * f, 20 * f, 0)
    d['antenne_droite_bout'] = (-40 * f, 0, 0)
    d['antenne_gauche_bout'] = (-40 * f, 0, 0)
    d['uropode_droit'] = (30 * f, 0, 0)
    d['uropode_gauche'] = (30 * f, 0, 0)
    return d


def gait(phase, swing=26.0, lift=16.0):
    """Marche en vague : chaque paire de pattes avance un peu apres celle de devant, droite et gauche en opposition."""
    d = {}
    for k in range(7):
        for side, sx, off in (('droite', 1, 0.0), ('gauche', -1, 0.5)):
            p = 2 * math.pi * (phase - k * 0.13 + off)
            d[f'patte_{k + 1}_{side}'] = (0, swing * math.sin(p) * sx, -sx * lift * max(0.0, math.cos(p)))
    return d


def animations(m):
    M, SC = ek.M, ek.SC
    L = 'linear'
    BODY = PLAQUES + ['tete', 'queue', 'mandibule_droite', 'mandibule_gauche', 'uropode_droit', 'uropode_gauche'] + PATTES + ANTENNES
    BALL = curl(1.0)
    LIFT = 4.5                                                  # la boule repose sur le sol
    ROND = (0.8, 1.0, 1.0)                                      # enroule, il se resserre en largeur : une boule, pas un tonneau

    def P(a, frames, channel='rotation', interp=None, bones=None):
        return ek.key_poses(a, frames, channel, interp, bones)

    def antennae(a, T, beats):
        P(a, [(t, {'antenne_droite': (x, y, 0), 'antenne_gauche': (x, -y, 0), 'antenne_droite_bout': (x * 0.6, 0, 0),
                   'antenne_gauche_bout': (x * 0.6, 0, 0)}) for t, x, y in beats], bones=ANTENNES)

    def ball_pos(a, frames):
        P(a, [(t, {'boule': (0, LIFT * f, dz)}) + ((i,) if i else ()) for t, f, dz, i in frames], 'position', bones=['boule'])

    # --- repos (3,0 s) : les antennes tatent l'air, une patte se gratte, le dos respire
    a = m.anim('repos', 3.0, 'loop')
    base = {}
    P(a, [(0, base), (0.75, M(base, {'tete': (4, 6, 0), 'mandibule_droite': (0, -12, 0), 'mandibule_gauche': (0, 12, 0)})),
          (1.5, M(base, {'plaque_3': (2, 0, 0), 'plaque_5': (-2, 0, 0), 'patte_1_droite': (0, 30, -24)})),
          (2.25, M(base, {'tete': (2, -8, 0), 'queue': (-6, 0, 0)})), (3.0, base)], bones=BODY)
    antennae(a, 3.0, [(0, 0, 0), (0.5, 12, 14), (1.0, -6, -8), (1.6, 8, -14), (2.2, -10, 10), (3.0, 0, 0)])
    ek.sway(a, CRISTAUX, 3.0, 1.2, axis=2, phase_step=0.13)

    # --- marche (0,8 s) : quatorze pattes en vague, le corps ondule a peine, les antennes rebondissent
    a = m.anim('marche', 0.8, 'loop')
    P(a, [(0.8 * i / 8, M(gait(i / 8), {'tete': (0, 4 * math.sin(2 * math.pi * i / 8), 0), 'queue': (0, -4 * math.sin(2 * math.pi * i / 8), 0),
                                         'plaque_2': (0, 2 * math.sin(2 * math.pi * i / 8), 0), 'plaque_6': (0, -2 * math.sin(2 * math.pi * i / 8), 0)}),
           'catmullrom') for i in range(9)], bones=BODY)
    antennae(a, 0.8, [(0, 8, 6), (0.2, -4, 2), (0.4, 8, -6), (0.6, -4, -2), (0.8, 8, 6)])
    P(a, [(0.8 * i / 8, {'boule': (0, 0.4 * abs(math.sin(2 * math.pi * i / 8)), 0)}, 'catmullrom') for i in range(9)], 'position', bones=['boule'])

    # --- morsure (0,9 s, frappe 0,42) : se cabre (l'avant se souleve, les pattes de devant en l'air), ouvre les mandibules,
    #     puis plonge et pince
    a = m.anim('morsure', 0.9, 'once')
    cabre = {'plaque_3': (14, 0, 0), 'plaque_2': (12, 0, 0), 'plaque_1': (10, 0, 0), 'tete': (6, 0, 0), 'plaque_5': (-4, 0, 0),
             'mandibule_droite': (0, -34, 0), 'mandibule_gauche': (0, 34, 0), 'patte_1_droite': (0, -30, -40), 'patte_1_gauche': (0, 30, 40),
             'patte_2_droite': (0, -20, -30), 'patte_2_gauche': (0, 20, 30), 'patte_3_droite': (0, -10, -16), 'patte_3_gauche': (0, 10, 16)}
    pince = {'plaque_3': (-2, 0, 0), 'plaque_2': (-3, 0, 0), 'plaque_1': (-4, 0, 0), 'tete': (-10, 0, 0), 'plaque_5': (1, 0, 0),
             'mandibule_droite': (0, 18, 0), 'mandibule_gauche': (0, -18, 0), 'patte_1_droite': (0, 20, 10), 'patte_1_gauche': (0, -20, -10)}
    P(a, [(0, {}), (0.3, cabre), (0.36, M(cabre, {'tete': (4, 0, 0)})), (0.42, pince, L), (0.55, M(pince, {'tete': (4, 8, 0)})),
          (0.66, M(pince, {'tete': (4, -8, 0)})), (0.9, {})], bones=BODY)
    P(a, [(0, {}), (0.3, {'boule': (0, 1.5, 2)}), (0.42, {'boule': (0, -0.5, -4)}, L), (0.66, {'boule': (0, 0, -3)}), (0.9, {})], 'position',
      bones=['boule'])
    antennae(a, 0.9, [(0, 0, 0), (0.3, 24, 20), (0.42, -20, -6), (0.7, 6, 10), (0.9, 0, 0)])

    # --- roulade (2,6 s, depart 0,5) : se roule en boule (0,45 s), roule (6 tours), se deroule en freinant
    a = m.anim('roulade', 2.6, 'once')
    P(a, [(0, {}), (0.12, M(curl(0.15), {'tete': (8, 0, 0)})), (0.42, BALL), (2.05, BALL), (2.35, curl(0.45)), (2.6, {})], bones=BODY)
    P(a, [(0, {'boule': (0, 0, 0)}), (0.42, {'boule': (0, 0, 0)}), (0.5, {'boule': (-30, 0, 0)}, L), (2.05, {'boule': (-2160, 0, 0)}, L),
          (2.35, {'boule': (-2190, 0, 0)}), (2.6, {'boule': (-2160, 0, 0)})], bones=['boule'], interp=L)
    ball_pos(a, [(0, 0, 0, None), (0.42, 1, 0, None), (2.05, 1, 0, None), (2.25, 1.3, 2, None), (2.6, 0, 0, None)])
    P(a, [(0, {'boule': SC(1)}), (0.42, {'boule': ROND}), (2.05, {'boule': ROND}), (2.6, {'boule': SC(1)})], 'scale', bones=['boule'])

    # --- herisson (1,8 s, eclat 1,0) : se roule sur place, les cristaux grandissent en tremblant, puis eclatent ; il se deroule
    a = m.anim('herisson', 1.8, 'once')
    P(a, [(0, {}), (0.4, BALL), (0.95, BALL), (1.0, M(BALL, {'plaque_3': (6, 0, 0), 'plaque_5': (-6, 0, 0)}), L), (1.3, BALL), (1.8, {})], bones=BODY)
    shake = [(0.4 + 0.05 * k, {'boule': ((-1) ** k * 4, 0, (-1) ** k * 5)}, L) for k in range(12)]
    P(a, [(0, {'boule': (0, 0, 0)}), (0.4, {'boule': (0, 0, 0)})] + shake + [(1.0, {'boule': (0, 0, 0)}, L), (1.8, {'boule': (0, 0, 0)})],
      bones=['boule'], interp=L)
    ball_pos(a, [(0, 0, 0, None), (0.4, 1, 0, None), (0.95, 1, 0, None), (1.0, 1.4, 0, L), (1.3, 1, 0, None), (1.8, 0, 0, None)])
    P(a, [(0, {'boule': SC(1)}), (0.4, {'boule': ROND}), (1.3, {'boule': ROND}), (1.8, {'boule': SC(1)})], 'scale', bones=['boule'])
    P(a, [(0, {c: SC(1) for c in CRISTAUX}), (0.45, {c: SC(1) for c in CRISTAUX}), (0.95, {c: SC(1.75) for c in CRISTAUX}),
          (1.02, {c: SC(0.5) for c in CRISTAUX}, L), (1.5, {c: SC(0.8) for c in CRISTAUX}), (1.8, {c: SC(1) for c in CRISTAUX})], 'scale', bones=CRISTAUX)

    # --- choc (1,6 s) : la boule percute un mur, rebondit en arriere, se deroule a moitie, sonnee ; les pattes battent l'air
    a = m.anim('choc', 1.6, 'once')
    sonne = M(curl(0.35), {'tete': (-16, 0, 0), 'queue': (-10, 0, 0)})
    flail = [(0.55 + 0.1 * k, M(sonne, gait(k * 0.25, 30, 26), {'tete': (0, 14 if k % 2 else -14, 0)})) for k in range(7)]
    P(a, [(0, BALL), (0.25, BALL), (0.45, sonne)] + flail + [(1.6, {})], bones=BODY)
    P(a, [(0, {'boule': (-2160, 0, 0)}), (0.25, {'boule': (-2120, 0, 0)}), (0.45, {'boule': (-2160, 0, 16)}), (1.2, {'boule': (-2160, 0, -10)}),
          (1.6, {'boule': (-2160, 0, 0)})], bones=['boule'])
    ball_pos(a, [(0, 1, 0, None), (0.12, 2.6, 5, None), (0.25, 1.2, 8, None), (0.45, 0.3, 8, None), (1.6, 0, 0, None)])
    P(a, [(0, {'boule': ROND}), (0.25, {'boule': ROND}), (0.5, {'boule': SC(1)})], 'scale', bones=['boule'])
    antennae(a, 1.6, [(0, -30, 0), (0.45, 20, 30), (0.8, -10, -10), (1.1, 16, 20), (1.6, 0, 0)])

    # --- degats (0,45 s) : se tasse, l'avant et l'arriere se replient a moitie (reflexe de boule), les antennes se plaquent
    a = m.anim('degats', 0.45, 'once')
    P(a, [(0, {}), (0.07, curl(0.3), L), (0.2, curl(0.22)), (0.45, {})], bones=BODY)
    P(a, [(0, {c: SC(1) for c in CRISTAUX}), (0.07, {c: SC(1.12) for c in CRISTAUX}, L), (0.3, {c: SC(1) for c in CRISTAUX})], 'scale', bones=CRISTAUX)

    # --- mort (2,0 s, figee) : se cabre, bascule sur le dos ; les pattes se replient en tremblant, les cristaux s'eteignent
    a = m.anim('mort', 2.0, 'hold')
    dos = M(curl(0.25), {'tete': (10, 0, 0)})
    twitch = [(1.0 + 0.1 * k, M(dos, gait(k * 0.3, 10, 30))) for k in range(6)]
    P(a, [(0, {}), (0.3, M(curl(0.2), {'plaque_3': (20, 0, 0), 'tete': (14, 0, 0)})), (0.75, dos)] + twitch + [(1.6, M(dos, curl(0.25))),
                                                                                                          (2.0, M(dos, curl(0.25)))], bones=BODY)
    P(a, [(0, {'boule': (0, 0, 0)}), (0.3, {'boule': (0, 0, -20)}), (0.75, {'boule': (0, 0, -100)}), (0.9, {'boule': (0, 0, -92)}),
          (2.0, {'boule': (0, 0, -95)})], bones=['boule'])
    ball_pos(a, [(0, 0, 0, None), (0.3, 0.4, 0, None), (0.75, 2.0, 0, None), (2.0, 2.0, 0, None)])
    P(a, [(0, {c: SC(1) for c in CRISTAUX}), (1.0, {c: SC(1) for c in CRISTAUX}), (2.0, {c: SC(0.6) for c in CRISTAUX})], 'scale', bones=CRISTAUX)
