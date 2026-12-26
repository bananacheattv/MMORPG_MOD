# -*- coding: utf-8 -*-
"""Gobelin artificier : le fou des explosifs. Lunettes de soudeur aux verres verts, tablier de cuir roussi, bandouliere
de bombes, tonnelet de poudre sur le dos, oreilles brulees ; une bombe allumee dans la main droite, une fiole
alchimique verte dans la gauche (couleur d'effet : vert alchimique, explosions de feu).
Portee MOYENNE, ZONES : bombe lancee en cloche (grosse explosion), grappe qui se divise en quatre bombettes,
fiole qui eclate en nuage de gaz corrosif."""
import entity_kit as ek
from entity_kit import pal, border
from style import (CUIR, CUIR_SOMBRE, FER, BOIS, P_CUIR, P_FER, Mat, glow_mat, stitches, wraps)
import corps
from corps import P, M, SC

KEY = 'gobelin_artificier'
TITLE = 'Gobelin artificier'
CLS = 'GobelinArtificier'
ENTITY_CLASS = 'GobelinArtificierEntity'
VISIBLE_BOX = (1.0, 1.4, 0)
VIEW_SCALE = 6.0
SHEET_SCALE = 3.5
GIF_SCALE = 3.5
FRAPPES = {'bombe': 0.6, 'grappe': 0.8, 'fiole': 0.45}

P_ALCHI = pal('#1e4a08', '#2e7410', '#4aa81c', '#7ee03a', '#b8ff7a', '#eaffd0')
ALCHI = glow_mat(P_ALCHI)
P_MECHE = pal('#7a2a06', '#c24a0a', '#ff8a1a', '#ffc04a', '#fff0b0')
MECHE = glow_mat(P_MECHE)
P_BOMBE = pal('#0e0e10', '#18181c', '#232328', '#303038', '#44444e')
BOMBE = Mat(P_BOMBE, level=0.45, noise=0.2, scale=2, grad=0.3, rim=0.35)
CUIR_ROUSSI = Mat(pal('#1a100a', '#26170e', '#352014', '#46301c', '#583c24'), level=0.45, noise=0.35, scale=(3, 2), grad=0.15)


def lens(f):
    """Verres des lunettes : vert lumineux avec reflet."""
    if f.name != 'north':
        return
    for x in range(f.w):
        for y in range(f.h):
            f.px(x, y, P_ALCHI[5] if (x == 0 and y == 0) else P_ALCHI[3], glow=True)


def rivets(f):
    if not f.side:
        return
    for x in range(0, f.w, 2):
        f.px(x, 0, P_FER[4])


def bomb(m, bone, name, c, s=4, fuse=True, share=None):
    """Bombe ronde (cube arrondi par un anneau) avec meche allumee ; c = coin bas."""
    x, y, z = c
    m.cube(bone, f'{name}_corps', (x, y, z), (s, s, s), BOMBE, inflate=0.1, share=share and f'{share}_corps')
    m.cube(bone, f'{name}_anneau', (x + s / 2 - 1, y + s, z + s / 2 - 1), (2, 1, 2), FER, share=share and f'{share}_anneau')
    if fuse:
        m.cube(bone, f'{name}_meche', (x + s / 2 - 0.5, y + s + 1, z + s / 2 - 0.5), (1, 1, 1), MECHE, inflate=0.1, share=share and f'{share}_meche')


