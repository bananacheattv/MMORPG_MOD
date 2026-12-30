# -*- coding: utf-8 -*-
"""Topiaire : golem de haie des Jardins Suspendus. Un buis taille en colosse par un jardinier oublie : un tronc de haie
massif pose sur une jarre de terre cuite, des membres en boules taillees (comme un caniche de topiaire) enfilees sur une
armature de treille, des pieds plantes dans des pots, une tete ronde au creux de laquelle luisent deux yeux d'ambre, une
couronne de roses. Une arche de treille fleurie lui pousse dans le dos. Son bras droit se termine par une grande cisaille
de jardinier rouillee, soudee dans le bois.

Attaques : cisaille (ouvre et referme les lames devant lui), haie (frappe le sol du poing : une ligne de haies jaillit vers
sa cible), tonte (tournoie bras tendus, cisaille ouverte, dans un tourbillon de feuilles taillees)."""
import math

import entity_kit as ek
from style import HAIE, HAIE_FLEURIE, TETE_HAIE, TERRE_CUITE, TERREAU, TREILLE, ROSE, FER, LAME

KEY = 'topiaire'
TITLE = 'Topiaire'
CLS = 'Topiaire'
ENTITY_CLASS = 'TopiaireEntity'
VISIBLE_BOX = (1.4, 2.6, 0)
VIEW_SCALE = 3.6
SHEET_SCALE = 2.4
GIF_SCALE = 2.4
NOMS = ('Topiaire', 'Topiary')
SONS = {
    'pas': (4, 'Des pas de pots de terre', 'Clay pot footsteps'),
    'bruisse': (3, 'Le Topiaire bruisse', 'The Topiary rustles'),
    'ouvre': (1, 'La cisaille s’ouvre', 'Shears open'),
    'cisaille': (2, 'La cisaille claque', 'Shears snap'),
    'touche': (1, 'La cisaille tranche', 'Shears cut'),
    'frappe': (1, 'Le poing de haie frappe le sol', 'Hedge fist slams'),
    'jaillit': (3, 'Des haies jaillissent', 'Hedges burst up'),
    'tonte': (1, 'Le Topiaire tournoie', 'The Topiary spins'),
    'feuilles': (1, 'Un tourbillon de feuilles', 'Leaves whirl'),
    'cri': (2, 'Le Topiaire craque', 'The Topiary creaks'),
    'mort': (1, 'Le Topiaire s’effondre', 'The Topiary collapses'),
    'ambiance': (2, 'Le Topiaire grince', 'The Topiary groans'),
}
FRAPPES = {'cisaille': 0.45, 'haie': 0.8, 'tonte': 0.6}

BRAS = ['bras_droit', 'avant_bras_droit', 'main_droit', 'bras_gauche', 'avant_bras_gauche', 'main_gauche']
JAMBES = ['cuisse_droite', 'jambe_droite', 'cuisse_gauche', 'jambe_gauche']


def ball(m, bone, name, cx, cz, y, levels, mat, deco=None):
    """Boule taillee : paliers fins en plaques croisees (coins coupes -> octogone)."""
    for k, (w, d, cut, h) in enumerate(levels):
        m.cube(bone, f'{name}_{k}a', (cx - w / 2, y, cz - (d - 2 * cut) / 2), (w, h, d - 2 * cut), mat)
        if cut > 0:
            m.cube(bone, f'{name}_{k}b', (cx - (w - 2 * cut) / 2, y, cz - d / 2), (w - 2 * cut, h, d), mat)
        c2 = cut // 2
        if c2 >= 1:
            m.cube(bone, f'{name}_{k}c', (cx - (w - 2 * c2) / 2, y, cz - (d - 2 * c2) / 2), (w - 2 * c2, h, d - 2 * c2), mat)
        y += h
    return y


B5 = [(5, 5, 1, 5)]
B6 = [(4, 4, 1, 1), (6, 6, 2, 4), (4, 4, 1, 1)]
B8 = [(6, 6, 1, 1), (8, 8, 2, 6), (6, 6, 1, 1)]
B9 = [(7, 7, 2, 1), (9, 9, 3, 7), (7, 7, 2, 1)]


