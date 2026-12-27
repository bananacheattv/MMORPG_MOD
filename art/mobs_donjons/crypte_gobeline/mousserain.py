# -*- coding: utf-8 -*-
"""Mousserain : gardien de pierre de la Crypte Gobeline. Le gisant d'un roi oublie, sculpte en chevalier sur son tombeau,
s'est leve quand la mousse de la crypte a fini de le couvrir : elle le tient debout, coule de son heaume en longue barbe,
pousse en touffes sur ses epaules d'ou sortent des champignons qui luisent. Les gobelins, qui campent dans la crypte, lui
ont noue un tabard rouge rapiece autour des hanches. Il porte encore l'epee de pierre du gisant et, au bras gauche, la
dalle de son propre tombeau en guise de bouclier.

Attaques : taille (leve l'epee par-dessus le heaume et l'abat devant lui : onde de choc), rempart (plante la dalle devant
lui, encaisse tout ce qui vient de face, puis charge d'un coup de bouclier), spores (plante l'epee, se cambre : les
champignons de ses epaules crachent un nuage de spores qui retombe en tapis empoisonne autour de lui)."""
import math

import entity_kit as ek
from entity_kit import stamp
from style import (C, GLOW, PIERRE, PIERRE_CLAIRE, PIERRE_SOMBRE, PIERRE_NUE, FRISE, MOUSSE, CHAMPI, CHAMPI_PIED, SPORE, TOILE_ROUGE,
                   FER, ROUILLE, CREUX, BOIS, OS, P_MOUSSE)

KEY = 'mousserain'
TITLE = 'Mousserain'
CLS = 'Mousserain'
ENTITY_CLASS = 'MousserainEntity'
VISIBLE_BOX = (1.6, 2.6, 0)
VIEW_SCALE = 4.0
SHEET_SCALE = 2.6
GIF_SCALE = 2.6
NOMS = ('Mousserain', 'Mossward')
SONS = {
    'pas': (4, 'Des pas de pierre lourds', 'Heavy stone footsteps'),
    'leve': (2, "Le Mousserain lève son épée", 'Mossward raises its sword'),
    'taille': (2, "Une épée de pierre s'abat", 'A stone sword crashes down'),
    'onde': (1, 'Le sol se fend', 'The ground cracks'),
    'garde': (1, 'Une dalle de pierre se plante', 'A stone slab slams down'),
    'bloque': (3, 'Un coup ricoche sur la dalle', 'A blow glances off the slab'),
    'charge': (1, 'Le Mousserain charge', 'Mossward charges'),
    'bouclier': (2, 'Un coup de bouclier', 'A shield bash'),
    'spores': (1, 'Des champignons crachent leurs spores', 'Mushrooms burst into spores'),
    'nuage': (2, 'Les spores grésillent', 'Spores fizzle'),
    'grondement': (2, 'Le Mousserain gronde', 'Mossward rumbles'),
    'cri': (2, 'La pierre du Mousserain craque', 'Mossward cracks'),
    'mort': (1, "Le Mousserain s'écroule", 'Mossward collapses'),
    'ambiance': (2, 'La mousse craque et suinte', 'Moss creaks and drips'),
}
FRAPPES = {'taille': 0.62, 'rempart': 1.45, 'spores': 0.85}

BRAS = ['bras_droit', 'avant_bras_droit', 'main_droit', 'bras_gauche', 'avant_bras_gauche', 'main_gauche']
JAMBES = ['cuisse_droite', 'jambe_droite', 'cuisse_gauche', 'jambe_gauche']
LIERRE = [f'lierre_{k}' for k in range(4)]
BARBE = ['barbe', 'barbe_bout']
TABARD = ['tabard', 'tabard_bas']
CHAMPIS = [f'champi_{k}' for k in range(5)]

# visiere du heaume : fente creuse ou brulent deux yeux de spores
VISIERE = stamp(['KKKKKKKKKK', 'KgGK..KGgK', 'KKKKKKKKKK'], C, glow=GLOW, ay='c', dy=-1)
VISIERE_TROUS = stamp(['k.k.k.k', '.......', 'k.k.k.k'], C, ay='b', dy=-1)
CROIX = stamp(['..PP..', '..PP..', 'PPPPPP', '..PP..', '..PP..', '..PP..', '..PP..'], C, ay='c', dy=-1)
CRANE = stamp(['.oooo.', 'oKooKo', 'oooooo', '.oKKo.', '.o.o.o'], C, ay='b', dy=-2)
RUNES = stamp(['g.g..g', '.g.gg.', 'g..g.g'], C, glow=GLOW)