def build():
    rest = {'bras_droit': (10, 0, 12), 'avant_bras_droit': (40, 0, 0), 'bras_gauche': (6, 0, -10), 'avant_bras_gauche': (36, 0, 0),
            'oreille_droite': (0, 0, -6), 'oreille_gauche': (0, 0, 6)}
    m = corps.body(ek.Model(KEY, TITLE), rest=rest, ears=0.9)
    # lunettes de soudeur
    m.cube('tete', 'lunettes_sangle', (-6.5, 30, -9.5), (13, 2, 11), CUIR_SOMBRE, inflate=0.2)
    for sx in (1, -1):
        m.cube('tete', f'lunette_{"d" if sx > 0 else "g"}', (1 if sx > 0 else -5, 29.5, -10.8), (4, 3, 2), FER, inflate=0.1,
               deco={'north': [lens]}, share='lunette', mirror=sx < 0)
    m.cube('tete', 'meche_cheveux', (-2, 36, -6), (4, 2, 6), CUIR_ROUSSI)
    # tablier roussi, bandouliere de bombes
    m.cube('torse', 'tablier', (-6.3, 13, -5.2), (12, 12, 1), CUIR_ROUSSI, deco={'*': [stitches, border((20, 12, 8), 'b')]})
    m.cube('bassin', 'tablier_bas', (-5, 5, -5.4), (10, 8, 1), CUIR_ROUSSI, deco={'sides': [ek.tatter(2, seed=4.4)]})
    bd = m.bone('bandouliere', (0, 20, 0), 'torse', rot=(0, 0, -35))
    m.cube(bd, 'bandouliere_sangle', (-1.5, 12, -5.8), (3, 16, 1), CUIR, deco={'*': [rivets]})
    for i, yy in enumerate((14, 19, 24)):
        bomb(m, bd, f'bandouliere_bombe_{i}', (-1.5, yy, -8.5), s=3, fuse=False, share='bombette')
    # tonnelet de poudre sur le dos, meche qui fume
    tn = m.bone('tonnelet', (0, 20, 5), 'torse', rot=(0, 0, 90))
    m.cube(tn, 'tonnelet_corps', (-4, 16, 4.5), (8, 7, 7), BOIS, deco={'sides': [wraps]})
    m.cube(tn, 'tonnelet_cercle_a', (-4.5, 16.5, 4), (1, 6, 8), FER, inflate=0.1, share='cercle')
    m.cube(tn, 'tonnelet_cercle_b', (3.5, 16.5, 4), (1, 6, 8), FER, inflate=0.1, share='cercle')
    m.cube(tn, 'tonnelet_meche', (-0.5, 23, 7.5), (1, 3, 1), MECHE)
    m.cube('bassin', 'ceinture', (-6.5, 13, -4.5), (13, 2, 9), CUIR_SOMBRE, inflate=0.1)
    # bombe dans la main droite, fiole dans la gauche
    bm = m.bone('bombe_main', (8, 7, -1), 'main_droite')
    bomb(m, bm, 'bombe_main', (6, 2.5, -6), s=4)
    fl = m.bone('fiole', (-8, 7, -1), 'main_gauche')
    m.cube(fl, 'fiole_verre', (-9.5, 3.5, -2.5), (3, 4, 3), ALCHI, inflate=0.05)
    m.cube(fl, 'fiole_col', (-8.5, 7.5, -1.5), (1, 2, 1), ALCHI)
    m.cube(fl, 'fiole_bouchon', (-9, 9.5, -2), (2, 1, 2), CUIR)
    return m


COLORS = {'racine': 0, 'bassin': 3, 'torse': 1, 'tete': 2, 'bras_droit': 4, 'bras_gauche': 4, 'jambe_droite': 6, 'jambe_gauche': 6,
          'bombe_main': 7, 'fiole': 7}


def hide(bone, t_hide, t_back, length):
    """Cle d'echelle : l'objet disparait au lancer et revient (nouvel objet pris a la ceinture)."""
    return [(0, {}), (t_hide - 0.01, {}), (t_hide, {bone: SC(0.0)}, 'linear'), (t_back, {bone: SC(0.0)}), (t_back + 0.12, {}), (length, {})]


