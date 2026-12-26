# -*- coding: utf-8 -*-
"""Chef de guerre gobelin (BOSS de la famille) : le plus grand et le plus vieux de la tribu. Couronne de fer a pointes
d'os sur un casque a cornes, cicatrice et peintures de guerre, deux enormes epaulieres a pointes (crane sur la gauche),
plastron de plaques rivetees, cape de guerre dechiree, etendard de la tribu dans le dos ; grande hache de guerre a
double lame fendue de runes de feu (couleur d'effet : rouge furie), cor de guerre en corne dans la main gauche.
Attaques : hache (balayage large au contact), fracas (la hache fend le sol : ligne d'eruptions de feu), charge
(ruee epaule en avant), cor (appelle les renforts de la tribu), bombardement (l'artillerie de la tribu pilonne des
cercles annonces), bond (saut ecrasant, anneau de feu)."""
import entity_kit as ek
from entity_kit import pal, Mat, stamp, border, rivets
from style import (PEAU, CUIR, CUIR_SOMBRE, FER, FER_ROUILLE, OS, BOIS, TISSU, P_FER, P_CUIR, P_OS, P_TISSU, ROUGE_GUERRE,
                   glow_mat, stitches, wraps, teeth_band)
import corps
from corps import P, M, SC

KEY = 'gobelin_chef_de_guerre'
TITLE = 'Chef de guerre gobelin'
CLS = 'GobelinChefDeGuerre'
ENTITY_CLASS = 'GobelinChefDeGuerreEntity'
VISIBLE_BOX = (1.6, 2.5, 0)
VIEW_SCALE = 5.0
SHEET_SCALE = 3.0
GIF_SCALE = 3.0
FRAPPES = {'eveil': 1.6, 'hache': 0.6, 'fracas': 0.85, 'charge': 0.45, 'cor': 0.9, 'bombardement': 0.95, 'bond': 0.95}

P_FURIE = pal('#4a0806', '#7d100a', '#b81e10', '#ee3a1a', '#ff7a3a', '#ffc08a')
FURIE = glow_mat(P_FURIE)
P_ACIER = pal('#1c1d22', '#2a2c33', '#3b3e47', '#50545e', '#6c717c', '#9095a0')
ACIER = Mat(P_ACIER, level=0.5, noise=0.22, scale=3, rim=0.3, decos=[ek.scratches(2, P_ACIER[5])])
P_OR = pal('#4a3008', '#6e4a0e', '#946816', '#bc8c22', '#e0b444', '#f6dc8a')
OR = Mat(P_OR, level=0.55, noise=0.2, scale=2, grad=0.3, rim=0.3)
CAPE = Mat(P_TISSU, level=0.42, noise=0.3, scale=(1.5, 3), grad=0.2)


def runes(f):
    """Runes de feu gravees sur le fer de la hache."""
    if not f.side or f.w < 3:
        return
    for y in range(1, f.h - 1, 3):
        x = (y * 3 + 1) % max(1, f.w - 2) + 1
        f.px(x, y, P_FURIE[4], glow=True)
        f.px(x, y + 1, P_FURIE[3], glow=True)
        if x + 1 < f.w:
            f.px(x + 1, y + 1, P_FURIE[3], glow=True)


def edge(f):
    """Fil de la lame : liseré clair."""
    if f.side:
        for y in range(f.h):
            f.px(0, y, P_ACIER[5])


def skull(f):
    """Crane d'os peint sur l'epauliere et l'etendard."""
    if f.name not in ('north', 'south', 'west', 'east') or f.w < 5 or f.h < 4:
        return
    stamp(['.ooo.', 'oKoKo', 'ooooo', '.o.o.'], {'o': P_OS[3], 'K': (20, 14, 12)})(f)


def banner_emblem(f):
    if f.name != 'south' and f.name != 'north':
        return
    stamp(['..ooo..', '.ooooo.', '.oKoKo.', '.ooooo.', '..o.o..', '.......', 'o.....o', '.o...o.', '..o.o..', '...o...', '..o.o..',
           '.o...o.'], {'o': P_OS[3], 'K': (30, 10, 8)}, ay='t', dy=2)(f)


