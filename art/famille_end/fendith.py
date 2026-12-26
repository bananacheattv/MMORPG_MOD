# -*- coding: utf-8 -*-
"""Fendith : duelliste du Neant, guerrier de corps a corps de la famille de l'End. Silhouette souple et ramassee,
capuche d'obsidienne etoilee aux deux cornes de chorus, masque de pierre de l'End fendu d'une fente de neant, longue
echarpe de purpur dechiquetee, cuirasse legere, gantelets a griffes et deux lames courbes d'obsidienne au fil de neant.
Fonce sur sa cible. Attaques : enchainement (trois taillades : droite, gauche, double plongeante), estoc fantome
(disparait et reapparait dans le dos de la cible pour la transpercer), tourbillon (tourne sur lui-meme lames
tendues dans un vortex de neant)."""
import entity_kit as ek
from entity_kit import stamp, tatter
from style import (C, OBSI, OBSI_FENDUE, OBSI_SOMBRE, PIERRE, PURPUR, PURPUR_SOMBRE, CHORUS, VIDE, OR,
                   void_tip, crystal, gold_trim, rune_band, plates)

KEY = 'fendith'
TITLE = 'Fendith'
CLS = 'Fendith'
ENTITY_CLASS = 'FendithEntity'
VISIBLE_BOX = (1.4, 2.2, 0)
VIEW_SCALE = 5.0
SHEET_SCALE = 3.0
GIF_SCALE = 3.0
NOMS = ('Fendith', 'Fendith')
SONS = {
    'taillade': (3, 'Une lame de néant tranche', 'A void blade slashes'),
    'touche': (2, 'Une lame frappe', 'A blade hits'),
    'disparition': (1, 'Le Fendith disparaît', 'Fendith vanishes'),
    'estoc': (1, 'Le Fendith transperce', 'Fendith thrusts'),
    'tourbillon': (1, 'Un tourbillon de lames', 'A whirl of blades'),
    'pas': (3, 'Des pas légers', 'Light steps'),
    'cri': (2, 'Le Fendith siffle', 'Fendith hisses'),
    'mort': (1, "Le Fendith s'effondre", 'Fendith collapses'),
    'ambiance': (2, 'Des lames tintent', 'Blades ring'),
}
FRAPPES = {'enchainement': 0.45, 'estoc': 0.9, 'tourbillon': 0.8}

BRAS = ['bras_droit', 'avant_bras_droit', 'main_droite', 'bras_gauche', 'avant_bras_gauche', 'main_gauche']
JAMBES = ['cuisse_droite', 'jambe_droite', 'cuisse_gauche', 'jambe_gauche']
MASQUE = stamp(['......', 'aGGGGa', '......', '..KK..'], C, glow='Gga', ay='c', dy=0)