def build():
    m = ek.Model(KEY, TITLE)
    m.bone('racine', (0, 0, 0))
    co = m.bone('corps', (0, 22, 0), 'racine')
    m.cube(co, 'jarre', (-6, 17, -4.5), (12, 5, 9), TERRE_CUITE)
    m.cube(co, 'jarre_levre', (-6.5, 22, -5), (13, 1, 10), TERRE_CUITE)
    # jambes : pieux de treille, genoux en boules de buis, pieds plantes dans des pots
    for side, sx in (('droite', 1), ('gauche', -1)):
        cu = m.bone(f'cuisse_{side}', (4 * sx, 18, 0), co)
        m.cube(cu, f'cuisse_{side}_pieu', (4 * sx - 1.5, 11, -1.5), (3, 8, 3), TREILLE, share='pieu_cuisse')
        ball(m, cu, f'genou_{side}', 4 * sx, 0, 8, B6, HAIE)
        ja = m.bone(f'jambe_{side}', (4 * sx, 9, 0), cu)
        m.cube(ja, f'jambe_{side}_pieu', (4 * sx - 1, 4, -1), (2, 5, 2), TREILLE, share='pieu_jambe')
        m.cube(ja, f'pot_{side}', (4 * sx - 3.5, 0, -3.5), (7, 4, 7), TERRE_CUITE, share='pot')
        m.cube(ja, f'pot_{side}_levre', (4 * sx - 4, 4, -4), (8, 1, 8), TERRE_CUITE, share='pot_levre')
        m.cube(ja, f'pot_{side}_terreau', (4 * sx - 3, 4.5, -3), (6, 1, 6), TERREAU, share='terreau')
    # tronc de haie massif, arche de treille fleurie dans le dos
    to = m.bone('torse', (0, 23, 0), co)
    ball(m, to, 'tronc', 0, 0, 23, [(14, 10, 3, 2), (18, 12, 3, 10), (16, 11, 3, 3), (12, 9, 2, 2)], HAIE_FLEURIE)
    for k, x in enumerate((-7.5, 6.5)):
        m.cube(to, f'arche_montant_{k}', (x, 27, 6), (1, 19, 1), TREILLE, share='montant')
    m.cube(to, 'arche_haut', (-7.5, 46, 6), (15, 1, 1), TREILLE)
    for k, (x, y, z) in enumerate(((-7.5, 40, 5.5), (6, 44, 5.5), (-3, 46.5, 5.5), (2.5, 46, 5.5), (6.5, 33, 5.5))):
        m.cube(to, f'arche_rose_{k}', (x - 0.5, y, z), (2, 2, 2), ROSE, share='rose')
    for k, (x, y, h) in enumerate(((-7.2, 30, 6), (6.8, 36, 5), (-1, 45, 2), (4, 45, 3))):
        m.cube(to, f'arche_lierre_{k}', (x - 1, y, 5.5), (3, h, 2), HAIE_FLEURIE, share=f'lierre_{h}')
    # tete ronde, creux d'ombre et yeux d'ambre, couronne de roses
    te = m.bone('tete', (0, 40, -1), to)
    ball(m, te, 'tete', 0, -1, 40, [(6, 6, 1, 1), (10, 10, 3, 2), (10, 10, 2, 4), (10, 10, 3, 2), (6, 6, 1, 1)], HAIE)
    m.cube(te, 'visage', (-3.5, 42, -6.5), (7, 6, 1), TETE_HAIE)
    for k, (x, z) in enumerate(((-3, -2.5), (1, -3.5), (-0.5, 0.5), (2.5, 0))):
        m.cube(te, f'couronne_rose_{k}', (x, 49.5, z), (2, 2, 2), ROSE, share='rose')
    # bras : boules taillees sur armature ; le gauche finit en gros pompon, le droit en cisaille rouillee
    for side, sx in (('droit', 1), ('gauche', -1)):
        b = m.bone(f'bras_{side}', (10 * sx, 36, 0), to)
        ball(m, b, f'epaule_{side}', 10 * sx, 0, 32, B8, HAIE)
        m.cube(b, f'bras_{side}_pieu', (10 * sx - 1, 26, -1), (2, 7, 2), TREILLE, share='pieu_bras')
        ab = m.bone(f'avant_bras_{side}', (10 * sx, 27, 0), b)
        ball(m, ab, f'coude_{side}', 10 * sx, 0, 24.5, B5, HAIE)
        m.cube(ab, f'avant_bras_{side}_pieu', (10 * sx - 1, 18, -1), (2, 7, 2), TREILLE, share='pieu_avant')
        m.bone(f'main_{side}', (10 * sx, 19, 0), ab)
    ball(m, 'main_gauche', 'poing', -10, 0, 11, B9, HAIE_FLEURIE)
    ball(m, 'main_droit', 'poignet', 10, 0, 14, B6, HAIE)
    ci = m.bone('cisaille', (10, 16, -2), 'main_droit')
    m.cube(ci, 'cisaille_virole', (8.5, 14.5, -4), (3, 3, 3), FER)
    m.cube(ci, 'cisaille_manche_h', (9, 16, -2), (2, 2, 4), TREILLE)
    m.cube(ci, 'cisaille_manche_b', (9, 14, -2), (2, 2, 4), TREILLE)
    lh = m.bone('lame_haut', (10, 16.5, -4), ci)
    m.cube(lh, 'lame_haut_c', (9.5, 16, -13), (1, 3, 9), LAME)
    m.cube(lh, 'lame_haut_bout', (9.5, 16.5, -19), (1, 2, 6), LAME)
    m.cube(lh, 'lame_haut_pointe', (9.5, 17, -21), (1, 1, 2), LAME)
    lb = m.bone('lame_bas', (10, 15.5, -4), ci)
    m.cube(lb, 'lame_bas_c', (10.5, 13, -13), (1, 3, 9), LAME)
    m.cube(lb, 'lame_bas_bout', (10.5, 13.5, -19), (1, 2, 6), LAME)
    m.cube(lb, 'lame_bas_pointe', (10.5, 14, -21), (1, 1, 2), LAME)
    m.cube(ci, 'cisaille_rivet', (8.5, 15, -5), (4, 1, 1), FER)
    return m


