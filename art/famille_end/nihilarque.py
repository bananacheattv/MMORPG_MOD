# -*- coding: utf-8 -*-
"""Nihilarque, l'Archonte du Neant : boss de la famille de l'End, souverain du Dracith, du Necrith, du Golith, du Javelith et
du Fendith. Titan flottant sans jambes : longue robe d'obsidienne etoilee au bas dechiquete qui traine dans une brume de
neant, cuirasse de purpur cerclee d'or, enormes epaulieres herissees de cristaux de chorus, heaume-capuche au masque de
pierre de l'End et aux yeux de neant, couronne de cinq pointes de cristal, halo de neant qui tourne derriere la tete,
quatre eclats de neant en orbite autour du buste. Main droite : une glaive d'obsidienne a lame de neant ; main gauche :
nue, griffue, ou se forme un orbe. Attaques : fauchage (balaie devant lui), orbes (salve de tetes chercheuses), failles
(sous chaque ennemi), pics (trois lignes de pointes), appel (les cinq serviteurs), singularite (aspire tout puis explose)."""
import math

import entity_kit as ek
from entity_kit import stamp, tatter
from style import (C, OBSI, OBSI_FENDUE, OBSI_SOMBRE, PIERRE, PIERRE_FENDUE, PURPUR, PURPUR_SOMBRE, CHORUS, VIDE, OR, CREUX,
                   void_tip, crystal, gold_trim, rune_band, plates, eyes)

KEY = 'nihilarque'
TITLE = "Nihilarque, l'Archonte du Néant"
CLS = 'Nihilarque'
ENTITY_CLASS = 'NihilarqueEntity'
VISIBLE_BOX = (2.4, 4.6, 0)
VIEW_SCALE = 3.0
SHEET_SCALE = 1.8
GIF_SCALE = 2.0
NOMS = ("Nihilarque, l'Archonte du Néant", 'Nihilarch, the Void Archon')
SONS = {
    'eveil': (1, "L'Archonte du Néant s'éveille", 'The Void Archon awakens'),
    'rugissement': (1, "L'Archonte rugit", 'The Archon roars'),
    'fauchage': (1, 'Une glaive de néant fauche', 'A void glaive sweeps'),
    'orbes': (1, "Des orbes de néant s'assemblent", 'Void orbs gather'),
    'failles': (1, "Des failles s'ouvrent partout", 'Rifts tear open'),
    'pics': (1, 'Le sol se hérisse de pointes', 'The ground bristles with spikes'),
    'appel': (1, "L'Archonte appelle ses serviteurs", 'The Archon summons its servants'),
    'singularite': (1, 'Une singularité aspire tout', 'A singularity pulls everything'),
    'implosion': (1, 'La singularité explose', 'The singularity explodes'),
    'flottement': (2, "La robe de l'Archonte ondule", "The Archon's robe ripples"),
    'cri': (2, "L'Archonte gronde de douleur", 'The Archon growls in pain'),
    'mort': (1, "L'Archonte du Néant se disloque", 'The Void Archon breaks apart'),
    'ambiance': (2, "L'Archonte murmure dans le vide", 'The Archon whispers into the void'),
}
FRAPPES = {'eveil': 2.0, 'fauchage': 0.8, 'orbes': 0.9, 'failles': 1.0, 'pics': 0.85, 'appel': 1.3, 'singularite': 2.2}

BRAS = ['bras_droit', 'avant_bras_droit', 'main_droite', 'bras_gauche', 'avant_bras_gauche', 'main_gauche']
ROBE = ['robe_bas', 'robe_avant', 'robe_arriere', 'robe_droite', 'robe_gauche']
ECLATS = ['eclat_0', 'eclat_1', 'eclat_2', 'eclat_3']
MASQUE = stamp(['..........', '.aGGa.aGGa', '..........', '...kkkk...', '....kk....'], C, glow='Gga', ay='c', dy=0)
SCEAU = stamp(['..G..', '.gAg.', 'GAKAG', '.gAg.', '..G..'], C, glow='GgA', ay='c')


