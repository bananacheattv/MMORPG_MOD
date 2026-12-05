#!/usr/bin/env python3
"""Style Guerrier : armure lourde et agressive, asymetrique. Grosse spalliere sur le bras de l'arme (droit, +x) et epaule legere a gauche,
baudrier en travers du torse, cornes, pointes et cranes, fourrures, jupe de lanieres (pteruges), brassards cloutes, bottes a revers.
Casques souvent ouverts (visage visible) ou a machoire. Chaque panoplie choisit ses pieces et ses matieres (voir panoplies_guerrier.py)."""
import math

from kit import CF, CR
from kit_panoplie import Panoplie, grille, texte, trous
from kit_tank import visiere_fentes
from armure_paladin_solaire import aile

H, B, A, J = 'head', 'body', 'right_arm|left_arm', 'right_leg|left_leg'
R = dict(rot=(0, 0, -22.5), pivot=(5, 22, 0))           # spalliere droite (bras +x)
RG = dict(rot=(0, 0, 22.5), pivot=(-5, 22, 0))          # epaule gauche (bras -x)

CRANE = ['..#####..', '.#######.', '#########', '#oo###oo#', '#oo###oo#', '####o####', '.###o###.', '..#####..', '..#o#o#..', '..#####..']
HACHES = ['##.......##', '###.....###', '.##.....##.', '..#.....#..', '...#...#...', '....#.#....', '.....#.....', '....#.#....',
          '...#...#...', '..#.....#..', '.#.......#.']
AIGLE = ['#.....###.....#', '##...#####...##', '###..##o##..###', '.####.###.####.', '..###########..', '....#######....', '.....#####.....',
         '....##.#.##....', '...##.....##...']
GRIFFES = ['#...#...#', '#...#...#', '.#...#...#', '.#...#...#', '..#...#...#', '..#...#...#', '...#...#...#', '...#...#...#', '....#...#...#', '....#...#...#']
EPEES = ['#.........#', '.#.......#.', '..#.....#..', '...#...#...', '....#.#....', '.....#.....', '....#.#....', '.ooo...ooo.', '..#.....#..', '.#.......#.', '#.........#']


def motif(rows, plein='5', creux='k'):
    return [r.replace('#', plein).replace('o', creux) for r in rows]


def guerrier(name, seed, description, c):
    p = Panoplie(name, seed, description)
    casque(p, c)
    torse(p, c)
    bras(p, c)
    jambes(p, c)
    if c.get('extra'):
        c['extra'](p)
    return p


def mat(c, k, defaut=None):
    return c.get(k, defaut)


# ====================================================================== casque
def casque_ouvert(p, c, P, G, M, nuque='mailles', nasal=True):
    """Calotte, bandeau, nasal et coiffe (mailles ou plaques) : le visage reste visible."""
    N = M if nuque == 'mailles' else P
    p.cube(H, 'calotte', (-4.75, 29.25, -4.75), (4.75, 33.25, 4.75), P, base=3.4)
    p.cube(H, 'calotte_haut', (-3.75, 33.25, -3.75), (3.75, 34, 3.75), P, base=3.7)
    p.cube(H, 'bandeau', (-5, 29, -5), (5, 30, 5), G, base=3.2)
    for i, (a, b) in enumerate((((-.25, 30, -5), (.25, 33.5, -4.75)), ((-.25, 30, 4.75), (.25, 33.5, 5)))):
        p.cube(H, f'bande{i}', a, b, G, base=3.6)
    p.sym(H, 'bande_cote', (4.75, 30, -.25), (5, 33.5, .25), G, base=3.6)
    if nasal:
        p.cube(H, 'nasal', (-.5, 25.75, -5.25), (.5, 29, -4.75), G, base=3.8)
    p.cube(H, 'nuque', (-5, 23.5, 1), (5, 29, 5), N, base=2.8)
    p.sym(H, 'cote', (4.5, 23.5, -4.75), (5, 29, 1), N, base=2.8)
    p.cube(H, 'camail', (-5.5, 22.75, -5.25), (5.5, 24, 5.5), M, base=2.5)


def casque_ferme(p, c, P, S, G, haut=33):
    p.cube(H, 'heaume', (-5, 23.5, -5), (5, haut, 5), P, base=3.2)
    p.cube(H, 'nuque_lame', (-5.25, 23, 5), (5.25, 25, 5.75), S, base=3.0)
    p.cube(H, 'calotte', (-4.5, haut, -4.5), (4.5, haut + .75, 4.5), P, base=3.6)


