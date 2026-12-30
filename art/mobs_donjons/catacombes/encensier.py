# -*- coding: utf-8 -*-
"""Encensier : pretre mort des Catacombes qui fumige encore l'ossuaire. Haute mitre d'or terni, masque funeraire d'or aux
yeux de braise sous le capuchon, chape de pourpre brodee d'orfrois sur une soutane noire, col et fermail d'argent ; il
balance au bout de sa chaine un encensoir d'or ajoure ou couvent les braises, et tient un goupillon d'os.

Attaques : balancier (fait tournoyer l'encensoir en un large arc devant lui), fumigation (le leve et jette une nuee
d'encens mortuaire sur la cible : aveugle et empoisonne), benediction (l'eleve a deux mains : une onde de cendre doree
soigne les morts autour de lui et brule les vivants)."""
import entity_kit as ek
from entity_kit import stamp
from style import (P_OR, P_BRAISE, P_OS, SOUTANE, SOUTANE_BAS, CHAPE, CHAPE_UNIE, OR, CUVE, BRAISES, ARGENT, OS, CHAINE, CAPUCHON)

KEY = 'encensier'
TITLE = 'Encensier'
CLS = 'Encensier'
ENTITY_CLASS = 'EncensierEntity'
VISIBLE_BOX = (0.9, 2.2, 0)
VIEW_SCALE = 4.4
SHEET_SCALE = 3.0
GIF_SCALE = 3.0
NOMS = ('Encensier', 'Censer Priest')
SONS = {
    'pas': (4, 'Une chape traîne sur la dalle', 'A cope sweeps the floor'),
    'prie': (3, 'L’Encensier psalmodie', 'The Censer Priest chants'),
    'balance': (2, 'L’encensoir fend l’air', 'The censer swings'),
    'touche': (2, 'L’encensoir frappe', 'The censer strikes'),
    'fume': (1, 'Une nuée d’encens se répand', 'A cloud of incense spreads'),
    'benit': (1, 'L’Encensier bénit les morts', 'The Censer Priest blesses the dead'),
    'cri': (2, 'L’Encensier gémit', 'The Censer Priest moans'),
    'mort': (1, 'L’encensoir tombe et s’éteint', 'The censer falls and dies'),
    'ambiance': (2, 'La chaîne de l’encensoir tinte', 'The censer chain chimes'),
}
FRAPPES = {'balancier': 0.6, 'fumigation': 0.7, 'benediction': 1.0}

F = {'o': P_OR[4], 'O': P_OR[6], 'd': P_OR[2], 'K': (10, 6, 4), 'r': P_BRAISE[4], 'R': P_BRAISE[6]}
MASQUE = stamp(['.OOOOO.', 'OooooOO', 'oKKoKKo', 'oKRoRKo', 'oodOdoo', 'ooodooo', '.oKKKo.', '.dodod.'], F, glow='rR')


def build():
    m = ek.Model(KEY, TITLE)
    m.bone('racine', (0, 0, 0))
    ba = m.bone('bassin', (0, 22, 0), 'racine')
    # robe longue en trois etages
    m.cube(ba, 'robe_haut', (-5, 14, -3.5), (10, 9, 7), SOUTANE)
    rb = m.bone('robe', (0, 14, 0), ba)
    m.cube(rb, 'robe_bas', (-6, 5, -4), (12, 9, 8), SOUTANE)
    m.cube(rb, 'robe_ourlet', (-7, 0, -4.5), (14, 5, 9), SOUTANE_BAS)
    m.cube(rb, 'galon', (-7.5, 4, -5), (15, 1, 10), OR)
    co = m.bone('corps', (0, 23, 0), ba)
    m.cube(co, 'torse', (-5, 23, -3), (10, 12, 6), SOUTANE)
    m.cube(co, 'etole', (-2, 16, -4.5), (4, 18, 1), CHAPE)
    m.cube(co, 'fermail', (-1.5, 31, -5), (3, 3, 1), ARGENT)
    m.cube(co, 'mantelet', (-7, 31, -4), (14, 4, 8), CHAPE_UNIE)
    ch = m.bone('chape', (0, 34, 3), co)
    m.cube(ch, 'chape_dos', (-7, 6, 3.5), (14, 28, 1), CHAPE)
    for side, sx in (('d', 1), ('g', -1)):
        m.cube(ch, f'chape_{side}', (6 * sx - 1, 10, -3), (2, 23, 7), CHAPE, share='chape_cote')
    te = m.bone('tete', (0, 35, -0.5), co)
    m.cube(te, 'capuchon', (-4.5, 35, -3.5), (9, 9, 8), CAPUCHON)
    m.cube(te, 'masque', (-3.5, 35.5, -5), (7, 8, 2), OR, deco={'north': [MASQUE]})
    m.cube(te, 'mitre_base', (-4, 44, -3), (8, 3, 6), OR)
    m.cube(te, 'mitre', (-3.5, 47, -2), (7, 5, 4), CHAPE)
    m.cube(te, 'mitre_haut', (-2, 52, -1.5), (4, 3, 3), CHAPE_UNIE)
    m.cube(te, 'mitre_pointe', (-0.5, 55, -0.5), (1, 3, 1), OR)
    for side, sx in (('d', 1), ('g', -1)):
        b = m.bone(f'bras_{side}', (7 * sx, 33, -0.5), co)
        m.cube(b, f'manche_{side}', (7 * sx - 2.5, 25, -3), (5, 9, 5), CHAPE_UNIE, share='manche')
        ab = m.bone(f'avant_bras_{side}', (7 * sx, 25, -0.5), b)
        m.cube(ab, f'manche_bas_{side}', (7 * sx - 3, 18, -3.5), (6, 8, 6), CHAPE, share='manche_bas')
        mn = m.bone(f'main_{side}', (7 * sx, 18, -0.5), ab)
        m.cube(mn, f'main_{side}_c', (7 * sx - 1.5, 15, -2), (3, 3, 3), OS, share='main')
    # main droite : l'encensoir au bout de sa chaine
    en = m.bone('encensoir', (7, 16, -0.5), 'main_d')
    m.cube(en, 'chaine', (6.5, 6, -1), (1, 10, 1), CHAINE)
    cs = m.bone('cassolette', (7, 6, -0.5), en)
    m.cube(cs, 'anneau', (5.5, 5, -2), (3, 1, 3), OR)
    m.cube(cs, 'couvercle', (4.5, 2, -3), (5, 3, 5), CUVE)
    m.cube(cs, 'braises', (5, 1, -2.5), (4, 1, 4), BRAISES)
    m.cube(cs, 'cuve', (4, -1.5, -3.5), (6, 3, 6), OR)
    m.cube(cs, 'pied', (5.5, -3, -2), (3, 2, 3), OR)
    # main gauche : goupillon d'os
    gp = m.bone('goupillon', (-7, 16, -0.5), 'main_g')
    m.cube(gp, 'hampe', (-7.5, 15, -9), (1, 1, 10), OS)
    m.cube(gp, 'boule', (-8.5, 14, -11), (3, 3, 3), OR)
    return m


