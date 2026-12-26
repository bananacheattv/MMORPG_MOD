# -*- coding: utf-8 -*-
"""Javelith : lanceur de javelots du Neant, guerrier a distance de la famille de l'End. Silhouette haute et elancee,
armure de purpur aux liseres d'or sur une cotte d'obsidienne etoilee, heaume ferme a fente de neant surmonte d'une
crete de cristal de chorus, cape dechiquetee, carquois de javelots de cristal dans le dos, javelot d'obsidienne a
pointe de neant a la main.
Garde ses distances. Attaques : javelot (lancer par-dessus l'epaule, rapide et tendu), eventail (balaie l'air des
deux bras : cinq eclats de cristal en eventail), balise (lobe un javelot par-dessus la cible et se teleporte a son
point de chute en frappant le sol)."""
import entity_kit as ek
from entity_kit import stamp, tatter
from style import (C, OBSI, OBSI_FENDUE, OBSI_SOMBRE, PURPUR, PURPUR_SOMBRE, CHORUS, VIDE, OR,
                   eyes, void_tip, crystal, gold_trim, rune_band, plates)

KEY = 'javelith'
TITLE = 'Javelith'
CLS = 'Javelith'
ENTITY_CLASS = 'JavelithEntity'
VISIBLE_BOX = (1.2, 2.4, 0)
VIEW_SCALE = 5.0
SHEET_SCALE = 3.0
GIF_SCALE = 3.0
NOMS = ('Javelith', 'Javelith')
SONS = {
    'javelot': (2, 'Un javelot de néant siffle', 'A void javelin whistles'),
    'impact': (2, 'Un javelot se plante', 'A javelin strikes'),
    'eventail': (1, 'Des éclats de cristal fusent', 'Crystal shards fly'),
    'eclat': (2, 'Un éclat de cristal se brise', 'A crystal shard breaks'),
    'balise': (1, 'Un javelot-balise est lancé', 'A beacon javelin is thrown'),
    'saut': (1, 'Le Javelith se téléporte', 'Javelith teleports'),
    'reception': (1, 'Le Javelith frappe le sol', 'Javelith lands'),
    'pas': (3, 'Des pas en armure', 'Armored steps'),
    'cri': (2, 'Le Javelith grogne', 'Javelith grunts'),
    'mort': (1, "Le Javelith s'effondre", 'Javelith collapses'),
    'ambiance': (2, 'Le Javelith respire sous son heaume', 'Javelith breathes'),
}
FRAPPES = {'javelot': 0.8, 'eventail': 0.9, 'balise': 0.9}

BRAS = ['bras_droit', 'avant_bras_droit', 'main_droite', 'bras_gauche', 'avant_bras_gauche', 'main_gauche']
JAMBES = ['cuisse_droite', 'jambe_droite', 'cuisse_gauche', 'jambe_gauche']
VISIERE = stamp(['KKKKKKKK', 'KaGGGGaK', 'KKKKKKKK'], C, glow='Gga', ay='c', dy=-1)


