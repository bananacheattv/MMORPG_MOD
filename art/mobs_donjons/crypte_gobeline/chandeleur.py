# -*- coding: utf-8 -*-
"""Chandeleur : goule de cire de la Crypte Gobeline. Les gobelins y allument leurs cierges verdatres par centaines, et la
cire a coule pendant des annees sur un vieux mort de l'ossuaire jusqu'a l'enrober entierement : une goule voutee, faite de
cire fondue qui ne seche jamais, les cotes qui affleurent, une machoire qui pend, des bras trop longs aux doigts d'os. Son
dos est un buisson de cierges qui brulent toujours, et trois chandelles lui font une couronne. Ses orbites luisent vert.

Attaques : griffe (leve le bras et lacere en diagonale, la cire brulante colle), cire (puise de la cire fondue dans sa
poitrine et la jette : elle s'etale en flaque brulante qui englue), extinction (souffle toutes ses flammes : tenebres
autour de lui ; puis les rallume d'un coup dans un anneau de feu qui deferle)."""
import math

import entity_kit as ek
from entity_kit import stamp
from style import C, GLOW, CIRE, CIRE_SOMBRE, CIERGE, CIERGE_IVOIRE, MECHE, FLAMME, OS

KEY = 'chandeleur'
TITLE = 'Chandeleur'
CLS = 'Chandeleur'
ENTITY_CLASS = 'ChandeleurEntity'
VISIBLE_BOX = (1.2, 2.0, 0)
VIEW_SCALE = 5.0
SHEET_SCALE = 3.2
GIF_SCALE = 3.2
NOMS = ('Chandeleur', 'Waxghoul')
SONS = {
    'pas': (4, 'Des pas de cire collent au sol', 'Waxy footsteps squelch'),
    'griffe': (2, 'La Chandeleur lacère', 'Waxghoul slashes'),
    'puise': (1, 'La Chandeleur puise dans sa cire', 'Waxghoul scoops its wax'),
    'jet': (1, 'Un jet de cire fondue', 'Molten wax is flung'),
    'flaque': (2, 'La cire brûlante grésille', 'Hot wax sizzles'),
    'souffle': (1, 'Toutes les flammes s’éteignent', 'All flames go out'),
    'embrase': (1, 'Les flammes se rallument d’un coup', 'Flames roar back'),
    'gemit': (2, 'La Chandeleur gémit', 'Waxghoul moans'),
    'cri': (2, 'La Chandeleur hurle', 'Waxghoul shrieks'),
    'mort': (1, 'La Chandeleur fond', 'Waxghoul melts'),
    'ambiance': (2, 'La cire crépite et goutte', 'Wax crackles and drips'),
}
FRAPPES = {'griffe': 0.5, 'cire': 0.7, 'extinction': 1.4}

BRAS = ['bras_droit', 'avant_bras_droit', 'main_droit', 'bras_gauche', 'avant_bras_gauche', 'main_gauche']
JAMBES = ['cuisse_droite', 'jambe_droite', 'cuisse_gauche', 'jambe_gauche']
FLAMMES = []
VISAGE = stamp(['kk...kk', 'kGk.kGk', '.kg.gk.', '.......', '..k.k..'], C, glow=GLOW, ay='t', dy=1)
DENTS = stamp(['o.o.o.o', '.......'], C, ay='t')


def candle(m, name, parent, x, y, z, h, w, rx=0, rz=0, mat=CIERGE):
    """Cierge : fut de cire coulante, meche noire, flamme (os a part : elle vacille, s'eteint, s'embrase)."""
    b = m.bone(name, (x, y, z), parent, rot=(rx, 0, rz))
    m.cube(b, f'{name}_fut', (x - w / 2, y, z - w / 2), (w, h, w), mat, share=f'cierge_{h}_{w}_{mat is CIERGE}')
    m.cube(b, f'{name}_meche', (x - 0.5, y + h, z - 0.5), (1, 1, 1), MECHE, share='meche')
    fl = m.bone(f'{name}_flamme', (x, y + h + 1, z), b)
    fw = 2 if w >= 3 else 1
    m.cube(fl, f'{name}_flamme_c', (x - fw / 2, y + h + 1, z - fw / 2), (fw, 3 if w >= 3 else 2, fw), FLAMME, share=f'flamme_{fw}')
    FLAMMES.append(f'{name}_flamme')
    return b