def animations(m):
    L = 'linear'
    corps.repos(m, 2.0, extra={'torse': (2, 0, 0), 'bombe_main': (0, 20, 0), 'fiole': (8, 0, 0)}, extra_bones=['bombe_main', 'fiole'])
    corps.course(m, 0.5, leg=34, lean=-12, bob=1.2, arms=False,
                 extra={'bras_droit': (-30, 0, 12), 'avant_bras_droit': (30, 0, 0), 'bras_gauche': (30, 0, -12), 'avant_bras_gauche': (20, 0, 0)})

    # --- bombe (1,2 s, frappe 0,6) : se baisse, balance le bras en arriere, lance par en dessous en cloche
    a = m.anim('bombe', 1.2, 'once')
    arme = M(ek.crouch(3.0, 3), {'torse': (-20, 20, 0), 'tete': (14, -16, 0), 'bras_droit': (-70, 0, 10), 'avant_bras_droit': (-20, 0, 0),
                                'bras_gauche': (40, 0, -20), 'machoire': (-10, 0, 0)})
    lance = {'torse': (10, -14, 0), 'tete': (-8, 10, 0), 'bras_droit': (120, 0, 0), 'avant_bras_droit': (-20, 0, 0), 'bras_gauche': (-30, 0, -20),
             'machoire': (-22, 0, 0), 'jambe_droite': (-16, 0, 0), 'jambe_gauche': (16, 0, 0), 'oreille_droite': (0, 0, 14), 'oreille_gauche': (0, 0, -14)}
    P(a, [(0, {}), (0.4, arme), (0.52, arme, L), (0.6, lance, L), (0.8, lance), (1.2, {})])
    P(a, [(0, {}), (0.4, {'bassin': (0, -3, 0)}), (0.52, {'bassin': (0, -3, 0)}), (0.6, {'bassin': (0, 0.5, 0)}, L), (1.2, {})], 'position', bones=['bassin'])
    P(a, hide('bombe_main', 0.6, 0.95, 1.2), 'scale', bones=['bombe_main'])

    # --- grappe (1,5 s, frappe 0,8) : leve le paquet de bombes a deux mains, tourne sur lui-meme, lance par-dessus la tete
    a = m.anim('grappe', 1.5, 'once')
    haut = {'torse': (16, 0, 0), 'tete': (-14, 0, 0), 'bras_droit': (165, 0, 10), 'avant_bras_droit': (-10, 0, 0), 'bras_gauche': (165, 0, -10),
            'avant_bras_gauche': (-10, 0, 0), 'machoire': (-14, 0, 0), 'bombe_main': (0, 0, 0)}
    tourne = M(haut, {'torse': (0, 60, 0), 'tete': (0, -30, 0), 'racine': (0, 120, 0)})
    tourne2 = M(haut, {'torse': (0, -40, 0), 'racine': (0, 300, 0)})
    hurle = {'torse': (-24, 0, 0), 'tete': (10, 0, 0), 'bras_droit': (60, 0, 10), 'avant_bras_droit': (-10, 0, 0), 'bras_gauche': (60, 0, -10),
             'avant_bras_gauche': (-10, 0, 0), 'machoire': (-26, 0, 0), 'jambe_droite': (-20, 0, 0), 'jambe_gauche': (20, 0, 0), 'racine': (0, 360, 0)}
    P(a, [(0, {}), (0.3, haut), (0.5, tourne), (0.7, tourne2), (0.8, hurle, L), (1.05, hurle), (1.5, {'racine': (0, 360, 0)})])
    P(a, hide('bombe_main', 0.8, 1.25, 1.5), 'scale', bones=['bombe_main'])

    # --- fiole (0,9 s, frappe 0,45) : petit coup de poignet de la main gauche, la fiole part en tournoyant
    a = m.anim('fiole', 0.9, 'once')
    prepare = {'torse': (0, 20, 0), 'tete': (-4, -16, 0), 'bras_gauche': (40, 30, -60), 'avant_bras_gauche': (60, 0, 0), 'fiole': (40, 0, 0),
               'machoire': (-8, 0, 0)}
    flick = {'torse': (-6, -16, 0), 'tete': (2, 10, 0), 'bras_gauche': (100, -20, 0), 'avant_bras_gauche': (-10, 0, 0), 'fiole': (-40, 0, 0),
             'machoire': (-18, 0, 0)}
    P(a, [(0, {}), (0.3, prepare), (0.38, prepare, L), (0.45, flick, L), (0.6, flick), (0.9, {})])
    P(a, hide('fiole', 0.45, 0.7, 0.9), 'scale', bones=['fiole'])

    corps.degats(m, 0.4)
    corps.mort(m, 1.5, drop={'bombe_main': (60, 0, 0), 'fiole': (-40, 0, 30)})


NOMS = ('Gobelin artificier', 'Goblin Bomber')
SONS = {
    'meche': (1, 'Une mèche grésille', 'Fuse hisses'),
    'lancer': (2, 'Une bombe est lancée', 'Bomb thrown'),
    'explosion': (2, 'Une bombe explose', 'Bomb explodes'),
    'petard': (2, 'Une bombette éclate', 'Bomblet pops'),
    'fiole': (1, 'Une fiole se brise', 'Flask shatters'),
    'gaz': (1, 'Un gaz corrosif siffle', 'Corrosive gas hisses'),
    'cri': (2, "Le gobelin artificier est blessé", 'Goblin Bomber hurts'),
    'mort': (1, "Le gobelin artificier meurt", 'Goblin Bomber dies'),
    'ambiance': (2, "Le gobelin artificier ricane", 'Goblin Bomber cackles'),
}
