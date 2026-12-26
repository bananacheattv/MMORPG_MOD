# -*- coding: utf-8 -*-
"""Necrith : liche du Neant, de la famille de l'End. Mage mort-vivant qui flotte au-dessus du sol : crane de pierre de
l'End fendu de neant, couronne d'or herissee de cristaux de chorus, haut col et robe de purpur aux runes lumineuses,
jupe d'obsidienne etoilee dechiquetee qui ondule, cage thoracique ouverte ou palpite un coeur de neant, bras d'os aux
griffes de neant, baton d'obsidienne coiffe d'un cristal, et un phylactere de cristal qui tourne autour de lui.
Garde ses distances. Attaques : rafale de trois orbes de neant a tete chercheuse, faille (cercle de runes sous la
cible d'ou jaillissent des pointes de neant), clignement (s'evapore et reapparait loin en laissant une nova)."""
import entity_kit as ek
from entity_kit import stamp, tatter
from style import (C, GLOW, OBSI, OBSI_FENDUE, OBSI_SOMBRE, PIERRE, PIERRE_FENDUE, PURPUR, PURPUR_SOMBRE, CHORUS, VIDE, OR,
                   P_PIERRE, P_CREUX, eyes, void_tip, crystal, gold_trim, rune_band, plates)

KEY = 'necrith'
TITLE = 'Necrith'
CLS = 'Necrith'
ENTITY_CLASS = 'NecrithEntity'
VISIBLE_BOX = (1.2, 2.3, 0)
VIEW_SCALE = 5.0
SHEET_SCALE = 3.0
GIF_SCALE = 3.0
NOMS = ('Nécrith', 'Necrith')
SONS = {
    'orbe': (3, "Un orbe de néant file", 'A void orb flies'),
    'impact': (2, "Un orbe de néant éclate", 'A void orb bursts'),
    'incantation': (1, 'Le Nécrith incante', 'Necrith chants'),
    'faille': (1, "Une faille s'ouvre sous vos pieds", 'A rift opens'),
    'pointes': (1, 'Des pointes de néant jaillissent', 'Void spikes erupt'),
    'disparition': (1, "Le Nécrith s'évapore", 'Necrith vanishes'),
    'apparition': (1, 'Le Nécrith réapparaît', 'Necrith reappears'),
    'nova': (1, 'Une nova de néant explose', 'A void nova explodes'),
    'flottement': (2, 'Une robe flotte', 'A robe drifts'),
    'cri': (2, 'Le Nécrith siffle de douleur', 'Necrith hisses'),
    'mort': (1, "Le Nécrith s'effondre en poussière", 'Necrith crumbles'),
    'ambiance': (2, 'Le Nécrith murmure', 'Necrith whispers'),
}
FRAPPES = {'rafale': 0.8, 'faille': 1.0, 'clignement': 0.55}

BRAS = ['bras_droit', 'avant_bras_droit', 'main_droite', 'bras_gauche', 'avant_bras_gauche', 'main_gauche']
TISSUS = ['robe_bas', 'robe_avant', 'robe_arriere', 'manche_droite', 'manche_gauche']
BOUCHE = stamp(['W.W.W.', 'KKKKKK'], C, ay='b', dy=0)
NEZ = stamp(['.KK.'], C, ay='t', dy=4)
CAGE = stamp(['kkWWkk', 'WWWWWW', 'kkWWkk', 'WWWWWW', 'kkWWkk', 'wwWWww', 'kkWWkk'], C, ay='c')