def build():
    FLAMMES.clear()
    m = ek.Model(KEY, TITLE)
    m.bone('racine', (0, 0, 0))
    co = m.bone('corps', (0, 24, 0), 'racine')
    m.cube(co, 'bassin', (-5, 21, -3), (10, 6, 6), CIRE_SOMBRE)
    m.cube(co, 'pagne', (-4.5, 15, -3.5), (9, 6, 1), CIRE)
    # jambes grêles, pieds fondus en flaques de cire
    for side, sx in (('droite', 1), ('gauche', -1)):
        cu = m.bone(f'cuisse_{side}', (3.5 * sx, 23, 0), co)
        m.cube(cu, f'cuisse_{side}_os', (3.5 * sx - 1.5, 13, -1.5), (3, 11, 3), CIRE, share='cuisse')
        ja = m.bone(f'jambe_{side}', (3.5 * sx, 14, 0), cu)
        m.cube(ja, f'jambe_{side}_os', (3.5 * sx - 1.5, 3, -1), (3, 11, 3), CIRE_SOMBRE, share='jambe')
        m.cube(ja, f'jambe_{side}_pied', (3.5 * sx - 2.5, 0, -4), (5, 3, 7), CIRE, share='pied')
        m.cube(ja, f'jambe_{side}_coulee', (3.5 * sx - 3, 0, -1), (6, 1, 5), CIERGE, share='coulee')
    # buste voute : ventre, poitrine aux cotes qui affleurent, bosse de cire herissee de cierges
    to = m.bone('torse', (0, 27, 0), co)
    m.cube(to, 'ventre', (-5, 26, -3.5), (10, 8, 7), CIRE_SOMBRE)
    m.cube(to, 'poitrine', (-7, 33, -5), (14, 11, 10), CIRE)
    for k in range(3):
        m.cube(to, f'cote_{k}', (-5.5, 35 + 3 * k, -5.5), (11, 1, 1), OS, share='cote')
    m.cube(to, 'creux_poitrine', (-2, 36, -5.8), (4, 4, 1), CIRE_SOMBRE)
    m.cube(to, 'bosse', (-6.5, 38, 0), (13, 7, 7), CIRE)
    for k, (x, z, h, w, rx, rz) in enumerate(((-4, 3, 9, 3, 8, 10), (0, 3, 13, 3, 4, 0), (4.5, 4, 7, 2, 10, -14), (-1.5, 6, 6, 2, 20, 6),
                                              (3, 1, 10, 3, -4, -6), (-5.5, 1, 6, 2, 0, 20), (1.5, 6.5, 4, 2, 26, -8))):
        candle(m, f'cierge_dos_{k}', to, x, 44, z, h, w, rx, rz, CIERGE if k % 2 else CIERGE_IVOIRE)
    for k, (x, y, z, h) in enumerate(((-6, 36, -5.5, 4), (5, 34, -5.5, 5), (-2, 32, -5.5, 3), (7.5, 38, -2, 4))):
        m.cube(to, f'goutte_torse_{k}', (x, y - h, z), (1, h, 1), CIERGE, share=f'goutte_{h}')
    # tete : crane noye de cire, orbites vertes, couronne de trois chandelles ; machoire pendante
    te = m.bone('tete', (0, 43, -4), to)
    m.cube(te, 'crane', (-4.5, 42, -12), (9, 9, 8), CIRE, deco={'north': [VISAGE]})
    m.cube(te, 'front_coulee', (-5, 49, -12.5), (10, 2, 9), CIERGE)
    for k, (x, z, h) in enumerate(((-2.5, -9, 4), (0.5, -7.5, 6), (3, -9.5, 3))):
        candle(m, f'cierge_tete_{k}', te, x, 51, z, h, 2, 0, (-14, 0, 16)[k], CIERGE_IVOIRE if k != 1 else CIERGE)
    ma = m.bone('machoire', (0, 44, -8), te)
    m.cube(ma, 'machoire_bloc', (-3.5, 38, -12.5), (7, 5, 6), CIRE_SOMBRE, deco={'north': [DENTS]})
    m.cube(ma, 'bave_0', (-2, 35, -12), (1, 3, 1), CIERGE, share='bave')
    m.cube(ma, 'bave_1', (1.5, 33, -12), (1, 5, 1), CIERGE)
    # bras trop longs, doigts d'os gaines de cire
    for side, sx in (('droit', 1), ('gauche', -1)):
        b = m.bone(f'bras_{side}', (8.5 * sx, 42, -2), to)
        m.cube(b, f'bras_{side}_epaule', (8.5 * sx - 2.5, 39, -4.5), (5, 5, 5), CIRE, share='epaule')
        m.cube(b, f'bras_{side}_haut', (8.5 * sx - 1.5, 31, -3.5), (3, 10, 3), CIRE_SOMBRE, share='bras_haut')
        ab = m.bone(f'avant_bras_{side}', (8.5 * sx, 32, -2), b)
        m.cube(ab, f'avant_bras_{side}_os', (8.5 * sx - 1.5, 18, -3.5), (3, 14, 3), CIRE, share='avant_bras')
        m.cube(ab, f'avant_bras_{side}_goutte', (8.5 * sx + 0.5 * sx - 0.5, 14, -1), (1, 4, 1), CIERGE, share='goutte_bras')
        mn = m.bone(f'main_{side}', (8.5 * sx, 19, -2), ab)
        m.cube(mn, f'main_{side}_paume', (8.5 * sx - 2, 15, -4), (4, 4, 4), CIRE_SOMBRE, share='paume')
        for j, oz in enumerate((-4, -2, 0)):
            m.cube(mn, f'main_{side}_doigt_{j}', (8.5 * sx - 0.5 + 1.5 * sx * (j == 1), 8, oz - 0.5), (1, 7, 1), OS, share='doigt')
    return m