def build():
    m = ek.Model(KEY, TITLE)
    m.bone('racine', (0, 0, 0))
    co = m.bone('corps', (0, 31, 0), 'racine')
    m.cube(co, 'bassin', (-5.5, 27, -3), (11, 7, 6), OBSI)
    m.cube(co, 'ceinture', (-6, 31, -3.5), (12, 2, 7), OR, deco={'sides': [gold_trim]})
    pa = m.bone('pagne', (0, 31, -3.5), co)
    m.cube(pa, 'pagne_avant', (-3.5, 19, -4), (7, 12, 1), PURPUR, deco={'*': [tatter(3, 0.7)], 'sides': [rune_band]})
    for side, sx in (('droite', 1), ('gauche', -1)):
        cu = m.bone(f'cuisse_{side}', (3.2 * sx, 28, 0), co)
        m.cube(cu, f'cuisse_{side}_c', (3.2 * sx - 2.5, 16, -2.5), (5, 13, 5), OBSI_SOMBRE, share='cuisse', mirror=sx < 0)
        ja = m.bone(f'jambe_{side}', (3.2 * sx, 16, 0), cu)
        m.cube(ja, f'jambe_{side}_c', (3.2 * sx - 2.5, 2, -2.5), (5, 15, 5), PURPUR_SOMBRE, deco={'sides': [plates]}, share='jambe', mirror=sx < 0)
        m.cube(ja, f'jambe_{side}_genou', (3.2 * sx - 2, 12, -3.5), (4, 4, 1), OBSI_FENDUE, share='genou')
        m.cube(ja, f'jambe_{side}_pied', (3.2 * sx - 2.5, 0, -4.5), (5, 3, 7), OBSI, share='pied', mirror=sx < 0)
    to = m.bone('torse', (0, 33, 0), co)
    m.cube(to, 'ventre', (-4.5, 33, -2.5), (9, 8, 5), OBSI_FENDUE)
    m.cube(to, 'cuirasse', (-6.5, 40, -4), (13, 10, 8), PURPUR, deco={'sides': [plates]})
    m.cube(to, 'sangle', (-6.5, 41, -4.5), (13, 2, 1), OR)
    cr = m.bone('coeur', (0, 45, -4.5), to)
    m.cube(cr, 'coeur_gemme', (-1, 44, -5), (2, 2, 1), VIDE)
    # echarpe : tour de cou et deux pans qui flottent derriere
    m.cube(to, 'echarpe_cou', (-5, 48, -4.5), (10, 4, 9), PURPUR_SOMBRE, deco={'sides': [rune_band]})
    for k, (x, w, l) in enumerate(((-3.5, 4, 22), (0.5, 4, 17))):
        e = m.bone(f'echarpe_{k}', (x + w / 2, 50, 4), to)
        m.cube(e, f'echarpe_{k}_c', (x, 50 - l, 4), (w, l, 1), PURPUR, deco={'*': [tatter(4, 1.7 + k)]})
    # tete : capuche d'obsidienne, deux cornes de chorus, masque de pierre fendu
    te = m.bone('tete', (0, 51, 0), to)
    m.cube(te, 'capuche', (-4.5, 51, -4), (9, 10, 9), OBSI, deco={'sides': [rune_band]})
    m.cube(te, 'masque', (-3.5, 52, -4.5), (7, 7, 1), PIERRE, deco={'north': [MASQUE]})
    m.cube(te, 'capuche_bord', (-4.5, 59, -5), (9, 2, 2), OBSI_FENDUE)
    for side, sx in (('d', 1), ('g', -1)):
        cb = m.bone(f'corne_{side}', (3 * sx, 60, -1), te, rot=(-30, 0, -25 * sx))
        m.cube(cb, f'corne_{side}_c', (3 * sx - 1, 60, -2), (2, 7, 2), CHORUS, deco={'sides': [crystal], 'up': [void_tip]}, share='corne')
    # bras, gantelets a griffes, lames courbes (le long de -z depuis la main)
    for side, sx in (('droit', 1), ('gauche', -1)):
        fem = 'droite' if sx > 0 else 'gauche'
        b = m.bone(f'bras_{side}', (8 * sx, 48, 0), to)
        m.cube(b, f'bras_{side}_epaule', (8 * sx - 3, 46, -3.5), (6, 5, 7), OBSI_FENDUE, share='epaule', mirror=sx < 0)
        m.cube(b, f'bras_{side}_haut', (8 * sx - 2, 37, -2), (4, 10, 4), PURPUR_SOMBRE, share='bras_haut', mirror=sx < 0)
        ab = m.bone(f'avant_bras_{side}', (8 * sx, 37, 0), b)
        m.cube(ab, f'avant_bras_{side}_c', (8 * sx - 2.5, 27, -2.5), (5, 10, 5), OBSI, deco={'sides': [rune_band]}, share='gantelet', mirror=sx < 0)
        m.cube(ab, f'avant_bras_{side}_aileron', (8 * sx + (2.5 if sx > 0 else -3.5), 29, -1), (1, 8, 3), CHORUS, deco={'sides': [crystal]},
               share='aileron')
        mn = m.bone(f'main_{fem}', (8 * sx, 27, 0), ab)
        m.cube(mn, f'main_{fem}_c', (8 * sx - 2, 23, -2), (4, 4, 4), OBSI_SOMBRE, share='main')
        la = m.bone(f'lame_{fem}', (8 * sx, 25, -1), mn)
        m.cube(la, f'lame_{fem}_garde', (8 * sx - 2, 24, -3), (4, 2, 1), OR, share='garde')
        m.cube(la, f'lame_{fem}_fil', (8 * sx - 0.5, 23, -21), (1, 4, 18), OBSI, deco={'sides': [rune_band]}, share='lame')
        m.cube(la, f'lame_{fem}_tranchant', (8 * sx - 0.5, 22, -19), (1, 1, 16), VIDE, share='tranchant')
        m.cube(la, f'lame_{fem}_pointe', (8 * sx - 0.5, 23.5, -24), (1, 3, 3), VIDE, deco={'*': [void_tip]}, share='pointe_lame')
    return m