def mushroom(m, name, parent, x, y, z, h, w, rx=0, rz=0):
    """Champignon de crypte : pied pale, chapeau rouge a points blancs, lamelles qui luisent vert dessous."""
    b = m.bone(name, (x, y, z), parent, rot=(rx, 0, rz))
    m.cube(b, f'{name}_pied', (x - 0.5, y, z - 0.5), (1 if w < 4 else 2, h, 1 if w < 4 else 2), CHAMPI_PIED, share=f'pied_{h}_{w}')
    m.cube(b, f'{name}_chapeau', (x - w / 2, y + h, z - w / 2), (w, 2, w), CHAMPI, share=f'chap_{w}')
    m.cube(b, f'{name}_lamelles', (x - w / 2 + 0.5, y + h - 0.5, z - w / 2 + 0.5), (w - 1, 1, w - 1), SPORE, share=f'lam_{w}')
    if w >= 4:
        m.cube(b, f'{name}_dome', (x - w / 2 + 1, y + h + 2, z - w / 2 + 1), (w - 2, 1, w - 2), CHAMPI, share=f'dome_{w}')
    return b


def build():
    m = ek.Model(KEY, TITLE)
    m.bone('racine', (0, 0, 0))
    co = m.bone('corps', (0, 38, 0), 'racine')
    # bassin cuirasse, ceinture de fer rouillee, faudes de pierre ; tabard rouge noue par les gobelins
    m.cube(co, 'bassin', (-9, 33, -6), (18, 9, 12), PIERRE)
    m.cube(co, 'ceinture', (-9.5, 39, -6.5), (19, 3, 13), FER, deco={'north': [stamp(['.ii.', 'i..i', '.ii.'], C)]})
    for k, (x, z, w, d) in enumerate(((-9.5, -6.5, 6, 2), (3.5, -6.5, 6, 2), (-10.5, -5, 2, 10), (8.5, -5, 2, 10))):
        m.cube(co, f'faude_{k}', (x, 29, z), (w, 8, d), PIERRE_CLAIRE, share=f'faude_{w}')
    ta = m.bone('tabard', (0, 39, -7), co)
    m.cube(ta, 'tabard_haut', (-4, 28, -7.5), (8, 11, 1), TOILE_ROUGE)
    tb = m.bone('tabard_bas', (0, 28, -7), ta)
    m.cube(tb, 'tabard_pan', (-3.5, 18, -7.5), (7, 10, 1), TOILE_ROUGE, deco={'north': [stamp(['.oo.', 'o..o', '.oo.'], C, dy=-2)]})
    m.cube(co, 'tabard_noeud', (3, 37, -8), (3, 3, 2), TOILE_ROUGE)
    # jambes de chevalier : cuissots, genouilleres, greves, solerets ; mousse aux chevilles
    for side, sx in (('droite', 1), ('gauche', -1)):
        cu = m.bone(f'cuisse_{side}', (5 * sx, 35, 0), co)
        m.cube(cu, f'cuisse_{side}_bloc', (5 * sx - 3.5, 20, -4), (7, 15, 8), PIERRE, share='cuisse', mirror=sx < 0)
        ja = m.bone(f'jambe_{side}', (5 * sx, 21, -0.5), cu)
        m.cube(ja, f'jambe_{side}_genou', (5 * sx - 3, 18, -5.5), (6, 6, 3), PIERRE_CLAIRE, share='genou')
        m.cube(ja, f'jambe_{side}_greve', (5 * sx - 3.5, 5, -4), (7, 15, 8), PIERRE_NUE, share='greve', mirror=sx < 0)
        m.cube(ja, f'jambe_{side}_mousse', (5 * sx - 4, 4, -4.5), (8, 3, 9), MOUSSE, share='cheville')
        m.cube(ja, f'jambe_{side}_soleret', (5 * sx - 3.5, 0, -8), (7, 5, 11), PIERRE_SOMBRE, share='soleret', mirror=sx < 0)
        m.cube(ja, f'jambe_{side}_pointe', (5 * sx - 2.5, 0, -10), (5, 3, 2), PIERRE_SOMBRE, share='pointe_pied')
    # buste : ventre, plastron sculpte d'une frise funeraire, gorgerin ; dos couvert d'une chape de mousse d'ou pend du lierre
    to = m.bone('torse', (0, 42, 0), co)
    m.cube(to, 'ventre', (-9, 41, -6), (18, 8, 12), PIERRE_NUE)
    m.cube(to, 'plastron', (-12, 48, -8), (24, 14, 15), PIERRE, deco={'north': [CROIX]})
    m.cube(to, 'frise', (-12.5, 55, -8.5), (25, 3, 16), FRISE)
    m.cube(to, 'gorgerin', (-7, 61, -6), (14, 3, 11), PIERRE_CLAIRE)
    m.cube(to, 'chape', (-11, 50, 6.5), (22, 13, 3), MOUSSE)
    for k, (x, h) in enumerate(((-8, 14), (-3, 20), (3, 17), (8, 11))):
        b = m.bone(LIERRE[k], (x, 51, 8.5), to)
        m.cube(b, f'{LIERRE[k]}_brin', (x - 1, 51 - h, 8), (2, h, 1), MOUSSE, share=f'lierre_{h}')
        m.cube(b, f'{LIERRE[k]}_feuille', (x - 1.5, 51 - h, 7.5), (3, 2, 2), MOUSSE, share='lierre_bout')
    # heaume de gisant : fente de visiere ou brulent les yeux, cimier sculpte, mousse sur le dessus et barbe de mousse
    te = m.bone('tete', (0, 63, -1), to)
    m.cube(te, 'heaume', (-6, 63, -7), (12, 13, 12), PIERRE_CLAIRE, deco={'north': [VISIERE, VISIERE_TROUS]})
    m.cube(te, 'nasal', (-1, 64, -8), (2, 8, 1), PIERRE_SOMBRE)
    m.cube(te, 'cimier', (-1, 76, -6), (2, 3, 11), PIERRE)
    m.cube(te, 'couronne', (-6.5, 74, -7.5), (13, 2, 13), FER, deco={'sides': [stamp(['i.i.i.i.i.i.i'], C, ay='t')]})
    m.cube(te, 'mousse_heaume', (-5.5, 76, -6), (11, 1, 10), MOUSSE)
    for k, (x, z) in enumerate(((-6.5, -7.5), (-1, -7.5), (4.5, -7.5), (-6.5, 4.5), (4.5, 4.5), (-6.5, -1.5), (4.5, -1.5))):
        m.cube(te, f'fleuron_{k}', (x + (0.5 if x > 0 else 0), 76, z), (1, 2, 1) if k != 1 else (2, 3, 1), FER, share='fleuron' if k != 1 else None)
    for sx in (1, -1):
        m.cube(te, f'joue_{sx}', (5.5 if sx > 0 else -7.5, 62, -7.5), (2, 9, 8), PIERRE, share='joue', mirror=sx < 0)
    ba = m.bone('barbe', (0, 64, -7.5), te)
    m.cube(ba, 'barbe_haut', (-4.5, 58, -8.5), (9, 6, 3), MOUSSE)
    bb = m.bone('barbe_bout', (0, 58, -7.5), ba)
    m.cube(bb, 'barbe_pointe', (-3, 51, -8), (6, 7, 2), MOUSSE)
    m.cube(bb, 'barbe_meche', (-1, 48, -7.5), (2, 3, 1), MOUSSE)
    # bras : grandes spalieres moussues ou poussent des champignons, brassards, gantelets
    spots = {1: ((3, 2, 4, 5, -12, -10), (-1, 4, 3, 3, -20, 18)), -1: ((-2, 1, 5, 6, -8, 14), (2, -3, 3, 4, 10, -14), (-4, 5, 2, 3, -30, 30))}
    n = 0
    for side, sx in (('droit', 1), ('gauche', -1)):
        b = m.bone(f'bras_{side}', (15 * sx, 58, 0), to)
        m.cube(b, f'bras_{side}_spaliere', (15 * sx - 6, 55, -7), (12, 7, 14), PIERRE, mirror=sx < 0)
        m.cube(b, f'bras_{side}_spaliere_bas', (15 * sx - 6.5 + 1.5 * sx, 52, -6.5), (10, 3, 13), PIERRE_SOMBRE, mirror=sx < 0)
        m.cube(b, f'bras_{side}_mousse', (15 * sx - 5.5, 62, -6.5), (11, 2, 13), MOUSSE, mirror=sx < 0)
        for (dx, dz, h, w, rx, rz) in spots[sx]:
            mushroom(m, CHAMPIS[n], b, 15 * sx + dx, 63, dz, h, w, rx, rz)
            n += 1
        m.cube(b, f'bras_{side}_haut', (15 * sx - 3.5, 45, -3.5), (7, 10, 7), PIERRE_NUE, mirror=sx < 0)
        ab = m.bone(f'avant_bras_{side}', (15 * sx, 46, 0), b)
        m.cube(ab, f'avant_bras_{side}_coude', (15 * sx - 3, 43, 2), (6, 5, 3), PIERRE_CLAIRE, share='coude')
        m.cube(ab, f'avant_bras_{side}_brassard', (15 * sx - 4, 35, -4), (8, 10, 8), PIERRE, mirror=sx < 0)
        m.cube(ab, f'avant_bras_{side}_lien', (15 * sx - 4.5, 41, -4.5), (9, 2, 9), FER, share='brassard_lien')
        mn = m.bone(f'main_{side}', (15 * sx, 35, 0), ab)
        m.cube(mn, f'main_{side}_gantelet', (15 * sx - 3.5, 29, -3.5), (7, 7, 7), PIERRE_SOMBRE, share='gantelet')
        m.cube(mn, f'main_{side}_doigts', (15 * sx - 3, 28, -4), (6, 3, 3), PIERRE_SOMBRE, share='doigts')
    # epee du gisant (main droite), lame vers l'avant : pommeau, fusee de cuir, quillons, lame moussue gravee de runes
    ep = m.bone('epee', (15, 32, 0), 'main_droit')
    m.cube(ep, 'pommeau', (13.5, 30.5, 5), (3, 3, 3), FER)
    m.cube(ep, 'fusee', (14, 31, -3), (2, 2, 8), BOIS)
    m.cube(ep, 'quillons', (14, 30, -6), (2, 4, 3), FER, deco={'*': [stamp(['i'], C)]})
    m.cube(ep, 'quillon_haut', (14, 34, -5.5), (2, 4, 2), FER)
    m.cube(ep, 'quillon_bas', (14, 26, -5.5), (2, 4, 2), FER)
    m.cube(ep, 'lame', (14, 29.5, -38), (2, 5, 32), PIERRE_NUE, deco={'east': [RUNES], 'west': [RUNES]})
    m.cube(ep, 'lame_mousse', (13.5, 31, -16), (3, 2, 9), MOUSSE)
    m.cube(ep, 'lame_pointe', (14, 30.5, -41), (2, 3, 3), PIERRE_CLAIRE)
    # bouclier : la dalle du tombeau, sanglee a l'avant-bras gauche ; crane grave, croix, clous de fer, mousse au sommet
    bo = m.bone('bouclier', (-20, 39, 0), 'avant_bras_gauche')
    m.cube(bo, 'dalle', (-23, 26, -8), (3, 22, 16), PIERRE_CLAIRE, deco={'west': [CRANE]})
    m.cube(bo, 'dalle_arrondi', (-23, 48, -6), (3, 2, 12), PIERRE_CLAIRE)
    m.cube(bo, 'dalle_sommet', (-23, 50, -3), (3, 1, 6), PIERRE_CLAIRE)
    m.cube(bo, 'dalle_mousse', (-23.5, 47, -7), (4, 3, 14), MOUSSE)
    m.cube(bo, 'dalle_croix_v', (-24, 34, -1), (1, 11, 2), PIERRE_SOMBRE)
    m.cube(bo, 'dalle_croix_h', (-24, 40, -4), (1, 2, 8), PIERRE_SOMBRE)
    for k, (y, z) in enumerate(((27, -7), (27, 6), (45, -7), (45, 6))):
        m.cube(bo, f'dalle_clou_{k}', (-24, y, z), (1, 1, 1), ROUILLE, share='clou')
    m.cube(bo, 'dalle_sangle', (-20, 35, -5), (2, 8, 10), FER)
    return m