COLORS = {'racine': 0, 'corps': 1, 'tete': 2, 'bras_d': 3, 'encensoir': 4, 'chape': 5}


def animations(m):
    M = ek.M
    L = 'linear'
    ARMS = ['bras_d', 'avant_bras_d', 'main_d', 'bras_g', 'avant_bras_g', 'main_g']
    ALL = ['bassin', 'robe', 'corps', 'chape', 'tete', 'encensoir', 'cassolette', 'goupillon'] + ARMS
    DOS = ('corps', 'tete', 'bassin')

    def S(base, d):
        out = dict(base)
        out.update(d)
        return out

    def P(a, frames, channel='rotation', interp=None, bones=None):
        if channel == 'rotation':
            frames = [(f[0], {k: ((-v[0], v[1], v[2]) if k in DOS else v) for k, v in f[1].items()}) + tuple(f[2:]) for f in frames]
        return ek.key_poses(a, frames, channel, interp, bones)

    def pend(pose, sw=0.0, sz=0.0):
        """L'encensoir pend toujours a la verticale (compense bras et torse) ; sw / sz = balancement en plus."""
        out = dict(pose)
        tr = sum(pose.get(b, (0, 0, 0))[0] for b in ('bras_d', 'avant_bras_d', 'main_d'))
        lean = pose.get('corps', (0, 0, 0))[0]
        out['encensoir'] = (lean - tr + sw, 0, sz - pose.get('bras_d', (0, 0, 0))[2] * 0.7)
        out['cassolette'] = (-sw * 0.3, 0, -sz * 0.3)
        out['chape'] = (-lean * 0.6, 0, 0)
        return out

    garde = {'corps': (6, 0, 0), 'tete': (-4, 0, 0), 'bras_d': (30, 0, 14), 'avant_bras_d': (50, 0, 0), 'main_d': (0, 0, 0),
             'bras_g': (14, 0, -10), 'avant_bras_g': (34, 0, 0), 'main_g': (0, 0, 0)}

    a = m.anim('repos', 2.8, 'loop')
    P(a, [(0, pend(garde, 22)), (0.7, pend(M(garde, {'tete': (6, 4, 0)}), 0)), (1.4, pend(garde, -22)), (2.1, pend(M(garde, {'tete': (6, -4, 0)}), 0)),
          (2.8, pend(garde, 22))], 'rotation', 'catmullrom', bones=ALL)

    a = m.anim('marche', 1.6, 'loop')
    p1 = pend(S(garde, {'corps': (8, 6, 0), 'bras_g': (30, 0, -10)}), 34)
    p2 = pend(S(garde, {'corps': (8, -6, 0), 'bras_g': (-4, 0, -10)}), -34)
    P(a, [(0, p1), (0.8, p2), (1.6, p1)], bones=ALL)
    P(a, [(0, {'bassin': (0, 0, 0)}), (0.4, {'bassin': (0, 0.8, 0)}), (0.8, {'bassin': (0, 0, 0)}), (1.2, {'bassin': (0, 0.8, 0)}), (1.6, {'bassin': (0, 0, 0)})],
      'position', bones=['bassin'])

    # balancier (1,4 s, frappe 0,6) : ramene l'encensoir loin a droite puis le balaie a l'horizontale
    a = m.anim('balancier', 1.4, 'once')
    arme = pend(S(garde, {'corps': (4, -40, 0), 'tete': (-4, 26, 0), 'bras_d': (50, 0, 80), 'avant_bras_d': (20, 0, 0)}), 0, 60)
    frappe = pend(S(garde, {'corps': (14, 30, 0), 'tete': (-6, -18, 0), 'bras_d': (90, 0, -20), 'avant_bras_d': (6, 0, 0)}), 0, -50)
    frappe['encensoir'] = (-96, 0, -30)
    apres = pend(S(garde, {'corps': (10, 46, 0), 'bras_d': (70, 0, -60), 'avant_bras_d': (20, 0, 0)}), 0, -60)
    P(a, [(0, pend(garde)), (0.4, arme), (0.5, M(arme, {'corps': (0, -6, 0)})), (0.6, frappe, L), (0.8, apres), (1.4, pend(garde))], bones=ALL)

    # fumigation (1,4 s, nuee 0,7) : eleve l'encensoir et le jette vers l'avant
    a = m.anim('fumigation', 1.4, 'once')
    leve = pend(S(garde, {'corps': (-10, 0, 0), 'tete': (-14, 0, 0), 'bras_d': (150, 0, 20), 'avant_bras_d': (40, 0, 0), 'bras_g': (60, 0, -40)}), 30)
    jet = pend(S(garde, {'corps': (20, 0, 0), 'tete': (-10, 0, 0), 'bras_d': (80, 0, 0), 'avant_bras_d': (6, 0, 0), 'bras_g': (20, 0, -30)}), -70)
    P(a, [(0, pend(garde)), (0.45, leve), (0.58, M(leve, {'corps': (4, 0, 0)})), (0.7, jet, L), (0.9, pend(jet, -40)), (1.4, pend(garde))], bones=ALL)

    # benediction (2,0 s, onde 1,0) : eleve les deux mains, l'encensoir tourne au-dessus de sa tete, puis l'abaisse d'un coup
    a = m.anim('benediction', 2.0, 'once')
    haut = pend(S(garde, {'corps': (-8, 0, 0), 'tete': (-20, 0, 0), 'bras_d': (165, 0, 10), 'avant_bras_d': (10, 0, 0), 'bras_g': (165, 0, -10),
                          'avant_bras_g': (10, 0, 0)}))
    fr = [(0, pend(garde)), (0.35, haut)]
    for k, (sw, sz) in enumerate(((50, 0), (0, 50), (-50, 0), (0, -50))):
        fr.append((0.45 + k * 0.12, pend(haut, sw, sz)))
    bas = pend(S(garde, {'corps': (24, 0, 0), 'tete': (6, 0, 0), 'bras_d': (60, 0, 40), 'avant_bras_d': (20, 0, 0), 'bras_g': (60, 0, -40),
                         'avant_bras_g': (20, 0, 0)}))
    fr += [(0.88, haut), (1.0, bas, L), (1.45, bas), (2.0, pend(garde))]
    P(a, fr, bones=ALL)

    a = m.anim('degats', 0.45, 'once')
    choc = pend(M(garde, {'corps': (-16, 8, 0), 'tete': (-12, -10, 0), 'bras_d': (-10, 0, 14)}), 36)
    P(a, [(0, pend(garde)), (0.07, choc, L), (0.22, pend(M(garde, {'corps': (-4, -4, 0)}), -20)), (0.45, pend(garde))], bones=ALL)

    a = m.anim('mort', 2.4, 'hold')
    plie = pend(S(garde, {'corps': (26, 0, 0), 'tete': (20, 0, 0), 'bras_d': (30, 0, 30), 'bras_g': (30, 0, -30)}))
    tombe = pend(S(garde, {'corps': (78, 0, 8), 'tete': (16, 20, 0), 'bras_d': (110, 0, 40), 'avant_bras_d': (10, 0, 0), 'bras_g': (120, 0, -30)}), 40)
    P(a, [(0, pend(garde)), (0.6, plie), (1.3, tombe, L), (1.42, M(tombe, {'corps': (-6, 0, 0)})), (1.55, tombe), (2.4, tombe)], bones=ALL)
    P(a, [(0, {'bassin': (0, 0, 0)}), (0.6, {'bassin': (0, -5, 0)}), (1.3, {'bassin': (0, -14, -2)}, L), (2.4, {'bassin': (0, -14, -2)})], 'position', bones=['bassin'])
    P(a, [(0, {'robe': ek.SC(1)}), (0.6, {'robe': (1.08, 0.7, 1.08)}), (1.3, {'robe': (1.2, 0.3, 1.2)}), (2.4, {'robe': (1.2, 0.3, 1.2)})], 'scale', bones=['robe'])
