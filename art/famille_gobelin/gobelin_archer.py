# -*- coding: utf-8 -*-
"""Gobelin archer : le guetteur de la tribu. Bonnet de cuir a longue plume, mantelet de plumes de corbeau, carquois dans
le dos, grand arc d'os et de bois, fleches a pointe de cristal turquoise (couleur d'effet : turquoise glacial).
Portee LONGUE : tir charge (jusqu'a 22 blocs), pluie de fleches sur une zone, saut en arriere + fleche entravante
(il garde ses distances : la fleche cloue la cible au sol)."""
import entity_kit as ek
from entity_kit import pal, border
from style import (CUIR, CUIR_SOMBRE, OS, BOIS, P_CUIR, P_OS, Mat, glow_mat, stitches, wraps)
import corps
from corps import P, M, SC

KEY = 'gobelin_archer'
TITLE = 'Gobelin archer'
CLS = 'GobelinArcher'
ENTITY_CLASS = 'GobelinArcherEntity'
VISIBLE_BOX = (1.0, 1.4, 0)
VIEW_SCALE = 6.0
SHEET_SCALE = 3.5
GIF_SCALE = 3.5
FRAPPES = {'tir': 0.7, 'pluie': 0.75, 'piege': 0.5}

P_CRISTAL = pal('#0a3a3c', '#11625e', '#1c8f86', '#35c4b4', '#7ae8dc', '#d0fff8')
CRISTAL = glow_mat(P_CRISTAL)
P_PLUME = pal('#0c0e14', '#141823', '#1c2232', '#262e44', '#344060', '#4a5a80')
PLUME = Mat(P_PLUME, level=0.5, noise=0.3, scale=(1, 3), grad=0.3, rim=0.2)
PLUME_CLAIRE = Mat(pal('#4a5260', '#6a7686', '#8e9cae', '#b8c4d4', '#dfe6ee'), level=0.6, noise=0.25, scale=(1, 3), grad=0.35, rim=0.2)
CORDE = Mat(pal('#8a8070', '#b0a690', '#d4cbb2'), level=0.6, noise=0.1, scale=1)

DRAW = 6.0          # recul de la corde quand l'arc est bande (px)
STRING = 10       # longueur d'une demi-corde (px)
ANG = 37            # angle des demi-cordes, arc bande (asin(DRAW / STRING))


def quills(f):
    """Plumes : rachis clair et barbes en chevrons."""
    if not f.side:
        return
    for x in range(f.w):
        for y in range(f.h):
            if (x + y) % 3 == 0:
                f.px(x, y, P_PLUME[4])


def tips(f):
    """Fleches dans le carquois : pointes de cristal qui depassent en haut."""
    if f.name == 'up':
        for x in range(f.w):
            for y in range(f.h):
                if (x + y) % 2 == 0:
                    f.px(x, y, P_CRISTAL[4], glow=True)