def build():
    m = ek.Model(KEY, TITLE)
    m.bone('racine', (0, 0, 0))
    co = m.bone('corps', (0, 33, 0), 'racine')
    m.cube(co, 'bassin', (-6, 29, -3.5), (12, 7, 7), OBSI)
    m.cube(co, 'ceinture', (-6.5, 33, -4), (13, 2, 8), OR, deco={'sides': [gold_trim]})
    ta = m.bone('tassette', (0, 33, -4), co)
    m.cube(ta, 'tassette_avant', (-4.5, 22, -4.5), (9, 11, 1), PURPUR, deco={'*': [tatter(2, 1.1)], 'sides': [rune_band]})
    for side, sx in (('droite', 1), ('gauche', -1)):
        cu = m.bone(f'cuisse_{side}', (3.5 * sx, 30, 0), co)
        m.cube(cu, f'cuisse_{side}_c', (3.5 * sx - 2.5, 17, -2.5), (5, 14, 5), OBSI_SOMBRE, share='cuisse', mirror=sx < 0)
        m.cube(cu, f'cuisse_{side}_plaque', (3.5 * sx + (1.5 if sx > 0 else -3.5), 19, -3), (2, 10, 6), PURPUR, share='cuissard', mirror=sx < 0)
        ja = m.bone(f'jambe_{side}', (3.5 * sx, 17, 0), cu)
        m.cube(ja, f'jambe_{side}_greve', (3.5 * sx - 3, 2, -3), (6, 16, 6), PURPUR, deco={'sides': [plates]}, share='greve', mirror=sx < 0)
        m.cube(ja, f'jambe_{side}_genou', (3.5 * sx - 2, 14, -4), (4, 4, 1), OR, share='genou')
        m.cube(ja, f'jambe_{side}_pied', (3.5 * sx - 3, 0, -5), (6, 3, 8), OBSI, share='pied', mirror=sx < 0)
    to = m.bone('torse', (0, 35, 0), co)
    m.cube(to, 'ventre', (-5, 35, -3), (10, 8, 6), OBSI)
    m.cube(to, 'poitrine', (-7.5, 42, -4.5), (15, 11, 9), PURPUR, deco={'sides': [plates]})
    m.cube(to, 'gorgerin', (-5, 52, -4), (10, 3, 8), OR, deco={'sides': [gold_trim]})
    cr = m.bone('coeur', (0, 47.5, -5), to)
    m.cube(cr, 'coeur_gemme', (-1.5, 46, -5.5), (3, 3, 1), VIDE)
    # cape dechiquetee et carquois de javelots de cristal
    ca = m.bone('cape', (0, 53, 4.5), to)
    m.cube(ca, 'cape_c', (-7, 20, 4.5), (14, 33, 1), PURPUR_SOMBRE, deco={'*': [tatter(6, 2.9)], 'sides': [rune_band]})
    cq = m.bone('carquois', (2, 48, 6), to, rot=(0, 0, -18))
    m.cube(cq, 'carquois_c', (-1, 36, 5.5), (5, 13, 4), OBSI_FENDUE, deco={'sides': [gold_trim]})
    for k, (dx, h) in enumerate(((-0.5, 9), (1.5, 11), (3.0, 8))):
        m.cube(cq, f'carquois_jav_{k}', (dx, 49, 7), (1, h, 1), OBSI_SOMBRE, share=f'jav_hampe_{h}')
        m.cube(cq, f'carquois_pointe_{k}', (dx - 0.5, 49 + h, 6.5), (2, 3, 2), CHORUS, deco={'sides': [crystal], 'up': [void_tip]}, share='jav_pointe')
    # heaume ferme a fente de neant, crete de cristal
    te = m.bone('tete', (0, 54, 0), to)
    m.cube(te, 'heaume', (-4, 54, -4.5), (8, 9, 9), OBSI_FENDUE, deco={'north': [VISIERE]})
    m.cube(te, 'heaume_bord', (-4.5, 58, -5), (9, 2, 10), PURPUR, deco={'sides': [gold_trim]})
    m.cube(te, 'crete', (-0.5, 63, -4), (1, 5, 8), CHORUS, deco={'sides': [crystal], 'up': [void_tip]})
    for side, sx in (('d', 1), ('g', -1)):
        m.cube(te, f'aile_heaume_{side}', ((4 if sx > 0 else -5), 59, -1), (1, 5, 5), OR, share='aile_heaume')
    # bras
    for side, sx in (('droit', 1), ('gauche', -1)):
        fem = 'droite' if sx > 0 else 'gauche'
        b = m.bone(f'bras_{side}', (9 * sx, 51, 0), to)
        m.cube(b, f'bras_{side}_epauliere', (9 * sx - 3.5, 49, -4), (7, 5, 8), PURPUR, deco={'sides': [plates]}, share='epauliere', mirror=sx < 0)
        m.cube(b, f'bras_{side}_pic', (9 * sx + (2 if sx > 0 else -3), 54, -1), (1, 4, 2), CHORUS, deco={'sides': [crystal], 'up': [void_tip]}, share='epaule_pic')
        m.cube(b, f'bras_{side}_haut', (9 * sx - 2, 40, -2), (4, 10, 4), OBSI_SOMBRE, share='bras_haut', mirror=sx < 0)
        ab = m.bone(f'avant_bras_{side}', (9 * sx, 40, 0), b)
        m.cube(ab, f'avant_bras_{side}_c', (9 * sx - 2.5, 29, -2.5), (5, 11, 5), PURPUR, deco={'sides': [rune_band]}, share='avant_bras', mirror=sx < 0)
        mn = m.bone(f'main_{fem}', (9 * sx, 29, 0), ab)
        m.cube(mn, f'main_{fem}_c', (9 * sx - 2, 25, -2), (4, 4, 4), OBSI, share='main')
    # javelot tenu a la main droite (hampe le long de y, pointe en haut)
    jv = m.bone('javelot', (9, 27, 0), 'main_droite')
    m.cube(jv, 'javelot_hampe', (8.5, 12, -0.5), (1, 42, 1), OBSI, deco={'sides': [rune_band]})
    m.cube(jv, 'javelot_bague', (8, 52, -1), (2, 2, 2), OR)
    m.cube(jv, 'javelot_pointe', (8, 54, -1), (2, 7, 2), VIDE, deco={'*': [void_tip]})
    m.cube(jv, 'javelot_ailette', (7, 55, -0.5), (4, 3, 1), CHORUS, deco={'sides': [crystal]})
    m.cube(jv, 'javelot_talon', (8, 10, -1), (2, 2, 2), OR)
    return m


