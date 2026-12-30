# -*- coding: utf-8 -*-
"""Palimpseste, le Grimoire Devoreur : boss de la Bibliotheque Arcanique. « Les livres s'y lisent entre eux et n'aiment pas
les visiteurs. » Le plus vieux grimoire de la bibliotheque a lu tous les autres et s'en est fait un corps : il flotte au-dessus
d'un tourbillon de pages arrachees, le tronc fait d'une pile de trois enormes livres relies de cuir (violet, bleu nuit, sang),
coins et nerfs d'or, ceinture de chaines et cadenas. Sa tete est le grimoire lui-meme, ouvert comme une gueule : les pages
taillees en crocs, un signet de soie rouge qui pend comme une langue, un grand oeil arcanique serti d'or sur le plat superieur
et trois chandelles a flamme bleue plantees sur la reliure. Ses bras sont des piles de livres ; la main droite tient une plume
geante comme une lame, la gauche porte un livre de sorts ouvert dont les runes luisent.

Attaques : claque (la gueule s'abat et se referme devant lui), pages (il lance un eventail de pages tranchantes), encre (des
flaques d'encre s'etalent sous les joueurs), runes (phase 2 : il ecrit dans l'air, des cercles de runes explosent l'un apres
l'autre), rayonnages (phase 2 : il leve les bras, des livres tombent du plafond), tempete (phase 3 : il tourne, onde arcane et
pages), enigme (au changement de phase : il s'eleve, invulnerable ; un sceau apparait sur ses pages, quatre sceaux au sol : il
faut se tenir sur le sceau identique avant la fin du compte, trois fois)."""
import entity_kit as ek
from entity_kit import stamp
from style import (C_PAL, GLOW_PAL, RELIURE, RELIURE_B, RELIURE_R, RELIURE_DOS, RELIURE_RUNES, PAGES, PAGE_ECRITE, ARCANE, ENCRE, RUBAN,
                   FLAMME_ARC, OR, CHAINE, CIRE, PLUME, DENTS)

KEY = 'palimpseste'
TITLE = 'Palimpseste, le Grimoire Dévoreur'
CLS = 'Palimpseste'
ENTITY_CLASS = 'PalimpsesteEntity'
VISIBLE_BOX = (3.0, 4.8, 0)
VIEW_SCALE = 2.2
SHEET_SCALE = 1.3
GIF_SCALE = 1.4
NOMS = ('Palimpseste, le Grimoire Dévoreur', 'Palimpsest, the Devouring Grimoire')
SONS = {
    'eveil': (1, 'Le grimoire s’éveille', 'The grimoire awakens'),
    'cri': (2, 'Palimpseste grogne', 'Palimpsest growls'),
    'rugissement': (2, 'Palimpseste rugit', 'Palimpsest roars'),
    'murmure': (1, 'Des voix murmurent dans les pages', 'Voices whisper in the pages'),
    'claque': (1, 'Le grimoire claque', 'The grimoire slams shut'),
    'pages': (1, 'Des pages fendent l’air', 'Pages slice the air'),
    'page': (3, 'Une page tranche', 'A page slices'),
    'encre': (1, 'L’encre se répand', 'Ink spreads'),
    'runes': (1, 'Des runes s’inscrivent', 'Runes are written'),
    'rune': (3, 'Une rune explose', 'A rune explodes'),
    'rayonnages': (1, 'Les rayonnages tremblent', 'The shelves shake'),
    'livre': (3, 'Un livre s’écrase', 'A book crashes down'),
    'tempete': (1, 'Une tempête de pages', 'A storm of pages'),
    'enigme': (1, 'Le grimoire pose son énigme', 'The grimoire poses its riddle'),
    'tic': (1, 'Le compte s’égrène', 'The count ticks'),
    'juste': (1, 'Le sceau est lu', 'The seal is read'),
    'faux': (1, 'Le sceau se venge', 'The seal strikes back'),
    'brise': (1, 'Le grimoire se déchire', 'The grimoire tears'),
    'pas': (4, 'Des pages bruissent', 'Pages rustle'),
    'mort': (1, 'Le grimoire tombe en lambeaux', 'The grimoire falls to shreds'),
    'ambiance': (2, 'Pages et murmures', 'Pages and whispers'),
}
FRAPPES = {'eveil': 3.0, 'claque': 0.6, 'pages': 0.8, 'encre': 0.8, 'runes': 1.0, 'rayonnages': 0.9, 'tempete': 1.1, 'enigme': 1.0}

