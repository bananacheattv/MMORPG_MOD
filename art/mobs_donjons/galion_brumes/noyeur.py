# -*- coding: utf-8 -*-
"""Noyeur : marin gobelin noye du Galion des Brumes. Gonfle d'eau, la chair gris-bleu, le tricot de marin en loques, un
bonnet affaisse, des algues pour cheveux et des balanes plein l'epaule ; une chaine d'ancre lui ceint la taille et une
petite ancre lui bat la cuisse. Un oeil luit de la brume, l'autre a disparu sous les coquillages. Il tient un harpon de
baleinier dont la corde est roulee en bandouliere.

Attaques : estocade (deux coups de harpon vers l'avant, 3 blocs), harpon (le lance a 12 blocs : touche, la corde ramene la
proie), deferlante (frappe le pont du talon du harpon : une lame d'eau jaillit et court devant lui, projette et ralentit)."""
import math

import entity_kit as ek
from entity_kit import stamp
from style import C, CHAIR, CHAIR_SOMBRE, TRICOT, LIN, ALGUE, BALANE, BOIS, CORDE, FER, ROUILLE, OS, BONNET

KEY = 'noyeur'
TITLE = 'Noyeur'
CLS = 'Noyeur'
ENTITY_CLASS = 'NoyeurEntity'
VISIBLE_BOX = (1.1, 2.1, 0)
VIEW_SCALE = 5.0
SHEET_SCALE = 3.2
GIF_SCALE = 3.2
NOMS = ('Noyeur', 'Drowned Sailor')
SONS = {
    'pas': (4, 'Des pieds mouillés claquent', 'Wet feet slap'),
    'goutte': (2, 'Le Noyeur ruisselle', 'The Drowned Sailor drips'),
    'estoc': (2, 'Un coup de harpon', 'A harpoon thrust'),
    'lance': (1, 'Le harpon est lancé', 'The harpoon is thrown'),
    'touche': (1, 'Le harpon se plante', 'The harpoon strikes'),
    'corde': (1, 'La corde se tend et ramène', 'The rope snaps taut'),
    'deferlante': (1, 'Une lame d’eau déferle', 'A wave crashes forward'),
    'gerbe': (3, 'L’eau jaillit', 'Water bursts up'),
    'gargouille': (2, 'Le Noyeur gargouille', 'The Drowned Sailor gurgles'),
    'cri': (2, 'Le Noyeur râle', 'The Drowned Sailor groans'),
    'mort': (1, 'Le Noyeur s’effondre dans une flaque', 'The Drowned Sailor collapses'),
    'ambiance': (2, 'De l’eau gargouille dans sa gorge', 'Water gurgles in his throat'),
}
FRAPPES = {'estocade': 0.45, 'harpon': 0.7, 'deferlante': 0.95}

BRAS = ['bras_droit', 'avant_bras_droit', 'main_droit', 'bras_gauche', 'avant_bras_gauche', 'main_gauche']
JAMBES = ['cuisse_droite', 'jambe_droite', 'cuisse_gauche', 'jambe_gauche']
VISAGE = stamp(['ll.kk', 'lL.Bk', '.....', '.kkk.', '.kKk.'], C, glow='B', ay='t', dy=1)
DENTS = stamp(['o.o.o.', '......'], C, ay='t')


