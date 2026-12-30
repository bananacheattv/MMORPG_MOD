# -*- coding: utf-8 -*-
"""Jadeon, l'Empereur de Jade : boss du Temple de Jade. Au sommet des mille marches, derriere les neuf portes, l'empereur
qui voulut regner a jamais s'est change en statue de jade vivant. Il medite, assis en lotus sur une fleur de jade qui flotte
au-dessus du dallage : longue robe de soie vert sombre brodee de nuages d'or, plastron de lamelles de jade, larges manches
qui pendent, ceinture cramoisie a disque bi. Son visage est un masque serein de jade blanc aux yeux d'or mi-clos, longue
barbe de jade ; il porte la couronne a planche des empereurs, ses cordons de perles de jade se balancent devant et derriere.
Derriere sa tete tourne un grand halo, un disque bi d'or et de jade ; quatre disques bi gravitent autour de lui. De la main
droite il tient un sceptre ruyi de jade ; la gauche reste ouverte, prete a frapper de la paume.

Attaques : paume (la paume de jade geante s'abat devant lui), disques (les disques bi tournoyants partent sur les joueurs),
dragon (un dragon d'esprit de jade ondule a travers la salle), portes (neuf portes s'ouvrent au sol : une seule est sure),
sceptre (frappe le sol du sceptre : anneaux de jade qui s'elargissent, a sauter), lotus (le lotus s'ouvre : pétales
tranchants qui fusent en etoile), regard (au changement de phase : il medite, invulnerable, et son regard balaie la salle ;
qui croise son regard en bougeant se change en jade. Un sceau de jade flotte dans son dos : il faut le frapper trois fois
sans croiser le regard, et il se retourne d'un coup quand on le touche)."""
import entity_kit as ek
from entity_kit import stamp
from style import (C_JAD, GLOW_JAD, JADE, JADE_SOMBRE, JADE_PALE, JADE_ECAILLES, SOIE_JADE, SOIE_JADE_NUE, CRAMOISI, PERLES_JADE,
                   LOTUS, DISQUE_BI, ESPRIT_J, OR)

KEY = 'jadeon'
TITLE = 'Jadéon, l’Empereur de Jade'
CLS = 'Jadeon'
ENTITY_CLASS = 'JadeonEntity'
VISIBLE_BOX = (2.6, 4.0, 0)
VIEW_SCALE = 2.4
SHEET_SCALE = 1.4
GIF_SCALE = 1.5
NOMS = ('Jadéon, l’Empereur de Jade', 'Jadeon, the Jade Emperor')
SONS = {
    'eveil': (1, 'La statue de jade s’éveille', 'The jade statue awakens'),
    'cri': (2, 'Jadéon gronde', 'Jadeon rumbles'),
    'rugissement': (2, 'Jadéon tonne', 'Jadeon thunders'),
    'rire': (1, 'Jadéon rit gravement', 'Jadeon laughs deeply'),
    'paume': (1, 'La paume de jade s’abat', 'The jade palm strikes'),
    'disques': (1, 'Les disques de jade tournoient', 'The jade discs whirl'),
    'disque': (3, 'Un disque de jade frappe', 'A jade disc strikes'),
    'dragon': (1, 'Le dragon de jade rugit', 'The jade dragon roars'),
    'portes': (1, 'Les neuf portes s’ouvrent', 'The nine gates open'),
    'porte': (3, 'Une porte se referme', 'A gate slams shut'),
    'sceptre': (1, 'Le sceptre frappe le sol', 'The scepter strikes the ground'),
    'lotus': (1, 'Le lotus de jade s’ouvre', 'The jade lotus opens'),
    'regard': (1, 'Le regard de l’Empereur s’ouvre', 'The Emperor’s gaze opens'),
    'gong': (1, 'Un gong : l’Empereur se retourne', 'A gong: the Emperor turns'),
    'petrifie': (1, 'Quelqu’un se change en jade', 'Someone turns to jade'),
    'fissure': (3, 'Le sceau de jade se fend', 'The jade seal cracks'),
    'sceau_brise': (1, 'Le sceau impérial se brise', 'The imperial seal shatters'),
    'pas': (4, 'Des carillons de jade tintent', 'Jade chimes tinkle'),
    'mort': (1, 'L’Empereur de Jade se fige pour toujours', 'The Jade Emperor freezes forever'),
    'ambiance': (2, 'Gongs lointains, vent des cimes', 'Distant gongs, mountain wind'),
}
FRAPPES = {'eveil': 3.0, 'paume': 0.7, 'disques': 0.8, 'dragon': 1.0, 'portes': 0.9, 'sceptre': 0.7, 'lotus': 0.9, 'regard': 1.0}