OEIL = stamp(['...KKKKK...', '.KKbbbbbKK.', 'KbbeeeeebbK', 'KbeeEKEeebK', 'beeEKKKEeeb', 'KbeeEKEeebK', 'KbbeeeeebbK', '.KKbbbbbKK.', '...KKKKK...'],
             C_PAL, glow=GLOW_PAL, ay='c')
RUNE_LIVRE = stamp(['.E.E.', 'EeEeE', '.EeE.', 'EeEeE', '.E.E.'], C_PAL, glow=GLOW_PAL, ay='c')

ORBIT = [f'page_{k}' for k in range(8)]
STACK = ['livre_0', 'livre_1', 'livre_2']
ALLB = ['corps', 'tourbillon', 'tete', 'machoire', 'oeil', 'signet', 'bras_d', 'avant_bras_d', 'plume', 'bras_g', 'avant_bras_g', 'grimoire_main',
        'chaine_0', 'chaine_1'] + STACK
BODY = [b for b in ALLB if b not in ('chaine_0', 'chaine_1', 'signet', 'tourbillon')]


def book(m, b, name, x0, y0, z0, w, h, d, cover, pages=PAGES, spine=RELIURE_DOS, rot=None, origin=None, plate=2):
    """Un livre ferme couche : deux plats de cuir (plate px), dos a gauche (-x), feuillets entre les plats, en retrait d'1 px a
    l'avant et a droite ; rot/origin pour le tourner."""
    kw = {}
    if rot:
        kw = dict(rot=rot, origin=origin)
    m.cube(b, f'{name}_plat_b', (x0, y0, z0), (w, plate, d), cover, **kw)
    m.cube(b, f'{name}_plat_h', (x0, y0 + h - plate, z0), (w, plate, d), cover, **kw)
    m.cube(b, f'{name}_dos', (x0, y0 + plate, z0), (2, h - 2 * plate, d), spine, **kw)
    m.cube(b, f'{name}_pages', (x0 + 2, y0 + plate, z0 + 1), (w - 3, h - 2 * plate, d - 2), pages, **kw)