def build():
    m = ek.Model(KEY, TITLE)
    m.bone('racine', (0, 0, 0))
    co = m.bone('corps', (0, 30, 0), 'racine')
    m.cube(co, 'robe_taille', (-6, 26, -4), (12, 12, 8), PURPUR_SOMBRE, deco={'sides': [rune_band]})
    m.cube(co, 'ceinture', (-6.5, 30, -4.5), (13, 2, 9), OR, deco={'sides': [gold_trim]})
    m.cube(co, 'ceinture_gemme', (-1.5, 29.5, -5.5), (3, 3, 1), VIDE)
    # jupe d'obsidienne etoilee, pans avant et arriere qui flottent (bas dechiquete)
    rb = m.bone('robe_bas', (0, 27, 0), co)
    m.cube(rb, 'jupe', (-7, 10, -5), (14, 17, 10), OBSI, deco={'*': [tatter(5, 1.3)], 'sides': [rune_band]})
    ra = m.bone('robe_avant', (0, 26, -5.5), co)
    m.cube(ra, 'pan_avant', (-4.5, 5, -6), (9, 21, 1), PURPUR, deco={'*': [tatter(4, 2.2)], 'sides': [plates]})
    rr = m.bone('robe_arriere', (0, 26, 5.5), co)
    m.cube(rr, 'pan_arriere', (-6, 2, 5), (12, 24, 1), OBSI_SOMBRE, deco={'*': [tatter(5, 3.7)]})
    # torse : robe ouverte sur une cage thoracique de pierre de l'End, coeur de neant
    to = m.bone('torse', (0, 37, 0), co)
    m.cube(to, 'poitrine', (-6, 37, -3.5), (12, 9, 7), PURPUR, deco={'sides': [plates]})
    m.cube(to, 'cage', (-3, 38, -4.5), (6, 7, 1), PIERRE, deco={'north': [CAGE]})
    co_ = m.bone('coeur', (0, 41.5, -2), to)
    m.cube(co_, 'coeur_neant', (-1.5, 40, -3.5), (3, 3, 3), VIDE)
    m.cube(to, 'col', (-6, 44, 2), (12, 11, 2), PURPUR, deco={'sides': [gold_trim]})
    m.cube(to, 'col_cotes', (-7, 44, -2), (1, 9, 4), PURPUR_SOMBRE, share='col_cote')
    m.cube(to, 'col_cotes_g', (6, 44, -2), (1, 9, 4), PURPUR_SOMBRE, share='col_cote', mirror=True)
    for side, sx in (('d', 1), ('g', -1)):
        m.cube(to, f'epauliere_{side}', ((6 if sx > 0 else -11), 43, -3.5), (5, 4, 7), OBSI_FENDUE, share='epauliere', mirror=sx < 0)
        for k, (dz, h) in enumerate(((-2, 4), (1, 6))):
            m.cube(to, f'epauliere_{side}_pic_{k}', ((8 if sx > 0 else -9), 47, dz), (1, h, 1), CHORUS, deco={'sides': [crystal], 'up': [void_tip]},
                   share=f'pic_epaule_{h}')
    # tete : crane fendu, yeux de neant, machoire, couronne de cristaux
    te = m.bone('tete', (0, 46, 0), to)
    m.cube(te, 'crane', (-4, 47, -4.5), (8, 8, 8), PIERRE_FENDUE, deco={'north': [eyes(2, 2, 2), NEZ]})
    ma = m.bone('machoire', (0, 47, -0.5), te)
    m.cube(ma, 'machoire_cube', (-3, 44.5, -4.5), (6, 3, 6), PIERRE, deco={'north': [BOUCHE]})
    m.cube(te, 'couronne', (-4.5, 54, -5), (9, 2, 9), OR, deco={'sides': [gold_trim]})
    for k, (x, z, h, w) in enumerate(((-0.5 - 0.5, -5.5, 7, 2), (-4, -4, 4, 1), (3, -4, 4, 1), (-4.5, 1, 5, 1), (3.5, 1, 5, 1))):
        m.cube(te, f'couronne_cristal_{k}', (x, 56, z), (w, h, w), CHORUS, deco={'sides': [crystal], 'up': [void_tip]}, share=f'cristal_{h}_{w}')
    # bras d'os dans de larges manches, griffes de neant
    for side, sx in (('droit', 1), ('gauche', -1)):
        fem = 'droite' if sx > 0 else 'gauche'
        b = m.bone(f'bras_{side}', (8 * sx, 43, 0), to)
        m.cube(b, f'bras_{side}_manche', (8 * sx - 2, 35, -2), (4, 9, 4), PURPUR, deco={'sides': [plates]}, share='manche_haut', mirror=sx < 0)
        ab = m.bone(f'avant_bras_{side}', (8 * sx, 35, 0), b)
        m.cube(ab, f'avant_bras_{side}_os', (8 * sx - 1, 26, -1), (2, 9, 2), PIERRE, share='avant_bras', mirror=sx < 0)
        mc = m.bone(f'manche_{fem}', (8 * sx, 35, 0), ab)
        m.cube(mc, f'manche_{fem}_cube', (8 * sx - 2.5, 28, -2.5), (5, 7, 5), PURPUR_SOMBRE, deco={'*': [tatter(3, 4 + sx)], 'sides': [rune_band]},
               share='manche_bas', mirror=sx < 0)
        mn = m.bone(f'main_{fem}', (8 * sx, 26, 0), ab)
        m.cube(mn, f'main_{fem}_os', (8 * sx - 1.5, 22, -1.5), (3, 4, 3), PIERRE, share='main', mirror=sx < 0)
        m.cube(mn, f'main_{fem}_griffes', (8 * sx - 1.5, 21, -2), (3, 1, 3), VIDE, deco={'*': [void_tip]}, share='griffes')
    # baton d'obsidienne coiffe d'un cristal de neant pris dans quatre griffes
    ba = m.bone('baton', (8, 24, 0), 'main_droite')
    m.cube(ba, 'baton_hampe', (7.5, 10, -0.5), (1, 47, 1), OBSI, deco={'sides': [rune_band]})
    m.cube(ba, 'baton_poignee', (7, 21, -1), (2, 6, 2), OR, deco={'sides': [gold_trim]})
    m.cube(ba, 'baton_collier', (6.5, 56, -1.5), (3, 2, 3), OR)
    m.cube(ba, 'baton_cristal', (6.5, 59, -1.5), (3, 6, 3), VIDE)
    for k, (dx, dz) in enumerate(((-2, 0), (2, 0), (0, -2), (0, 2))):
        m.cube(ba, f'baton_griffe_{k}', (7.5 + dx, 58, -0.5 + dz), (1, 6, 1), OBSI_SOMBRE, share='baton_griffe')
    m.cube(ba, 'baton_pointe', (7.5, 8, -0.5), (1, 2, 1), VIDE, deco={'*': [void_tip]})
    # phylactere : cristal en orbite autour de lui (os d'orbite au centre)
    ob = m.bone('orbite', (0, 36, 0), 'racine')
    ph = m.bone('phylactere', (-13, 36, 0), ob)
    m.cube(ph, 'phylactere_cristal', (-14.5, 33.5, -1.5), (3, 5, 3), VIDE)
    m.cube(ph, 'phylactere_haut', (-14, 38.5, -1), (2, 2, 2), CHORUS, deco={'*': [crystal]})
    m.cube(ph, 'phylactere_bas', (-14, 31.5, -1), (2, 2, 2), CHORUS, deco={'*': [crystal]})
    m.cube(ph, 'phylactere_cercle', (-15, 35.5, -2), (4, 1, 4), OR)
    return m