def build():
    rest = {'bras_gauche': (24, 0, -8), 'avant_bras_gauche': (20, 0, 0), 'bras_droit': (0, 0, 10), 'avant_bras_droit': (16, 0, 0),
            'torse': (-8, 0, 0), 'tete': (8, 0, 0)}
    m = corps.body(ek.Model(KEY, TITLE), rest=rest, ears=1.05)
    # bonnet de cuir et grande plume
    m.cube('tete', 'bonnet', (-6.5, 33, -9.5), (13, 3, 11), CUIR, inflate=0.2, deco={'sides': [stitches]})
    m.cube('tete', 'bonnet_bord', (-6.8, 32, -10.2), (14, 1, 12), CUIR_SOMBRE, inflate=-0.1)
    pl = m.bone('plume', (4, 35, -2), 'tete', rot=(-25, 0, -15))
    m.cube(pl, 'plume_tige', (3.5, 35, -1), (1, 1, 13), PLUME_CLAIRE)
    m.cube(pl, 'plume_barbe', (3.5, 33, 2), (1, 4, 10), PLUME_CLAIRE, inflate=-0.1)
    m.cube(pl, 'plume_bout', (3.5, 34, 11), (1, 2, 2), CRISTAL, inflate=-0.1)
    # mantelet de plumes sur les epaules
    m.cube('torse', 'mantelet', (-7.5, 22, -5.5), (15, 4, 11), PLUME, inflate=0.2, deco={'sides': [quills, ek.tatter(2, seed=1.3)]})
    for sx in (1, -1):
        m.cube('torse', f'epaulette_{"d" if sx > 0 else "g"}', (6 if sx > 0 else -10, 21, -4), (4, 5, 8), PLUME,
               deco={'sides': [quills, ek.tatter(2, seed=0.7 + sx)]}, share='epaulette', mirror=sx < 0)
    m.cube('torse', 'plastron', (-6.4, 16, -5), (13, 6, 1), CUIR_SOMBRE, deco={'*': [stitches]})
    # carquois en travers du dos
    cq = m.bone('carquois', (0, 20, 5), 'torse', rot=(10, 0, -28))
    m.cube(cq, 'carquois_tube', (-2, 12, 4.5), (4, 13, 4), CUIR, deco={'sides': [wraps]})
    m.cube(cq, 'carquois_fleches', (-1.5, 25, 5), (3, 3, 3), BOIS, deco={'*': [tips]})
    m.cube(cq, 'carquois_pointes', (-1, 28, 5.5), (2, 1, 2), CRISTAL, inflate=0.2)
    m.cube('bassin', 'ceinture', (-6.5, 13, -4.5), (13, 2, 9), CUIR_SOMBRE, inflate=0.1)
    m.cube('avant_bras_gauche', 'brassard', (-10, 11, -3), (4, 6, 4), CUIR, inflate=0.15, deco={'sides': [stitches]})

    # arc tenu dans la main gauche : il s'etend le long de Z de la main (vertical quand le bras se leve vers l'avant),
    # la corde est cote +Y (vers le coude), la fleche part vers -Y (dans l'axe du bras)
    x0 = -8.5
    arc = m.bone('arc', (-8, 8.5, -1), 'main_gauche')
    m.cube(arc, 'arc_poignee', (x0, 7.5, -2.5), (1, 2, 3), CUIR, inflate=0.2)
    m.cube(arc, 'arc_haut_1', (x0, 7.5, -7), (1, 2, 5), BOIS, inflate=-0.1, share='arc_bras_1')
    m.cube(arc, 'arc_haut_2', (x0, 8.5, -11), (1, 1, 4), OS, inflate=0.1, share='arc_bras_2')
    m.cube(arc, 'arc_haut_bout', (x0, 9.5, -12), (1, 1, 1), CRISTAL, inflate=0.15, share='arc_bout')
    m.cube(arc, 'arc_bas_1', (x0, 7.5, 0), (1, 2, 5), BOIS, inflate=-0.1, share='arc_bras_1')
    m.cube(arc, 'arc_bas_2', (x0, 8.5, 5), (1, 1, 4), OS, inflate=0.1, share='arc_bras_2')
    m.cube(arc, 'arc_bas_bout', (x0, 9.5, 9), (1, 1, 1), CRISTAL, inflate=0.15, share='arc_bout')
    ch = m.bone('corde_haut', (-8, 10, -11.5), arc)
    m.cube(ch, 'corde_haut_fil', (-8.5, 9.5, -11.5), (1, 1, STRING), CORDE, inflate=-0.35, share='corde')
    cb = m.bone('corde_bas', (-8, 10, 9.5), arc)
    m.cube(cb, 'corde_bas_fil', (-8.5, 9.5, 9.5 - STRING), (1, 1, STRING), CORDE, inflate=-0.35, share='corde')
    fl = m.bone('fleche', (-7.5, 10, -1), arc)
    m.cube(fl, 'fleche_hampe', (-8, -3, -1.5), (1, 13, 1), BOIS, inflate=-0.25)
    m.cube(fl, 'fleche_pointe', (-8, -5, -1.5), (1, 2, 1), CRISTAL, inflate=0.1)
    m.cube(fl, 'fleche_empennage', (-8, 7, -2.5), (1, 3, 3), PLUME, inflate=-0.25)
    return m