def build():
    m = ek.Model(KEY, TITLE)
    m.bone('racine', (0, 0, 0))
    # tourbillon de pages arrachees sous lui (tourne autour de l'axe)
    tb = m.bone('tourbillon', (0, 6, 0), 'racine')
    for k in range(8):
        a = k * 45
        p = m.bone(f'page_{k}', (0, 6, 0), tb, rot=(0, a, 0))
        y = 3 + (k % 3) * 4
        m.cube(p, f'page_{k}_c', (-4, y, -19), (8, 1, 10), PAGE_ECRITE, rot=(-50 if k % 2 else -38, 0, 25), origin=(0, y, -14), share=f'page_{k % 2}')
    co = m.bone('corps', (0, 16, 0), 'racine')
    # pile de trois livres (tronc), chacun legerement tourne
    specs = [('livre_0', RELIURE, 30, 10, 22, 14, 8), ('livre_1', RELIURE_B, 26, 9, 20, 24, -7), ('livre_2', RELIURE_R, 22, 8, 17, 33, 11)]
    for name, cov, w, h, d, y0, yaw in specs:
        lb = m.bone(name, (0, y0, 0), co)
        book(m, lb, name, -w / 2, y0, -d / 2, w, h, d, cov, rot=(0, yaw, 0), origin=(0, y0, 0))
    # ceinture de chaines et cadenas d'or autour de la pile
    m.cube(co, 'chaine_ceinture', (-14.5, 27, -11.5), (29, 2, 23), CHAINE, rot=(0, -7, 4), origin=(0, 28, 0))
    m.cube(co, 'cadenas', (-3, 24, -13.5), (6, 6, 2), OR, rot=(0, -7, 0), origin=(0, 28, 0))
    m.cube(co, 'cadenas_anse', (-2, 30, -13), (4, 2, 1), OR, rot=(0, -7, 0), origin=(0, 28, 0))
    for k, sx in enumerate((1, -1)):                                    # bouts de chaine qui pendent sur les flancs
        x = sx * 15.5
        c = m.bone(f'chaine_{k}', (x, 28, -3 + k * 6), co)
        m.cube(c, f'chaine_{k}_c', (x - 1, 17, -4 + k * 6), (2, 11, 2), CHAINE, share='chaine_pend')
        m.cube(c, f'chaine_{k}_cadenas', (x - 2, 13, -5 + k * 6), (4, 4, 3), OR, share='cadenas_pend')
    # tete : le grimoire ouvert comme une gueule ; moitie basse fixe, moitie haute = machoire superieure (charniere a l'arriere)
    te = m.bone('tete', (0, 41, 4), co)
    m.cube(te, 'gueule_plat_b', (-16, 41, -14), (32, 2, 26), RELIURE)
    m.cube(te, 'gueule_pages_b', (-15, 43, -13), (30, 3, 24), PAGE_ECRITE)
    m.cube(te, 'gueule_dos', (-16, 41, 12), (32, 7, 3), RELIURE_DOS)
    for k in range(7):                                                  # crocs de pages, rangee basse
        m.cube(te, f'croc_b_{k}', (-13 + k * 4.3, 46, -13), (2, 3, 1), DENTS, share='croc')
    m.cube(te, 'gueule_rune', (-6, 45.5, -9), (12, 1, 10), ARCANE, deco={'up': [RUNE_LIVRE]})
    sg = m.bone('signet', (2, 43, -13), te)
    m.cube(sg, 'signet_c', (0.5, 31, -14), (3, 12, 1), RUBAN)
    mc = m.bone('machoire', (0, 47, 12), te, rot=(28, 0, 0))
    m.cube(mc, 'gueule_plat_h', (-16, 50, -14), (32, 2, 26), RELIURE)
    m.cube(mc, 'gueule_runes', (-12, 51.5, -6), (24, 1, 16), RELIURE_RUNES)
    m.cube(mc, 'gueule_pages_h', (-15, 47, -13), (30, 3, 24), PAGE_ECRITE)
    for k in range(7):                                                  # crocs de pages, rangee haute
        m.cube(mc, f'croc_h_{k}', (-11 + k * 4.3, 44, -13), (2, 3, 1), DENTS, share='croc')
    m.cube(mc, 'fermoir', (-2, 46, -15.5), (4, 6, 2), OR)
    oe = m.bone('oeil', (0, 56, -13), mc)                               # grand oeil serti d'or dresse a l'avant du plat
    m.cube(oe, 'oeil_serti', (-7, 51, -14), (14, 12, 2), OR)
    m.cube(oe, 'oeil_c', (-5.5, 52.5, -14.5), (11, 9, 1), ARCANE, deco={'north': [OEIL]})
    m.cube(oe, 'oeil_pointe', (-1.5, 63, -14), (3, 3, 2), OR)
    for k, (x, z, h) in enumerate(((-11, 6, 7), (0, 8, 9), (11, 5, 6))):  # chandelles a flamme bleue sur la reliure
        m.cube(mc, f'chandelle_{k}', (x - 1, 52, z - 1), (2, h, 2), CIRE, share=f'chandelle_{h}')
        m.cube(mc, f'flamme_{k}', (x - 1, 52 + h, z - 1), (2, 3, 2), FLAMME_ARC, share='flamme')
    # bras : piles de livres ; plume-lame a droite, livre de sorts ouvert a gauche
    for s, sx in (('d', 1), ('g', -1)):
        x = sx * 13
        ba = m.bone(f'bras_{s}', (x, 38, -1), co, rot=(0, 0, 18 * sx))
        book(m, ba, f'bras_{s}_l1', x - 4 + sx * 2, 29, -4, 8, 9, 7, RELIURE_B if sx > 0 else RELIURE_R, rot=(0, 0, 90), origin=(x + sx * 2, 33.5, -0.5))
        m.cube(ba, f'bras_{s}_epaule', (x - 4 + sx * 2, 36, -5), (8, 5, 9), RELIURE, share='epaule')
        m.cube(ba, f'bras_{s}_epaule_or', (x - 4.5 + sx * 2, 38, -5.5), (9, 1, 10), OR, share='epaule_or')
        ab = m.bone(f'avant_bras_{s}', (x + sx * 2, 28, -1), ba)
        book(m, ab, f'bras_{s}_l2', x - 3.5 + sx * 2, 19, -3.5, 7, 9, 6, RELIURE, rot=(0, 0, 90), origin=(x + sx * 2, 23.5, -0.5))
        m.cube(ab, f'bras_{s}_chaine', (x - 4 + sx * 2, 26, -4), (8, 1, 7), CHAINE, share='bras_chaine')
    pl = m.bone('plume', (15, 19, -1), 'avant_bras_d')
    m.cube(pl, 'plume_bague', (13, 16, -3), (4, 3, 4), OR)
    m.cube(pl, 'plume_tige', (14, 15, -26), (2, 2, 26), CIRE)
    m.cube(pl, 'plume_barbe', (14.5, 13, -38), (1, 6, 22), PLUME)
    m.cube(pl, 'plume_pointe', (14, 14, -42), (2, 3, 5), ENCRE)
    gm = m.bone('grimoire_main', (-15, 18, -1), 'avant_bras_g')
    m.cube(gm, 'grimoire_main_plat_g', (-24, 14, -6), (9, 1, 12), RELIURE_R, rot=(0, 0, -12), origin=(-15, 14, 0))
    m.cube(gm, 'grimoire_main_plat_d', (-15, 14, -6), (9, 1, 12), RELIURE_R, rot=(0, 0, 12), origin=(-15, 14, 0))
    m.cube(gm, 'grimoire_main_pages', (-23, 15, -5), (16, 1, 10), PAGE_ECRITE)
    m.cube(gm, 'grimoire_main_rune', (-19, 16.5, -3), (5, 1, 5), ARCANE, deco={'up': [RUNE_LIVRE]})
    return m