# masque de jade blanc : sourcils de jade, yeux d'or mi-clos, fine moustache, bouche close
MASQUE = stamp(['.jj.....jj.', 'j..j...j..j', '.GGGk.kGGG.', '...........', '....kJk....', '...........', '.jj.....jj.',
                '..jjj.jjj..', '....rrr....'], C_JAD, glow=GLOW_JAD, ay='t', dy=2)
BOUCLE = stamp(['.ggg.', 'gEeEg', 'geKeg', 'gEeEg', '.ggg.'], C_JAD, glow=GLOW_JAD, ay='c')
FRONT = stamp(['ggggggg', 'g.eEe.g', 'ggggggg'], C_JAD, glow=GLOW_JAD, ay='c')

PERLES_AV = [f'perles_av_{k}' for k in range(5)]
PERLES_AR = [f'perles_ar_{k}' for k in range(5)]
BARBES = [f'barbe_{k}' for k in range(3)]
GLANDS = [f'gland_{s}' for s in ('d', 'g')]
PETALES = [f'petale_{k}' for k in range(8)]
DISQUES = [f'disque_{k}' for k in range(4)]
BRAS_D = ['bras_d', 'avant_bras_d', 'main_d', 'sceptre']
BRAS_G = ['bras_g', 'avant_bras_g', 'main_g']
HAUT = ['corps', 'torse', 'tete', 'couronne']
ALLB = HAUT + BRAS_D + BRAS_G