COLORS = {'racine': 0, 'corps': 1, 'torse': 1, 'coeur': 5, 'tete': 2, 'javelot': 3, 'cape': 4}


def animations(m):
    M, SC = ek.M, ek.SC
    L = 'linear'
    ALL = BRAS + JAMBES + ['corps', 'torse', 'tete', 'javelot', 'cape', 'tassette']
    # x > 0 = vers l'avant pour les bras et les jambes ; pour le buste, la tete et le corps (os au-dessus du pivot) la
    # meme valeur penche en arriere : les poses sont ecrites « x > 0 = en avant » et P inverse x pour ces os.
    DOS = ('corps', 'torse', 'tete')

    def P(a, frames, channel='rotation', interp=None, bones=None):
        if channel == 'rotation':
            frames = [(f[0], {k: ((-v[0], v[1], v[2]) if k in DOS else v) for k, v in f[1].items()}) + tuple(f[2:]) for f in frames]
        return ek.key_poses(a, frames, channel, interp, bones)

    def jav(bras, avant, total, zb=0):
        """Bras droit + javelot ; total = inclinaison du javelot (0 = pointe en haut, -90 = vers l'avant)."""
        return {'bras_droit': (bras, 0, zb), 'avant_bras_droit': (avant, 0, 0), 'javelot': (total - bras - avant, 0, 0)}

    garde = M(jav(12, 22, 0, 6), {'bras_gauche': (8, 0, -6), 'avant_bras_gauche': (18, 0, 0), 'torse': (2, 0, 0)})
    vu = {'javelot': SC(1)}
    cache = {'javelot': SC(0.01)}

    def shown(a, T):
        P(a, [(0, vu), (T, vu)], 'scale', bones=['javelot'])

    # --- repos (3 s) : respire, tourne la tete, la cape ondule, le javelot balance un peu
    a = m.anim('repos', 3.0, 'loop')
    P(a, [(0, garde), (0.8, M(garde, {'tete': (0, 16, 0)})), (1.5, M(garde, {'torse': (-3, 0, 0), 'javelot': (4, 0, 0)})),
          (2.3, M(garde, {'tete': (4, -14, 0)})), (3.0, garde)], bones=ALL)
    ek.sway(a, ['cape', 'tassette'], 3.0, (6, 5), axis=0, phase_step=0.3, base={'cape': (8, 0, 0)})
    P(a, [(0, {}), (1.5, {'torse': (0, 0.6, 0)}), (3.0, {})], 'position', bones=['torse'])
    shown(a, 3.0)

    # --- marche (1,0 s) : foulee souple, javelot porte vertical, la cape claque
    a = m.anim('marche', 1.0, 'loop')
    import math
    fr = []
    for i in range(9):
        s = math.sin(2 * math.pi * i / 8)
        c = math.cos(2 * math.pi * i / 8)
        fr.append((1.0 * i / 8, M(garde, {'cuisse_droite': (-30 * s, 0, 0), 'jambe_droite': (max(0.0, 40 * c) if s > 0 else 0, 0, 0),
                                           'cuisse_gauche': (30 * s, 0, 0), 'jambe_gauche': (max(0.0, -40 * c) if s < 0 else 0, 0, 0),
                                           'bras_gauche': (-26 * s, 0, -6), 'bras_droit': (8 * s, 0, 6), 'torse': (6, 5 * s, 0),
                                           'cape': (20 + 6 * c, 0, 0), 'tassette': (12 * abs(s), 0, 0)}), 'catmullrom'))
    P(a, fr, bones=ALL)
    P(a, [(1.0 * i / 8, {'corps': (0, -1.0 * abs(math.cos(2 * math.pi * i / 8)) + 0.4, 0)}, 'catmullrom') for i in range(9)], 'position',
      bones=['corps'])
    shown(a, 1.0)

    # --- javelot (1,4 s, frappe 0,8) : recule l'epaule, le javelot pointe vers l'avant au-dessus de l'epaule, le bras
    #     gauche vise ; puis lancer tendu de tout le corps, suivi du bras ; un nouveau javelot sort du carquois
    a = m.anim('javelot', 1.4, 'once')
    arme = M(jav(165, -70, -80, 10), {'bras_gauche': (85, 0, -10), 'avant_bras_gauche': (0, 0, 0), 'torse': (-14, -35, 0), 'tete': (6, 30, 0),
                                       'cuisse_droite': (16, 0, 0), 'cuisse_gauche': (-22, 0, 0), 'jambe_gauche': (14, 0, 0), 'cape': (-6, 0, 0)})
    lance = M(jav(70, 0, -95, 4), {'bras_gauche': (-30, 0, -20), 'torse': (22, 20, 0), 'tete': (-10, -14, 0),
                                    'cuisse_droite': (-26, 0, 0), 'jambe_droite': (20, 0, 0), 'cuisse_gauche': (14, 0, 0), 'cape': (24, 0, 0)})
    suite = M(lance, {'bras_droit': (-40, 0, 0), 'torse': (6, 6, 0)})
    P(a, [(0, garde), (0.55, arme), (0.7, M(arme, {'torse': (-4, -6, 0)})), (0.8, lance, L), (0.95, suite), (1.15, suite), (1.4, garde)], bones=ALL)
    P(a, [(0, vu), (0.81, vu), (0.83, cache, L), (1.15, cache), (1.3, vu), (1.4, vu)], 'scale', bones=['javelot'])
    P(a, [(0, {'coeur': SC(1)}), (0.6, {'coeur': SC(1.4)}), (0.8, {'coeur': SC(1)}, L), (1.4, {'coeur': SC(1)})], 'scale', bones=['coeur'])

    # --- eventail (1,6 s, frappe 0,9) : croise les bras devant la poitrine (les eclats se forment), puis les ouvre d'un
    #     grand balayage : cinq eclats partent en eventail
    a = m.anim('eventail', 1.6, 'once')
    croise = M(jav(75, 50, -40, -40), {'bras_gauche': (75, 0, 40), 'avant_bras_gauche': (50, 0, 0), 'torse': (18, 0, 0), 'tete': (14, 0, 0),
                                       'cuisse_droite': (-14, 0, 0), 'jambe_droite': (20, 0, 0), 'cuisse_gauche': (-14, 0, 0), 'jambe_gauche': (20, 0, 0)})
    ouvre = M(jav(85, 0, -90, 75), {'bras_gauche': (85, 0, -75), 'avant_bras_gauche': (0, 0, 0), 'torse': (-12, 0, 0), 'tete': (-8, 0, 0),
                                     'cuisse_droite': (10, 0, 0), 'cuisse_gauche': (-18, 0, 0), 'cape': (-10, 0, 0)})
    P(a, [(0, garde), (0.5, croise), (0.8, M(croise, {'torse': (4, 0, 0)})), (0.9, ouvre, L), (1.1, M(ouvre, {'torse': (-4, 0, 0)})),
          (1.3, ouvre), (1.6, garde)], bones=ALL)
    P(a, [(0, {}), (0.5, {'corps': (0, -3, 0)}), (0.9, {'corps': (0, 0, 0)}, L), (1.6, {})], 'position', bones=['corps'])
    P(a, [(0, {'coeur': SC(1)}), (0.7, {'coeur': SC(1.5)}), (0.9, {'coeur': SC(0.9)}, L), (1.6, {'coeur': SC(1)})], 'scale', bones=['coeur'])
    shown(a, 1.6)

    # --- balise (1,8 s, frappe 0,9) : abaisse le javelot derriere lui, le lobe en avant d'un grand mouvement de bas en
    #     haut (0,9), se ramasse, s'evapore (1,35) et reapparait accroupi au point de chute (1,45), frappe le sol, se releve
    a = m.anim('balise', 1.8, 'once')
    bas = M(jav(-55, 10, 30, 12), {'bras_gauche': (40, 0, -20), 'torse': (16, -20, 0), 'tete': (-10, 16, 0),
                                    'cuisse_droite': (-30, 0, 0), 'jambe_droite': (40, 0, 0), 'cuisse_gauche': (10, 0, 0), 'jambe_gauche': (30, 0, 0)})
    lob = M(jav(150, 0, -50, 8), {'bras_gauche': (-40, 0, -30), 'torse': (-18, 16, 0), 'tete': (-20, -10, 0), 'cuisse_droite': (10, 0, 0),
                                   'cuisse_gauche': (-10, 0, 0), 'cape': (10, 0, 0)})
    ramasse = M(jav(-20, 30, 0, 40), {'bras_gauche': (-20, 0, -40), 'torse': (26, 0, 0), 'tete': (-20, 0, 0), 'cuisse_droite': (-60, 0, 0),
                                       'jambe_droite': (80, 0, 0), 'cuisse_gauche': (-60, 0, 0), 'jambe_gauche': (80, 0, 0), 'cape': (-20, 0, 0)})
    sol = M(jav(70, 20, -60, 30), {'bras_gauche': (20, 0, -60), 'torse': (34, 0, 0), 'tete': (-24, 0, 0), 'cuisse_droite': (-80, 0, 0),
                                   'jambe_droite': (100, 0, 0), 'cuisse_gauche': (-40, 0, 0), 'jambe_gauche': (90, 0, 0), 'cape': (40, 0, 0)})
    P(a, [(0, garde), (0.55, bas), (0.9, lob, L), (1.05, lob), (1.3, ramasse), (1.45, sol, L), (1.55, M(sol, {'torse': (4, 0, 0)})), (1.8, garde)],
      bones=ALL)
    P(a, [(0, {}), (0.55, {'corps': (0, -4, 0)}), (0.9, {'corps': (0, 1, 0)}, L), (1.3, {'corps': (0, -6, 0)}), (1.45, {'corps': (0, -9, 0)}, L),
          (1.6, {'corps': (0, -8, 0)}), (1.8, {})], 'position', bones=['corps'])
    P(a, [(0, {'corps': SC(1)}), (1.3, {'corps': SC(1)}), (1.37, {'corps': SC(0.05)}, L), (1.41, {'corps': SC(0.05)}), (1.46, {'corps': SC(1.05)}, L),
          (1.55, {'corps': SC(1)}), (1.8, {'corps': SC(1)})], 'scale', bones=['corps'])
    P(a, [(0, vu), (0.91, vu), (0.93, cache, L), (1.6, cache), (1.75, vu), (1.8, vu)], 'scale', bones=['javelot'])

    # --- degats (0,5 s) : recule d'un pas, buste rejete, cape qui claque
    a = m.anim('degats', 0.5, 'once')
    choc = M(garde, {'torse': (-16, 12, 0), 'tete': (-14, -12, 0), 'bras_gauche': (-30, 0, -30), 'cuisse_droite': (20, 0, 0), 'cape': (24, 0, 0)})
    P(a, [(0, garde), (0.08, choc, L), (0.25, M(choc, {'torse': (6, 0, 0)})), (0.5, garde)], bones=ALL)
    shown(a, 0.5)

    # --- mort (2,0 s, figee) : touche au coeur, lache le javelot, tombe a genoux puis sur le cote
    a = m.anim('mort', 2.0, 'hold')
    touche = M(garde, {'torse': (-20, 0, 0), 'tete': (-24, 0, 0), 'bras_gauche': (60, 0, 10), 'avant_bras_gauche': (90, 0, 0), 'bras_droit': (-20, 0, 30)})
    genoux = M(touche, {'cuisse_droite': (-85, 0, 0), 'jambe_droite': (95, 0, 0), 'cuisse_gauche': (-85, 0, 0), 'jambe_gauche': (95, 0, 0),
                        'torse': (40, 0, 0), 'tete': (30, 0, 0)})
    cote = M(genoux, {'corps': (0, 0, 80), 'bras_droit': (60, 0, 40), 'tete': (0, 0, 10), 'cape': (40, 0, 20)})
    P(a, [(0, garde), (0.25, touche, L), (0.8, genoux, L), (1.0, M(genoux, {'torse': (-6, 0, 0)})), (1.2, genoux), (1.7, cote, L),
          (1.85, M(cote, {'corps': (0, 0, -6)})), (2.0, cote)], bones=ALL)
    P(a, [(0, {}), (0.8, {'corps': (0, -13, 0)}, L), (1.2, {'corps': (0, -13, 0)}), (1.7, {'corps': (4, -22, 0)}, L), (2.0, {'corps': (4, -22, 0)})],
      'position', bones=['corps'])
    P(a, [(0, vu), (0.3, vu), (0.32, cache, L), (2.0, cache)], 'scale', bones=['javelot'])
    P(a, [(0, {'coeur': SC(1)}), (0.25, {'coeur': SC(1.6)}), (1.0, {'coeur': SC(0.3)}), (2.0, {'coeur': SC(0.05)})], 'scale', bones=['coeur'])