def scar(f):
    if f.name != 'north':
        return
    for i in range(5):
        f.px(2 + i // 2, 1 + i, (60, 30, 24))


def build():
    rest = {'avant_bras_droit': (40, 0, 0), 'main_droite': (0, 0, 0), 'bras_droit': (10, 0, 12), 'bras_gauche': (14, 0, -12),
            'avant_bras_gauche': (44, 0, 0), 'oreille_droite': (0, 0, -6), 'oreille_gauche': (0, 0, 6)}
    m = corps.body(ek.Model(KEY, TITLE), rest=rest, ears=1.1, hunch=-8)
    # casque a cornes et couronne de fer a pointes d'os
    m.cube('tete', 'casque', (-6.5, 33, -9.5), (13, 4, 11), ACIER, inflate=0.25,
           deco={'sides': [rivets(P_ACIER[5], P_ACIER[0], every=3, rows=('b',))]})
    m.cube('tete', 'couronne', (-7, 36.5, -10), (14, 2, 12), OR, deco={'sides': [rivets(P_OR[5], P_OR[1], every=2, rows=('t',))]})
    for i, (x, z) in enumerate(((-6, -9.5), (-2.5, -10.2), (1.5, -10.2), (5, -9.5), (-6, 0), (5, 0))):
        m.cube('tete', f'couronne_pointe_{i}', (x, 38.5, z), (1, 3 if i in (1, 2) else 2, 1), OS, share='couronne_pointe' if i not in (1, 2) else 'couronne_pointe_h')
    m.cube('tete', 'nasal', (-1, 29, -10.8), (2, 5, 1), ACIER)
    m.cube('tete', 'cicatrice', (1, 27, -9.2), (5, 6, 1), PEAU, inflate=-0.45, deco={'north': [scar]})
    for sx, side in ((1, 'd'), (-1, 'g')):
        b = m.bone(f'corne_{side}', (6 * sx, 35, -4), 'tete', rot=(0, 0, -45 * sx))
        m.cube(b, f'corne_{side}_base', (6 * sx - 1 + (0 if sx > 0 else -3), 34, -5.5), (4, 4, 4), OS, share='corne_base')
        m.cube(b, f'corne_{side}_milieu', (6 * sx + (3 if sx > 0 else -6), 35, -5), (3, 5, 3), OS, share='corne_milieu')
        m.cube(b, f'corne_{side}_pointe', (6 * sx + (4 if sx > 0 else -6), 40, -4.5), (2, 4, 2), OS, share='corne_pointe')
    # plastron de plaques, collier de crocs, ceinture a boucle d'or
    m.cube('torse', 'plastron', (-6.6, 15, -5.4), (13, 10, 2), ACIER, inflate=0.1,
           deco={'sides': [rivets(P_ACIER[5], P_ACIER[0], every=3)], 'north': [ek.stamp(['k...k', '.k.k.', '..k..'], {'k': ROUGE_GUERRE}, dy=1)]})
    m.cube('torse', 'dos', (-6.6, 15, 3.4), (13, 10, 2), FER_ROUILLE, inflate=0.1)
    m.cube('torse', 'collier', (-5.5, 23.5, -6.2), (11, 3, 1), CUIR_SOMBRE, deco={'north': [teeth_band]})
    m.cube('bassin', 'ceinture', (-6.5, 12.5, -4.6), (13, 3, 9), CUIR_SOMBRE, inflate=0.15)
    m.cube('bassin', 'boucle', (-2, 12, -5.6), (4, 4, 1), OR, deco={'north': [stamp(['k..k', '.kk.', 'k..k'], {'k': (60, 40, 10)})]})
    m.cube('bassin', 'tassette_d', (2, 7, -5), (5, 6, 1), ACIER, deco={'sides': [rivets(P_ACIER[5], P_ACIER[0], rows=('t',))]}, share='tassette')
    m.cube('bassin', 'tassette_g', (-7, 7, -5), (5, 6, 1), ACIER, share='tassette', mirror=True)
    # epaulieres a pointes (crane peint a gauche)
    for sx, side, bras in ((1, 'd', 'bras_droit'), (-1, 'g', 'bras_gauche')):
        x0 = 4.5 if sx > 0 else -11.5
        m.cube(bras, f'epauliere_{side}', (x0, 21.5, -4.5), (7, 5, 8), ACIER, inflate=0.3,
               deco={'sides': [rivets(P_ACIER[5], P_ACIER[0], rows=('b',))], 'up': [skull] if sx < 0 else []})
        m.cube(bras, f'epauliere_{side}_bord', (x0 + (0 if sx > 0 else 0), 20.5, -4.5), (7, 1, 8), OR, inflate=0.3)
        for i, z in enumerate((-3.5, -0.5, 2.5)):
            m.cube(bras, f'epauliere_{side}_pointe_{i}', (x0 + 3 + sx * 1, 26.8, z), (1, 3, 1), OS, share='epauliere_pointe')
        m.cube(f'avant_bras_{"droit" if sx > 0 else "gauche"}', f'brassard_{side}', (5.5 if sx > 0 else -10.5, 11.5, -3.5), (5, 5, 5), ACIER,
               inflate=0.1, deco={'sides': [rivets(P_ACIER[5], P_ACIER[0], rows=('t', 'b'))]}, share='brassard', mirror=sx < 0)
    # cape de guerre dechiree
    cp = m.bone('cape', (0, 24.5, 5), 'torse')
    m.cube(cp, 'cape_tissu', (-6, 6, 5.2), (12, 18, 1), CAPE, deco={'sides': [border(P_TISSU[0], 'b'), ek.tatter(3, seed=2.2, holes=0.04)]})
    # etendard de la tribu dans le dos
    et = m.bone('etendard', (3, 22, 6), 'torse', rot=(-8, 0, 0))
    m.cube(et, 'etendard_hampe', (2.5, 14, 6.4), (1, 34, 1), BOIS, inflate=0.2)
    m.cube(et, 'etendard_pointe', (2.5, 48, 6.4), (1, 3, 1), OS)
    m.cube(et, 'etendard_barre', (-4, 45, 6.4), (8, 1, 1), BOIS)
    dr = m.bone('drapeau', (0, 45, 6.9), et)
    m.cube(dr, 'drapeau_tissu', (-4, 31, 6.9), (7, 14, 1), TISSU, inflate=-0.3,
           deco={'sides': [banner_emblem, border(P_TISSU[0], 'lr'), ek.tatter(3, seed=5.1)]})
    # cor de guerre (corne) dans la main gauche
    cr = m.bone('cor', (-8, 8.5, -1), 'main_gauche', rot=(-20, 0, 0))
    m.cube(cr, 'cor_embout', (-9, 7.5, 1), (2, 2, 2), OR)
    m.cube(cr, 'cor_corps', (-9.5, 7, -4), (3, 3, 5), OS, deco={'sides': [border(P_OS[0], 'lr')]})
    m.cube(cr, 'cor_bague', (-10, 6.5, -5), (4, 4, 1), OR)
    m.cube(cr, 'cor_pavillon', (-10.5, 6, -9), (5, 5, 4), OS, deco={'north': [stamp(['.kkk.', 'kkkkk', 'kkkkk', 'kkkkk', '.kkk.'], {'k': (40, 30, 20)})]})
    # grande hache de guerre a double lame, runes de feu
    hx = m.bone('hache', (8, 8.5, -1), 'main_droite', rot=(30, 0, 0))
    m.cube(hx, 'manche', (7, 7.5, -26), (2, 2, 32), BOIS, deco={'sides': [wraps]})
    m.cube(hx, 'pommeau', (6.5, 7, 6), (3, 3, 2), OR)
    m.cube(hx, 'cercle_haut', (6.5, 7, -24), (3, 3, 2), OR)
    m.cube(hx, 'douille', (6, 6.5, -29), (4, 4, 5), ACIER, deco={'sides': [rivets(P_ACIER[5], P_ACIER[0], every=2, rows=('t',))]})
    for sy, part in ((1, 'haut'), (-1, 'bas')):
        y0 = 10.5 if sy > 0 else -1.5
        m.cube(hx, f'lame_{part}_talon', (7, y0 if sy > 0 else y0 + 4, -28.5), (2, 4, 4), ACIER, deco={'*': [runes]}, share='lame_talon')
        m.cube(hx, f'lame_{part}', (7.2, y0 + (4 if sy > 0 else -2), -31), (1, 6, 9), ACIER, inflate=0.2, deco={'*': [runes, edge]}, share='lame')
        m.cube(hx, f'lame_{part}_fil', (7.2, y0 + (10 if sy > 0 else -4), -32), (1, 2, 11), ACIER, inflate=0.15, deco={'*': [edge]}, share='lame_fil')
    m.cube(hx, 'rune_coeur', (6.5, 7, -28.6), (3, 3, 1), FURIE, inflate=0.1)
    m.cube(hx, 'pique', (7.5, 8, -34), (1, 1, 5), ACIER)
    return m


COLORS = {'racine': 0, 'bassin': 3, 'torse': 1, 'tete': 2, 'bras_droit': 4, 'bras_gauche': 4, 'jambe_droite': 6, 'jambe_gauche': 6,
          'hache': 7, 'cor': 7, 'etendard': 5, 'cape': 5}


def animations(m):
    L = 'linear'
    corps.repos(m, 3.0, extra={'hache': (4, 0, 0), 'cape': (4, 0, 0), 'drapeau': (0, 8, 0), 'torse': (2, 0, 0)},
                extra_bones=['hache', 'cape', 'drapeau'])
    corps.course(m, 0.7, leg=28, arm=18, lean=-10, extra={'bras_droit': (10, 0, 0), 'cape': (24, 0, 0), 'drapeau': (0, 14, 0)})

    # --- eveil (2,6 s, frappe 1,6) : genou a terre tete basse, se releve, hache levee a deux mains, l'abat dans le sol et rugit
    a = m.anim('eveil', 2.6, 'once')
    genou = M(ek.crouch(5.0, 4), {'torse': (34, 0, 0), 'tete': (26, 0, 0), 'bras_droit': (-30, 0, 10), 'bras_gauche': (-20, 0, -14),
                                 'oreille_droite': (0, 0, -24), 'oreille_gauche': (0, 0, 24), 'cape': (-20, 0, 0)})
    leve = {'torse': (12, 0, 0), 'tete': (-16, 0, 0), 'bras_droit': (160, 0, 0), 'avant_bras_droit': (-30, 0, 0), 'hache': (-20, 0, 0),
            'bras_gauche': (140, 0, 20), 'avant_bras_gauche': (-30, 0, 0), 'machoire': (-14, 0, 0), 'cape': (10, 0, 0)}
    abat = {'torse': (-30, 0, 0), 'tete': (18, 0, 0), 'bras_droit': (20, 0, 0), 'avant_bras_droit': (-40, 0, 0), 'hache': (24, 0, 0),
            'bras_gauche': (10, 0, 10), 'avant_bras_gauche': (-30, 0, 0), 'machoire': (-24, 0, 0), 'jambe_droite': (24, 0, 0),
            'jambe_gauche': (-18, 0, 0), 'tibia_droit': (-24, 0, 0), 'cape': (-26, 0, 0), 'oreille_droite': (0, 0, -16), 'oreille_gauche': (0, 0, 16)}
    cri = {'torse': (16, 0, 0), 'tete': (-28, 0, 0), 'machoire': (-34, 0, 0), 'bras_droit': (30, 0, 50), 'avant_bras_droit': (-30, 0, 0),
           'bras_gauche': (30, 0, -70), 'avant_bras_gauche': (-40, 0, 0), 'oreille_droite': (0, 0, 24), 'oreille_gauche': (0, 0, -24),
           'cape': (16, 0, 0), 'drapeau': (0, 20, 0)}
    P(a, [(0, genou), (0.5, genou), (1.0, leve), (1.45, M(leve, {'torse': (4, 0, 0)}), L), (1.6, abat, L), (1.75, abat), (2.0, cri),
          (2.25, M(cri, {'tete': (-4, 0, 0)})), (2.6, {})])
    P(a, [(0, {'bassin': (0, -5, 0)}), (0.5, {'bassin': (0, -5, 0)}), (1.0, {'bassin': (0, 0.8, 0)}), (1.6, {'bassin': (0, -2.4, -1.5)}, L),
          (1.75, {'bassin': (0, -2.4, -1.5)}), (2.0, {}), (2.6, {})], 'position', bones=['bassin'])

    # --- hache (1,3 s, frappe 0,6) : arme la hache loin sur le cote, balayage horizontal large devant lui
    a = m.anim('hache', 1.3, 'once')
    arme = M(ek.crouch(2.0, 6), {'torse': (-6, -55, 0), 'tete': (6, 40, 0), 'bras_droit': (40, 0, 90), 'avant_bras_droit': (-30, 0, 0),
                                'hache': (-40, 0, 0), 'bras_gauche': (20, 0, -30), 'machoire': (-14, 0, 0), 'cape': (10, 0, 0)})
    balaye = M(ek.crouch(2.5, 7), {'torse': (-10, 60, 0), 'tete': (8, -40, 0), 'bras_droit': (30, 0, 90), 'avant_bras_droit': (-20, 0, 0),
                                  'hache': (-50, 0, 0), 'bras_gauche': (-30, 0, -50), 'machoire': (-26, 0, 0), 'cape': (24, 0, 0),
                                  'oreille_droite': (0, -20, -10), 'oreille_gauche': (0, 20, 10), 'drapeau': (0, -24, 0)})
    P(a, [(0, {}), (0.4, arme), (0.48, arme, L), (0.6, balaye, L), (0.68, M(balaye, {'torse': (0, 8, 0)}), L), (0.95, balaye), (1.3, {})])
    P(a, [(0, {}), (0.4, {'bassin': (0, -2, 0)}), (0.6, {'bassin': (0, -2.5, -1)}, L), (0.95, {'bassin': (0, -2.5, -1)}), (1.3, {})],
      'position', bones=['bassin'])

    # --- fracas (1,6 s, frappe 0,85) : hache levee a deux mains au-dessus de la tete, l'abat et fend le sol
    a = m.anim('fracas', 1.6, 'once')
    leve2 = M(leve, {'jambe_droite': (-10, 0, 0), 'jambe_gauche': (14, 0, 0), 'oreille_droite': (0, 0, 14), 'oreille_gauche': (0, 0, -14)})
    fend = M(abat, {'torse': (-6, 0, 0), 'hache': (10, 0, 0), 'pagne': (-20, 0, 0)})
    P(a, [(0, {}), (0.55, leve2), (0.72, M(leve2, {'torse': (6, 0, 0), 'bras_droit': (10, 0, 0)}), L), (0.85, fend, L),
          (0.92, M(fend, {'torse': (4, 0, 0)}), L), (1.2, fend), (1.6, {})])
    P(a, [(0, {}), (0.55, {'bassin': (0, 1.0, 0)}), (0.85, {'bassin': (0, -3, -2)}, L), (1.2, {'bassin': (0, -3, -2)}), (1.6, {})],
      'position', bones=['bassin'])

    # --- charge (1,5 s, ruee de 0,45 a 1,05) : baisse l'epaule cloutee, court tete baissee, freine
    a = m.anim('charge', 1.5, 'once')
    base = {'torse': (-34, -28, 0), 'tete': (22, 24, 0), 'bras_gauche': (-50, 0, -20), 'avant_bras_gauche': (-20, 0, 0),
            'bras_droit': (-30, 0, 30), 'hache': (30, 0, 0), 'machoire': (-20, 0, 0), 'cape': (40, 0, 0), 'drapeau': (0, 30, 0),
            'oreille_droite': (0, 0, -24), 'oreille_gauche': (0, 0, 24)}
    pas = lambda s: M(base, {'jambe_droite': (40 * s, 0, 0), 'jambe_gauche': (-40 * s, 0, 0),  # noqa: E731
                             'tibia_droit': (-40 if s < 0 else -8, 0, 0), 'tibia_gauche': (-40 if s > 0 else -8, 0, 0)})
    prep = M(ek.crouch(3.5, 4), base)
    frein = M(ek.crouch(3.0, 8), {'torse': (14, -10, 0), 'tete': (-6, 10, 0), 'bras_gauche': (20, 0, -40), 'bras_droit': (10, 0, 30),
                                  'jambe_droite': (-30, 0, 0), 'jambe_gauche': (30, 0, 0), 'cape': (-10, 0, 0), 'machoire': (-10, 0, 0)})
    P(a, [(0, {}), (0.35, prep), (0.45, pas(1), L), (0.6, pas(-1)), (0.75, pas(1)), (0.9, pas(-1)), (1.05, pas(1)), (1.18, frein), (1.5, {})])
    P(a, [(0, {}), (0.35, {'bassin': (0, -3.5, 0)}), (0.45, {'bassin': (0, -1, 0)}), (0.52, {'bassin': (0, 0.5, 0)}), (0.6, {'bassin': (0, -1, 0)}),
          (0.67, {'bassin': (0, 0.5, 0)}), (0.75, {'bassin': (0, -1, 0)}), (0.82, {'bassin': (0, 0.5, 0)}), (0.9, {'bassin': (0, -1, 0)}),
          (1.05, {'bassin': (0, -1, 0)}), (1.18, {'bassin': (0, -3, 0)}), (1.5, {})], 'position', bones=['bassin'])

    # --- cor (2,0 s, frappe 0,9) : porte le cor a la bouche, gonfle la poitrine et souffle longuement, appelle la tribu
    a = m.anim('cor', 2.0, 'once')
    porte = {'torse': (10, 10, 0), 'tete': (-18, -6, 0), 'bras_gauche': (95, -30, -10), 'avant_bras_gauche': (-10, 0, 0), 'cor': (-60, 30, 0),
             'bras_droit': (-10, 0, 30), 'hache': (10, 0, 0), 'machoire': (-6, 0, 0), 'cape': (4, 0, 0)}
    souffle = M(porte, {'torse': (8, 0, 0), 'tete': (-10, 0, 0), 'bras_gauche': (10, 0, 0), 'machoire': (-4, 0, 0), 'cape': (14, 0, 0),
                        'oreille_droite': (0, 0, 20), 'oreille_gauche': (0, 0, -20), 'drapeau': (0, 26, 0)})
    P(a, [(0, {}), (0.5, porte), (0.8, M(porte, {'torse': (-6, 0, 0)})), (0.9, souffle, L), (1.2, M(souffle, {'tete': (-3, 3, 0)})),
          (1.5, M(souffle, {'tete': (2, -3, 0)})), (1.65, souffle), (2.0, {})])
    P(a, [(0, {}), (0.8, {'torse': (0, -0.6, 0)}), (0.9, {'torse': (0, 0.8, 0)}, L), (1.65, {'torse': (0, 0.8, 0)}), (2.0, {})],
      'position', bones=['torse'])

    # --- bombardement (2,2 s, frappe 0,95) : brandit la hache vers le ciel en hurlant, puis l'abaisse vers la cible (signal)
    a = m.anim('bombardement', 2.2, 'once')
    ciel = {'torse': (18, 0, 0), 'tete': (-30, 0, 0), 'machoire': (-30, 0, 0), 'bras_droit': (175, 0, -10), 'avant_bras_droit': (-10, 0, 0),
            'hache': (-60, 0, 0), 'bras_gauche': (30, 0, -60), 'avant_bras_gauche': (-30, 0, 0), 'cape': (16, 0, 0),
            'oreille_droite': (0, 0, 20), 'oreille_gauche': (0, 0, -20), 'drapeau': (0, 20, 0)}
    vise = {'torse': (-10, 10, 0), 'tete': (6, -6, 0), 'machoire': (-20, 0, 0), 'bras_droit': (85, 0, 0), 'avant_bras_droit': (-10, 0, 0),
            'hache': (-40, 0, 0), 'bras_gauche': (-10, 0, -30), 'jambe_droite': (-20, 0, 0), 'jambe_gauche': (20, 0, 0), 'cape': (6, 0, 0)}
    P(a, [(0, {}), (0.55, ciel), (0.8, M(ciel, {'bras_droit': (6, 0, 0)})), (0.95, vise, L), (1.05, M(vise, {'torse': (-4, 0, 0)}), L),
          (1.8, vise), (2.2, {})])

    # --- bond (1,7 s, atterrissage 0,95) : s'accroupit, saute tres haut hache levee, s'ecrase et fait trembler le sol
    a = m.anim('bond', 1.7, 'once')
    accroupi = M(ek.crouch(5.0, 4), {'torse': (-26, 0, 0), 'tete': (18, 0, 0), 'bras_droit': (-30, 0, 20), 'bras_gauche': (-30, 0, -20),
                                    'machoire': (-8, 0, 0), 'cape': (-10, 0, 0)})
    envol = {'torse': (16, 0, 0), 'tete': (-10, 0, 0), 'bras_droit': (170, 0, 6), 'avant_bras_droit': (-30, 0, 0), 'hache': (-30, 0, 0),
             'bras_gauche': (150, 0, -10), 'jambe_droite': (-14, 0, 0), 'jambe_gauche': (20, 0, 0), 'tibia_gauche': (-30, 0, 0),
             'pied_droit': (30, 0, 0), 'machoire': (-26, 0, 0), 'oreille_droite': (0, 0, 24), 'oreille_gauche': (0, 0, -24), 'pagne': (24, 0, 0),
             'cape': (50, 0, 0), 'drapeau': (0, 30, 0)}
    groupe = M(envol, {'jambe_droite': (60, 0, 0), 'jambe_gauche': (50, 0, 0), 'tibia_droit': (-70, 0, 0), 'tibia_gauche': (-50, 0, 0)})
    impact = M(ek.crouch(5.5, 7), {'torse': (-34, 0, 0), 'tete': (22, 0, 0), 'bras_droit': (10, 0, 0), 'avant_bras_droit': (-40, 0, 0),
                                  'hache': (26, 0, 0), 'bras_gauche': (-10, 0, -40), 'machoire': (-28, 0, 0), 'oreille_droite': (0, 0, -24),
                                  'oreille_gauche': (0, 0, 24), 'pagne': (-24, 0, 0), 'cape': (-30, 0, 0)})
    P(a, [(0, {}), (0.32, accroupi), (0.4, envol, L), (0.68, groupe), (0.88, M(groupe, {'bras_droit': (-30, 0, 0)})), (0.95, impact, L),
          (1.02, M(impact, {'torse': (4, 0, 0)}), L), (1.3, impact), (1.7, {})])
    P(a, [(0, {}), (0.32, {'bassin': (0, -5, 0)}), (0.4, {'bassin': (0, 1.5, 0)}, L), (0.95, {'bassin': (0, -5.5, -1)}, L),
          (1.3, {'bassin': (0, -5.5, -1)}), (1.7, {})], 'position', bones=['bassin'])

    corps.degats(m, 0.5, extra={'hache': (-10, 0, 0), 'cape': (-16, 0, 0)})
    corps.mort(m, 2.4, drop={'hache': (40, 30, 0), 'avant_bras_droit': (-30, 0, 0), 'cor': (40, 0, 0)})


NOMS = ('Chef de guerre gobelin', 'Goblin Warchief')
SONS = {
    'rugissement': (1, 'Le chef de guerre gobelin rugit', 'Goblin Warchief roars'),
    'hache': (2, 'La hache de guerre fend l\'air', 'War axe swings'),
    'impact': (2, 'La hache frappe', 'War axe hits'),
    'fracas': (1, 'Le sol se fend', 'Ground splits'),
    'eruption': (2, 'Le feu jaillit du sol', 'Fire erupts'),
    'charge': (1, 'Le chef de guerre gobelin charge', 'Goblin Warchief charges'),
    'cor': (1, 'Le cor de guerre retentit', 'War horn blows'),
    'bombardement': (1, 'Le chef de guerre gobelin ordonne le pilonnage', 'Goblin Warchief calls the barrage'),
    'sifflement': (2, 'Une bombe siffle', 'Bomb whistles'),
    'bond': (1, 'Le chef de guerre gobelin bondit', 'Goblin Warchief leaps'),
    'atterrissage': (1, 'Le sol tremble', 'Ground shakes'),
    'cri': (2, 'Le chef de guerre gobelin est blessé', 'Goblin Warchief hurts'),
    'mort': (1, 'Le chef de guerre gobelin meurt', 'Goblin Warchief dies'),
    'ambiance': (2, 'Le chef de guerre gobelin gronde', 'Goblin Warchief growls'),
}