def cornes_arriere(p, Mc, base=1.8, prefixe='corne', y0=30):
    """Cornes balayees vers l'arriere puis relevees (seigneur de guerre, dragon)."""
    segs = [((4.5, y0, -.5), (6.25, y0 + 2, 1.75)), ((5, y0 + 1.5, 1.25), (6.5, y0 + 3.25, 3.75)), ((5.25, y0 + 2.75, 3.25), (6.25, y0 + 4.5, 5.75)),
            ((5.25, y0 + 3.75, 5.25), (6, y0 + 5.5, 7.25)), ((5.25, y0 + 5, 6.75), (5.75, y0 + 6.75, 7.75))]
    for i, (a, b) in enumerate(segs):
        p.sym(H, f'{prefixe}{i}', a, b, Mc, base=base + i * .5, anneaux=3)


def casque(p, c):
    p.slot = 'head'
    P, S, G, L, M = c['P'], c['S'], c['G'], c.get('L'), c.get('M', ('mailles', 'fer'))
    pal, forme = c['pal'], c['casque']
    if forme == 'nasal':
        casque_ouvert(p, c, P, G, M)
        p.sym(H, 'joue', (4.75, 24.5, -5.25), (5.25, 29, -2.5), P, base=3.4)
    elif forme == 'barbute':
        casque_ouvert(p, c, P, G, M, nuque='plaques', nasal=False)
        p.cube(H, 'front', (-4.75, 29, -5.5), (4.75, 31.5, -5), P, base=3.5)
        p.sym(H, 'joue', (1, 23.5, -5.5), (4.75, 27.25, -5), P, base=3.5)
        p.sym(H, 'coin', (3.5, 27.25, -5.5), (4.75, 29, -5), P, base=3.3)
        p.cube(H, 'arete', (-.25, 33.25, -4.25), (.25, 34.5, 4.25), G, base=3.8)
        p.sym(H, 'rivet', (4.25, 24, -5.75), (4.5, 24.5, -5.5), G, base=4)
    elif forme == 'viking':
        casque_ouvert(p, c, P, G, M, nuque='mailles')
        p.sym(H, 'lunette', (.75, 28.25, -5.25), (4.5, 29, -4.75), G, base=3.4)          # lunettes de fer autour des yeux
        p.sym(H, 'lunette_cote', (3.75, 26.5, -5.25), (4.5, 28.25, -4.75), G, base=3.2)
        Mc = c.get('corne', ('corne', 'os'))
        segs = [((4.75, 29.5, -1), (6.75, 31.25, 1)), ((6.5, 30.25, -.75), (8, 32, .75)), ((7.5, 31.5, -.75), (8.75, 33.5, .5)),
                ((8, 33.25, -1), (9, 35.25, 0)), ((8, 35, -1.75), (8.75, 36.5, -.75)), ((7.75, 36.25, -2.5), (8.25, 37.25, -1.75))]
        for i, (a, b) in enumerate(segs):
            p.sym(H, f'corne{i}', a, b, Mc, base=2.6 + i * .3, anneaux=3)
        p.sym(H, 'corne_bague', (6.25, 29.25, -1.25), (6.75, 31.5, 1.25), G, base=3.4)
    elif forme == 'galea':
        casque_ouvert(p, c, P, G, M, nuque='plaques', nasal=False)
        p.sym(H, 'paragnathide', (4.75, 23.5, -5.25), (5.5, 29, -1), P, base=3.5)
        p.cube(H, 'couvre_nuque', (-5.5, 23.25, 5), (5.5, 24.75, 6.75), P, base=3.2)
        p.cube(H, 'visiere', (-5.25, 29.5, -5.75), (5.25, 30.25, -4.75), G, base=3.6)
        p.cube(H, 'crete_support', (-4.75, 34, -.5), (4.75, 34.5, .5), G, base=3.4)
        p.cube(H, 'crete', (-5.5, 34.5, -.75), (5.5, 37.25, .75), ('poils_longs', c.get('crin', 'rouge')), base=3.4, l=1, h=10)
        if L:
            p.cube(H, 'front_lueur', (-.5, 30.5, -5.25), (.5, 31.5, -5), L, base=4.4)
    elif forme == 'aile':
        casque_ouvert(p, c, P, G, M, nuque='plaques', nasal=False)
        p.sym(H, 'joue', (4.75, 24, -5.25), (5.25, 29, -1.5), P, base=3.5)
        p.cube(H, 'diademe', (-4.25, 30, -5.5), (4.25, 31.25, -5), G, base=3.6)
        p.cube(H, 'diademe_pointe', (-.75, 31.25, -5.5), (.75, 32.5, -5), G, base=3.8)
        if L:
            p.cube(H, 'diademe_lueur', (-.5, 30.25, -5.75), (.5, 31.25, -5.5), L, base=4.4)
        p.sym(H, 'aile_socle', (4.75, 28.75, -2), (5.5, 31.5, 1.5), G, base=3.5)
        p.sym(H, 'aile', (5.5, 28.5, -2.5), (6, 39.5, 8.5), ('plan', c.get('aile', 'argent')), base=4.4, masque=aile(44, 44), fil=1, no_ao=True, **CR)
    elif forme == 'heaume_lames':
        casque_ferme(p, c, P, S, G, 32.5)
        p.cube(H, 'face', (-4.75, 23.5, -5.5), (4.75, 32.25, -5), S, base=3.7, filet=False)
        p.embleme('face', 'north', visiere_fentes(), pal, 0, 27.875)
        p.cube(H, 'arete_face', (-.5, 23.75, -6), (.5, 31.75, -5.5), G, base=3.8)
        p.cube(H, 'crete_lame', (-.25, 33.25, -4.5), (.25, 37, 5), ('pics', c.get('pics', 'or_corne')), base=2.8, pas=6, dent=7, **CR)
        p.sym(H, 'pic_tempe', (5, 29, -2), (6.75, 30, -1), G, base=3.6)
        p.sym(H, 'pic_tempe_bout', (6.75, 29.25, -1.75), (7.75, 29.75, -1.25), G, base=4.2)
    elif forme in ('cornu_ferme', 'couronne_pointes', 'dragon'):
        casque_ferme(p, c, P, S, G)
        p.cube(H, 'visiere', (-4.5, 24, -5.5), (4.5, 30.25, -5), S, base=3.8, filet=False)
        p.cube(H, 'arcade', (-5, 28.75, -6), (5, 30, -5.25), P, base=3.0)
        p.sym(H, 'yeux', (.75, 27, -5.75), (3.75, 28.5, -5.5), ('uni', 'obsidienne'), base=.5)
        if L:
            p.sym(H, 'yeux_lueur', (1, 27.25, -6), (3.5, 28.25, -5.75), L, base=4.4)
        p.cube(H, 'machoire', (-4.25, 23.25, -6.25), (4.25, 25.5, -5.5), S, base=3.4, filet=False, rivets=False)
        crocs = grille(34, 9)
        for x in range(2, 33, 4):
            for y in range(0, 4):
                if abs(x - 17) > 2 and y < 4 - abs(x - 17) // 6:
                    crocs[y][x] = crocs[y][x + 1] = 'w'
        for x in range(3, 32, 3):
            for y in range(5, 8):
                crocs[y][x] = 'k'
        p.embleme('machoire', 'north', texte(crocs), pal, 0, 24.375)
        p.sym(H, 'croc', (2.5, 22.5, -6.25), (3, 23.25, -5.75), ('ivoire', 'ivoire'), base=4)
        if forme == 'cornu_ferme':
            cornes_arriere(p, c.get('corne', ('corne', 'obsidienne')))
            p.cube(H, 'crete', (-.25, 33.5, -3.5), (.25, 35.75, 4.5), ('pics', c.get('pics', 'or_corne')), base=2.6, pas=5, dent=6, **CR)
        elif forme == 'dragon':
            p.cube(H, 'museau', (-3, 29.25, -8.25), (3, 31.25, -5.25), P, base=3.4)
            p.cube(H, 'museau_bout', (-2.25, 28.5, -9), (2.25, 30.75, -8.25), P, base=3.6, filet=False, rivets=False)
            p.sym(H, 'naseau', (.75, 30, -9.25), (1.75, 30.5, -9), ('uni', 'obsidienne'), base=.4)
            dents = grille(24, 3)
            for x in range(0, 24, 3):
                dents[0][x] = dents[1][x] = dents[0][x + 1] = 'w'
            p.embleme('museau', 'north', texte(dents), pal, 0, 29.625)
            p.cube(H, 'arete_museau', (-.25, 31.25, -8), (.25, 31.75, -5), G, base=3.8)
            cornes_arriere(p, c.get('corne', ('corne', 'dragon_or')), 2.2)
            p.cube(H, 'crete', (-.25, 33.5, -3), (.25, 36.25, 6.5), ('pics', c.get('pics', 'dragon_or')), base=2.6, pas=5, dent=7, **CR)
            p.sym(H, 'collerette', (5, 24.5, -.5), (5.5, 31, 5.5), ('crete', c.get('membrane', 'dragon_rouge')), base=2.4, pas=6, dent=6, **CR)
        else:
            p.cube(H, 'couronne', (-5.25, 32.25, -5.25), (5.25, 33.5, 5.25), G, base=3.4)
            pics = [(0, -5, 4.5, (22.5, 0, 0)), (-2.75, -5, 3.25, (22.5, 0, 10)), (2.75, -5, 3.25, (22.5, 0, -10)), (-5, -2, 3.75, (0, 0, 22.5)),
                    (5, -2, 3.75, (0, 0, -22.5)), (-5, 2, 3, (0, 0, 22.5)), (5, 2, 3, (0, 0, -22.5)), (0, 5, 3.5, (-22.5, 0, 0))]
            for i, (x, z, h, rot) in enumerate(pics):
                m = round(h * .55 * 4) / 4
                p.cube(H, f'pic{i}', (x - .5, 33.5, z - .5), (x + .5, 33.5 + m, z + .5), G, base=3.4, rot=rot, pivot=(x, 33.5, z))
                p.cube(H, f'pic_bout{i}', (x - .25, 33.5 + m, z - .25), (x + .25, 33.5 + h, z + .25), G, base=4.2, rot=rot, pivot=(x, 33.5, z))
            if L:
                p.cube(H, 'couronne_lueur', (-.75, 32.5, -5.5), (.75, 33.25, -5.25), L, base=4.4)