COLORS = {'racine': 0, 'corps': 1, 'torse': 1, 'tete': 2, 'barbe': 2, 'epee': 3, 'bouclier': 3, 'bras_droit': 4, 'bras_gauche': 4, 'lierre_0': 5}


def animations(m):
    M, SC = ek.M, ek.SC

    def S(base, d):
        """Pose : base dont les os cites prennent les valeurs donnees (M additionne, S remplace)."""
        out = dict(base)
        out.update(d)
        return out
    L = 'linear'
    ALL = BRAS + JAMBES + ['corps', 'torse', 'tete', 'epee', 'bouclier', 'barbe', 'tabard']
    DOS = ('corps', 'torse', 'tete')

    def P(a, frames, channel='rotation', interp=None, bones=None):
        if channel == 'rotation':
            frames = [(f[0], {k: ((-v[0], v[1], v[2]) if k in DOS else v) for k, v in f[1].items()}) + tuple(f[2:]) for f in frames]
        return ek.key_poses(a, frames, channel, interp, bones)

    def soft(a, T, amp=1.0):
        """Lierre, barbe et pan du tabard : balancement continu, dephase."""
        ek.sway(a, LIERRE, T, 5 * amp, axis=0, phase_step=0.21)
        ek.sway(a, ['barbe_bout', 'tabard_bas'], T, 6 * amp, axis=0, phase_step=0.33)

    # garde : epee tenue basse, pointe vers le sol devant lui ; dalle au bras gauche, un peu avancee ; posture droite, raide
    garde = {'bras_droit': (16, 0, 4), 'avant_bras_droit': (30, 0, 0), 'epee': (-110, 0, 0), 'bras_gauche': (24, 0, -6),
             'avant_bras_gauche': (40, 0, 0), 'bouclier': (0, 20, 0), 'torse': (4, 0, 0), 'tete': (-4, 0, 0),
             'cuisse_droite': (-4, 0, 0), 'cuisse_gauche': (-4, 0, 0), 'jambe_droite': (4, 0, 0), 'jambe_gauche': (4, 0, 0)}

    # --- repos (3,6 s) : respiration de pierre, tourne lentement le heaume, la mousse suinte et oscille
    a = m.anim('repos', 3.6, 'loop')
    P(a, [(0, garde), (0.9, M(garde, {'tete': (-2, 18, 0), 'torse': (2, 4, 0)})),
          (1.8, M(garde, {'torse': (-1, 0, 0), 'bras_droit': (-3, 0, 0), 'bras_gauche': (-3, 0, 0), 'epee': (4, 0, 0)})),
          (2.7, M(garde, {'tete': (-6, -14, 0), 'torse': (3, -4, 0)})), (3.6, garde)], bones=ALL)
    P(a, [(0, {}), (1.8, {'torse': (0, 0.8, 0)}), (3.6, {})], 'position', bones=['torse'])
    soft(a, 3.6)
    ek.sway(a, CHAMPIS, 3.6, 3, axis=2, phase_step=0.19)

    # --- marche (1,6 s) : pas lourds de chevalier, bouclier en avant, epee qui balance un peu
    a = m.anim('marche', 1.6, 'loop')
    frames = []
    for i in range(9):
        s = math.sin(2 * math.pi * i / 8)
        c = math.cos(2 * math.pi * i / 8)
        frames.append((1.6 * i / 8, S(garde, {'cuisse_droite': (-26 * s, 0, 0), 'jambe_droite': (max(0, 30 * c) * (s > 0) + 4, 0, 0),
                                               'cuisse_gauche': (26 * s, 0, 0), 'jambe_gauche': (max(0, 30 * -c) * (s < 0) + 4, 0, 0),
                                               'bras_droit': (16 + 12 * s, 0, 4), 'epee': (-84, 0, 0), 'bras_gauche': (24 - 6 * s, 0, -6),
                                               'corps': (0, 0, 3 * s), 'torse': (6, 6 * s, 0), 'tete': (-6, -4 * s, 0)}), 'catmullrom'))
    P(a, frames, bones=ALL)
    P(a, [(1.6 * i / 8, {'corps': (0, -1.4 * abs(math.cos(2 * math.pi * i / 8)) + 0.5, 0)}, 'catmullrom') for i in range(9)], 'position',
      bones=['corps'])
    soft(a, 0.8, 1.4)
    ek.sway(a, CHAMPIS, 0.8, 4, axis=2, phase_step=0.19)

    # --- taille (1,3 s, frappe 0,62) : leve l'epee haut par-dessus le heaume en se cambrant, dalle ramenee contre lui, et
    #     l'abat de tout son poids ; la lame reste plantee un instant
    a = m.anim('taille', 1.3, 'once')
    leve = S(garde, {'bras_droit': (172, 0, -10), 'avant_bras_droit': (20, 0, 0), 'epee': (-50, 0, 0), 'torse': (-14, -18, 0), 'tete': (-8, 10, 0),
                     'bras_gauche': (40, 0, -16), 'avant_bras_gauche': (60, 0, 0), 'cuisse_gauche': (-22, 0, 0), 'jambe_gauche': (16, 0, 0)})
    abat = S(garde, {'bras_droit': (70, 0, 2), 'avant_bras_droit': (4, 0, 0), 'epee': (-120, 0, 0), 'torse': (32, 10, 0), 'tete': (-22, -6, 0),
                     'bras_gauche': (-10, 0, -22), 'avant_bras_gauche': (30, 0, 0), 'cuisse_droite': (-32, 0, 0), 'jambe_droite': (28, 0, 0)})
    P(a, [(0, garde), (0.42, leve), (0.52, M(leve, {'torse': (-4, -4, 0)})), (0.62, abat, L), (0.7, M(abat, {'torse': (4, 0, 0)})),
          (0.95, abat), (1.3, garde)], bones=ALL)
    P(a, [(0, {}), (0.42, {'corps': (0, 1.5, 1)}), (0.62, {'corps': (0, -3, -2)}, L), (0.95, {'corps': (0, -3, -2)}), (1.3, {})], 'position',
      bones=['corps'])
    soft(a, 1.3, 1.6)

    # --- rempart (2,0 s, frappe 1,45) : plante la dalle devant lui en s'accroupissant (il encaisse tout ce qui vient de face),
    #     puis se detend et charge d'un grand coup de bouclier
    a = m.anim('rempart', 2.0, 'once')
    mur = S(garde, {'bras_gauche': (50, -30, 0), 'avant_bras_gauche': (130, 0, 0), 'bouclier': (180, 90, 0), 'torse': (14, 18, 0),
                    'tete': (-14, -12, 0), 'bras_droit': (30, 0, 14), 'avant_bras_droit': (50, 0, 0), 'epee': (-84, 0, 0),
                    'cuisse_droite': (-34, 0, 0), 'jambe_droite': (38, 0, 0), 'cuisse_gauche': (-48, 0, 0), 'jambe_gauche': (40, 0, 0)})
    arme = S(mur, {'torse': (4, 34, 0), 'bras_gauche': (36, -10, 0), 'avant_bras_gauche': (140, 0, 0), 'cuisse_droite': (-14, 0, 0), 'jambe_droite': (20, 0, 0)})
    coup = S(garde, {'bras_gauche': (80, -24, 0), 'avant_bras_gauche': (100, 0, 0), 'bouclier': (180, 90, 0), 'torse': (24, -22, 0),
                     'tete': (-18, 10, 0), 'bras_droit': (-20, 0, 20), 'epee': (-60, 0, 0), 'cuisse_gauche': (-40, 0, 0), 'jambe_gauche': (24, 0, 0),
                     'cuisse_droite': (14, 0, 0), 'jambe_droite': (10, 0, 0)})
    tremble = [(0.55 + 0.12 * k, S(mur, {'torse': (14 + (2 if k % 2 else -2), 18, 0)})) for k in range(5)]
    P(a, [(0, garde), (0.3, mur, L), (0.42, S(mur, {'torse': (18, 18, 0)}))] + tremble +
      [(1.25, arme), (1.45, coup, L), (1.55, S(coup, {'torse': (28, -26, 0)})), (1.7, coup), (2.0, garde)], bones=ALL)
    P(a, [(0, {}), (0.3, {'corps': (0, -5, 0)}, L), (1.25, {'corps': (0, -4, 1)}), (1.45, {'corps': (0, -1, -6)}, L), (1.7, {'corps': (0, -1, -6)}),
          (2.0, {})], 'position', bones=['corps'])
    soft(a, 1.0, 1.5)

    # --- spores (1,7 s, frappe 0,85) : plante l'epee devant lui a deux mains, se cambre, les epaules gonflent et les
    #     champignons crachent leurs spores
    a = m.anim('spores', 1.7, 'once')
    plante = S(garde, {'bras_droit': (60, -20, -14), 'avant_bras_droit': (30, 0, 0), 'epee': (-190, 0, 0), 'bras_gauche': (50, 30, 10),
                       'avant_bras_gauche': (50, 0, 0), 'torse': (16, 0, 0), 'tete': (-10, 0, 0)})
    cambre = S(plante, {'torse': (-14, 0, 0), 'tete': (-24, 0, 0), 'bras_droit': (48, -20, -24), 'avant_bras_droit': (36, 0, 0), 'epee': (-160, 0, 0), 'bras_gauche': (36, 30, 20),
                        'cuisse_droite': (4, 0, 0), 'cuisse_gauche': (4, 0, 0)})
    P(a, [(0, garde), (0.35, plante, L), (0.45, S(plante, {'torse': (20, 0, 0)})), (0.75, cambre), (0.85, S(cambre, {'torse': (-20, 0, 0)}), L),
          (1.2, S(cambre, {'torse': (-10, 0, 0)})), (1.7, garde)], bones=ALL)
    P(a, [(0, {}), (0.35, {'corps': (0, -2, 0)}), (0.85, {'corps': (0, 1, 1)}), (1.7, {})], 'position', bones=['corps'])
    P(a, [(0, {c: SC(1) for c in CHAMPIS}), (0.6, {c: SC(1) for c in CHAMPIS}), (0.8, {c: SC(1.45) for c in CHAMPIS}),
          (0.88, {c: SC(0.85) for c in CHAMPIS}, L), (1.3, {c: SC(1) for c in CHAMPIS})], 'scale', bones=CHAMPIS)
    soft(a, 0.85, 1.6)

    # --- degats (0,5 s) : encaisse, recule d'un pas, le heaume part de cote
    a = m.anim('degats', 0.5, 'once')
    choc = M(garde, {'torse': (-10, 12, -5), 'tete': (-14, -16, 6), 'bras_gauche': (6, 0, -16), 'bras_droit': (4, 0, 14)})
    P(a, [(0, garde), (0.07, choc, L), (0.2, M(choc, {'torse': (3, -10, 6)})), (0.5, garde)], bones=ALL)
    P(a, [(0, {c: SC(1) for c in CHAMPIS}), (0.07, {c: SC(1.15) for c in CHAMPIS}, L), (0.3, {c: SC(1) for c in CHAMPIS})], 'scale', bones=CHAMPIS)

    # --- mort (2,2 s, figee) : tombe a genou, s'appuie sur l'epee comme sur son tombeau, puis bascule sur le cote
    a = m.anim('mort', 2.2, 'hold')
    genou = S(garde, {'cuisse_droite': (-86, 0, 0), 'jambe_droite': (86, 0, 0), 'cuisse_gauche': (-30, 0, -6), 'jambe_gauche': (100, 0, 0),
                      'torse': (18, 0, 6), 'tete': (14, 0, 8), 'bras_droit': (52, 0, 0), 'avant_bras_droit': (20, 0, 0), 'epee': (-170, 0, 0),
                      'bras_gauche': (-4, 0, -16), 'avant_bras_gauche': (20, 0, 0)})
    bascule = S(genou, {'corps': (78, 0, -12), 'torse': (6, 0, -4), 'tete': (-24, 18, 0), 'bras_droit': (150, 0, 16), 'avant_bras_droit': (-10, 0, 0),
                        'epee': (-40, 0, 0), 'bras_gauche': (120, 0, -36), 'avant_bras_gauche': (10, 0, 0), 'cuisse_droite': (-4, 0, 6),
                        'jambe_droite': (12, 0, 0), 'cuisse_gauche': (-10, 0, -8), 'jambe_gauche': (20, 0, 0)})
    P(a, [(0, garde), (0.5, genou), (0.65, S(genou, {'torse': (24, 0, 6)})), (1.15, genou), (1.6, bascule), (1.72, M(bascule, {'corps': (-5, 0, 0), 'tete': (8, 0, 0)})),
          (1.85, bascule), (2.2, bascule)], bones=ALL)
    P(a, [(0, {}), (0.5, {'corps': (0, -12, 0)}), (1.15, {'corps': (0, -12, 0)}), (1.6, {'corps': (0, -22, -8)}), (2.2, {'corps': (0, -22, -8)})],
      'position', bones=['corps'])
    P(a, [(0, {c: SC(1) for c in CHAMPIS}), (1.4, {c: SC(1) for c in CHAMPIS}), (2.2, {c: SC(0.6) for c in CHAMPIS})], 'scale', bones=CHAMPIS)