COLORS = {'racine': 0, 'bassin': 3, 'torse': 1, 'tete': 2, 'bras_droit': 4, 'bras_gauche': 4, 'jambe_droite': 6, 'jambe_gauche': 6,
          'arc': 7, 'carquois': 5}


def bande(k=1.0):
    """Corde tiree (k = 0 relachee, 1 bandee) : demi-cordes inclinees ; la fleche recule avec la corde (pose de position)."""
    return {'corde_haut': (-ANG * k, 0, 0), 'corde_bas': (ANG * k, 0, 0)}


def fleche_pos(k):
    return {'fleche': (0, DRAW * k, 0)}


def animations(m):
    L = 'linear'
    corps.repos(m, 2.0, extra={'torse': (2, 0, 0), 'arc': (4, 0, 0)}, extra_bones=['arc'])
    corps.course(m, 0.5, leg=34, lean=-12, bob=1.1, arms=False,
                 extra={'bras_gauche': (30, 0, -10), 'avant_bras_gauche': (10, 0, 0), 'bras_droit': (-30, 0, 12), 'avant_bras_droit': (20, 0, 0)})

    # vise droit devant : bras de l'arc tendu, main droite a la joue
    vise = {'torse': (6, 24, 0), 'tete': (-8, -20, 0), 'bras_gauche': (62, 20, 0), 'avant_bras_gauche': (-20, 0, 0),
            'bras_droit': (70, 40, 0), 'avant_bras_droit': (95, 0, 0), 'jambe_droite': (14, 0, 0), 'jambe_gauche': (-12, 0, 0),
            'oreille_droite': (0, 0, 10), 'oreille_gauche': (0, 0, -10)}
    tire = M(vise, {'bras_droit': (60, 70, 0), 'avant_bras_droit': (110, 0, 0), 'torse': (8, 30, 0)}, bande(1.0))
    lache = M(vise, {'bras_droit': (40, 90, 20), 'avant_bras_droit': (40, 0, 0), 'torse': (14, 22, 0), 'tete': (-14, -18, 0),
                     'machoire': (-14, 0, 0)})

    # --- tir (1,1 s, frappe 0,7) : leve l'arc, bande lentement (la pointe s'illumine), lache
    a = m.anim('tir', 1.1, 'once')
    P(a, [(0, {}), (0.3, vise), (0.62, tire), (0.69, tire, L), (0.72, lache, L), (0.85, lache), (1.1, {})])
    P(a, [(0, {}), (0.3, fleche_pos(0)), (0.62, fleche_pos(1)), (0.69, fleche_pos(1), L), (0.7, fleche_pos(0), L), (1.1, {})],
      'position', bones=['fleche'])
    P(a, [(0, {}), (0.69, {}), (0.7, {'fleche': SC(0.0)}, L), (0.95, {'fleche': SC(0.0)}), (1.05, {}), (1.1, {})], 'scale', bones=['fleche'])

    # --- pluie (1,6 s, frappe 0,75) : vise vers le ciel, lache, garde la pose pendant que les fleches retombent
    a = m.anim('pluie', 1.6, 'once')
    ciel = M(vise, {'torse': (28, 24, 0), 'tete': (-30, -20, 0), 'bras_gauche': (110, 20, 0), 'bras_droit': (118, 40, 0),
                    'jambe_droite': (24, 0, 0), 'jambe_gauche': (-20, 0, 0), 'tibia_gauche': (-10, 0, 0)})
    ciel_tire = M(ciel, {'bras_droit': (108, 70, 0), 'avant_bras_droit': (110, 0, 0)}, bande(1.0))
    ciel_lache = M(ciel, {'bras_droit': (90, 90, 20), 'avant_bras_droit': (40, 0, 0), 'machoire': (-16, 0, 0)})
    P(a, [(0, {}), (0.35, ciel), (0.68, ciel_tire), (0.74, ciel_tire, L), (0.77, ciel_lache, L), (1.2, ciel_lache), (1.6, {})])
    P(a, [(0, {}), (0.35, fleche_pos(0)), (0.68, fleche_pos(1)), (0.74, fleche_pos(1), L), (0.75, fleche_pos(0), L), (1.6, {})],
      'position', bones=['fleche'])
    P(a, [(0, {}), (0.74, {}), (0.75, {'fleche': SC(0.0)}, L), (1.4, {'fleche': SC(0.0)}), (1.5, {}), (1.6, {})], 'scale', bones=['fleche'])

    # --- piege (1,3 s, frappe 0,5) : s'accroupit, bondit en arriere jambes repliees, tire en plein vol, se recoit
    a = m.anim('piege', 1.3, 'once')
    accroupi = M(ek.crouch(4.0, 4), {'torse': (-24, 0, 0), 'tete': (18, 0, 0), 'bras_gauche': (20, 0, -20), 'bras_droit': (-20, 0, 20)})
    saut = M(vise, {'racine': (18, 0, 0), 'jambe_droite': (70, 0, 0), 'jambe_gauche': (50, 0, 0), 'tibia_droit': (-90, 0, 0),
                    'tibia_gauche': (-80, 0, 0), 'pagne': (40, 0, 0), 'oreille_droite': (0, 30, -20), 'oreille_gauche': (0, -30, 20)})
    saut_tire = M(saut, {'bras_droit': (60, 70, 0), 'avant_bras_droit': (110, 0, 0)}, bande(1.0))
    saut_lache = M(saut, {'bras_droit': (40, 90, 20), 'avant_bras_droit': (40, 0, 0), 'machoire': (-16, 0, 0)})
    recu = M(ek.crouch(4.5, 5), {'torse': (-20, 10, 0), 'tete': (14, -8, 0), 'bras_gauche': (40, 10, -10), 'bras_droit': (10, 40, 20)})
    P(a, [(0, {}), (0.1, accroupi), (0.2, saut, L), (0.45, saut_tire), (0.5, saut_lache, L), (0.6, recu), (0.85, recu), (1.3, {})])
    P(a, [(0, {}), (0.1, {'bassin': (0, -4, 0)}), (0.2, {'bassin': (0, 1, 0)}, L), (0.5, {'bassin': (0, 2, 0)}), (0.6, {'bassin': (0, -4.5, 0)}, L),
          (0.85, {'bassin': (0, -4.5, 0)}), (1.3, {})], 'position', bones=['bassin'])
    P(a, [(0, {}), (0.2, fleche_pos(0)), (0.45, fleche_pos(1)), (0.49, fleche_pos(1), L), (0.5, fleche_pos(0), L), (1.3, {})],
      'position', bones=['fleche'])
    P(a, [(0, {}), (0.49, {}), (0.5, {'fleche': SC(0.0)}, L), (1.1, {'fleche': SC(0.0)}), (1.2, {}), (1.3, {})], 'scale', bones=['fleche'])

    corps.degats(m, 0.4)
    corps.mort(m, 1.5, drop={'arc': (40, 0, 30)})


NOMS = ('Gobelin archer', 'Goblin Archer')
SONS = {
    'bander': (1, "Un arc se bande", 'Bow draws'),
    'tir': (2, 'Une flèche siffle', 'Arrow whistles'),
    'impact': (2, 'Une flèche se plante', 'Arrow hits'),
    'pluie': (1, 'Des flèches pleuvent', 'Arrows rain down'),
    'saut': (1, 'Le gobelin archer bondit', 'Goblin Archer leaps'),
    'entrave': (1, 'Une flèche entrave', 'Snare arrow binds'),
    'cri': (2, 'Le gobelin archer est blessé', 'Goblin Archer hurts'),
    'mort': (1, 'Le gobelin archer meurt', 'Goblin Archer dies'),
    'ambiance': (2, 'Le gobelin archer ricane', 'Goblin Archer snickers'),
}