COLORS = {'racine': 0, 'corps': 1, 'torse': 1, 'coeur': 5, 'tete': 2, 'lame_droite': 3, 'lame_gauche': 3}


def animations(m):
    M, SC = ek.M, ek.SC
    L = 'linear'
    LAMES = ['lame_droite', 'lame_gauche']
    TISSU = ['echarpe_0', 'echarpe_1', 'pagne']
    ALL = BRAS + JAMBES + LAMES + TISSU + ['corps', 'torse', 'tete']
    DOS = ('corps', 'torse', 'tete')

    def P(a, frames, channel='rotation', interp=None, bones=None):
        if channel == 'rotation':
            frames = [(f[0], {k: ((-v[0], v[1], v[2]) if k in DOS else v) for k, v in f[1].items()}) + tuple(f[2:]) for f in frames]
        return ek.key_poses(a, frames, channel, interp, bones)

    # garde basse : genoux flechis, buste penche, lames vers l'avant et le bas
    garde = {'cuisse_droite': (-18, 0, 0), 'jambe_droite': (22, 0, 0), 'cuisse_gauche': (-8, 0, 0), 'jambe_gauche': (16, 0, 0),
             'torse': (14, 0, 0), 'tete': (-10, 0, 0), 'bras_droit': (24, 0, 14), 'avant_bras_droit': (30, 0, 0), 'lame_droite': (-40, 0, 0),
             'bras_gauche': (14, 0, -16), 'avant_bras_gauche': (40, 0, 0), 'lame_gauche': (-50, 0, 0), 'echarpe_0': (20, 0, 0), 'echarpe_1': (16, 0, 0)}
    base_pos = {'corps': (0, -1.5, 0)}

    # --- repos (2 s) : se balance d'un pied sur l'autre, tourne les lames, l'echarpe flotte
    a = m.anim('repos', 2.0, 'loop')
    P(a, [(0, garde), (0.5, M(garde, {'torse': (0, 8, 0), 'tete': (0, -10, 0), 'lame_droite': (10, 0, 0)})), (1.0, M(garde, {'torse': (-3, 0, 0)})),
          (1.5, M(garde, {'torse': (0, -8, 0), 'tete': (0, 10, 0), 'lame_gauche': (10, 0, 0)})), (2.0, garde)], bones=ALL)
    ek.sway(a, TISSU, 2.0, (10, 8, 5), axis=0, phase_step=0.25, base={'echarpe_0': (20, 0, 0), 'echarpe_1': (16, 0, 0)})
    P(a, [(0, base_pos), (0.5, {'corps': (0.5, -2.0, 0)}), (1.0, base_pos), (1.5, {'corps': (-0.5, -2.0, 0)}), (2.0, base_pos)], 'position', bones=['corps'])

    # --- marche (0,8 s) : course basse et rapide, lames en arriere, echarpe a l'horizontale
    a = m.anim('marche', 0.8, 'loop')
    import math
    run = M(garde, {'torse': (14, 0, 0), 'bras_droit': (-30, 0, 10), 'bras_gauche': (-30, 0, -10), 'lame_droite': (-30, 0, 0), 'lame_gauche': (-30, 0, 0),
                    'echarpe_0': (50, 0, 0), 'echarpe_1': (46, 0, 0), 'pagne': (30, 0, 0)})
    fr = []
    for i in range(9):
        s = math.sin(2 * math.pi * i / 8)
        c = math.cos(2 * math.pi * i / 8)
        fr.append((0.8 * i / 8, M(run, {'cuisse_droite': (-40 * s + 18, 0, 0), 'jambe_droite': (max(0.0, 60 * c) if s > 0 else 0, 0, 0),
                                         'cuisse_gauche': (40 * s + 8, 0, 0), 'jambe_gauche': (max(0.0, -60 * c) if s < 0 else 0, 0, 0),
                                         'bras_droit': (20 * s, 0, 0), 'bras_gauche': (-20 * s, 0, 0), 'torse': (0, 8 * s, 0),
                                         'echarpe_0': (8 * c, 0, 0), 'echarpe_1': (-8 * c, 0, 0)}), 'catmullrom'))
    P(a, fr, bones=ALL)
    P(a, [(0.8 * i / 8, {'corps': (0, -2.5 * abs(math.cos(2 * math.pi * i / 8)) - 0.5, 0)}, 'catmullrom') for i in range(9)], 'position', bones=['corps'])

    # --- enchainement (1,6 s, frappes 0,45 / 0,8 / 1,15) : taillade de la droite, revers de la gauche, double plongeante
    a = m.anim('enchainement', 1.6, 'once')
    d_arme = M(garde, {'bras_droit': (110, 0, 70), 'avant_bras_droit': (20, 0, 0), 'lame_droite': (-10, 0, 0), 'torse': (6, 40, 0), 'tete': (0, -20, 0)})
    d_coup = M(garde, {'bras_droit': (80, 0, -50), 'avant_bras_droit': (0, 0, 0), 'lame_droite': (-20, -30, 0), 'torse': (16, -35, 0), 'tete': (0, 20, 0),
                       'cuisse_droite': (-36, 0, 0), 'jambe_droite': (36, 0, 0)})
    g_arme = M(d_coup, {'bras_gauche': (100, 0, -60), 'avant_bras_gauche': (20, 0, 0), 'lame_gauche': (-10, 0, 0), 'torse': (0, 0, 0)})
    g_coup = M(garde, {'bras_droit': (40, 0, 20), 'bras_gauche': (80, 0, 50), 'avant_bras_gauche': (0, 0, 0), 'lame_gauche': (-20, 30, 0), 'torse': (16, 35, 0),
                       'tete': (0, -20, 0), 'cuisse_gauche': (-36, 0, 0), 'jambe_gauche': (36, 0, 0)})
    haut = M(garde, {'bras_droit': (170, 0, 14), 'bras_gauche': (170, 0, -14), 'avant_bras_droit': (10, 0, 0), 'avant_bras_gauche': (10, 0, 0),
                     'lame_droite': (20, 0, 0), 'lame_gauche': (20, 0, 0), 'torse': (-14, 0, 0), 'tete': (-10, 0, 0), 'cuisse_droite': (0, 0, 0), 'jambe_droite': (0, 0, 0)})
    plonge = M(garde, {'bras_droit': (50, 0, 10), 'bras_gauche': (50, 0, -10), 'avant_bras_droit': (0, 0, 0), 'avant_bras_gauche': (0, 0, 0),
                       'lame_droite': (-60, 0, 0), 'lame_gauche': (-60, 0, 0), 'torse': (40, 0, 0), 'tete': (-30, 0, 0),
                       'cuisse_droite': (-60, 0, 0), 'jambe_droite': (70, 0, 0), 'cuisse_gauche': (-20, 0, 0), 'jambe_gauche': (60, 0, 0)})
    P(a, [(0, garde), (0.3, d_arme), (0.45, d_coup, L), (0.6, g_arme), (0.8, g_coup, L), (0.95, haut), (1.15, plonge, L), (1.3, plonge), (1.6, garde)],
      bones=ALL)
    P(a, [(0, base_pos), (0.45, {'corps': (0, -2, -2)}), (0.8, {'corps': (0, -2, -4)}), (0.95, {'corps': (0, 2, -4)}), (1.15, {'corps': (0, -6, -6)}, L),
          (1.3, {'corps': (0, -6, -6)}), (1.6, base_pos)], 'position', bones=['corps'])

    # --- estoc (1,6 s, frappe 0,9) : se ramasse et s'evanouit (0,5), reapparait dans le dos de la cible, lame droite
    #     ramenee le long du flanc, et la plante droit devant d'une fente
    a = m.anim('estoc', 1.6, 'once')
    ramasse = M(garde, {'cuisse_droite': (-50, 0, 0), 'jambe_droite': (70, 0, 0), 'cuisse_gauche': (-50, 0, 0), 'jambe_gauche': (70, 0, 0),
                        'torse': (30, 0, 0), 'bras_droit': (-20, 0, 30), 'bras_gauche': (-20, 0, -30), 'echarpe_0': (-10, 0, 0), 'echarpe_1': (-10, 0, 0)})
    arme = M(garde, {'bras_droit': (-40, 0, 20), 'avant_bras_droit': (60, 0, 0), 'lame_droite': (-110, 0, 0), 'bras_gauche': (70, 0, -20),
                     'avant_bras_gauche': (10, 0, 0), 'torse': (10, -30, 0), 'tete': (0, 30, 0)})
    fente = M(garde, {'bras_droit': (92, 0, 0), 'avant_bras_droit': (0, 0, 0), 'lame_droite': (-90, 0, 0), 'bras_gauche': (-40, 0, -40),
                      'torse': (26, 20, 0), 'tete': (-16, -20, 0), 'cuisse_droite': (-70, 0, 0), 'jambe_droite': (60, 0, 0), 'cuisse_gauche': (30, 0, 0),
                      'jambe_gauche': (20, 0, 0), 'echarpe_0': (60, 0, 0), 'echarpe_1': (55, 0, 0)})
    P(a, [(0, garde), (0.35, ramasse), (0.5, ramasse), (0.6, arme), (0.8, M(arme, {'bras_droit': (-6, 0, 0)})), (0.9, fente, L), (1.15, fente), (1.6, garde)],
      bones=ALL)
    P(a, [(0, {'corps': SC(1)}), (0.4, {'corps': SC(1)}), (0.5, {'corps': SC(0.05)}, L), (0.56, {'corps': SC(0.05)}), (0.62, {'corps': SC(1.06)}, L),
          (0.7, {'corps': SC(1)}), (1.6, {'corps': SC(1)})], 'scale', bones=['corps'])
    P(a, [(0, base_pos), (0.35, {'corps': (0, -6, 0)}), (0.6, {'corps': (0, -3, 0)}), (0.9, {'corps': (0, -7, -6)}, L), (1.15, {'corps': (0, -7, -6)}),
          (1.6, base_pos)], 'position', bones=['corps'])

    # --- tourbillon (1,8 s, de 0,8 a 1,4) : bras ecartes lames vers l'exterieur, il tourne deux fois sur lui-meme
    a = m.anim('tourbillon', 1.8, 'once')
    ouvert = M(garde, {'bras_droit': (0, 0, 85), 'bras_gauche': (0, 0, -85), 'avant_bras_droit': (0, 0, 0), 'avant_bras_gauche': (0, 0, 0),
                       'lame_droite': (0, 60, 0), 'lame_gauche': (0, -60, 0), 'torse': (0, 0, 0), 'tete': (0, 0, 0), 'echarpe_0': (70, 0, 0), 'echarpe_1': (65, 0, 0)})
    charge = M(ouvert, {'torse': (10, 50, 0), 'tete': (0, -30, 0), 'cuisse_droite': (-30, 0, 0), 'jambe_droite': (40, 0, 0)})
    fr = [(0, garde), (0.55, charge), (0.75, M(charge, {'torse': (0, 10, 0)}))]
    for k in range(7):
        t = 0.8 + 0.1 * k
        fr.append((t, M(ouvert, {'corps': (0, -120 * (k + 1), 0)}), L))
    fr += [(1.5, M(garde, {'corps': (0, -720, 0)})), (1.8, M(garde, {'corps': (0, -720, 0)}))]
    P(a, fr, bones=ALL)
    P(a, [(0, base_pos), (0.55, {'corps': (0, -3, 0)}), (0.8, {'corps': (0, 1, 0)}), (1.4, {'corps': (0, 1, 0)}), (1.8, base_pos)], 'position', bones=['corps'])

    # --- degats (0,5 s) : recul, buste rejete, lames ecartees
    a = m.anim('degats', 0.5, 'once')
    choc = M(garde, {'torse': (-18, -14, 0), 'tete': (-14, 16, 0), 'bras_droit': (-10, 0, 40), 'bras_gauche': (-10, 0, -40), 'cuisse_droite': (20, 0, 0)})
    P(a, [(0, garde), (0.08, choc, L), (0.25, M(choc, {'torse': (6, 0, 0)})), (0.5, garde)], bones=ALL)

    # --- mort (1,8 s, figee) : touche, laisse tomber les lames, tombe en avant sur les genoux puis face au sol
    a = m.anim('mort', 1.8, 'hold')
    touche = M(garde, {'torse': (-24, 0, 0), 'tete': (-24, 0, 0), 'bras_droit': (-20, 0, 40), 'bras_gauche': (-20, 0, -40),
                       'lame_droite': (60, 0, 0), 'lame_gauche': (60, 0, 0)})
    genoux = M(touche, {'cuisse_droite': (-90, 0, 0), 'jambe_droite': (110, 0, 0), 'cuisse_gauche': (-90, 0, 0), 'jambe_gauche': (110, 0, 0),
                        'torse': (54, 0, 0), 'tete': (34, 0, 0)})
    face = M(genoux, {'corps': (70, 0, 0), 'bras_droit': (100, 0, 30), 'bras_gauche': (100, 0, -30), 'cuisse_droite': (50, 0, 0), 'cuisse_gauche': (50, 0, 0),
                      'jambe_droite': (-50, 0, 0), 'jambe_gauche': (-50, 0, 0), 'echarpe_0': (-40, 0, 0), 'echarpe_1': (-30, 0, 0)})
    P(a, [(0, garde), (0.25, touche, L), (0.75, genoux, L), (0.9, M(genoux, {'torse': (-6, 0, 0)})), (1.05, genoux), (1.5, face, L),
          (1.62, M(face, {'corps': (-4, 0, 0)})), (1.8, face)], bones=ALL)
    P(a, [(0, base_pos), (0.75, {'corps': (0, -13, 0)}, L), (1.05, {'corps': (0, -13, 0)}), (1.5, {'corps': (0, -24, -6)}, L), (1.8, {'corps': (0, -24, -6)})],
      'position', bones=['corps'])
    P(a, [(0, {'coeur': SC(1)}), (0.25, {'coeur': SC(1.6)}), (1.0, {'coeur': SC(0.3)}), (1.8, {'coeur': SC(0.05)})], 'scale', bones=['coeur'])