def build():
    m = ek.Model(KEY, TITLE)
    m.bone('racine', (0, 0, 0))
    co = m.bone('corps', (0, 44, 0), 'racine')
    # brume de neant sous la robe (il flotte)
    br = m.bone('brume', (0, 10, 0), co)
    m.cube(br, 'brume_c', (-9, 4, -7), (18, 6, 14), VIDE, deco={'*': [void_tip]})
    # robe : taille, jupe longue dechiquetee, quatre pans qui ondulent
    m.cube(co, 'robe_taille', (-12, 36, -9), (24, 12, 18), PURPUR_SOMBRE, deco={'sides': [rune_band]})
    m.cube(co, 'ceinture', (-12.5, 42, -9.5), (25, 3, 19), OR, deco={'sides': [gold_trim]})
    m.cube(co, 'ceinture_sceau', (-2.5, 40, -10.5), (5, 5, 1), VIDE, deco={'north': [SCEAU]})
    rb = m.bone('robe_bas', (0, 37, 0), co)
    m.cube(rb, 'jupe', (-14, 12, -11), (28, 25, 22), OBSI, deco={'*': [tatter(6, 1.1)], 'sides': [rune_band]})
    for nom, frm, size, piv, mat, seed in (('robe_avant', (-7, 6, -12), (14, 31, 1), (0, 37, -11.5), PURPUR, 2.3),
                                           ('robe_arriere', (-10, 2, 11), (20, 35, 1), (0, 37, 11.5), OBSI_SOMBRE, 3.1),
                                           ('robe_droite', (14, 8, -6), (1, 29, 12), (14.5, 37, 0), PURPUR_SOMBRE, 4.7),
                                           ('robe_gauche', (-15, 8, -6), (1, 29, 12), (-14.5, 37, 0), PURPUR_SOMBRE, 5.9)):
        b = m.bone(nom, piv, co)
        m.cube(b, nom + '_c', frm, size, mat, deco={'*': [tatter(5, seed)], 'sides': [plates] if mat is PURPUR else []})
    # torse : ventre d'obsidienne fendue, cuirasse de purpur cerclee d'or, coeur de neant
    to = m.bone('torse', (0, 47, 0), co)
    m.cube(to, 'ventre', (-10, 47, -7), (20, 12, 14), OBSI_FENDUE)
    m.cube(to, 'cuirasse', (-15, 58, -10), (30, 20, 19), PURPUR, deco={'sides': [plates]})
    m.cube(to, 'col', (-11, 76, -8), (22, 5, 16), OBSI, deco={'sides': [rune_band]})
    m.cube(to, 'cerclage', (-15.5, 60, -10.5), (31, 2, 20), OR, deco={'sides': [gold_trim]})
    cr = m.bone('coeur', (0, 68, -11), to)
    m.cube(cr, 'coeur_gemme', (-3, 65, -12), (6, 6, 2), VIDE)
    m.cube(cr, 'coeur_serti', (-4, 64, -11), (8, 8, 1), OR, deco={'sides': [gold_trim]})
    # epaulieres herissees de cristaux
    for side, sx in (('droite', 1), ('gauche', -1)):
        ep = m.bone(f'epauliere_{side}', (17 * sx, 76, 0), to)
        m.cube(ep, f'epauliere_{side}_c', (17 * sx - 7, 72, -8), (14, 9, 16), OBSI, deco={'sides': [rune_band], 'up': [plates]}, share='epauliere',
               mirror=sx < 0)
        m.cube(ep, f'epauliere_{side}_bord', (17 * sx - 7.5, 71, -8.5), (15, 2, 17), OR, share='epauliere_bord')
        for k, (dx, dz, h, rz) in enumerate(((2, -4, 12, 12), (5, 2, 9, 26), (-1, 4, 7, 6))):
            cb = m.bone(f'cristal_{side}_{k}', (17 * sx + dx * sx, 81, dz), ep, rot=(0, 0, -rz * sx))
            m.cube(cb, f'cristal_{side}_{k}_c', (17 * sx + dx * sx - 1.5, 81, dz - 1.5), (3, h, 3), CHORUS, deco={'sides': [crystal], 'up': [void_tip]},
                   share=f'cristal_{k}')
    # tete : heaume-capuche, masque de pierre de l'End, couronne de cristal, halo
    te = m.bone('tete', (0, 81, 0), to)
    m.cube(te, 'heaume', (-8, 81, -7), (16, 17, 15), OBSI, deco={'sides': [rune_band]})
    m.cube(te, 'masque', (-6, 82, -8), (12, 12, 1), PIERRE, deco={'north': [MASQUE]})
    m.cube(te, 'visiere', (-8, 94, -9), (16, 3, 3), OBSI_FENDUE)
    m.cube(te, 'mentonniere', (-5, 81, -8.5), (10, 2, 1), OR)
    co_ = m.bone('couronne', (0, 98, 0), te)
    m.cube(co_, 'couronne_cercle', (-8.5, 97, -7.5), (17, 3, 16), OR, deco={'sides': [gold_trim]})
    for k, (x, h, rz) in enumerate(((-6, 7, 18), (-3, 10, 8), (0, 13, 0), (3, 10, -8), (6, 7, -18))):
        p = m.bone(f'pointe_{k}', (x, 100, -6), co_, rot=(-12, 0, rz))
        m.cube(p, f'pointe_{k}_c', (x - 1, 100, -7), (2, h, 2), CHORUS, deco={'sides': [crystal], 'up': [void_tip]}, share=f'pointe_{k}')
    ha = m.bone('halo', (0, 92, 12), te)
    for k in range(10):
        ang = 2 * math.pi * k / 10
        x, y = round(15 * math.cos(ang)), round(92 + 15 * math.sin(ang))
        m.cube(ha, f'halo_{k}', (x - 1.5, y - 1.5, 11), (3, 3, 2), VIDE, deco={'*': [void_tip]}, share='halo')
    # eclats en orbite autour du buste
    for k in range(4):
        ang = 2 * math.pi * k / 4 + math.pi / 4
        x, z = round(24 * math.cos(ang)), round(24 * math.sin(ang))
        e = m.bone(f'eclat_{k}', (x, 62, z), co)
        m.cube(e, f'eclat_{k}_c', (x - 2, 58, z - 2), (4, 8, 4), CHORUS, deco={'sides': [crystal], 'up': [void_tip], 'down': [void_tip]}, share='eclat')
    # bras : epaule, avant-bras gantelet, mains griffues ; glaive dans la droite, orbe dans la gauche
    for side, sx in (('droit', 1), ('gauche', -1)):
        fem = 'droite' if sx > 0 else 'gauche'
        b = m.bone(f'bras_{side}', (18 * sx, 72, 0), to)
        m.cube(b, f'bras_{side}_haut', (18 * sx - 4, 54, -4), (8, 18, 8), PURPUR_SOMBRE, deco={'sides': [plates]}, share='bras_haut', mirror=sx < 0)
        ab = m.bone(f'avant_bras_{side}', (18 * sx, 54, 0), b)
        m.cube(ab, f'avant_bras_{side}_c', (18 * sx - 5, 37, -5), (10, 17, 10), OBSI, deco={'sides': [rune_band]}, share='gantelet', mirror=sx < 0)
        m.cube(ab, f'avant_bras_{side}_garde', (18 * sx - 5.5, 49, -5.5), (11, 3, 11), OR, share='gantelet_or')
        m.cube(ab, f'avant_bras_{side}_aileron', (18 * sx + (5 if sx > 0 else -7), 40, -2), (2, 12, 4), CHORUS, deco={'sides': [crystal]},
               share='aileron')
        mn = m.bone(f'main_{fem}', (18 * sx, 37, 0), ab)
        m.cube(mn, f'main_{fem}_c', (18 * sx - 4, 30, -4), (8, 7, 8), OBSI_SOMBRE, share='main')
        for k, dx in enumerate((-3, 0, 3)):
            m.cube(mn, f'main_{fem}_griffe_{k}', (18 * sx + dx - 0.5, 26, -4.5), (1, 4, 1), CHORUS, deco={'*': [void_tip]}, share='griffe')
    # glaive : hampe le long de -z depuis la main droite (avant-bras a l'horizontale = glaive debout)
    gl = m.bone('glaive', (18, 33, 0), 'main_droite')
    m.cube(gl, 'glaive_hampe', (17, 32, -46), (2, 2, 66), OBSI_SOMBRE, deco={'sides': [rune_band]})
    m.cube(gl, 'glaive_talon', (16, 31, 19), (4, 4, 3), OR)
    m.cube(gl, 'glaive_garde', (14, 30, -50), (8, 6, 4), OR, deco={'sides': [gold_trim]})
    m.cube(gl, 'glaive_gemme', (16, 31, -51), (4, 4, 1), VIDE)
    m.cube(gl, 'glaive_lame', (17, 27, -74), (2, 9, 24), OBSI, deco={'sides': [rune_band]})
    m.cube(gl, 'glaive_fil', (17, 25, -72), (2, 2, 20), VIDE)
    m.cube(gl, 'glaive_crochet', (17, 33, -60), (2, 6, 6), OBSI_FENDUE)
    m.cube(gl, 'glaive_pointe', (17, 28, -78), (2, 6, 4), VIDE, deco={'*': [void_tip]})
    # orbe de la main gauche (cache au repos)
    ob = m.bone('orbe', (-18, 22, -2), 'main_gauche')
    m.cube(ob, 'orbe_c', (-22, 18, -6), (8, 8, 8), VIDE, deco={'*': [void_tip]})
    return m