def build():
    m = ek.Model(KEY, TITLE)
    m.bone('racine', (0, 0, 0))
    co = m.bone('corps', (0, 22, 0), 'racine')
    # fleur de lotus de jade qui flotte : coeur, huit grands petales inclines vers l'exterieur, huit petits dedans,
    # anneau d'esprit dessous
    lo = m.bone('lotus', (0, 14, 0), co)
    m.cube(lo, 'lotus_coeur', (-13, 12, -13), (26, 6, 26), JADE_SOMBRE)
    m.cube(lo, 'lotus_coeur_b', (-10, 9, -10), (20, 3, 20), JADE)
    m.cube(lo, 'lotus_esprit', (-9, 7, -9), (18, 2, 18), ESPRIT_J)
    for k in range(8):
        a = k * 45
        pb = m.bone(f'petale_{k}', (0, 12, 0), lo, rot=(0, a, 0))
        m.cube(pb, f'petale_{k}_c', (-6, 11, -27), (12, 3, 15), LOTUS, rot=(-26, 0, 0), origin=(0, 12, -13), share='petale')
        m.cube(pb, f'petale_{k}_pointe', (-3.5, 11.5, -31), (7, 2, 5), LOTUS, rot=(-26, 0, 0), origin=(0, 12, -13), share='pointe')
        m.cube(lo, f'petit_petale_{k}', (-4, 14, -17), (8, 2, 7), LOTUS, rot=(-40, a + 22.5, 0), origin=(0, 15, 0), share='petit_petale')
    # assis en lotus : jambes croisees sous la robe (genoux larges), pans de robe qui tombent sur la fleur
    m.cube(co, 'jambes', (-17, 18, -14), (34, 9, 22), SOIE_JADE_NUE)
    for s, sx in (('d', 1), ('g', -1)):
        m.cube(co, f'genou_{s}', (11 * sx - 7, 17, -17), (14, 9, 10), SOIE_JADE_NUE, share='genou', mirror=sx < 0)
    m.cube(co, 'pan_avant', (-8, 12, -18), (16, 14, 2), SOIE_JADE, rot=(14, 0, 0), origin=(0, 26, -17))
    m.cube(co, 'pan_arriere', (-12, 14, 7), (24, 12, 2), SOIE_JADE, rot=(-12, 0, 0), origin=(0, 26, 8))
    # buste : robe, plastron de lamelles de jade, ceinture cramoisie a disque bi, epaulieres en nuage
    to = m.bone('torse', (0, 27, 0), co)
    m.cube(to, 'taille', (-11, 26, -8), (22, 9, 15), SOIE_JADE_NUE)
    m.cube(to, 'ceinture', (-12, 27, -9), (24, 5, 17), CRAMOISI)
    m.cube(to, 'boucle', (-3.5, 26, -10.5), (7, 7, 2), OR, deco={'north': [BOUCLE]})
    for s, sx in (('d', 1), ('g', -1)):
        gl = m.bone(f'gland_{s}', (6 * sx, 27, -10), to)
        m.cube(gl, f'gland_{s}_cordon', (6 * sx - 0.5, 17, -10.5), (1, 10, 1), CRAMOISI, share='cordon')
        m.cube(gl, f'gland_{s}_c', (6 * sx - 1.5, 13, -11), (3, 4, 2), CRAMOISI, share='gland')
        m.cube(gl, f'gland_{s}_perle', (6 * sx - 1, 17, -11), (2, 2, 2), JADE_PALE, share='gland_perle')
    m.cube(to, 'buste', (-10, 34, -7), (20, 14, 13), SOIE_JADE)
    m.cube(to, 'plastron', (-8, 35, -8.5), (16, 12, 2), JADE_ECAILLES)
    m.cube(to, 'col', (-8, 47, -7), (16, 3, 13), OR)
    for s, sx in (('d', 1), ('g', -1)):
        m.cube(to, f'revers_{s}', (3 * sx - 1, 36, -9), (2, 12, 1), OR, rot=(0, 0, -22 * sx), origin=(0, 48, -9), share='revers')
    m.cube(to, 'dos', (-9, 34, 5), (18, 13, 2), JADE_ECAILLES)
    for s, sx in (('d', 1), ('g', -1)):
        e = m.bone(f'epaule_{s}', (12 * sx, 46, 0), to, rot=(0, 0, -18 * sx))
        m.cube(e, f'epaule_{s}_c', (12 * sx - 6, 42, -7), (12, 6, 14), JADE_ECAILLES, share='epaule', mirror=sx < 0)
        m.cube(e, f'epaule_{s}_nuage', (12 * sx - 7, 41, -8), (14, 2, 16), OR, share='epaule_bord')
        m.cube(e, f'epaule_{s}_volute', (17 * sx - 2, 44, -9), (4, 4, 4), JADE, share='volute')
    # tete : masque de jade blanc, oreilles longues, barbe de jade en trois meches
    te = m.bone('tete', (0, 50, -1), to)
    m.cube(te, 'cou', (-3.5, 48, -4), (7, 4, 7), JADE_PALE)
    m.cube(te, 'visage', (-7, 51, -8), (14, 14, 13), JADE_PALE, deco={'north': [MASQUE]})
    for s, sx in (('d', 1), ('g', -1)):
        m.cube(te, f'oreille_{s}', (7.5 * sx - 1, 52, -3), (2, 9, 4), JADE_PALE, share='oreille', mirror=sx < 0)
        m.cube(te, f'lobe_{s}', (7.5 * sx - 1, 49, -2.5), (2, 3, 3), JADE_PALE, share='lobe')
    m.cube(te, 'nez', (-1.5, 55, -9.5), (3, 4, 2), JADE_PALE)
    for k, x in enumerate((-3.5, 0, 3.5)):
        b = m.bone(f'barbe_{k}', (x, 52, -7), te)
        ln = 14 if k == 1 else 9
        m.cube(b, f'barbe_{k}_c', (x - 1.5, 52 - ln, -9), (3, ln, 2), JADE, share=f'barbe_{ln}')
        m.cube(b, f'barbe_{k}_bout', (x - 1, 52 - ln - 2, -9), (2, 2, 2), OR, share='barbe_bout')
    # couronne a planche (mian) : bonnet noir et or, planche plate inclinee vers l'avant, epingle d'or, cordons de perles
    cr = m.bone('couronne', (0, 65, -1), te)
    m.cube(cr, 'bonnet', (-6, 64, -7), (12, 7, 11), JADE_SOMBRE)
    m.cube(cr, 'bonnet_bande', (-6.5, 64, -7.5), (13, 2, 12), OR, deco={'north': [FRONT]})
    m.cube(cr, 'epingle', (-11, 67, -2.5), (22, 2, 2), OR)
    m.cube(cr, 'epingle_perles', (-12, 66.5, -3), (2, 3, 3), JADE, share='epingle_bout')
    m.cube(cr, 'epingle_perles_g', (10, 66.5, -3), (2, 3, 3), JADE, share='epingle_bout')
    m.cube(cr, 'planche', (-9, 71, -14), (18, 2, 24), JADE_SOMBRE, rot=(-6, 0, 0), origin=(0, 70, -1))
    m.cube(cr, 'planche_or', (-9.5, 70.5, -14.5), (19, 1, 25), OR, rot=(-6, 0, 0), origin=(0, 70, -1))
    for k in range(5):
        x = (k - 2) * 4
        pa = m.bone(f'perles_av_{k}', (x, 70.5, -13.5), cr)
        m.cube(pa, f'perles_av_{k}_c', (x - 1, 64.5, -14.5), (2, 6, 2), PERLES_JADE, share='perles_av')
        pr = m.bone(f'perles_ar_{k}', (x, 73, 9.5), cr)
        m.cube(pr, f'perles_ar_{k}_c', (x - 1, 63, 8.5), (2, 10, 2), PERLES_JADE, share='perles')
    # halo : grand disque bi d'or et de jade derriere la tete (douze segments), rayons d'esprit
    ha = m.bone('halo', (0, 62, 11), to)
    import math
    R = 21
    for k in range(12):
        a = k * 30
        x, y = math.sin(math.radians(a)) * R, 62 + math.cos(math.radians(a)) * R
        m.cube(ha, f'halo_{k}', (x - 6, y - 2.5, 10), (12, 5, 2), JADE, rot=(0, 0, -a), origin=(x, y, 11), share='halo_seg')
        m.cube(ha, f'halo_or_{k}', (x - 5.5, y - 3.5, 9.5), (11, 1, 3), OR, rot=(0, 0, -a), origin=(x, y, 11), share='halo_or')
        if k % 3 == 0:
            m.cube(ha, f'halo_rayon_{k}', (x - 1.5, y + 2.5, 10.5), (3, 6, 1), ESPRIT_J, rot=(0, 0, -a), origin=(x, y, 11), share='rayon')
    m.cube(ha, 'halo_coeur', (-4, 58, 12), (8, 8, 1), ESPRIT_J)
    # quatre disques bi en orbite (l'os orbite tourne)
    ob = m.bone('orbite', (0, 40, 0), co)
    for k in range(4):
        a = math.radians(k * 90 + 45)
        x, z = math.sin(a) * 27, -math.cos(a) * 27
        db = m.bone(f'disque_{k}', (x, 40, z), ob, rot=(0, -k * 90 - 45, 0))
        m.cube(db, f'disque_{k}_c', (x - 5, 35, z - 1), (10, 10, 2), DISQUE_BI, share='disque')
        m.cube(db, f'disque_{k}_bord', (x - 5.5, 39, z - 1), (11, 2, 2), OR, share='disque_bord')
    # bras : larges manches qui pendent, mains de jade blanc ; sceptre ruyi a droite, paume ouverte a gauche
    for s, sx in (('d', 1), ('g', -1)):
        x = 14 * sx
        b = m.bone(f'bras_{s}', (x, 44, 0), to, rot=(0, 0, 10 * sx))
        m.cube(b, f'bras_{s}_c', (x - 4, 34, -4), (8, 11, 8), SOIE_JADE_NUE, share='bras', mirror=sx < 0)
        ab = m.bone(f'avant_bras_{s}', (x, 35, 0), b)
        m.cube(ab, f'manche_{s}', (x - 6, 21, -6), (12, 15, 12), SOIE_JADE, share='manche', mirror=sx < 0)
        m.cube(ab, f'manche_{s}_bord', (x - 6.5, 21, -6.5), (13, 3, 13), OR, share='manche_bord')
        mb = m.bone(f'main_{s}', (x, 23, 0), ab)
        m.cube(mb, f'poignet_{s}', (x - 2.5, 19, -2.5), (5, 4, 5), JADE_PALE, share='poignet')
        m.cube(mb, f'main_{s}_c', (x - 3, 13, -3), (6, 7, 4), JADE_PALE, share='main', mirror=sx < 0)
        m.cube(mb, f'pouce_{s}', (x - 3.5 if sx > 0 else x + 1.5, 15, -4), (2, 4, 2), JADE_PALE, share='pouce')
        m.cube(mb, f'bague_{s}', (x - 3.5, 16, -3.5), (7, 1, 5), OR, share='bague')
    # sceptre ruyi : hampe incurvee de jade, tete en nuage, glands cramoisis
    sc = m.bone('sceptre', (14, 15, -1), 'main_d')
    m.cube(sc, 'hampe', (13, 14, -27), (2, 2, 30), JADE)
    m.cube(sc, 'hampe_bague', (12.5, 13.5, -10), (3, 3, 2), OR)
    m.cube(sc, 'hampe_bague_2', (12.5, 13.5, -22), (3, 3, 2), OR)
    m.cube(sc, 'tete_ruyi', (10, 12, -35), (8, 7, 8), JADE, rot=(-20, 0, 0), origin=(14, 15, -30))
    m.cube(sc, 'tete_ruyi_coeur', (11.5, 13.5, -36), (5, 4, 1), ESPRIT_J, rot=(-20, 0, 0), origin=(14, 15, -30))
    m.cube(sc, 'tete_ruyi_or', (9.5, 11.5, -31), (9, 1, 9), OR, rot=(-20, 0, 0), origin=(14, 15, -30))
    m.cube(sc, 'pommeau', (12, 13, 3), (4, 4, 3), JADE_PALE)
    m.cube(sc, 'pommeau_gland', (13, 6, 4), (2, 7, 2), CRAMOISI)
    return m