# ====================================================================== torse (piece plastron)
def baudrier(p, c, K, G, z0, z1, nom='baudrier', boucle=True):
    """Lanieres en travers du torse, de l'epaule gauche a la hanche droite (rotation autour de z)."""
    rot = dict(rot=(0, 0, -37.5), pivot=(0, 18, (z0 + z1) / 2))
    p.cube(B, nom, (-.5, 11.25, z0), (.5, 24.75, z1), K, base=2.6, couture=False, **rot)
    if boucle:
        p.cube(B, nom + '_boucle', (-.75, 17.25, z0 - .25), (.75, 18.75, z0), G, base=3.6, **rot)
        p.cube(B, nom + '_clou1', (-.25, 21, z0 - .25), (.25, 21.5, z0), G, base=4, **rot)
        p.cube(B, nom + '_clou2', (-.25, 14.5, z0 - .25), (.25, 15, z0), G, base=4, **rot)


def torse(p, c):
    p.slot = 'chest'
    P, S, G, L, M, K, F, C = c['P'], c['S'], c['G'], c.get('L'), c.get('M', ('mailles', 'fer')), c.get('K', ('cuir', 'cuir')), c.get('F'), c.get('C')
    pal, t = c['pal'], c['torse']
    base = {'haubert': M, 'ecailles': c.get('E'), 'cuir': K, 'plates': P, 'lorica': P}[t]
    p.cube(B, 'cuirasse', (-4.5, 12, -2.5), (4.5, 24, 2.5), base, base=2.8, filet=False)
    devant = -2.5
    if t == 'plates':
        p.cube(B, 'plastron', (-4.25, 16.5, -3), (4.25, 23.75, -2.5), S, base=3.4)
        p.cube(B, 'plastron_arete', (-.25, 16.75, -3.25), (.25, 23.5, -3), G, base=3.8)
        for i in range(3):
            w, y1 = 4 - .25 * i, 16.5 - 1.25 * i
            p.cube(B, f'faude{i}', (-w, y1 - 1.25, -3), (w, y1, -2.5), P if i % 2 == 0 else S, base=3.5 - .2 * i)
        devant = -3.25
    elif t == 'lorica':
        for i in range(5):
            y1 = 23.75 - 2.25 * i
            p.cube(B, f'lame{i}', (-4.75, y1 - 2.25, -3), (4.75, y1, 3), P if i % 2 == 0 else S, base=3.5 - .1 * i, filet=False)
        p.cube(B, 'lorica_attache', (-.5, 13.5, -3.25), (.5, 23.5, -3), G, base=3.8)
        devant = -3.25
    elif t == 'cuir':
        p.cube(B, 'pourpoint', (-4.25, 12.5, -2.75), (4.25, 23.5, -2.5), K, base=2.8)
        for i, y in enumerate((14, 16.5, 19, 21.5)):
            p.cube(B, f'lacet{i}', (-1, y, -3), (1, y + .5, -2.75), ('corde', 'corde'), base=3)
        devant = -3
    elif t in ('haubert', 'ecailles'):
        p.cube(B, 'poitrine', (-4.25, 18, -2.75), (4.25, 23.5, -2.5), base, base=3.0, filet=False)
        devant = -2.75
    if c.get('emb_torse'):
        e = c['emb_torse']
        w = math.ceil((max(len(r) for r in e) / 4 + .5) * 2) / 2
        h = math.ceil((len(e) / 4 + .5) * 2) / 2
        y = c.get('emb_y', 19.75)
        p.cube(B, 'embleme', (-w / 2, y - h / 2, devant - .5), (w / 2, y + h / 2, devant), ('metal', c.get('medaillon', 'fer')), base=3.4, reflet=False)
        p.embleme('embleme', 'north', e, pal, 0, y)
        if L and c.get('emb_lueur'):
            p.cube(B, 'embleme_lueur', (-.5, y - .5, devant - .75), (.5, y + .5, devant - .5), L, base=4.4)
    # col : gorgerin de plaques ou col de fourrure
    if F and c.get('manteau'):
        p.cube(B, 'manteau', (-5.25, 21.5, -3.5), (5.25, 25, 3.75), ('fourrure', F[1]), base=3.2, y=(21.5, 25))
        if c.get('manteau_dos'):
            p.cube(B, 'manteau_dos', (-4.75, 12.5, 3), (4.75, 21.5, 4), ('poils_longs', F[1]), base=3.0, l=2, h=12)
    else:
        p.cube(B, 'gorgerin', (-4.75, 22.75, -3.25), (4.75, 24.5, 3.25), S, base=3.6)
        p.cube(B, 'gorgerin_col', (-4.25, 24.5, -2.75), (4.25, 25.25, 2.75), G, base=3.2)
    p.cube(B, 'dossiere', (-4.25, 14, 2.5), (4.25, 22.75, 3), S if t != 'cuir' else K, base=3.2)
    if c.get('baudrier', True):
        baudrier(p, c, K, G, devant - .5, devant)
        if c.get('dague'):
            p.cube(B, 'dague_fourreau', (-4.25, 12.25, devant - 1), (-3, 16.25, devant - .5), K, base=2.2)
            p.cube(B, 'dague_garde', (-4.5, 16.25, devant - 1.25), (-2.75, 16.75, devant - .5), G, base=3.6)
            p.cube(B, 'dague_poignee', (-4, 16.75, devant - 1), (-3.25, 18, devant - .5), K, base=3)
    if c.get('cape'):
        CC = c.get('cape_C', C)
        p.cube(B, 'cape', (-4.5, 2.5, 3.5 if c.get('manteau_dos') else 3.25), (4.5, 22.75, 4.25 if c.get('manteau_dos') else 3.75), CC, base=2.2, bord=2,
               motif=False, franges=c.get('franges', True))
        if c.get('emb_cape'):
            p.embleme('cape', 'south', c['emb_cape'], pal, 0, 14)
        if not (F and c.get('manteau')):
            p.cube(B, 'cape_col', (-5, 21.5, 2.75), (5, 23.25, 4), CC, base=2.6, bord=1, motif=False)
    if c.get('tabard'):
        p.cube(B, 'tabard', (-2.25, 3.25, devant - .5), (2.25, 11.5, devant), C, base=2.4, bord=1, motif=False, franges=True)
        if c.get('emb_tabard'):
            p.embleme('tabard', 'north', c['emb_tabard'], pal, 0, 8)
        p.cube(B, 'tabard_dos', (-2.25, 3.25, 2.75), (2.25, 11.5, 3), C, base=2.2, bord=1, motif=False, franges=True)