COLORS = {'racine': 0, 'corps': 1, 'torse': 1, 'tete': 2, 'cisaille': 3, 'lame_haut': 4, 'lame_bas': 4}


def animations(m):
    M, SC = ek.M, ek.SC
    L = 'linear'
    ALL = BRAS + JAMBES + ['corps', 'torse', 'tete', 'cisaille', 'lame_haut', 'lame_bas']
    DOS = ('corps', 'torse', 'tete')

    def S(base, d):
        out = dict(base)
        out.update(d)
        return out

    def P(a, frames, channel='rotation', interp=None, bones=None):
        if channel == 'rotation':
            frames = [(f[0], {k: ((-v[0], v[1], v[2]) if k in DOS else v) for k, v in f[1].items()}) + tuple(f[2:]) for f in frames]
        return ek.key_poses(a, frames, channel, interp, bones)

    # torse (P) x > 0 = penche en avant ; bras pendants x > 0 = vers l'avant (+ T pour compenser le torse)
    T = 8
    garde = {'torse': (T, 0, 0), 'tete': (-6, 0, 0), 'bras_droit': (T + 20, 0, 8), 'avant_bras_droit': (30, 0, 0), 'cisaille': (-(20 + 30), 0, 0),
             'bras_gauche': (T + 10, 0, -8), 'avant_bras_gauche': (20, 0, 0)}
    ferme = {'lame_haut': (0, 0, 0), 'lame_bas': (0, 0, 0)}
    ouvert = {'lame_haut': (24, 0, 0), 'lame_bas': (-24, 0, 0)}

    # --- repos (3 s) : le feuillage respire, la tete penche, la cisaille claque une fois dans le vide
    a = m.anim('repos', 3.0, 'loop')
    g0 = S(garde, ferme)
    P(a, [(0, g0), (0.9, M(g0, {'torse': (-2, 4, 0), 'tete': (6, 10, 4)})), (1.7, S(M(g0, {'tete': (0, 6, 0)}), {'lame_haut': (12, 0, 0), 'lame_bas': (-12, 0, 0)})),
          (1.85, g0, L), (2.3, M(g0, {'torse': (-2, -4, 0), 'tete': (2, -8, -3)})), (3.0, g0)], bones=ALL)

    # --- marche (1,4 s) : lourde, les pots raclent, les bras ballants
    a = m.anim('marche', 1.4, 'loop')
    fr = []
    for i in range(9):
        s, c = math.sin(2 * math.pi * i / 8), math.cos(2 * math.pi * i / 8)
        fr.append((1.4 * i / 8, S(g0, {'cuisse_droite': (22 * s, 0, 0), 'jambe_droite': (-max(0, 26 * c) * (s < 0), 0, 0),
                                        'cuisse_gauche': (-22 * s, 0, 0), 'jambe_gauche': (-max(0, -26 * c) * (s > 0), 0, 0),
                                        'corps': (0, 6 * s, 4 * s), 'torse': (T + 2, -5 * s, 0), 'tete': (-6, 5 * s, 0),
                                        'bras_droit': (T + 20 - 12 * s, 0, 8), 'bras_gauche': (T + 10 + 18 * s, 0, -8)}), 'catmullrom'))
    P(a, fr, bones=ALL)
    P(a, [(1.4 * i / 8, {'corps': (0, 0.9 * abs(math.cos(2 * math.pi * i / 8)) - 0.45, 0)}, 'catmullrom') for i in range(9)], 'position', bones=['corps'])

    # --- cisaille (0,9 s, frappe 0,45) : leve la cisaille ouverte a hauteur de tete et la referme d'un coup devant lui
    a = m.anim('cisaille', 0.9, 'once')
    arme = S(S(garde, ouvert), {'torse': (T - 6, -24, 0), 'tete': (-8, 14, 0), 'bras_droit': (95, 0, 24), 'avant_bras_droit': (10, 0, 0), 'cisaille': (-100, 0, 0),
                                'lame_haut': (34, 0, 0), 'lame_bas': (-34, 0, 0), 'bras_gauche': (30, 0, -16), 'cuisse_gauche': (-14, 0, 0)})
    coupe = S(S(garde, ferme), {'torse': (T + 18, 26, 0), 'tete': (-16, -14, 0), 'bras_droit': (95, 0, -6), 'avant_bras_droit': (0, 0, 0), 'cisaille': (-(95 - T - 18) - 4, 0, 0),
                                'bras_gauche': (20, 0, -24), 'cuisse_droite': (-24, 0, 0), 'jambe_droite': (20, 0, 0)})
    P(a, [(0, S(garde, ferme)), (0.3, arme), (0.4, M(arme, {'torse': (-4, -4, 0)})), (0.45, coupe, L), (0.55, M(coupe, {'lame_haut': (5, 0, 0), 'lame_bas': (-5, 0, 0)})),
          (0.62, coupe), (0.9, S(garde, ferme))], bones=ALL)
    P(a, [(0, {}), (0.3, {'corps': (0, 0, 1)}), (0.45, {'corps': (0, -0.5, -3)}, L), (0.9, {})], 'position', bones=['corps'])

    # --- haie (1,5 s, frappe 0,8) : leve le poing de buis au-dessus de la tete et l'abat dans le sol devant lui
    a = m.anim('haie', 1.5, 'once')
    leve = S(S(garde, ferme), {'torse': (-10, 18, 0), 'tete': (-16, -6, 0), 'bras_gauche': (165, 0, 14), 'avant_bras_gauche': (24, 0, 0),
                               'bras_droit': (40, 0, 24), 'cuisse_droite': (-18, 0, 0), 'jambe_droite': (16, 0, 0)})
    abat = S(S(garde, ferme), {'torse': (T + 32, -12, 0), 'tete': (-24, 6, 0), 'bras_gauche': (T + 32 + 62, 0, 4), 'avant_bras_gauche': (6, 0, 0),
                               'bras_droit': (T + 32 + 20, 0, 30), 'cuisse_gauche': (-30, 0, 0), 'jambe_gauche': (34, 0, 0), 'cuisse_droite': (12, 0, 0)})
    P(a, [(0, S(garde, ferme)), (0.55, leve), (0.68, M(leve, {'torse': (-4, 0, 0)})), (0.8, abat, L), (0.9, M(abat, {'torse': (4, 0, 0)})), (1.15, abat),
          (1.5, S(garde, ferme))], bones=ALL)
    P(a, [(0, {}), (0.55, {'corps': (0, 1.5, 0)}), (0.8, {'corps': (0, -3, -2)}, L), (1.15, {'corps': (0, -3, -2)}), (1.5, {})], 'position', bones=['corps'])

    # --- tonte (1,8 s, debut 0,6) : ecarte les bras, ouvre la cisaille et tournoie deux fois sur lui-meme
    a = m.anim('tonte', 1.8, 'once')
    bras = S(S(garde, ouvert), {'torse': (T - 4, 0, 0), 'tete': (-10, 0, 0), 'bras_droit': (10, 0, 80), 'avant_bras_droit': (10, 0, 0), 'cisaille': (-20, 0, 0),
                                'bras_gauche': (10, 0, -80), 'avant_bras_gauche': (10, 0, 0)})
    fr = [(0, S(garde, ferme)), (0.45, M(bras, {'corps': (0, 40, 0)})), (0.6, bras, L)]
    for k in range(1, 9):
        t = 0.6 + 0.85 * k / 8
        fr.append((t, M(bras, {'corps': (0, -90 * k, 0), 'lame_haut': (-12 * (k % 2), 0, 0), 'lame_bas': (12 * (k % 2), 0, 0)}), L))
    fr += [(1.5, M(bras, {'corps': (0, -730, 0)})), (1.8, S(garde, ferme))]
    P(a, fr, bones=ALL)
    P(a, [(0, {}), (0.45, {'corps': (0, -1.5, 0)}), (0.6, {'corps': (0, 0, 0)}), (1.45, {'corps': (0, 0, 0)}), (1.6, {'corps': (0, -1, 0)}), (1.8, {})], 'position', bones=['corps'])

    # --- degats (0,45 s)
    a = m.anim('degats', 0.45, 'once')
    choc = M(S(garde, ferme), {'torse': (-14, 10, -6), 'tete': (-12, -14, 6), 'bras_gauche': (-10, 0, -16), 'bras_droit': (-10, 0, 14)})
    P(a, [(0, S(garde, ferme)), (0.06, choc, L), (0.2, M(choc, {'torse': (4, -6, 4)})), (0.45, S(garde, ferme))], bones=ALL)

    # --- mort (2,2 s, figee) : les genoux lachent, le tronc bascule en avant, la tete roule sur le cote
    a = m.anim('mort', 2.2, 'hold')
    genoux = S(S(garde, ouvert), {'cuisse_droite': (80, 0, 8), 'jambe_droite': (-90, 0, 0), 'cuisse_gauche': (80, 0, -8), 'jambe_gauche': (-90, 0, 0),
                                  'torse': (24, 0, 0), 'tete': (14, 0, 10), 'bras_droit': (30, 0, 30), 'bras_gauche': (30, 0, -30)})
    tombe = S(genoux, {'torse': (82, 0, 0), 'tete': (30, 40, 60), 'bras_droit': (150, 0, 50), 'bras_gauche': (150, 0, -50), 'cisaille': (-60, 0, 30)})
    P(a, [(0, S(garde, ferme)), (0.3, M(S(garde, ferme), {'torse': (-12, 0, 0), 'tete': (-16, 0, 0)})), (0.75, genoux, L), (0.85, M(genoux, {'torse': (6, 0, 0)})),
          (1.35, tombe, L), (1.45, M(tombe, {'torse': (-6, 0, 0)})), (1.55, tombe), (2.2, tombe)], bones=ALL)
    P(a, [(0, {}), (0.3, {}), (0.75, {'corps': (0, -7, 0)}, L), (1.35, {'corps': (0, -10, -3)}, L), (2.2, {'corps': (0, -10, -3)})], 'position', bones=['corps'])
    P(a, [(0, {}), (1.35, {}), (1.7, {'tete': (5, -4, -3)}, L), (2.2, {'tete': (6, -4, -3)})], 'position', bones=['tete'])