COLORS = {'racine': 0, 'corps': 0, 'lotus': 5, 'torse': 1, 'tete': 2, 'couronne': 3, 'halo': 3, 'orbite': 5, 'bras_d': 4, 'bras_g': 4,
          'sceptre': 3}


def animations(m):
    import math
    SC = ek.SC

    def M(*ds):
        out = {}
        for d in ds:
            out.update(d)
        return out
    L = 'linear'
    P = ek.key_poses
    # posture : assis droit, main droite tenant le sceptre en travers des genoux, main gauche levee devant la poitrine (mudra)
    pose = {'corps': (0, 0, 0), 'torse': (0, 0, 0), 'tete': (0, 0, 0), 'couronne': (0, 0, 0),
            'bras_d': (20, 0, 6), 'avant_bras_d': (50, 0, 0), 'main_d': (0, 0, 0), 'sceptre': (0, 70, 0),
            'bras_g': (30, 0, -10), 'avant_bras_g': (80, 0, 0), 'main_g': (-30, 0, 0)}

    def beads(a, dur, amp=6):
        ek.sway(a, PERLES_AV, dur, amp, axis=0, phase_step=0.17)
        ek.sway(a, PERLES_AR, dur, amp, axis=0, phase_step=0.17, offset=0.5)
        ek.sway(a, BARBES, dur, amp * 0.8, axis=0, phase_step=0.21)
        ek.sway(a, GLANDS, dur, amp, axis=0, phase_step=0.3)

    def spin(a, dur, bone, deg, axis=1, offset=0.0):
        rot = [0, 0, 0]
        r0 = list(rot)
        r0[axis] = offset
        r1 = list(rot)
        r1[axis] = offset + deg
        P(a, [(0, {bone: tuple(r0)}, L), (dur, {bone: tuple(r1)}, L)], bones=[bone])

    def body(a, frames):
        P(a, frames, 'position', bones=['corps'])

    def float_(a, dur, n=1, amp=1.5, base=0.0):
        ts = [dur * k / (2 * n) for k in range(2 * n + 1)]
        body(a, [(t, {'corps': (0, base + (amp if i % 2 else 0), 0)}, 'catmullrom') for i, t in enumerate(ts)])

    # --- repos (4 s) : flotte en meditation ; les disques gravitent, le halo tourne, le lotus pivote, la tete scrute
    a = m.anim('repos', 4.0, 'loop')
    P(a, [(0, pose), (1.0, M(pose, {'tete': (4, -12, 0)})), (2.0, M(pose, {'tete': (0, 0, 0), 'main_g': (-36, 0, 0)})),
          (3.0, M(pose, {'tete': (4, 12, 0)})), (4.0, pose)], bones=ALLB)
    float_(a, 4.0, 1, 1.6)
    spin(a, 4.0, 'orbite', 90)
    spin(a, 4.0, 'halo', 30, axis=2)
    spin(a, 4.0, 'lotus', -45)
    beads(a, 2.0, 4)

    # --- marche (2 s) : glisse vers l'avant, penche, les manches trainent, les disques s'emballent
    a = m.anim('marche', 2.0, 'loop')
    glisse = M(pose, {'corps': (8, 0, 0), 'bras_d': (-20, 0, 14), 'avant_bras_d': (30, 0, 0), 'bras_g': (-20, 0, -14), 'avant_bras_g': (30, 0, 0)})
    P(a, [(0, glisse), (1.0, M(glisse, {'corps': (10, 0, 0)})), (2.0, glisse)], bones=ALLB)
    float_(a, 2.0, 1, 1.2)
    spin(a, 2.0, 'orbite', 90)
    spin(a, 2.0, 'halo', 30, axis=2)
    spin(a, 2.0, 'lotus', -45)
    beads(a, 1.0, 8)

    # --- eveil (4,4 s, frappe 3,0) : statue eteinte, tete basse, disques et halo eteints (minuscules) ; il releve la tete,
    #     le halo s'allume, les disques jaillissent, il ouvre les bras : onde de jade
    a = m.anim('eveil', 4.4, 'once')
    statue = M(pose, {'torse': (18, 0, 0), 'tete': (30, 0, 0), 'bras_d': (10, 0, 4), 'bras_g': (10, 0, -4), 'avant_bras_g': (60, 0, 0),
                      'main_g': (0, 0, 0)})
    ouvre = M(pose, {'torse': (-10, 0, 0), 'tete': (-14, 0, 0), 'bras_d': (60, 0, 70), 'avant_bras_d': (20, 0, 0), 'sceptre': (0, 20, 0),
                     'bras_g': (60, 0, -70), 'avant_bras_g': (20, 0, 0), 'main_g': (0, 0, 0)})
    P(a, [(0, statue), (1.4, statue), (2.2, M(pose, {'tete': (-6, 0, 0)})), (2.8, M(ouvre, {'bras_d': (30, 0, 40), 'bras_g': (30, 0, -40)})),
          (3.0, ouvre, L), (3.8, ouvre), (4.4, pose)], bones=ALLB)
    body(a, [(0, {'corps': (0, -6, 0)}), (1.4, {'corps': (0, -6, 0)}), (2.4, {'corps': (0, 1, 0)}), (3.0, {'corps': (0, 3, 0)}, L),
             (4.4, {'corps': (0, 0, 0)})])
    P(a, [(0, {'halo': SC(0.05)}), (1.6, {'halo': SC(0.05)}), (2.4, {'halo': SC(0.8)}), (3.0, {'halo': SC(1.2)}, L), (3.4, {'halo': SC(1)})],
      'scale', bones=['halo'])
    P(a, [(0, {'orbite': SC(0.01)}), (2.0, {'orbite': SC(0.01)}), (2.9, {'orbite': SC(0.6)}), (3.0, {'orbite': SC(1.25)}, L),
          (3.6, {'orbite': SC(1)})], 'scale', bones=['orbite'])
    P(a, [(0, {'orbite': (0, 0, 0)}), (2.0, {'orbite': (0, 0, 0)}), (4.4, {'orbite': (0, 360, 0)})], bones=['orbite'])
    P(a, [(0, {'halo': (0, 0, 0)}), (2.0, {'halo': (0, 0, 0)}), (4.4, {'halo': (0, 0, 120)})], bones=['halo'])
    beads(a, 0.8, 10)

    # --- paume (1,4 s, frappe 0,7) : ramene la main gauche a l'epaule et pousse la paume ouverte devant lui
    a = m.anim('paume', 1.4, 'once')
    arme = M(pose, {'torse': (4, 24, 0), 'tete': (0, -16, 0), 'bras_g': (30, 0, -50), 'avant_bras_g': (110, 0, 0), 'main_g': (-50, 0, 0)})
    pousse = M(pose, {'corps': (10, 0, 0), 'torse': (-10, -20, 0), 'tete': (-4, 10, 0), 'bras_g': (95, 0, 10), 'avant_bras_g': (0, 0, 0),
                      'main_g': (-80, 0, 0), 'bras_d': (10, 0, 20)})
    P(a, [(0, pose), (0.5, arme), (0.7, pousse, L), (0.85, M(pousse, {'torse': (-6, -20, 0)}), L), (1.1, pousse), (1.4, pose)], bones=ALLB)
    float_(a, 1.4, 1, 1.0)
    spin(a, 1.4, 'orbite', 60)
    beads(a, 0.5, 10)

    # --- disques (1,6 s, frappe 0,8) : bras en croix, les disques tournoient de plus en plus vite et partent (s'effacent),
    #     puis se reforment
    a = m.anim('disques', 1.6, 'once')
    croix = M(pose, {'torse': (-6, 0, 0), 'tete': (-8, 0, 0), 'bras_d': (80, 0, 80), 'avant_bras_d': (10, 0, 0), 'sceptre': (0, 0, 0),
                     'bras_g': (80, 0, -80), 'avant_bras_g': (10, 0, 0), 'main_g': (0, 0, 0)})
    lance = M(croix, {'bras_d': (90, 0, 30), 'bras_g': (90, 0, -30), 'torse': (6, 0, 0)})
    P(a, [(0, pose), (0.6, croix), (0.8, lance, L), (1.2, lance), (1.6, pose)], bones=ALLB)
    P(a, [(0, {'orbite': (0, 0, 0)}), (0.4, {'orbite': (0, 90, 0)}), (0.8, {'orbite': (0, 360, 0)}, L)], bones=['orbite'])
    P(a, [(0, {'orbite': SC(1)}), (0.6, {'orbite': SC(1.25)}), (0.8, {'orbite': SC(1.6)}, L), (0.85, {'orbite': SC(0.01)}, L),
          (1.25, {'orbite': SC(0.01)}), (1.6, {'orbite': SC(1)})], 'scale', bones=['orbite'])
    beads(a, 0.6, 9)

    # --- dragon (2 s, frappe 1,0) : fait tourner le sceptre au-dessus de la tete puis le pointe : le dragon jaillit
    a = m.anim('dragon', 2.0, 'once')
    leve = M(pose, {'torse': (-10, 0, 0), 'tete': (-20, 0, 0), 'bras_d': (170, 0, 10), 'avant_bras_d': (10, 0, 0), 'sceptre': (0, 0, 0),
                    'bras_g': (40, 0, -30)})
    pointe = M(pose, {'corps': (8, 0, 0), 'torse': (-4, 10, 0), 'tete': (-6, -8, 0), 'bras_d': (95, 0, -10), 'avant_bras_d': (0, 0, 0),
                      'sceptre': (-80, 0, 0), 'bras_g': (20, 0, -40)})
    P(a, [(0, pose), (0.5, leve), (0.7, M(leve, {'bras_d': (170, 0, -14)})), (0.85, M(leve, {'bras_d': (170, 0, 14)})), (1.0, pointe, L),
          (1.6, pointe), (2.0, pose)], bones=ALLB)
    P(a, [(0, {'halo': SC(1)}), (0.8, {'halo': SC(1.1)}), (1.0, {'halo': SC(1.3)}, L), (1.5, {'halo': SC(1)})], 'scale', bones=['halo'])
    P(a, [(0, {'halo': (0, 0, 0)}), (2.0, {'halo': (0, 0, 180)})], bones=['halo'])
    float_(a, 2.0, 1, 1.5)
    beads(a, 0.6, 10)

    # --- portes (1,8 s, frappe 0,9) : joint les mains, puis abaisse les paumes vers le sol : neuf portes s'ouvrent
    a = m.anim('portes', 1.8, 'once')
    joint = M(pose, {'torse': (-4, 0, 0), 'tete': (10, 0, 0), 'bras_d': (60, 0, -20), 'avant_bras_d': (70, 0, 0), 'sceptre': (0, 0, 0),
                     'bras_g': (60, 0, 20), 'avant_bras_g': (70, 0, 0), 'main_g': (0, 0, 0)})
    baisse = M(pose, {'torse': (14, 0, 0), 'tete': (20, 0, 0), 'bras_d': (40, 0, 50), 'avant_bras_d': (10, 0, 0), 'main_d': (60, 0, 0),
                      'bras_g': (40, 0, -50), 'avant_bras_g': (10, 0, 0), 'main_g': (60, 0, 0)})
    P(a, [(0, pose), (0.6, joint), (0.9, baisse, L), (1.4, baisse), (1.8, pose)], bones=ALLB)
    body(a, [(0, {}), (0.6, {'corps': (0, 4, 0)}), (0.9, {'corps': (0, -2, 0)}, L), (1.4, {'corps': (0, -2, 0)}), (1.8, {})])
    beads(a, 0.6, 8)

    # --- sceptre (1,4 s, frappe 0,7) : leve le sceptre a deux mains et en frappe le sol devant lui
    a = m.anim('sceptre', 1.4, 'once')
    haut = M(pose, {'torse': (-14, 0, 0), 'tete': (-10, 0, 0), 'bras_d': (165, 0, -14), 'avant_bras_d': (10, 0, 0), 'sceptre': (-90, 0, 0),
                    'bras_g': (165, 0, 14), 'avant_bras_g': (10, 0, 0)})
    frappe = M(pose, {'corps': (16, 0, 0), 'torse': (20, 0, 0), 'tete': (10, 0, 0), 'bras_d': (70, 0, -12), 'avant_bras_d': (10, 0, 0),
                      'sceptre': (-100, 0, 0), 'bras_g': (70, 0, 12), 'avant_bras_g': (10, 0, 0)})
    P(a, [(0, pose), (0.5, haut), (0.7, frappe, L), (0.8, M(frappe, {'corps': (14, 0, 0)}), L), (1.1, frappe), (1.4, pose)], bones=ALLB)
    body(a, [(0, {}), (0.5, {'corps': (0, 5, 0)}), (0.7, {'corps': (0, -4, 0)}, L), (1.1, {'corps': (0, -3, 0)}), (1.4, {})])
    beads(a, 0.5, 12)

    # --- lotus (1,8 s, frappe 0,9) : s'eleve, les petales s'ouvrent grand puis claquent : les lames de petales fusent
    a = m.anim('lotus', 1.8, 'once')
    eleve = M(pose, {'torse': (-8, 0, 0), 'tete': (-12, 0, 0), 'bras_d': (60, 0, 50), 'bras_g': (60, 0, -50), 'avant_bras_g': (30, 0, 0)})
    P(a, [(0, pose), (0.7, eleve), (0.9, M(eleve, {'bras_d': (30, 0, 80), 'bras_g': (30, 0, -80)}), L), (1.4, eleve), (1.8, pose)], bones=ALLB)
    body(a, [(0, {}), (0.7, {'corps': (0, 6, 0)}), (0.9, {'corps': (0, 7, 0)}, L), (1.4, {'corps': (0, 5, 0)}), (1.8, {})])
    P(a, [(0, {k: (0, 0, 0) for k in PETALES}), (0.7, {k: (-30, 0, 0) for k in PETALES}), (0.9, {k: (20, 0, 0) for k in PETALES}, L),
          (1.4, {k: (10, 0, 0) for k in PETALES}), (1.8, {k: (0, 0, 0) for k in PETALES})], bones=PETALES)
    P(a, [(0, {'lotus': (0, 0, 0)}), (0.9, {'lotus': (0, -90, 0)}, L), (1.8, {'lotus': (0, -135, 0)})], bones=['lotus'])
    beads(a, 0.6, 10)

    # --- regard (2,4 s, boucle) : meditation profonde, mains en coupe sur les genoux, la tete droite, le halo tourne lentement,
    #     les disques gravitent plus loin, il s'eleve un peu
    a = m.anim('regard', 2.4, 'loop')
    medite = M(pose, {'torse': (-2, 0, 0), 'tete': (-4, 0, 0), 'bras_d': (10, 0, -10), 'avant_bras_d': (60, 0, 0), 'main_d': (-20, 0, 0),
                      'sceptre': (0, 90, 0), 'bras_g': (10, 0, 10), 'avant_bras_g': (60, 0, 0), 'main_g': (-20, 0, 0)})
    P(a, [(0, medite), (1.2, M(medite, {'tete': (-6, 0, 0)})), (2.4, medite)], bones=ALLB)
    float_(a, 2.4, 1, 1.4, base=4)
    spin(a, 2.4, 'orbite', 90)
    spin(a, 2.4, 'halo', 30, axis=2)
    P(a, [(0, {'orbite': SC(1.3)}), (2.4, {'orbite': SC(1.3)})], 'scale', bones=['orbite'])
    beads(a, 1.2, 3)

    # --- volteface (0,8 s) : il se retourne d'un coup (la rotation est faite par l'entite) : bras qui claquent, halo qui flambe
    a = m.anim('volteface', 0.8, 'once')
    claque = M(medite, {'torse': (-12, 0, 0), 'tete': (-16, 0, 0), 'bras_d': (50, 0, 60), 'bras_g': (50, 0, -60), 'avant_bras_d': (20, 0, 0),
                        'avant_bras_g': (20, 0, 0)})
    P(a, [(0, medite), (0.12, claque, L), (0.5, claque), (0.8, medite)], bones=ALLB)
    body(a, [(0, {'corps': (0, 4, 0)}), (0.12, {'corps': (0, 6, 0)}, L), (0.8, {'corps': (0, 4, 0)})])
    P(a, [(0, {'halo': SC(1)}), (0.12, {'halo': SC(1.35)}, L), (0.8, {'halo': SC(1)})], 'scale', bones=['halo'])
    P(a, [(0, {'orbite': SC(1.3)}), (0.8, {'orbite': SC(1.3)})], 'scale', bones=['orbite'])
    beads(a, 0.4, 14)

    # --- degats (0,5 s) : encaisse, le buste part en arriere, les perles volent
    a = m.anim('degats', 0.5, 'once')
    choc = M(pose, {'torse': (-14, 8, 0), 'tete': (-16, -10, 4), 'bras_d': (30, 0, 26), 'bras_g': (40, 0, -26)})
    P(a, [(0, pose), (0.08, choc, L), (0.25, M(choc, {'torse': (-4, -4, 0)})), (0.5, pose)], bones=ALLB)
    beads(a, 0.25, 14)

    # --- mort (3,6 s, figee) : le halo se brise (retrecit), les disques tombent, il se fige, s'affaisse et sombre sur son lotus
    a = m.anim('mort', 3.6, 'hold')
    fige = M(pose, {'torse': (-16, 0, 0), 'tete': (-26, 0, 0), 'bras_d': (60, 0, 50), 'bras_g': (60, 0, -50), 'avant_bras_g': (20, 0, 0)})
    affaisse = M(pose, {'corps': (10, 0, 0), 'torse': (30, 0, 6), 'tete': (36, 8, 0), 'bras_d': (-6, 0, 10), 'avant_bras_d': (10, 0, 0),
                        'bras_g': (-6, 0, -10), 'avant_bras_g': (10, 0, 0), 'main_g': (0, 0, 0)})
    P(a, [(0, pose), (0.4, fige, L), (1.4, fige), (2.4, affaisse), (3.6, affaisse)], bones=ALLB)
    body(a, [(0, {}), (0.4, {'corps': (0, 4, 0)}), (1.4, {'corps': (0, 4, 0)}), (2.4, {'corps': (0, -4, 0)}), (3.0, {'corps': (0, -8, 0)}),
             (3.6, {'corps': (0, -8, 0)})])
    P(a, [(0, {'halo': SC(1)}), (0.4, {'halo': SC(1.3)}, L), (1.2, {'halo': SC(0.9)}), (2.0, {'halo': SC(0.01)})], 'scale', bones=['halo'])
    P(a, [(0, {'orbite': (0, 0, 0)}), (1.0, {'orbite': (0, 0, 0)}), (2.0, {'orbite': (0, 0, 0)})], 'position', bones=['orbite'])
    P(a, [(0, {'orbite': SC(1)}), (1.2, {'orbite': SC(1)}), (2.2, {'orbite': SC(0.01)})], 'scale', bones=['orbite'])
    P(a, [(0, {k: (0, 0, 0) for k in PETALES}), (2.4, {k: (0, 0, 0) for k in PETALES}), (3.4, {k: (24, 0, 0) for k in PETALES})], bones=PETALES)