# ====================================================================== bras (piece plastron) : epaule legere a gauche, spalliere a droite
def bras(p, c):
    p.slot = 'chest'
    P, S, G, L, M, K, F = c['P'], c['S'], c['G'], c.get('L'), c.get('M', ('mailles', 'fer')), c.get('K', ('cuir', 'cuir')), c.get('F')
    pal = c['pal']
    man = {'mailles': M, 'cuir': K, 'plaques': P}[c.get('manches', 'mailles')]
    p.sym(A, 'bras_haut', (4, 17.25, -2.75), (8.5, 21.75, 2.75), man, base=2.8, filet=False)
    p.sym(A, 'coude', (4.25, 15.75, -3), (8.75, 17.25, 3), S, base=3.5)
    p.sym(A, 'coude_pointe', (5.75, 15.5, 3), (7, 17.5, 3.75), G, base=3.6)
    bra = c.get('brassard', K)
    p.sym(A, 'brassard', (4.25, 12.5, -3), (8.75, 15.75, 3), bra, base=2.8)
    for i, y in enumerate((13, 14.75)):
        p.sym(A, f'brassard_sangle{i}', (4, y, -3.25), (9, y + .5, 3.25), K if bra != K else G, base=3.2)
    p.sym(A, 'gant', (4, 12, -3.25), (8.75, 12.5, 3.25), G, base=3.4)
    if c.get('brassard_pointes'):
        for i, z in enumerate((-1.5, 1)):
            p.sym(A, f'brassard_pic{i}', (8.75, 13.5, z), (9.75, 14.25, z + .5), G, base=3.8)
    if L and c.get('brassard_lueur'):
        p.sym(A, 'brassard_lueur', (8.75, 13.25, -.5), (9, 15.25, .5), L, base=4.3)
    ep = c['epaules']
    if ep in ('aile', 'lames'):                                  # symetriques (valkyrie, conquerant)
        if ep == 'lames':
            for i in range(4):
                y = 25 - 1.5 * i
                p.sym(A, f'epaule_lame{i}', (3.75 + .5 * i, y - 1.75, -3.5 + .125 * i * 2), (9.25 + .25 * i, y, 3.5 - .25 * i), P if i % 2 == 0 else S, base=3.6 - .1 * i,
                      filet=False, **R)
            p.sym(A, 'epaule_bouton', (9.25, 23.25, -.5), (9.5, 24.25, .5), G, base=3.8, **R)
        else:
            p.sym(A, 'epaule', (3.5, 21.25, -3.5), (9.5, 25.25, 3.5), P, base=3.4, **R)
            p.sym(A, 'epaule_haut', (4.5, 25.25, -3), (9, 26.25, 3), S, base=3.8, **R)
            for i in range(3):
                p.sym(A, f'epaule_lame{i}', (8.5 + .25 * i, 19.75 - 1.5 * i, -3.25 + .25 * i), (10 + .25 * i, 21.5 - 1.5 * i, 3.25 - .25 * i), S if i % 2 == 0 else P,
                      base=3.6, **R)
            p.sym(A, 'epaule_plumes', (6.75, 25.75, -2.5), (7.25, 32.25, 5), ('plan', c.get('aile', 'argent')), base=4.2, masque=aile(20, 17), fil=1, no_ao=True,
                  **R, **CR)
            if L:
                p.sym(A, 'epaule_lueur', (9.5, 22.75, -.75), (9.75, 24.25, .75), L, base=4.4, **R)
        return
    # epaule gauche : legere (cuir ou plaque simple)
    g = c.get('epaule_gauche', 'plaque')
    Eg = K if g == 'cuir' else P
    p.cube('left_arm', 'epaulette', (-9, 21.5, -3.25), (-3.75, 24.75, 3.25), Eg, base=3.2, **RG)
    p.cube('left_arm', 'epaulette_lame', (-9.5, 20, -3), (-8.25, 21.75, 3), S if g != 'cuir' else K, base=3.4, **RG)
    p.cube('left_arm', 'epaulette_rivet', (-9.25, 23, -.5), (-9, 23.5, .5), G, base=4, **RG)
    # spalliere droite : lourde
    D = 'right_arm'
    p.cube(D, 'spalliere', (3.25, 20.75, -4), (10, 25.75, 4), P, base=3.3, **R)
    p.cube(D, 'spalliere_haut', (4, 25.75, -3.5), (9.5, 27, 3.5), S, base=3.8, **R)
    for i in range(3):
        p.cube(D, f'spalliere_lame{i}', (9.25 + .25 * i, 19.25 - 1.5 * i, -3.75 + .25 * i), (10.75 + .25 * i, 21 - 1.5 * i, 3.75 - .25 * i), S if i % 2 == 0 else P,
               base=3.6 - .1 * i, **R)
    p.cube(D, 'spalliere_bord', (10, 21, -4.25), (10.25, 25.75, 4.25), G, base=3.5, **R)
    if ep == 'fourrure' or (F and c.get('pelisse')):
        p.cube(D, 'pelisse', (3.5, 25.5, -4), (9, 27.75, 4.25), ('fourrure', (F or ('fourrure', 'fourrure_brune'))[1]), base=3.4, y=(25.5, 27.75), **R)
    if ep in ('pointes', 'crane', 'dieu'):
        Mc = c.get('corne', ('corne', 'os'))
        hs = ((-2.25, 1.5, 3.25), (0, 2.25, 4.75), (2.25, 1.5, 3.25)) if ep != 'dieu' else ((-2.5, 2, 4.5), (0, 3, 6.5), (2.5, 2, 4.5))
        for i, (z, h1, h2) in enumerate(hs):
            p.cube(D, f'pointe{i}', (6, 27, z - .75), (7.5, 27 + h1, z + .75), Mc, base=2.2, anneaux=3, **R)
            p.cube(D, f'pointe_bout{i}', (6.25, 27 + h1, z - .5), (7.25, 27 + h2 - 1, z + .5), Mc, base=3.0, anneaux=9, **R)
            p.cube(D, f'pointe_cime{i}', (6.5, 27 + h2 - 1, z - .25), (7, 27 + h2, z + .25), Mc, base=4.0, anneaux=9, **R)
    if ep in ('crane', 'dieu'):
        p.cube(D, 'crane', (10.25, 21.25, -1.75), (11.75, 24.75, 1.75), ('os', c.get('os', 'os')), base=3.6, **R)
        oeil = grille(14, 14)
        for y in (4, 5, 6):
            for x in (3, 4, 9, 10):
                oeil[y][x] = 'k'
        oeil[8][6] = oeil[8][7] = oeil[9][7] = 'k'
        for x in range(4, 11, 2):
            oeil[11][x] = oeil[12][x] = 'k'
        p.embleme('crane', 'east', texte(oeil), pal, 0, 23)
        p.cube(D, 'crane_machoire', (10.25, 20.25, -1.25), (11.5, 21.25, 1.25), ('os', c.get('os', 'os')), base=3.2, **R)
        if L:
            p.cube(D, 'crane_yeux_lueur', (11.75, 23.25, -1.25), (12, 23.75, 1.25), L, base=4.2, **R)
    if ep == 'dragon':
        Mc = c.get('corne', ('corne', 'dragon_or'))
        for i, (z, h1, h2) in enumerate(((-2.5, 2, 3.5), (0, 2.5, 4.75), (2.5, 2, 3.5))):
            p.cube(D, f'griffe{i}', (6.25, 27, z - .5), (7.25, 27 + h1, z + .5), Mc, base=2.4, anneaux=3, rot=(0, 0, -45), pivot=(5, 22, 0))
            p.cube(D, f'griffe_bout{i}', (6.5, 27 + h1, z - .25), (7, 27 + h2, z + .25), Mc, base=3.8, anneaux=9, rot=(0, 0, -45), pivot=(5, 22, 0))
        p.cube(D, 'membrane', (6.75, 26.5, -1), (7.25, 33, 6), ('crete', c.get('membrane', 'dragon_rouge')), base=2.4, pas=7, dent=8, **R, **CR)
    if ep in ('acier', 'pointes', 'fourrure', 'dragon', 'crane', 'dieu') and c.get('emb_spalliere'):
        p.embleme('spalliere', 'east', c['emb_spalliere'], pal, 0, 23.25)
    if L and ep != 'crane' and ep != 'dieu':
        p.cube(D, 'spalliere_lueur', (10.25, 22.75, -.75), (10.5, 24.25, .75), L, base=4.4, **R)