COLORS = {'racine': 0, 'corps': 1, 'torse': 1, 'coeur': 5, 'tete': 2, 'baton': 3, 'orbite': 6, 'robe_bas': 4}


def animations(m):
    P, M, SC = ek.key_poses, ek.M, ek.SC
    L = 'linear'
    ALL = BRAS + TISSUS + ['corps', 'torse', 'tete', 'machoire', 'baton']
    # convention : x > 0 porte le bras vers l'avant ; le baton suit la main, staff(t) donne son inclinaison totale
    # (0 = pointe vers le haut, -90 = vers l'avant, -180 = vers le bas)
    def staff(bras, avant, total, zb=0):
        return {'bras_droit': (bras, 0, zb), 'avant_bras_droit': (avant, 0, 0), 'baton': (total - bras - avant, 0, 0)}
    tient = M(staff(10, 30, -10, 6), {'bras_gauche': (6, 0, -8), 'avant_bras_gauche': (24, 0, 0), 'main_gauche': (0, 0, 0)})

    def orbit(a, T, turns=1):
        n = 8 * turns
        a.rot('orbite', [(T * i / n, 0, 360.0 * i / 8, 0, L) for i in range(n + 1)])
        P(a, [(T * i / 8, {'phylactere': (0, 1.5 * __import__('math').sin(6.283 * i / 8), 0)}, 'catmullrom') for i in range(9)], 'position',
          bones=['phylactere'])

    # --- repos (3 s) : flotte (monte et descend), la robe ondule, le phylactere tourne, il murmure
    a = m.anim('repos', 3.0, 'loop')
    P(a, [(0, tient), (0.75, M(tient, {'tete': (4, 12, 0), 'machoire': (-8, 0, 0)})), (1.5, M(tient, {'tete': (-4, 0, 0), 'torse': (-3, 0, 0)})),
          (2.25, M(tient, {'tete': (4, -12, 0), 'machoire': (-6, 0, 0)})), (3.0, tient)], bones=ALL)
    ek.sway(a, ['robe_bas', 'robe_avant', 'robe_arriere', 'manche_droite', 'manche_gauche'], 1.5, (5, 10, 8, 8, 8), axis=0, phase_step=0.2)
    P(a, [(0, {'corps': (0, 0, 0)}), (1.5, {'corps': (0, 1.6, 0)}), (3.0, {'corps': (0, 0, 0)})], 'position', bones=['corps'])
    P(a, [(0, {'coeur': SC(1)}), (0.4, {'coeur': SC(1.25)}), (0.7, {'coeur': SC(1)}), (1.9, {'coeur': SC(1)}), (2.2, {'coeur': SC(1.25)}),
          (2.5, {'coeur': SC(1)}), (3.0, {'coeur': SC(1)})], 'scale', bones=['coeur'])
    orbit(a, 3.0)

    # --- vol (1,5 s) : glisse, penche en avant, la robe et les pans trainent derriere, le baton en arriere
    a = m.anim('vol', 1.5, 'loop')
    glide = M(tient, {'corps': (14, 0, 0), 'tete': (-10, 0, 0), 'robe_bas': (24, 0, 0), 'robe_avant': (30, 0, 0), 'robe_arriere': (40, 0, 0),
                      'manche_droite': (30, 0, 0), 'manche_gauche': (30, 0, 0), 'bras_gauche': (-20, 0, -12)})
    frames = []
    for i in range(9):
        k = __import__('math').sin(6.283 * i / 8)
        frames.append((1.5 * i / 8, M(glide, {'robe_bas': (6 * k, 0, 0), 'robe_arriere': (10 * k, 0, 0), 'robe_avant': (-6 * k, 0, 0),
                                              'corps': (0, 0, 3 * k)}), 'catmullrom'))
    P(a, frames, bones=ALL)
    P(a, [(0, {'corps': (0, 0.5, 0)}), (0.75, {'corps': (0, 1.5, 0)}), (1.5, {'corps': (0, 0.5, 0)})], 'position', bones=['corps'])
    orbit(a, 1.5)

    # --- rafale (2,0 s, frappes 0,8 / 1,05 / 1,3) : leve le baton, la main gauche ouverte rassemble le neant, puis trois
    #     coups de baton vers l'avant (un orbe a chacun)
    a = m.anim('rafale', 2.0, 'once')
    leve = M(tient, staff(150, 10, -10, 10), {'bras_gauche': (70, 0, -20), 'avant_bras_gauche': (30, 0, 0), 'torse': (-10, 0, 0), 'tete': (-14, 0, 0), 'machoire': (-20, 0, 0),
                     'robe_avant': (-10, 0, 0), 'robe_arriere': (14, 0, 0)})
    coup = M(tient, staff(90, 10, -90), {'bras_gauche': (40, 0, -10),
                     'torse': (12, 0, 0), 'tete': (6, 0, 0), 'machoire': (-26, 0, 0), 'robe_avant': (10, 0, 0)})
    frames = [(0, tient), (0.55, leve), (0.72, M(leve, staff(160, 10, -10, 10)))]
    for k, t in enumerate((0.8, 1.05, 1.3)):
        sw = -10 if k == 1 else 10
        frames += [(t, M(coup, {'torse': (0, sw, 0)}), L), (t + 0.15, M(coup, staff(120, 10, -40), {'torse': (0, -sw, 0)}))]
    frames += [(2.0, tient)]
    P(a, frames, bones=ALL)
    P(a, [(0, {'coeur': SC(1)}), (0.6, {'coeur': SC(1.4)}), (0.8, {'coeur': SC(1)}, L), (1.05, {'coeur': SC(1.3)}), (1.3, {'coeur': SC(1)}),
          (2.0, {'coeur': SC(1)})], 'scale', bones=['coeur'])
    P(a, [(0, {}), (0.55, {'corps': (0, 2.5, 0)}), (1.6, {'corps': (0, 2.0, 0)}), (2.0, {})], 'position', bones=['corps'])

    # --- faille (1,8 s, frappe 1,0) : souleve le baton a deux mains au-dessus de la tete, monte, puis l'abat pointe en bas
    a = m.anim('faille', 1.8, 'once')
    haut = M(staff(165, 10, 0, -20), {'bras_gauche': (165, 0, 20), 'avant_bras_gauche': (10, 0, 0), 'main_gauche': (0, 0, 0), 'torse': (-14, 0, 0), 'tete': (-20, 0, 0), 'machoire': (-30, 0, 0),
              'robe_avant': (-20, 0, 0), 'robe_arriere': (20, 0, 0), 'manche_droite': (-40, 0, 0), 'manche_gauche': (-40, 0, 0)})
    abat = M(staff(40, 20, -180, -14), {'bras_gauche': (40, 0, 14), 'avant_bras_gauche': (20, 0, 0), 'torse': (24, 0, 0), 'tete': (14, 0, 0), 'machoire': (-14, 0, 0), 'robe_avant': (20, 0, 0),
              'robe_arriere': (-10, 0, 0), 'robe_bas': (10, 0, 0)})
    vib = [(0.62 + 0.07 * k, M(haut, {'torse': (0, 0, 2 if k % 2 else -2)}), L) for k in range(5)]
    P(a, [(0, tient), (0.55, haut)] + vib + [(0.95, haut), (1.0, abat, L), (1.2, M(abat, {'torse': (-4, 0, 0)})), (1.8, tient)], bones=ALL)
    P(a, [(0, {}), (0.55, {'corps': (0, 5, 0)}), (0.95, {'corps': (0, 6, 0)}), (1.0, {'corps': (0, -1, -1)}, L), (1.3, {'corps': (0, 0, 0)}),
          (1.8, {})], 'position', bones=['corps'])
    P(a, [(0, {'coeur': SC(1)}), (0.9, {'coeur': SC(1.5)}), (1.0, {'coeur': SC(0.8)}, L), (1.8, {'coeur': SC(1)})], 'scale', bones=['coeur'])

    # --- clignement (1,4 s, frappe 0,55) : se replie dans sa robe, se reduit en un point de neant (disparait), puis
    #     se deploie ailleurs, bras ouverts
    a = m.anim('clignement', 1.4, 'once')
    replie = M(staff(30, 90, -10, -30), {'bras_gauche': (30, 0, 30), 'avant_bras_gauche': (90, 0, 0), 'torse': (20, 0, 0), 'tete': (20, 0, 0), 'robe_bas': (-10, 0, 0), 'robe_avant': (-20, 0, 0),
                'robe_arriere': (20, 0, 0)})
    ouvert = M(staff(20, 20, -10, 60), {'bras_gauche': (20, 0, -60), 'avant_bras_gauche': (20, 0, 0), 'torse': (-14, 0, 0), 'tete': (-12, 0, 0), 'machoire': (-30, 0, 0), 'robe_avant': (-30, 0, 0),
                'robe_arriere': (30, 0, 0), 'manche_droite': (-30, 0, 0), 'manche_gauche': (-30, 0, 0)})
    P(a, [(0, tient), (0.3, replie), (0.55, replie), (0.75, ouvert, L), (1.0, M(ouvert, {'torse': (-4, 0, 0)})), (1.4, tient)], bones=ALL)
    P(a, [(0, {'corps': SC(1)}), (0.3, {'corps': SC(0.85)}), (0.5, {'corps': SC(0.05)}, L), (0.6, {'corps': SC(0.05)}), (0.75, {'corps': SC(1.08)}, L),
          (0.9, {'corps': SC(1)}), (1.4, {'corps': SC(1)})], 'scale', bones=['corps'])
    P(a, [(0, {'orbite': SC(1)}), (0.45, {'orbite': SC(1)}), (0.5, {'orbite': SC(0.05)}, L), (0.6, {'orbite': SC(0.05)}), (0.8, {'orbite': SC(1)}, L),
          (1.4, {'orbite': SC(1)})], 'scale', bones=['orbite'])
    P(a, [(0, {}), (0.3, {'corps': (0, -2, 0)}), (0.55, {'corps': (0, 6, 0)}), (0.75, {'corps': (0, 2, 0)}), (1.4, {})], 'position', bones=['corps'])

    # --- degats (0,5 s) : rejete en arriere, la robe claque, le coeur vacille
    a = m.anim('degats', 0.5, 'once')
    choc = M(tient, {'torse': (-18, 0, 6), 'tete': (-20, 10, 0), 'machoire': (-24, 0, 0), 'bras_gauche': (-30, 0, -40), 'robe_avant': (-30, 0, 0),
                     'robe_bas': (-10, 0, 0), 'robe_arriere': (24, 0, 0)})
    P(a, [(0, tient), (0.08, choc, L), (0.22, M(choc, {'tete': (8, -16, 0)})), (0.5, tient)], bones=ALL)
    P(a, [(0, {'coeur': SC(1)}), (0.08, {'coeur': SC(0.6)}, L), (0.25, {'coeur': SC(1.2)}), (0.5, {'coeur': SC(1)})], 'scale', bones=['coeur'])

    # --- mort (2,0 s, figee) : hurle bras au ciel, le neant le quitte, il s'affaisse : la robe vide retombe au sol, le
    #     crane et la couronne roulent, le baton tombe
    a = m.anim('mort', 2.0, 'hold')
    cri = M(staff(170, 0, 10, 20), {'bras_gauche': (170, 0, -20), 'torse': (-24, 0, 0), 'tete': (-30, 0, 0),
             'machoire': (-40, 0, 0), 'robe_avant': (-20, 0, 0), 'robe_arriere': (20, 0, 0)})
    sol = M({'bras_droit': (30, 0, 80), 'avant_bras_droit': (20, 0, 0), 'bras_gauche': (20, 0, -70), 'baton': (-110, 40, 0), 'torse': (60, 0, 10),
             'tete': (30, 30, 20), 'machoire': (-30, 0, 0), 'robe_bas': (60, 0, 0), 'robe_avant': (80, 0, 0), 'robe_arriere': (-50, 0, 0),
             'manche_droite': (40, 0, 0), 'manche_gauche': (40, 0, 0)})
    P(a, [(0, tient), (0.45, cri), (0.7, M(cri, {'tete': (0, 0, 8)})), (1.3, sol, L), (1.45, M(sol, {'torse': (-8, 0, 0)})), (1.6, sol), (2.0, sol)],
      bones=ALL)
    P(a, [(0, {}), (0.45, {'corps': (0, 4, 0)}), (1.3, {'corps': (0, -22, 2)}, L), (2.0, {'corps': (0, -22, 2)})], 'position', bones=['corps'])
    P(a, [(0, {'coeur': SC(1)}), (0.45, {'coeur': SC(1.6)}), (1.2, {'coeur': SC(0.3)}), (2.0, {'coeur': SC(0.1)})], 'scale', bones=['coeur'])
    P(a, [(0, {'orbite': SC(1)}), (0.6, {'orbite': SC(1.2)}), (1.0, {'orbite': SC(0.05)}, L), (2.0, {'orbite': SC(0.05)})], 'scale', bones=['orbite'])