def build():
    m = ek.Model(KEY, TITLE)
    m.bone('racine', (0, 0, 0))
    co = m.bone('corps', (0, 24, 0), 'racine')
    m.cube(co, 'bassin', (-5.5, 20, -3.5), (11, 7, 7), LIN)
    m.cube(co, 'chaine', (-6, 24, -4), (12, 2, 8), FER)
    an = m.bone('ancre', (-6, 24, 0), co)
    m.cube(an, 'ancre_anneau', (-7, 21, -0.5), (1, 2, 1), FER)
    m.cube(an, 'ancre_verge', (-7, 13, -0.5), (1, 8, 1), FER)
    m.cube(an, 'ancre_bras', (-9.5, 13, -0.5), (6, 1, 1), FER)
    m.cube(an, 'ancre_pattes', (-10, 14, -0.5), (1, 2, 1), FER, share='ancre_patte')
    m.cube(an, 'ancre_pattes_b', (-4, 14, -0.5), (1, 2, 1), FER, share='ancre_patte')
    for side, sx in (('droite', 1), ('gauche', -1)):
        cu = m.bone(f'cuisse_{side}', (3 * sx, 21, 0), co)
        m.cube(cu, f'cuisse_{side}_c', (3 * sx - 2.5, 11, -2.5), (5, 11, 5), LIN, share='cuisse')
        ja = m.bone(f'jambe_{side}', (3 * sx, 12, 0), cu)
        m.cube(ja, f'jambe_{side}_c', (3 * sx - 2, 3, -2), (4, 9, 4), CHAIR_SOMBRE, share='jambe')
        m.cube(ja, f'jambe_{side}_pied', (3 * sx - 2.5, 0, -6), (5, 3, 8), CHAIR, share='pied')
    # gros ventre gonfle d'eau, tricot raye, bosse de balanes sur l'epaule, algues qui pendent
    to = m.bone('torse', (0, 27, 0), co)
    m.cube(to, 'ventre', (-6, 26, -4.5), (12, 8, 9), TRICOT)
    m.cube(to, 'panse', (-4, 27, -6), (8, 6, 2), CHAIR)
    m.cube(to, 'poitrine', (-7, 32, -4), (14, 9, 8), TRICOT)
    m.cube(to, 'col', (-3.5, 40, -3), (7, 2, 5), CHAIR)
    m.cube(to, 'balanes_epaule', (-9.5, 38, -3.5), (5, 4, 6), BALANE)
    m.cube(to, 'bandouliere', (-1, 30, -4.6), (2, 11, 1), CORDE)
    m.cube(to, 'rouleau', (4, 30, -5.2), (4, 4, 2), CORDE)
    for k, (x, y, h) in enumerate(((-6.5, 33, 6), (5, 34, 5), (-2, 31, 3), (6.5, 36, 7))):
        m.cube(to, f'algue_torse_{k}', (x, y - h, -4.6), (1, h, 1), ALGUE, share=f'algue_{h}')
    # tete ronde gonflee, oeil de brume, balanes sur l'autre oeil, bonnet affaisse, meches d'algues
    te = m.bone('tete', (0, 41, -2), to)
    m.cube(te, 'crane', (-4.5, 41, -9), (9, 8, 8), CHAIR, deco={'north': [VISAGE]})
    ma = m.bone('machoire', (0, 42, -5), te)
    m.cube(ma, 'machoire_c', (-3, 38, -9.5), (6, 3, 5), CHAIR, deco={'north': [DENTS]})
    bo = m.bone('bonnet', (0, 49, -5), te, rot=(0, 0, 10))
    m.cube(bo, 'bonnet_c', (-5, 48, -9.5), (10, 3, 9), BONNET)
    m.cube(bo, 'bonnet_pointe', (-2, 50, -4), (4, 2, 4), BONNET)
    for k, (x, z, h) in enumerate(((-4.5, -4, 7), (3.5, -3, 6), (-1, -1.5, 8), (2, -1.5, 5))):
        m.cube(te, f'meche_{k}', (x, 48 - h, z), (1, h, 1), ALGUE, share=f'meche_{h}')
    # bras ; le droit tient le harpon (le long de -z, la pointe devant)
    for side, sx in (('droit', 1), ('gauche', -1)):
        b = m.bone(f'bras_{side}', (8 * sx, 39, -1), to)
        m.cube(b, f'bras_{side}_epaule', (8 * sx - 2.5, 35, -3.5), (5, 5, 5), TRICOT, share='epaule')
        m.cube(b, f'bras_{side}_haut', (8 * sx - 2, 28, -3), (4, 8, 4), CHAIR, share='bras_haut')
        ab = m.bone(f'avant_bras_{side}', (8 * sx, 29, -1), b)
        m.cube(ab, f'avant_bras_{side}_c', (8 * sx - 2, 19, -3), (4, 10, 4), CHAIR, share='avant_bras')
        mn = m.bone(f'main_{side}', (8 * sx, 20, -1), ab)
        m.cube(mn, f'main_{side}_paume', (8 * sx - 2.5, 15, -3.5), (5, 5, 5), CHAIR_SOMBRE, share='paume')
    hp = m.bone('harpon', (8, 17.5, -1), 'main_droit')
    m.cube(hp, 'harpon_hampe', (7, 16.5, -24), (2, 2, 38), BOIS)
    m.cube(hp, 'harpon_corde', (6.5, 16, 12), (3, 3, 3), CORDE)
    m.cube(hp, 'harpon_douille', (6.5, 16, -27), (3, 3, 3), FER)
    m.cube(hp, 'harpon_fer', (7, 16.5, -33), (2, 2, 6), ROUILLE)
    m.cube(hp, 'harpon_barbe_d', (9, 16.5, -30), (1, 2, 2), ROUILLE, share='barbe')
    m.cube(hp, 'harpon_barbe_g', (6, 16.5, -30), (1, 2, 2), ROUILLE, share='barbe')
    m.cube(hp, 'harpon_pointe', (7.5, 17, -35), (1, 1, 2), FER)
    return m