COLORS = {'racine': 0, 'corps': 0, 'tourbillon': 3, 'tete': 2, 'machoire': 2, 'oeil': 5, 'bras_d': 4, 'bras_g': 4, 'plume': 1, 'grimoire_main': 5}


def animations(m):
    SC = ek.SC
    L = 'linear'
    P = ek.key_poses

    def M(*ds):
        out = {}
        for d in ds:
            out.update(d)
        return out
    pose = {k: (0, 0, 0) for k in ALLB}
    pose.update({'bras_d': (10, 0, 0), 'avant_bras_d': (24, 0, 0), 'bras_g': (10, 0, 0), 'avant_bras_g': (30, 0, 0)})

    def float_(a, dur, amp=1.5, n=1):
        ks = []
        for j in range(4 * n + 1):
            t = dur * j / (4 * n)
            ks.append((t, {'corps': (0, amp * (1 if j % 4 == 1 else -1 if j % 4 == 3 else 0), 0)}, 'catmullrom'))
        P(a, ks, 'position', bones=['corps'])

    def orbit(a, dur, turns=1, speed_sign=1):
        P(a, [(0, {'tourbillon': (0, 0, 0)}, L), (dur, {'tourbillon': (0, 360 * turns * speed_sign, 0)}, L)], bones=['tourbillon'])
        ek.sway(a, ORBIT, dur / 2, 10, axis=0, phase_step=0.17)

    def chains(a, dur):
        ek.sway(a, ['chaine_0', 'chaine_1', 'signet'], dur, 8, axis=0, phase_step=0.3)

    # --- repos (3 s) : il flotte, les pages tournoient, la gueule respire, la plume se balance
    a = m.anim('repos', 3.0, 'loop')
    P(a, [(0, pose), (0.75, M(pose, {'machoire': (6, 0, 0), 'tete': (-3, 6, 0)})), (1.5, M(pose, {'machoire': (0, 0, 0), 'bras_d': (16, 0, 4)})),
          (2.25, M(pose, {'machoire': (5, 0, 0), 'tete': (-3, -6, 0)})), (3.0, pose)], bones=BODY)
    float_(a, 3.0)
    orbit(a, 3.0)
    chains(a, 1.5)

    # --- marche (2 s) : il glisse en avant, penche, pages qui tournent vite
    a = m.anim('marche', 2.0, 'loop')
    av = M(pose, {'corps': (8, 0, 0), 'tete': (-6, 0, 0), 'bras_d': (-10, 0, 6), 'bras_g': (-10, 0, -6)})
    P(a, [(0, av), (1.0, M(av, {'machoire': (8, 0, 0)})), (2.0, av)], bones=BODY)
    float_(a, 2.0, 1.0)
    orbit(a, 2.0, 2)
    chains(a, 1.0)

    # --- eveil (4,4 s, frappe 3,0) : le livre ferme gît, s'eleve en tournoyant, les pages s'envolent, il s'ouvre et rugit
    a = m.anim('eveil', 4.4, 'once')
    ferme = M(pose, {'machoire': (-28, 0, 0), 'bras_d': (30, 0, -8), 'bras_g': (30, 0, 8), 'avant_bras_d': (10, 0, 0), 'avant_bras_g': (10, 0, 0),
                     'tete': (30, 0, 0)})
    ouvre = M(pose, {'machoire': (40, 0, 0), 'tete': (-16, 0, 0), 'bras_d': (60, 0, 50), 'bras_g': (60, 0, -50), 'avant_bras_d': (10, 0, 0),
                     'avant_bras_g': (10, 0, 0)})
    P(a, [(0, ferme), (1.4, ferme), (2.4, M(ouvre, {'machoire': (10, 0, 0)})), (3.0, ouvre, L), (3.8, ouvre), (4.4, pose)],
      bones=BODY)
    P(a, [(0, {'corps': (0, -12, 0)}), (1.2, {'corps': (0, -12, 0)}), (2.6, {'corps': (0, 3, 0)}), (3.2, {'corps': (0, 0, 0)})], 'position', bones=['corps'])
    P(a, [(0, {'tourbillon': SC(0.2)}), (1.4, {'tourbillon': SC(0.2)}), (2.6, {'tourbillon': SC(1.3)}), (3.4, {'tourbillon': SC(1.0)})], 'scale',
      bones=['tourbillon'])
    P(a, [(0, {'tourbillon': (0, 0, 0)}), (4.4, {'tourbillon': (0, 900, 0)}, L)], bones=['tourbillon'])
    chains(a, 1.0)

    # --- claque (1,2 s, frappe 0,6) : la gueule s'ouvre grand, il se penche et la referme d'un coup devant lui
    a = m.anim('claque', 1.2, 'once')
    beant = M(pose, {'machoire': (55, 0, 0), 'tete': (-14, 0, 0), 'corps': (-6, 0, 0)})
    claque = M(pose, {'machoire': (-26, 0, 0), 'tete': (24, 0, 0), 'corps': (14, 0, 0), 'bras_d': (30, 0, 10), 'bras_g': (30, 0, -10)})
    P(a, [(0, pose), (0.4, beant), (0.6, claque, L), (0.9, claque), (1.2, pose)], bones=BODY)
    chains(a, 0.6)

    # --- pages (1,6 s, frappe 0,8) : il leve le livre de sorts, l'arme en arriere et balaie : les pages partent en eventail
    a = m.anim('pages', 1.6, 'once')
    arme = M(pose, {'bras_g': (80, -20, -50), 'avant_bras_g': (10, 0, 0), 'corps': (0, 20, 0), 'machoire': (20, 0, 0)})
    lance = M(pose, {'bras_g': (80, 40, -10), 'avant_bras_g': (0, 0, 0), 'corps': (0, -24, 0), 'machoire': (30, 0, 0)})
    P(a, [(0, pose), (0.6, arme), (0.8, lance, L), (1.2, lance), (1.6, pose)], bones=BODY)
    orbit(a, 1.6, 2)

    # --- encre (1,6 s, frappe 0,8) : il se penche, la gueule bave l'encre, il plante la plume vers le sol
    a = m.anim('encre', 1.6, 'once')
    penche = M(pose, {'corps': (16, 0, 0), 'tete': (12, 0, 0), 'machoire': (36, 0, 0), 'bras_d': (60, 0, 10), 'avant_bras_d': (40, 0, 0)})
    plante = M(penche, {'bras_d': (20, 0, 10), 'avant_bras_d': (60, 0, 0)})
    P(a, [(0, pose), (0.6, penche), (0.8, plante, L), (1.2, plante), (1.6, pose)], bones=BODY)
    chains(a, 0.8)

    # --- runes (2,0 s, frappe 1,0) : il ecrit dans l'air avec la plume (trois traits), le livre de sorts luit
    a = m.anim('runes', 2.0, 'once')
    e0 = M(pose, {'bras_d': (100, 0, 30), 'avant_bras_d': (10, 0, 0), 'bras_g': (60, 0, -30), 'machoire': (14, 0, 0), 'tete': (-8, 0, 0)})
    e1 = M(e0, {'bras_d': (80, -30, 50)})
    e2 = M(e0, {'bras_d': (110, 30, 10)})
    e3 = M(e0, {'bras_d': (60, 0, 30), 'machoire': (40, 0, 0)})
    P(a, [(0, pose), (0.4, e0), (0.6, e1), (0.8, e2), (1.0, e3, L), (1.5, e3), (2.0, pose)], bones=BODY)
    P(a, [(0, {'grimoire_main': SC(1)}), (0.4, {'grimoire_main': SC(1.2)}), (1.0, {'grimoire_main': SC(1.35)}), (1.5, {'grimoire_main': SC(1)})], 'scale',
      bones=['grimoire_main'])

    # --- rayonnages (1,8 s, frappe 0,9) : il leve les deux bras vers la voute et rugit, gueule grande ouverte
    a = m.anim('rayonnages', 1.8, 'once')
    leve = M(pose, {'bras_d': (150, 0, 70), 'bras_g': (150, 0, -70), 'avant_bras_d': (0, 0, 0), 'avant_bras_g': (0, 0, 0), 'tete': (-30, 0, 0),
                    'machoire': (60, 0, 0), 'corps': (-8, 0, 0)})
    P(a, [(0, pose), (0.7, M(leve, {'machoire': (20, 0, 0)})), (0.9, leve, L), (1.4, leve), (1.8, pose)],
      bones=BODY)
    P(a, [(0, {}), (0.7, {'corps': (0, 4, 0)}), (0.9, {'corps': (0, 0, 0)}, L), (1.8, {})], 'position', bones=['corps'])

    # --- tempete (2,2 s, frappe 1,1) : il tourne sur lui-meme bras ouverts, pages en tempete, puis s'arrete net
    a = m.anim('tempete', 2.2, 'once')
    ouvert = M(pose, {'bras_d': (80, 0, 80), 'bras_g': (80, 0, -80), 'avant_bras_d': (0, 0, 0), 'avant_bras_g': (0, 0, 0), 'machoire': (30, 0, 0)})
    P(a, [(0, pose), (0.5, ouvert), (1.6, ouvert), (2.2, pose)], bones=[b for b in ALLB if b not in ('chaine_0', 'chaine_1', 'signet', 'corps', 'tourbillon')])
    P(a, [(0, {'corps': (0, 0, 0)}), (0.4, {'corps': (0, 0, 0)}), (1.2, {'corps': (0, 720, 0)}, L), (2.2, {'corps': (0, 720, 0)})], bones=['corps'])
    P(a, [(0, {'tourbillon': (0, 0, 0)}), (2.2, {'tourbillon': (0, -1080, 0)}, L)], bones=['tourbillon'])
    P(a, [(0, {'tourbillon': SC(1)}), (0.6, {'tourbillon': SC(1.4)}), (1.6, {'tourbillon': SC(1.4)}), (2.2, {'tourbillon': SC(1)})], 'scale',
      bones=['tourbillon'])
    chains(a, 0.6)

    # --- enigme (2,4 s, boucle) : il s'eleve, gueule ouverte vers les joueurs, l'oeil grand ouvert, les pages tournent lentement
    a = m.anim('enigme', 2.4, 'loop')
    lit = M(pose, {'machoire': (48, 0, 0), 'tete': (-12, 0, 0), 'bras_d': (40, 0, 40), 'bras_g': (40, 0, -40), 'avant_bras_d': (20, 0, 0),
                   'avant_bras_g': (20, 0, 0)})
    P(a, [(0, lit), (1.2, M(lit, {'machoire': (42, 0, 0), 'tete': (-10, 0, 0)})), (2.4, lit)],
      bones=[b for b in ALLB if b not in ('chaine_0', 'chaine_1', 'signet', 'tourbillon', 'corps')])
    P(a, [(0, {'corps': (0, 10, 0)}), (1.2, {'corps': (0, 12, 0)}), (2.4, {'corps': (0, 10, 0)})], 'position', bones=['corps'])
    P(a, [(0, {'oeil': SC(1.1)}), (1.2, {'oeil': SC(1.25)}), (2.4, {'oeil': SC(1.1)})], 'scale', bones=['oeil'])
    orbit(a, 2.4, 1, -1)
    chains(a, 1.2)

    # --- degats (0,5 s) : il recule, la gueule s'ouvre
    a = m.anim('degats', 0.5, 'once')
    choc = M(pose, {'corps': (-10, 8, 0), 'tete': (-16, -10, 6), 'machoire': (40, 0, 0)})
    P(a, [(0, pose), (0.08, choc, L), (0.25, M(choc, {'tete': (-6, -4, 0)})), (0.5, pose)], bones=BODY)

    # --- mort (3,6 s, figee) : un dernier cri, il se referme, les livres de la pile se decalent et il s'effondre au sol
    a = m.anim('mort', 3.6, 'hold')
    cri = M(pose, {'machoire': (60, 0, 0), 'tete': (-30, 0, 0), 'bras_d': (120, 0, 50), 'bras_g': (120, 0, -50)})
    ferme = M(pose, {'machoire': (-28, 0, 0), 'tete': (40, 0, 10), 'bras_d': (-20, 0, 30), 'bras_g': (-20, 0, -30), 'livre_1': (0, 20, 6), 'livre_2': (0, -30, -8),
                     'corps': (30, 0, 10)})
    P(a, [(0, pose), (0.4, cri, L), (1.2, cri), (2.2, ferme), (3.6, ferme)], bones=BODY)
    P(a, [(0, {}), (1.2, {}), (2.2, {'corps': (0, -6, 0)}), (2.6, {'corps': (0, -14, 0)}, L), (3.6, {'corps': (0, -14, 0)})], 'position', bones=['corps'])
    P(a, [(0, {'tourbillon': SC(1)}), (1.4, {'tourbillon': SC(1.4)}), (2.4, {'tourbillon': SC(0.001)}), (3.6, {'tourbillon': SC(0.001)})], 'scale',
      bones=['tourbillon'])
    return m