COLORS = {'racine': 0, 'corps': 1, 'torse': 1, 'tete': 2, 'machoire': 2, 'bras_droit': 4, 'bras_gauche': 4, 'cierge_dos_0': 5}


def animations(m):
    M, SC = ek.M, ek.SC
    L = 'linear'
    ALL = BRAS + JAMBES + ['corps', 'torse', 'tete', 'machoire']
    DOS = ('corps', 'torse', 'tete')

    def S(base, d):
        out = dict(base)
        out.update(d)
        return out

    def P(a, frames, channel='rotation', interp=None, bones=None):
        if channel == 'rotation':
            frames = [(f[0], {k: ((-v[0], v[1], v[2]) if k in DOS else v) for k, v in f[1].items()}) + tuple(f[2:]) for f in frames]
        return ek.key_poses(a, frames, channel, interp, bones)

    def flicker(a, T, amp=1.0, scale=None):
        """Les flammes vacillent (chacune a son rythme) ; scale : [(t, s)] pour les eteindre / embraser ensemble."""
        ek.sway(a, FLAMMES, T, 9 * amp, axis=2, phase_step=0.23)
        if scale:
            P(a, [(t, {f: SC(v * (1.0 + 0.08 * math.sin(i * 1.7 + t * 9))) for i, f in enumerate(FLAMMES)}) + ((it,) if it else ())
                  for t, v, it in scale], 'scale', bones=FLAMMES)
        else:
            n = 8
            P(a, [(T * k / n, {f: SC(1.0 + 0.12 * math.sin(2 * math.pi * k / n * 2 + i * 1.3)) for i, f in enumerate(FLAMMES)}, 'catmullrom')
                  for k in range(n + 1)], 'scale', bones=FLAMMES)

    # garde : voutee, la tete en avant, les longs bras qui pendent devant, la machoire entrouverte
    garde = {'torse': (28, 0, 0), 'tete': (-18, 0, 0), 'machoire': (12, 0, 0), 'bras_droit': (30, 0, 6), 'bras_gauche': (30, 0, -6),
             'avant_bras_droit': (-6, 0, 0), 'avant_bras_gauche': (-6, 0, 0), 'cuisse_droite': (-10, 0, 0), 'cuisse_gauche': (-10, 0, 0),
             'jambe_droite': (14, 0, 0), 'jambe_gauche': (14, 0, 0)}

    # --- repos (2,8 s) : se balance, la tete part en arriere d'un coup sec puis retombe, la machoire bat
    a = m.anim('repos', 2.8, 'loop')
    P(a, [(0, garde), (0.7, M(garde, {'corps': (0, 0, 4), 'bras_droit': (-6, 0, 4), 'machoire': (6, 0, 0)})),
          (1.3, M(garde, {'tete': (-14, 18, 10), 'machoire': (14, 0, 0)}), L), (1.45, M(garde, {'tete': (-10, 16, 8)})),
          (2.1, M(garde, {'corps': (0, 0, -4), 'bras_gauche': (-6, 0, -4), 'tete': (4, -8, 0)})), (2.8, garde)], bones=ALL)
    flicker(a, 2.8)

    # --- marche (1,4 s) : demarche de goule, boiteuse, les bras ballants
    a = m.anim('marche', 1.4, 'loop')
    fr = []
    for i in range(9):
        s, c = math.sin(2 * math.pi * i / 8), math.cos(2 * math.pi * i / 8)
        fr.append((1.4 * i / 8, S(garde, {'cuisse_droite': (-10 - 26 * s, 0, 0), 'jambe_droite': (14 + max(0, 30 * c) * (s > 0), 0, 0),
                                           'cuisse_gauche': (-10 + 22 * s, 0, 0), 'jambe_gauche': (14 + max(0, 24 * -c) * (s < 0), 0, 0),
                                           'bras_droit': (30 + 18 * s, 0, 6), 'bras_gauche': (30 - 18 * s, 0, -6),
                                           'corps': (0, 0, 6 * s), 'torse': (30, 8 * s, 0), 'tete': (-18, -6 * s, 4 * s)}), 'catmullrom'))
    P(a, fr, bones=ALL)
    P(a, [(1.4 * i / 8, {'corps': (0, -1.2 * abs(math.cos(2 * math.pi * i / 8)) + 0.4, 0)}, 'catmullrom') for i in range(9)], 'position', bones=['corps'])
    flicker(a, 0.7, 1.4)

    # --- griffe (1,0 s, frappe 0,5) : arme le bras droit tres haut derriere la tete, lacere en diagonale, le gauche suit
    a = m.anim('griffe', 1.0, 'once')
    arme = S(garde, {'bras_droit': (170, 0, 30), 'avant_bras_droit': (20, 0, 0), 'torse': (14, -26, 0), 'tete': (-10, 16, 0), 'machoire': (30, 0, 0),
                     'bras_gauche': (10, 0, -20)})
    lacere = S(garde, {'bras_droit': (40, 0, -40), 'avant_bras_droit': (-10, 0, 0), 'torse': (40, 24, 0), 'tete': (-28, -10, 0), 'machoire': (20, 0, 0),
                       'bras_gauche': (70, 0, -10), 'cuisse_droite': (-30, 0, 0), 'jambe_droite': (30, 0, 0)})
    P(a, [(0, garde), (0.36, arme), (0.44, M(arme, {'torse': (-4, -4, 0)})), (0.5, lacere, L), (0.62, M(lacere, {'torse': (4, 4, 0)})),
          (1.0, garde)], bones=ALL)
    flicker(a, 0.5, 1.6)

    # --- cire (1,3 s, jet 0,7) : plonge la main droite dans sa poitrine, en arrache de la cire fondue, arme et jette
    a = m.anim('cire', 1.3, 'once')
    puise = S(garde, {'bras_droit': (40, 0, -30), 'avant_bras_droit': (90, 0, 0), 'torse': (34, -10, 0), 'tete': (-6, -10, 0), 'machoire': (24, 0, 0)})
    arrache = S(puise, {'bras_droit': (20, 0, 20), 'avant_bras_droit': (60, 0, 0), 'torse': (20, -20, 0)})
    arme = S(garde, {'bras_droit': (160, 0, 10), 'avant_bras_droit': (40, 0, 0), 'torse': (6, -24, 0), 'tete': (-10, 10, 0), 'bras_gauche': (60, 0, -20),
                     'cuisse_gauche': (-30, 0, 0), 'jambe_gauche': (20, 0, 0)})
    jette = S(garde, {'bras_droit': (70, 0, 0), 'avant_bras_droit': (0, 0, 0), 'torse': (40, 14, 0), 'tete': (-24, -6, 0), 'machoire': (34, 0, 0),
                      'bras_gauche': (-10, 0, -20), 'cuisse_droite': (-30, 0, 0), 'jambe_droite': (24, 0, 0)})
    P(a, [(0, garde), (0.25, puise), (0.35, M(puise, {'torse': (4, 0, 0)})), (0.45, arrache), (0.62, arme), (0.7, jette, L),
          (0.85, M(jette, {'torse': (4, 0, 0)})), (1.3, garde)], bones=ALL)
    flicker(a, 0.65, 1.4)

    # --- extinction (2,2 s, embrasement 1,4) : se recroqueville, les mains en coupe, souffle : toutes les flammes meurent ;
    #     tremble dans le noir, puis se redresse bras ouverts et tout s'embrase
    a = m.anim('extinction', 2.2, 'once')
    recro = S(garde, {'torse': (46, 0, 0), 'tete': (-6, 0, 0), 'machoire': (40, 0, 0), 'bras_droit': (60, -30, -20), 'bras_gauche': (60, 30, 20),
                      'avant_bras_droit': (70, 0, 0), 'avant_bras_gauche': (70, 0, 0), 'cuisse_droite': (-34, 0, 0), 'cuisse_gauche': (-34, 0, 0),
                      'jambe_droite': (44, 0, 0), 'jambe_gauche': (44, 0, 0)})
    tremble = [(0.65 + 0.1 * k, M(recro, {'torse': ((-1) ** k * 3, 0, (-1) ** k * 3)})) for k in range(7)]
    ouvre = S(garde, {'torse': (-10, 0, 0), 'tete': (-30, 0, 0), 'machoire': (40, 0, 0), 'bras_droit': (120, 0, 60), 'bras_gauche': (120, 0, -60),
                      'avant_bras_droit': (10, 0, 0), 'avant_bras_gauche': (10, 0, 0)})
    P(a, [(0, garde), (0.45, recro)] + tremble + [(1.4, ouvre, L), (1.6, M(ouvre, {'torse': (-4, 0, 0)})), (2.2, garde)], bones=ALL)
    P(a, [(0, {}), (0.45, {'corps': (0, -4, 0)}), (1.3, {'corps': (0, -4, 0)}), (1.4, {'corps': (0, 1, 0)}, L), (2.2, {})], 'position', bones=['corps'])
    flicker(a, 0.6, 1.5, scale=[(0, 1.0, None), (0.35, 1.0, None), (0.6, 0.0, L), (1.35, 0.0, None), (1.42, 2.3, L), (1.7, 1.4, None), (2.2, 1.0, None)])

    # --- degats (0,45 s) : la cire se fend, il recule, les flammes se couchent
    a = m.anim('degats', 0.45, 'once')
    choc = M(garde, {'torse': (-14, 14, -6), 'tete': (-14, -18, 0), 'machoire': (20, 0, 0), 'bras_droit': (-10, 0, 16), 'bras_gauche': (-10, 0, -16)})
    P(a, [(0, garde), (0.06, choc, L), (0.2, M(choc, {'torse': (4, -10, 6)})), (0.45, garde)], bones=ALL)
    flicker(a, 0.45, 2.0)

    # --- mort (2,4 s, figee) : tombe a genoux, s'affaisse, la tete roule sur l'epaule, puis fond sur place : tout le corps
    #     s'ecrase et s'etale en flaque de cire, les flammes meurent une a une
    a = m.anim('mort', 2.4, 'hold')
    genoux = S(garde, {'cuisse_droite': (-85, 0, 6), 'jambe_droite': (95, 0, 0), 'cuisse_gauche': (-85, 0, -6), 'jambe_gauche': (95, 0, 0),
                       'torse': (34, 0, 0), 'tete': (-4, 0, 22), 'machoire': (36, 0, 0), 'bras_droit': (36, 0, 8), 'bras_gauche': (36, 0, -8),
                       'avant_bras_droit': (0, 0, 0), 'avant_bras_gauche': (0, 0, 0)})
    affaisse = S(genoux, {'torse': (46, 0, -8), 'tete': (14, 0, 34), 'bras_droit': (50, 0, 16), 'bras_gauche': (50, 0, -16)})
    P(a, [(0, garde), (0.2, M(garde, {'torse': (-16, 0, 0), 'tete': (-20, 0, 0), 'machoire': (20, 0, 0)})), (0.55, genoux),
          (0.65, M(genoux, {'torse': (6, 0, 0)})), (1.1, affaisse), (2.4, affaisse)], bones=ALL)
    P(a, [(0, {}), (0.2, {}), (0.55, {'corps': (0, -11, 0)}, L), (1.1, {'corps': (0, -12, 0)}), (2.2, {'corps': (0, -12.5, 0)}), (2.4, {'corps': (0, -12.5, 0)})],
      'position', bones=['corps'])
    P(a, [(0, {'corps': SC(1)}), (1.1, {'corps': SC(1)}), (1.5, {'corps': (1.12, 0.78, 1.12)}), (2.2, {'corps': (1.45, 0.22, 1.45)}),
          (2.4, {'corps': (1.5, 0.2, 1.5)})], 'scale', bones=['corps'])
    flicker(a, 0.7, 0.8, scale=[(0, 1.0, None), (1.0, 0.9, None), (1.8, 0.0, None), (2.4, 0.0, None)])