COLORS = {'racine': 0, 'corps': 1, 'torse': 1, 'tete': 2, 'harpon': 3, 'bonnet': 4, 'ancre': 5}


def animations(m):
    M, SC = ek.M, ek.SC
    L = 'linear'
    ALL = BRAS + JAMBES + ['corps', 'torse', 'tete', 'machoire', 'harpon', 'ancre', 'bonnet']
    DOS = ('corps', 'torse', 'tete')

    def S(base, d):
        out = dict(base)
        out.update(d)
        return out

    def P(a, frames, channel='rotation', interp=None, bones=None):
        if channel == 'rotation':
            frames = [(f[0], {k: ((-v[0], v[1], v[2]) if k in DOS else v) for k, v in f[1].items()}) + tuple(f[2:]) for f in frames]
        return ek.key_poses(a, frames, channel, interp, bones)

    # garde : lourd, un peu penche, le harpon tenu bas devant, pointe vers le sol devant lui
    garde = {'torse': (10, 0, 0), 'tete': (-6, 0, 6), 'machoire': (14, 0, 0), 'bras_droit': (24, 0, 6), 'avant_bras_droit': (30, 0, 0),
             'harpon': (-50, 0, 0), 'bras_gauche': (12, 0, -10), 'avant_bras_gauche': (20, 0, 0), 'cuisse_droite': (-6, 0, 0),
             'cuisse_gauche': (-6, 0, 0), 'jambe_droite': (8, 0, 0), 'jambe_gauche': (8, 0, 0)}

    # --- repos (3 s) : il tangue comme sur un pont, la tete roule, la machoire bat (il recrache de l'eau)
    a = m.anim('repos', 3.0, 'loop')
    P(a, [(0, garde), (0.75, M(garde, {'corps': (0, 0, 5), 'tete': (0, 0, 8)})), (1.5, M(garde, {'tete': (-8, 6, 0), 'machoire': (18, 0, 0)})),
          (1.65, M(garde, {'tete': (-4, 6, 0), 'machoire': (6, 0, 0)})), (2.25, M(garde, {'corps': (0, 0, -5), 'tete': (2, 0, -6)})), (3.0, garde)], bones=ALL)
    ek.sway(a, ['ancre'], 3.0, 6, axis=0)

    # --- marche (1,4 s) : lourde, chaloupee
    a = m.anim('marche', 1.4, 'loop')
    fr = []
    for i in range(9):
        s, c = math.sin(2 * math.pi * i / 8), math.cos(2 * math.pi * i / 8)
        fr.append((1.4 * i / 8, S(garde, {'cuisse_droite': (-6 - 24 * s, 0, 0), 'jambe_droite': (8 + max(0, 26 * c) * (s > 0), 0, 0),
                                           'cuisse_gauche': (-6 + 24 * s, 0, 0), 'jambe_gauche': (8 + max(0, 26 * -c) * (s < 0), 0, 0),
                                           'bras_gauche': (12 + 22 * s, 0, -10), 'corps': (0, 0, 7 * s), 'torse': (12, 6 * s, 0),
                                           'tete': (-6, -4 * s, 6 - 4 * s), 'ancre': (-18 * s, 0, 0)}), 'catmullrom'))
    P(a, fr, bones=ALL)
    P(a, [(1.4 * i / 8, {'corps': (0, -0.9 * abs(math.cos(2 * math.pi * i / 8)) + 0.3, 0)}, 'catmullrom') for i in range(9)], 'position', bones=['corps'])

    # --- estocade (1,1 s, frappes 0,45 et 0,75) : ramene le harpon a la hanche et pique deux fois droit devant
    a = m.anim('estocade', 1.1, 'once')
    arme = S(garde, {'torse': (4, -20, 0), 'bras_droit': (-20, 0, 10), 'avant_bras_droit': (70, 0, 0), 'harpon': (-70, 0, 0), 'bras_gauche': (40, 0, 20),
                     'avant_bras_gauche': (40, 0, 0), 'cuisse_gauche': (-24, 0, 0), 'jambe_gauche': (16, 0, 0)})
    pique = S(garde, {'torse': (26, 16, 0), 'tete': (-20, -10, 0), 'machoire': (26, 0, 0), 'bras_droit': (80, 0, 0), 'avant_bras_droit': (0, 0, 0), 'harpon': (-54, 0, 0),
                      'bras_gauche': (60, 0, 30), 'avant_bras_gauche': (20, 0, 0), 'cuisse_droite': (-34, 0, 0), 'jambe_droite': (26, 0, 0)})
    P(a, [(0, garde), (0.32, arme), (0.45, pique, L), (0.56, S(arme, {'torse': (10, -12, 0)})), (0.75, pique, L), (0.85, M(pique, {'torse': (4, 0, 0)})),
          (1.1, garde)], bones=ALL)
    P(a, [(0, {}), (0.32, {}), (0.45, {'corps': (0, 0, -3)}, L), (0.56, {'corps': (0, 0, -2)}), (0.75, {'corps': (0, 0, -5)}, L), (1.1, {})], 'position', bones=['corps'])

    # --- harpon (1,4 s, lancer 0,7) : arme le harpon au-dessus de l'epaule, le lance ; la corde le ramene (il reapparait a 1,25)
    a = m.anim('harpon', 1.4, 'once')
    leve = S(garde, {'torse': (-10, -24, 0), 'tete': (-8, 14, 0), 'bras_droit': (160, 0, 20), 'avant_bras_droit': (30, 0, 0), 'harpon': (-196, 0, 0),
                     'bras_gauche': (70, 0, 30), 'avant_bras_gauche': (10, 0, 0), 'cuisse_droite': (-10, 0, 0), 'cuisse_gauche': (-30, 0, 0), 'jambe_gauche': (20, 0, 0)})
    lance = S(garde, {'torse': (30, 20, 0), 'tete': (-20, -10, 0), 'machoire': (30, 0, 0), 'bras_droit': (90, 0, 0), 'avant_bras_droit': (0, 0, 0), 'harpon': (-90, 0, 0),
                      'bras_gauche': (-20, 0, -20), 'cuisse_droite': (-34, 0, 0), 'jambe_droite': (26, 0, 0)})
    tire = S(garde, {'torse': (-6, -10, 0), 'bras_droit': (60, 0, 10), 'avant_bras_droit': (60, 0, 0), 'bras_gauche': (60, 0, -10), 'avant_bras_gauche': (70, 0, 0)})
    P(a, [(0, garde), (0.5, leve), (0.6, M(leve, {'torse': (-4, -6, 0)})), (0.7, lance, L), (0.85, M(lance, {'torse': (4, 0, 0)})), (1.05, tire), (1.2, M(tire, {'torse': (-6, 0, 0)})),
          (1.4, garde)], bones=ALL)
    P(a, [(0, {'harpon': SC(1)}), (0.7, {'harpon': SC(1)}), (0.72, {'harpon': SC(0.01)}, L), (1.22, {'harpon': SC(0.01)}), (1.26, {'harpon': SC(1)}, L), (1.4, {'harpon': SC(1)})],
      'scale', bones=['harpon'])

    # --- deferlante (1,8 s, frappe 0,95) : leve le harpon a deux mains, pointe en l'air, et frappe le pont du talon
    a = m.anim('deferlante', 1.8, 'once')
    haut = S(garde, {'torse': (-14, 0, 0), 'tete': (-20, 0, 0), 'machoire': (34, 0, 0), 'bras_droit': (150, 0, -10), 'avant_bras_droit': (30, 0, 0), 'harpon': (-160, 0, 0),
                     'bras_gauche': (150, 0, 34), 'avant_bras_gauche': (40, 0, 0), 'cuisse_droite': (-10, 0, 0), 'cuisse_gauche': (-10, 0, 0)})
    frappe = S(garde, {'torse': (40, 0, 0), 'tete': (-30, 0, 0), 'machoire': (30, 0, 0), 'bras_droit': (40, 0, -6), 'avant_bras_droit': (40, 0, 0), 'harpon': (-136, 0, 0),
                       'bras_gauche': (50, 0, 30), 'avant_bras_gauche': (50, 0, 0), 'cuisse_droite': (-40, 0, 0), 'jambe_droite': (50, 0, 0),
                       'cuisse_gauche': (-40, 0, 0), 'jambe_gauche': (50, 0, 0)})
    P(a, [(0, garde), (0.65, haut), (0.8, M(haut, {'torse': (-4, 0, 0)})), (0.95, frappe, L), (1.05, M(frappe, {'torse': (4, 0, 0)})), (1.45, frappe), (1.8, garde)], bones=ALL)
    P(a, [(0, {}), (0.65, {'corps': (0, 2, 0)}), (0.95, {'corps': (0, -5, 0)}, L), (1.45, {'corps': (0, -5, 0)}), (1.8, {})], 'position', bones=['corps'])

    # --- degats (0,45 s)
    a = m.anim('degats', 0.45, 'once')
    choc = M(garde, {'torse': (-14, 12, -6), 'tete': (-14, -16, 0), 'machoire': (20, 0, 0), 'bras_gauche': (-10, 0, -16), 'bonnet': (-14, 0, 6)})
    P(a, [(0, garde), (0.06, choc, L), (0.2, M(choc, {'torse': (4, -8, 6)})), (0.45, garde)], bones=ALL)

    # --- mort (2,2 s, figee) : vomit de l'eau, tombe a genoux puis s'affale sur le dos
    a = m.anim('mort', 2.2, 'hold')
    genoux = S(garde, {'cuisse_droite': (-85, 0, 6), 'jambe_droite': (95, 0, 0), 'cuisse_gauche': (-85, 0, -6), 'jambe_gauche': (95, 0, 0),
                       'torse': (36, 0, 0), 'tete': (20, 0, 0), 'machoire': (40, 0, 0), 'bras_droit': (20, 0, 20), 'bras_gauche': (20, 0, -20), 'harpon': (-90, 0, 40)})
    dos = S(genoux, {'torse': (-80, 0, 0), 'tete': (-20, 0, 20), 'bras_droit': (-40, 0, 60), 'bras_gauche': (-40, 0, -60), 'machoire': (34, 0, 0)})
    P(a, [(0, garde), (0.3, M(garde, {'torse': (30, 0, 0), 'machoire': (40, 0, 0)})), (0.6, genoux), (0.7, M(genoux, {'torse': (6, 0, 0)})), (1.2, dos, L),
          (1.3, M(dos, {'torse': (6, 0, 0)})), (1.4, dos), (2.2, dos)], bones=ALL)
    P(a, [(0, {}), (0.3, {}), (0.6, {'corps': (0, -11, 0)}, L), (1.2, {'corps': (0, -14, 6)}, L), (2.2, {'corps': (0, -14, 6)})], 'position', bones=['corps'])