COLORS = {'racine': 0, 'corps': 1, 'torse': 1, 'coeur': 5, 'tete': 2, 'couronne': 3, 'halo': 5, 'glaive': 3, 'orbe': 5}


def animations(m):
    M, SC = ek.M, ek.SC
    L = 'linear'
    ALL = BRAS + ROBE + ['corps', 'torse', 'tete', 'glaive', 'brume']
    DOS = ('corps', 'torse', 'tete')

    def P(a, frames, channel='rotation', interp=None, bones=None):
        if channel == 'rotation':
            frames = [(f[0], {k: ((-v[0], v[1], v[2]) if k in DOS else v) for k, v in f[1].items()}) + tuple(f[2:]) for f in frames]
        return ek.key_poses(a, frames, channel, interp, bones)

    cache = {'orbe': SC(0.001)}

    def orbe(a, T, keys=None):
        P(a, keys or [(0, cache), (T, cache)], 'scale', bones=['orbe'])

    def halo(a, T, turns=1.0):
        n = 8
        P(a, [(T * i / n, {'halo': (0, 0, 360.0 * turns * i / n)}, L) for i in range(n + 1)], bones=['halo'])

    def orbit(a, T, turns=1.0, r_scale=None, lift=None):
        """Les eclats tournent autour du buste (position relative a leur place de repos)."""
        for k in range(4):
            a0 = 2 * math.pi * k / 4 + math.pi / 4
            x0, z0 = round(24 * math.cos(a0)), round(24 * math.sin(a0))
            frames = []
            for i in range(9):
                t = T * i / 8
                rs = r_scale(t) if r_scale else 1.0
                ang = a0 + 2 * math.pi * turns * i / 8
                dy = (lift(t) if lift else 0.0) + 2.5 * math.sin(2 * math.pi * i / 8 * 2 + k)
                frames.append((t, {f'eclat_{k}': (24 * rs * math.cos(ang) - x0, dy, 24 * rs * math.sin(ang) - z0)}, 'catmullrom'))
            P(a, frames, 'position', bones=[f'eclat_{k}'])
            P(a, [(T * i / 8, {f'eclat_{k}': (0, 45 * i * turns, 20 * math.sin(i))}, 'catmullrom') for i in range(9)], bones=[f'eclat_{k}'])

    def heart(a, T, beats):
        P(a, [(t, {'coeur': SC(v)}) for t, v in beats] + [(T, {'coeur': SC(1)})], 'scale', bones=['coeur'])

    def float_y(a, T, amp=2.0, base=0.0, extra=None):
        frames = [(T * i / 8, {'corps': (0, base + amp * math.sin(2 * math.pi * i / 8), 0)}, 'catmullrom') for i in range(9)]
        P(a, extra or frames, 'position', bones=['corps'])

    # garde : buste droit, glaive debout dans la droite, main gauche ouverte en avant, robe un peu en arriere
    garde = {'bras_droit': (16, 0, 12), 'avant_bras_droit': (74, 0, 0), 'main_droite': (0, 0, 0), 'glaive': (6, 0, 0),
             'bras_gauche': (10, 0, -14), 'avant_bras_gauche': (36, 0, 0), 'main_gauche': (10, 0, 0),
             'torse': (4, 0, 0), 'tete': (-6, 0, 0), 'robe_bas': (-4, 0, 0), 'robe_arriere': (-8, 0, 0), 'robe_avant': (4, 0, 0)}
    ROBE_BASE = {'robe_bas': (-4, 0, 0), 'robe_arriere': (-8, 0, 0), 'robe_avant': (4, 0, 0)}

    def robe_sway(a, T, amp=(5, 8, 6, 7, 7), base=None):
        ek.sway(a, ROBE, T, amp, axis=0, phase_step=0.2, base=base or ROBE_BASE)

    ALL_NOROBE = [b for b in ALL if b not in ROBE]

    # --- repos (3 s) : flotte en ondulant, la tete balaie l'arene, le halo tourne, les eclats orbitent, le coeur bat
    a = m.anim('repos', 3.0, 'loop')
    P(a, [(0, garde), (0.75, M(garde, {'tete': (0, 18, 0), 'torse': (-2, 6, 0)})), (1.5, M(garde, {'torse': (-4, 0, 0), 'bras_gauche': (6, 0, 0)})),
          (2.25, M(garde, {'tete': (0, -18, 0), 'torse': (-2, -6, 0)})), (3.0, garde)], bones=ALL_NOROBE)
    robe_sway(a, 3.0)
    float_y(a, 3.0)
    halo(a, 3.0, 0.5)
    orbit(a, 3.0, 0.5)
    heart(a, 3.0, [(0, 1), (0.25, 1.25), (0.5, 1), (1.5, 1), (1.75, 1.25), (2.0, 1)])
    orbe(a, 3.0)
    P(a, [(0, {'brume': SC(1)}), (1.5, {'brume': (1.15, 0.8, 1.15)}), (3.0, {'brume': SC(1)})], 'scale', bones=['brume'])

    # --- vol (2 s) : glisse en avant, buste penche, robe et pans tires vers l'arriere
    a = m.anim('vol', 2.0, 'loop')
    vol = M(garde, {'torse': (12, 0, 0), 'corps': (8, 0, 0), 'tete': (-10, 0, 0), 'bras_gauche': (-14, 0, -10), 'bras_droit': (-6, 0, 0)})
    P(a, [(0, vol), (1.0, M(vol, {'corps': (0, 0, 3), 'torse': (0, 5, 0)})), (2.0, vol)], bones=ALL_NOROBE)
    robe_sway(a, 2.0, amp=(6, 10, 8, 8, 8), base={'robe_bas': (-14, 0, 0), 'robe_arriere': (-26, 0, 0), 'robe_avant': (-10, 0, 0),
                                                 'robe_droite': (0, 0, 0), 'robe_gauche': (0, 0, 0)})
    float_y(a, 2.0, 1.5, 1.0)
    halo(a, 2.0, 0.5)
    orbit(a, 2.0, 0.5)
    orbe(a, 2.0)

    # --- eveil (3 s, rugit a 2,0) : replie sur lui-meme au ras du sol, la tete basse, il se deplie, s'eleve, ouvre les bras
    #     et rugit, couronne et halo s'embrasent
    a = m.anim('eveil', 3.0, 'once')
    replie = M(garde, {'torse': (40, 0, 0), 'tete': (30, 0, 0), 'bras_droit': (40, 0, -20), 'avant_bras_droit': (40, 0, 0),
                       'bras_gauche': (50, 0, 20), 'avant_bras_gauche': (70, 0, 0), 'robe_bas': (10, 0, 0)})
    ouvre = M(garde, {'torse': (-18, 0, 0), 'tete': (-26, 0, 0), 'bras_droit': (-20, 0, 70), 'avant_bras_droit': (40, 0, 0),
                      'bras_gauche': (-20, 0, -70), 'avant_bras_gauche': (20, 0, 0), 'main_gauche': (-30, 0, 0), 'robe_avant': (-16, 0, 0),
                      'robe_droite': (0, 0, 18), 'robe_gauche': (0, 0, -18)})
    P(a, [(0, replie), (0.8, replie), (1.6, M(garde, {'torse': (8, 0, 0)})), (1.85, M(ouvre, {'torse': (8, 0, 0)})), (2.0, ouvre, L),
          (2.6, M(ouvre, {'torse': (-4, 0, 0)})), (3.0, garde)], bones=ALL)
    P(a, [(0, {'corps': (0, -24, 0)}), (0.8, {'corps': (0, -24, 0)}), (1.6, {'corps': (0, 2, 0)}), (2.0, {'corps': (0, 6, 0)}), (3.0, {})], 'position',
      bones=['corps'])
    P(a, [(0, {'couronne': SC(0.2), 'halo': SC(0.001)}), (0.8, {'couronne': SC(0.2), 'halo': SC(0.001)}), (1.6, {'couronne': SC(0.9), 'halo': SC(0.6)}),
          (2.0, {'couronne': SC(1.3), 'halo': SC(1.35)}, L), (2.6, {'couronne': SC(1.0), 'halo': SC(1.0)}), (3.0, {'couronne': SC(1), 'halo': SC(1)})],
      'scale', bones=['couronne', 'halo'])
    orbit(a, 3.0, 1.0, r_scale=lambda t: 0.2 + 0.8 * min(1.0, max(0.0, (t - 0.8) / 1.2)), lift=lambda t: -20 * max(0.0, 1 - t / 1.6))
    heart(a, 3.0, [(0, 0.3), (0.8, 0.3), (1.9, 1.5), (2.0, 0.9), (2.3, 1.2)])
    orbe(a, 3.0)

    # --- fauchage (1,6 s, frappe 0,8) : arme la glaive loin a droite, buste tourne, puis la fait passer devant lui de droite a
    #     gauche a l'horizontale
    a = m.anim('fauchage', 1.6, 'once')
    arme = M(garde, {'torse': (-6, -45, 0), 'tete': (0, 30, 0), 'bras_droit': (60, 0, 70), 'avant_bras_droit': (30, 0, 0), 'glaive': (-10, 0, 0),
                     'bras_gauche': (30, 0, -30), 'robe_avant': (0, 0, 10)})
    fauche = M(garde, {'torse': (14, 55, 0), 'tete': (-6, -30, 0), 'bras_droit': (85, 0, -20), 'avant_bras_droit': (10, 0, 0), 'glaive': (-20, 0, 0),
                       'bras_gauche': (-20, 0, -50), 'robe_avant': (0, 0, -14), 'robe_droite': (0, 0, -16)})
    P(a, [(0, garde), (0.55, arme), (0.7, M(arme, {'torse': (0, -6, 0)})), (0.8, fauche, L), (0.92, M(fauche, {'torse': (0, 6, 0)})), (1.15, fauche),
          (1.6, garde)], bones=ALL)
    P(a, [(0, {}), (0.55, {'corps': (0, 4, 2)}), (0.8, {'corps': (0, -2, -6)}, L), (1.15, {'corps': (0, -2, -6)}), (1.6, {})], 'position', bones=['corps'])
    halo(a, 1.6, 0.3)
    orbit(a, 1.6, 0.4)
    orbe(a, 1.6)

    # --- orbes (1,8 s, frappe 0,9) : ramene la main gauche contre le coeur, un orbe y grossit, puis il tend le bras et le
    #     lance (la salve part du poing)
    a = m.anim('orbes', 1.8, 'once')
    charge = M(garde, {'bras_gauche': (50, 0, 20), 'avant_bras_gauche': (90, 0, 0), 'main_gauche': (20, 0, 0), 'torse': (-8, 16, 0), 'tete': (6, -10, 0)})
    lance = M(garde, {'bras_gauche': (88, 0, -6), 'avant_bras_gauche': (6, 0, 0), 'main_gauche': (-20, 0, 0), 'torse': (12, -20, 0), 'tete': (-4, 10, 0),
                      'bras_droit': (0, 0, 24)})
    P(a, [(0, garde), (0.6, charge), (0.8, M(charge, {'torse': (-4, 6, 0)})), (0.9, lance, L), (1.25, lance), (1.8, garde)], bones=ALL)
    orbe(a, 1.8, [(0, cache), (0.2, {'orbe': SC(0.3)}), (0.8, {'orbe': SC(1.6)}), (0.9, {'orbe': SC(2.0)}, L), (0.95, cache, L), (1.8, cache)])
    halo(a, 1.8, 0.4)
    orbit(a, 1.8, 0.8)
    heart(a, 1.8, [(0, 1), (0.8, 1.5), (0.9, 0.8)])
    float_y(a, 1.8, 1.5)

    # --- failles (1,8 s, frappe 1,0) : leve les deux bras au ciel, puis plaque les paumes vers le sol de toute sa hauteur
    a = m.anim('failles', 1.8, 'once')
    leve = M(garde, {'bras_droit': (165, 0, 20), 'avant_bras_droit': (10, 0, 0), 'bras_gauche': (165, 0, -20), 'avant_bras_gauche': (10, 0, 0),
                     'torse': (-18, 0, 0), 'tete': (-22, 0, 0), 'glaive': (40, 0, 0)})
    plaque = M(garde, {'bras_droit': (40, 0, 40), 'avant_bras_droit': (20, 0, 0), 'bras_gauche': (40, 0, -40), 'avant_bras_gauche': (20, 0, 0),
                       'main_gauche': (60, 0, 0), 'torse': (30, 0, 0), 'tete': (-20, 0, 0), 'robe_droite': (0, 0, 20), 'robe_gauche': (0, 0, -20)})
    P(a, [(0, garde), (0.65, leve), (0.85, M(leve, {'torse': (-4, 0, 0)})), (1.0, plaque, L), (1.1, M(plaque, {'torse': (4, 0, 0)})), (1.35, plaque),
          (1.8, garde)], bones=ALL)
    P(a, [(0, {}), (0.65, {'corps': (0, 8, 0)}), (1.0, {'corps': (0, -6, 0)}, L), (1.35, {'corps': (0, -6, 0)}), (1.8, {})], 'position', bones=['corps'])
    halo(a, 1.8, 0.6)
    orbit(a, 1.8, 0.6, lift=lambda t: 10 * math.sin(math.pi * min(1.0, t / 1.0)))
    heart(a, 1.8, [(0, 1), (0.85, 1.5), (1.0, 0.8)])
    orbe(a, 1.8)

    # --- pics (1,6 s, frappe 0,85) : leve la glaive a deux mains et en plante le talon dans le sol devant lui
    a = m.anim('pics', 1.6, 'once')
    hisse = M(garde, {'bras_droit': (150, 0, -4), 'avant_bras_droit': (30, 0, 0), 'glaive': (-40, 0, 0), 'bras_gauche': (150, 0, 16),
                      'avant_bras_gauche': (30, 0, 0), 'torse': (-14, 0, 0), 'tete': (-10, 0, 0)})
    plante = M(garde, {'bras_droit': (70, 0, -10), 'avant_bras_droit': (40, 0, 0), 'glaive': (60, 0, 0), 'bras_gauche': (70, 0, 24),
                       'avant_bras_gauche': (40, 0, 0), 'torse': (26, 0, 0), 'tete': (-16, 0, 0)})
    P(a, [(0, garde), (0.55, hisse), (0.72, M(hisse, {'torse': (-4, 0, 0)})), (0.85, plante, L), (0.95, M(plante, {'torse': (4, 0, 0)})), (1.2, plante),
          (1.6, garde)], bones=ALL)
    P(a, [(0, {}), (0.55, {'corps': (0, 6, 0)}), (0.85, {'corps': (0, -8, -3)}, L), (1.2, {'corps': (0, -8, -3)}), (1.6, {})], 'position', bones=['corps'])
    halo(a, 1.6, 0.3)
    orbit(a, 1.6, 0.4)
    heart(a, 1.6, [(0, 1), (0.7, 1.4), (0.85, 0.8)])
    orbe(a, 1.6)

    # --- appel (2,2 s, frappe 1,3) : brandit la glaive vers le ciel, tete en arriere, et appelle ses serviteurs
    a = m.anim('appel', 2.2, 'once')
    brandit = M(garde, {'bras_droit': (170, 0, 10), 'avant_bras_droit': (-10, 0, 0), 'glaive': (-60, 0, 0), 'bras_gauche': (-10, 0, -60),
                        'avant_bras_gauche': (30, 0, 0), 'torse': (-22, 0, 0), 'tete': (-34, 0, 0), 'robe_avant': (-14, 0, 0)})
    P(a, [(0, garde), (0.7, M(brandit, {'torse': (10, 0, 0), 'bras_droit': (-30, 0, 0)})), (1.1, brandit), (1.3, M(brandit, {'torse': (-6, 0, 0)}), L),
          (1.8, brandit), (2.2, garde)], bones=ALL)
    P(a, [(0, {}), (1.1, {'corps': (0, 10, 0)}), (1.3, {'corps': (0, 12, 0)}), (1.8, {'corps': (0, 10, 0)}), (2.2, {})], 'position', bones=['corps'])
    P(a, [(0, {'couronne': SC(1), 'halo': SC(1)}), (1.1, {'couronne': SC(1.1), 'halo': SC(1.1)}), (1.3, {'couronne': SC(1.35), 'halo': SC(1.5)}, L),
          (1.8, {'couronne': SC(1.15), 'halo': SC(1.2)}), (2.2, {'couronne': SC(1), 'halo': SC(1)})], 'scale', bones=['couronne', 'halo'])
    orbit(a, 2.2, 1.0, lift=lambda t: 16 * math.sin(math.pi * t / 2.2))
    heart(a, 2.2, [(0, 1), (1.2, 1.5), (1.3, 0.9), (1.5, 1.3)])
    orbe(a, 2.2)

    # --- singularite (3,0 s, frappe 2,2) : s'eleve, bras grands ouverts, les eclats foncent vers son coeur qui grossit (il
    #     aspire tout), puis il referme les bras d'un coup : implosion
    a = m.anim('singularite', 3.0, 'once')
    ecarte = M(garde, {'bras_droit': (40, 0, 90), 'avant_bras_droit': (20, 0, 0), 'bras_gauche': (40, 0, -90), 'avant_bras_gauche': (20, 0, 0),
                       'main_gauche': (-20, 0, 0), 'torse': (-14, 0, 0), 'tete': (-20, 0, 0), 'robe_droite': (0, 0, 24), 'robe_gauche': (0, 0, -24),
                       'robe_avant': (-20, 0, 0), 'robe_arriere': (16, 0, 0)})
    ferme = M(garde, {'bras_droit': (90, 0, -30), 'avant_bras_droit': (30, 0, 0), 'bras_gauche': (90, 0, 30), 'avant_bras_gauche': (30, 0, 0),
                      'torse': (24, 0, 0), 'tete': (-10, 0, 0), 'robe_avant': (16, 0, 0)})
    P(a, [(0, garde), (0.6, ecarte), (1.2, M(ecarte, {'torse': (-4, 0, 0)})), (1.9, M(ecarte, {'bras_droit': (0, 0, 10), 'bras_gauche': (0, 0, -10),
                                                                                                    'torse': (-6, 0, 0)})),
          (2.2, ferme, L), (2.35, M(ferme, {'torse': (6, 0, 0)})), (2.6, ferme), (3.0, garde)], bones=ALL)
    P(a, [(0, {}), (0.6, {'corps': (0, 12, 0)}), (1.9, {'corps': (0, 16, 0)}), (2.2, {'corps': (0, 6, 0)}, L), (2.6, {'corps': (0, 6, 0)}), (3.0, {})],
      'position', bones=['corps'])
    orbit(a, 3.0, 2.0, r_scale=lambda t: max(0.1, 1.0 - 0.9 * min(1.0, t / 2.1)) if t < 2.2 else 1.0)
    heart(a, 3.0, [(0, 1), (0.6, 1.4), (1.5, 1.8), (2.1, 2.3), (2.2, 0.6, ), (2.5, 1.2)])
    halo(a, 3.0, 1.5)
    orbe(a, 3.0)

    # --- degats (0,5 s) : encaisse, le buste recule, la tete se tourne
    a = m.anim('degats', 0.5, 'once')
    choc = M(garde, {'torse': (-16, 12, 0), 'tete': (-12, -18, 0), 'bras_droit': (-20, 0, 24), 'bras_gauche': (-20, 0, -26),
                     'robe_avant': (-10, 0, 0)})
    P(a, [(0, garde), (0.1, choc, L), (0.25, M(choc, {'torse': (4, 0, 0)})), (0.5, garde)], bones=ALL)
    heart(a, 0.5, [(0, 1), (0.1, 0.5), (0.3, 1.3)])
    orbe(a, 0.5)

    # --- mort (3,0 s, figee) : la couronne se brise, il se tord vers le ciel, puis s'affaisse et la robe vide retombe au sol ;
    #     le halo s'eteint, la glaive tombe
    a = m.anim('mort', 3.0, 'hold')
    tord = M(garde, {'torse': (-30, 20, 0), 'tete': (-40, 0, 0), 'bras_droit': (-30, 0, 80), 'bras_gauche': (-30, 0, -80), 'avant_bras_droit': (10, 0, 0),
                     'robe_avant': (-20, 0, 0)})
    effondre = M(garde, {'torse': (70, 0, 0), 'tete': (30, 0, 0), 'bras_droit': (10, 0, 40), 'avant_bras_droit': (0, 0, 0), 'glaive': (90, 0, 0),
                         'bras_gauche': (10, 0, -40), 'robe_bas': (0, 0, 0), 'robe_avant': (40, 0, 0), 'robe_arriere': (-40, 0, 0),
                         'robe_droite': (0, 0, 40), 'robe_gauche': (0, 0, -40)})
    P(a, [(0, garde), (0.5, tord), (0.9, M(tord, {'torse': (-6, 0, 0)})), (1.8, effondre, L), (2.0, M(effondre, {'torse': (-6, 0, 0)})), (3.0, effondre)],
      bones=ALL)
    P(a, [(0, {}), (0.5, {'corps': (0, 8, 0)}), (1.8, {'corps': (0, -30, 0)}, L), (3.0, {'corps': (0, -32, 0)})], 'position', bones=['corps'])
    P(a, [(0, {'couronne': SC(1), 'halo': SC(1), 'coeur': SC(1), 'brume': SC(1)}), (0.4, {'couronne': SC(1.4), 'halo': SC(1.4), 'coeur': SC(1.6),
                                                                                         'brume': SC(1)}),
          (0.55, {'couronne': SC(0.001), 'halo': SC(1.6), 'coeur': SC(1.4), 'brume': SC(1)}, L),
          (1.6, {'couronne': SC(0.001), 'halo': SC(0.001), 'coeur': SC(0.5), 'brume': SC(0.5)}),
          (3.0, {'couronne': SC(0.001), 'halo': SC(0.001), 'coeur': SC(0.05), 'brume': SC(0.001)})], 'scale', bones=['couronne', 'halo', 'coeur', 'brume'])
    orbit(a, 3.0, 0.3, lift=lambda t: -40 * min(1.0, t / 1.8))
    orbe(a, 3.0)