# ====================================================================== jambes (jambieres et bottes)
def jambes(p, c):
    P, S, G, L, M, K, F, C = c['P'], c['S'], c['G'], c.get('L'), c.get('M', ('mailles', 'fer')), c.get('K', ('cuir', 'cuir')), c.get('F'), c.get('C')
    pal = c['pal']
    p.slot = 'legs'
    p.cube(B, 'ceinture', (-4.75, 11.5, -2.75), (4.75, 13.25, 2.75), K, base=2.4)
    for i, x in enumerate((2.25, 3.5)):
        p.sym(B, f'clou{i}', (x, 12.25, -3), (x + .5, 12.75, -2.75), G, base=4)
    if c.get('boucle_crane'):
        p.cube(B, 'boucle', (-1.25, 11, -3.75), (1.25, 13.75, -2.75), ('os', c.get('os', 'os')), base=3.6)
        oeil = grille(10, 11)
        for y in (3, 4):
            for x in (2, 3, 6, 7):
                oeil[y][x] = 'k'
        for x in range(2, 9, 2):
            oeil[8][x] = 'k'
        p.embleme('boucle', 'north', texte(oeil), pal, 0, 12.375)
    else:
        p.cube(B, 'boucle', (-1.25, 11.25, -3.5), (1.25, 13.5, -2.75), G, base=3.4)
        if L:
            p.cube(B, 'boucle_lueur', (-.5, 12, -3.75), (.5, 12.75, -3.5), L, base=4.4)
    j = c.get('jupe', 'lanieres')
    if j == 'lanieres':                                            # pteruges : lanieres de cuir alternees avec des bandes d'etoffe
        Jm = c.get('lanieres', K)
        xs = (-4.5, -3, -1.5, 0, 1.5, 3)
        for i, x in enumerate(xs):
            m = Jm if i % 2 == 0 else (C or K)
            p.cube(B, f'laniere{i}', (x, 6.5 + (i % 2) * .5, -3.25), (x + 1.5, 11.5, -2.75), m, base=2.6 + (i % 2) * .4, couture=False, bord=0, motif=False)
            p.cube(B, f'laniere_dos{i}', (x, 7, 2.75), (x + 1.5, 11.5, 3.25), m, base=2.4, couture=False, bord=0, motif=False)
            if i % 2 == 0:
                p.cube(B, f'laniere_clou{i}', (x + .5, 7.25, -3.5), (x + 1, 7.75, -3.25), G, base=3.8)
        p.sym(B, 'laniere_hanche', (4.75, 7.5, -2.5), (5.25, 11.5, 2.5), Jm, base=2.6, couture=False)
    else:                                                         # tassettes de plaques
        p.sym(B, 'tassette_haut', (2, 9.25, -3.25), (4.75, 11.75, -2.75), P, base=3.3)
        p.sym(B, 'tassette_bas', (2.25, 6.75, -3.5), (5, 9.5, -3), S, base=3.6)
        p.sym(B, 'tassette_hanche', (4.5, 7.5, -2.5), (5, 11.75, 2.5), P, base=3.0)
        p.cube(B, 'braconniere', (-2, 8.5, -3), (2, 11.5, -2.75), M, base=2.6)
        p.cube(B, 'garde_reins', (-4.25, 8.5, 2.5), (4.25, 11.75, 3), S, base=3.2)
    cu = {'mailles': M, 'cuir': K, 'plaques': P}[c.get('cuisses', 'mailles')]
    p.sym(J, 'cuisse', (0, 7.5, -2.5), (4.5, 12, 2.5), cu, base=2.8, filet=False)
    if c.get('cuisses') == 'plaques':
        p.sym(J, 'cuisse_plaque', (.75, 8, -3), (3.75, 11.25, -2.5), S, base=3.6)
    p.sym(J, 'genou', (.25, 5.5, -3.25), (4.25, 8, -2.5), S, base=3.8)
    p.sym(J, 'genou_aile', (4.5, 5.75, -2.5), (4.75, 8.25, -.5), G, base=3.6)
    if c.get('genou_pointe', True):
        p.sym(J, 'genou_pic', (1.75, 6, -4), (2.75, 7.5, -3.25), G, base=3.6)
        p.sym(J, 'genou_pic_bout', (2, 6.25, -4.75), (2.5, 7, -4), G, base=4.2)
    p.slot = 'feet'
    bo = c.get('botte', K)
    p.sym(J, 'botte', (0, 1.25, -2.75), (4.5, 7.25, 2.75), bo, base=2.8)
    p.sym(J, 'greve', (.5, 2, -3.25), (4, 6.25, -2.75), P, base=3.5)
    for i, y in enumerate((2.75, 5)):
        p.sym(J, f'botte_sangle{i}', (-.25, y, -3), (4.75, y + .5, 3), K if bo != K else G, base=3.2)
    if F and c.get('revers_fourrure'):
        p.sym(J, 'revers', (-.25, 6.25, -3), (4.75, 8, 3), ('fourrure', F[1]), base=3.4, y=(6.25, 8))
    else:
        p.sym(J, 'revers', (-.25, 6.75, -3), (4.75, 7.5, 3), G, base=3.4)
    p.sym(J, 'semelle', (0, 0, -3.5), (4.75, 1.25, 2.75), S, base=3.2)
    p.sym(J, 'embout', (.5, 0, -4.25), (4.25, 1.25, -3.5), G, base=3.5)
    p.sym(J, 'eperon', (1.75, .5, 2.75), (2.75, 1, 3.75), G, base=3.6)
