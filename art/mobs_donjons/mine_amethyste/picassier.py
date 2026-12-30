# -*- coding: utf-8 -*-
"""Picassier : golem mineur de la Mine d'Amethyste. Quand la geode s'est mise a chanter, la roche des galeries s'est
levee autour de ce que les mineurs avaient abandonne : un etai de bois resté coince en travers des epaules, un casque de
fer et sa lampe (qui brule encore, d'une flamme d'amethyste), et surtout la grande pioche, qu'il ne lache plus.
Bossu et massif, dos fendu sur une petite geode herissee de cristaux, bras droit enorme qui tient la pioche, bras gauche
plus court aux doigts de pierre, jambes courtes, corde et sac de toile a la ceinture.

Attaques : coup de pioche (leve la pioche au-dessus de l'epaule et l'abat devant lui), fendage (la pioche a deux mains,
plantee dans le sol : une ligne de cristaux jaillit vers la cible), eboulement (frappe la voute de bas en haut : des
rochers tombent sur des cercles annonces autour de la cible)."""
import math

import entity_kit as ek
from entity_kit import stamp
from style import (C, GLOW, ROCHE, ROCHE_FENDUE, ROCHE_SOMBRE, ROCHE_CLAIRE, AME, AME_SOMBRE, QUARTZ, CREUX, FER, FER_SOMBRE, ROUILLE,
                   BOIS, BOIS_SOMBRE, CORDE, TOILE, FLAMME, glow_tip, strata, geode_cracks)

KEY = 'picassier'
TITLE = 'Picassier'
CLS = 'Picassier'
ENTITY_CLASS = 'PicassierEntity'
VISIBLE_BOX = (1.6, 2.2, 0)
VIEW_SCALE = 4.4
SHEET_SCALE = 2.8
GIF_SCALE = 2.8
NOMS = ('Picassier', 'Pickhewer')
SONS = {
    'pas': (4, 'Des pas de pierre résonnent', 'Stone footsteps echo'),
    'leve': (2, 'Le Picassier lève sa pioche', 'Pickhewer raises its pick'),
    'coup': (2, 'Une pioche frappe la roche', 'A pick strikes the rock'),
    'fendage': (1, 'La pioche fend le sol', 'The pick splits the ground'),
    'cristaux': (2, 'Des cristaux jaillissent', 'Crystals burst out'),
    'voute': (1, 'La pioche frappe la voûte', 'The pick strikes the ceiling'),
    'rocher': (3, "Un rocher s'écrase", 'A rock crashes down'),
    'grondement': (2, 'Le Picassier gronde', 'Pickhewer rumbles'),
    'cri': (2, 'La pierre du Picassier se fend', 'Pickhewer cracks'),
    'mort': (1, "Le Picassier s'effondre en éboulis", 'Pickhewer crumbles to rubble'),
    'ambiance': (2, 'La pierre craque et bourdonne', 'Stone creaks and hums'),
}
FRAPPES = {'coup': 0.55, 'fendage': 0.9, 'eboulement': 1.05}

BRAS = ['bras_droit', 'avant_bras_droit', 'main_droit', 'bras_gauche', 'avant_bras_gauche', 'main_gauche']
JAMBES = ['cuisse_droite', 'jambe_droite', 'cuisse_gauche', 'jambe_gauche']
CRISTAUX = [f'cristal_dos_{k}' for k in range(6)]
YEUX = stamp(['KK....KK', 'Kam..maK', '.K....K.'], C, glow=GLOW, ay='t', dy=2)
BOUCHE = stamp(['.KKKKKK.', 'K.q..q.K'], C, ay='b', dy=0)


def crystal(m, name, parent, x, y, z, h, w, rx=0, rz=0, share=None):
    """Prisme d'amethyste pose sur (x, y, z), incline (rx, rz) ; un petit cristal compagnon a sa base."""
    b = m.bone(name, (x, y, z), parent, rot=(rx, 0, rz))
    m.cube(b, f'{name}_c', (x - w / 2, y, z - w / 2), (w, h, w), AME, deco={'up': [glow_tip]}, share=share or f'cr_{h}_{w}')
    if w >= 3:
        m.cube(b, f'{name}_p', (x + w / 2 - 0.5, y, z - 0.5), (2, max(2, h // 2), 2), AME, deco={'up': [glow_tip]}, share=f'cr_{max(2, h // 2)}_2')
    return b


def build():
    m = ek.Model(KEY, TITLE)
    m.bone('racine', (0, 0, 0))
    co = m.bone('corps', (0, 26, 0), 'racine')
    # bassin de pierre, ceinture de corde, sac de toile et marteau de mineur pendus a la hanche gauche
    m.cube(co, 'bassin', (-9, 21, -6), (18, 9, 12), ROCHE)
    m.cube(co, 'ceinture', (-9.5, 25, -6.5), (19, 3, 13), CORDE)
    m.cube(co, 'noeud', (-2, 23, -7.5), (4, 4, 2), CORDE)
    m.cube(co, 'sac', (-13, 17, -2), (4, 8, 6), TOILE, deco={'up': [stamp(['KKKK'], C)]})
    m.cube(co, 'sac_lien', (-12.5, 24, -1.5), (3, 2, 5), CORDE)
    m.cube(co, 'marteau_manche', (10, 15, 1), (1, 10, 1), BOIS_SOMBRE)
    m.cube(co, 'marteau_tete', (9, 14, -0.5), (3, 2, 4), FER_SOMBRE)
    # jambes courtes et massives, pieds larges aux orteils de quartz
    for side, sx in (('droite', 1), ('gauche', -1)):
        cu = m.bone(f'cuisse_{side}', (5.5 * sx, 23, 0), co)
        m.cube(cu, f'cuisse_{side}_bloc', (5.5 * sx - 4, 12, -4.5), (8, 12, 9), ROCHE_FENDUE, share='cuisse', mirror=sx < 0)
        ja = m.bone(f'jambe_{side}', (5.5 * sx, 13, 0), cu)
        m.cube(ja, f'jambe_{side}_bloc', (5.5 * sx - 4.5, 3, -5), (9, 11, 10), ROCHE, share='jambe', mirror=sx < 0)
        m.cube(ja, f'jambe_{side}_genou', (5.5 * sx - 3, 10, -6), (6, 4, 2), ROCHE_CLAIRE, share='genou')
        m.cube(ja, f'jambe_{side}_pied', (5.5 * sx - 5, 0, -8), (10, 4, 12), ROCHE_SOMBRE, share='pied', mirror=sx < 0)
        for k, ox in enumerate((-3.5, -0.5, 2.5)):
            m.cube(ja, f'jambe_{side}_orteil_{k}', (5.5 * sx + ox - 0.5, 0, -10), (2, 2, 2), QUARTZ, share='orteil')
    # buste bossu : ventre, poitrail enorme, bosse du dos fendue sur une geode herissee de cristaux
    to = m.bone('torse', (0, 30, 0), co)
    m.cube(to, 'ventre', (-10, 29, -7), (20, 10, 14), ROCHE)
    m.cube(to, 'poitrail', (-13, 37, -10), (26, 14, 18), ROCHE_FENDUE)
    m.cube(to, 'pectoral', (-11, 39, -11), (22, 9, 2), ROCHE_CLAIRE, deco={'north': [stamp(['....KK....', '...K..K...'], C, ay='b')]})
    m.cube(to, 'bosse', (-11, 44, 1), (22, 11, 10), ROCHE)
    m.cube(to, 'geode_bord', (-7, 47, 10), (14, 9, 2), ROCHE_SOMBRE)
    m.cube(to, 'geode_creux', (-5.5, 48, 11), (11, 7, 1), CREUX, deco={'south': [stamp(['.a.m.a.m.a.', 'mAmaAmAamAm', '.m.a.m.a.m.'], C, glow=GLOW)]})
    for k, (x, z, h, w, rx, rz) in enumerate(((-7, 6, 10, 3, -30, 18), (-2, 7, 14, 4, -22, 4), (4, 6, 11, 3, -28, -14), (9, 5, 7, 2, -16, -30),
                                              (0, 10, 7, 2, -60, 0), (-9, 3, 6, 2, -10, 36))):
        crystal(m, CRISTAUX[k], to, x, 54, z, h, w, rx, rz)
    # etai de mine coince en travers des epaules, attache par des cordes
    m.cube(to, 'etai', (-18, 50, 3), (36, 4, 4), BOIS, deco={'east': [stamp(['b.', '.b'], C)], 'west': [stamp(['.b', 'b.'], C)]})
    for k, x in enumerate((-12, 11)):
        m.cube(to, f'etai_corde_{k}', (x - 0.5, 49, 2), (2, 6, 6), CORDE, share='etai_corde')
    m.cube(to, 'etai_clou', (15, 51, 2), (1, 2, 1), ROUILLE)
    # tete basse enfoncee dans les epaules, casque de mineur cabosse, lampe a flamme d'amethyste
    te = m.bone('tete', (0, 50, -9), to)
    m.cube(te, 'tete_bloc', (-6, 44, -19), (12, 10, 10), ROCHE, deco={'north': [YEUX]})
    m.cube(te, 'arcade', (-6.5, 51, -20), (13, 2, 3), ROCHE_SOMBRE)
    m.cube(te, 'casque', (-6.5, 53, -19.5), (13, 4, 11), FER, deco={'sides': [ek.rivets(ek.hexc('#aeb2b5'), ek.hexc('#1f2023'), every=4, rows=('b',))]})
    m.cube(te, 'casque_dome', (-5, 57, -18), (10, 2, 8), FER)
    m.cube(te, 'casque_bord', (-7.5, 52, -21), (15, 1, 14), FER_SOMBRE)
    m.cube(te, 'lampe_socle', (-2, 54, -21.5), (4, 3, 1), FER_SOMBRE)
    la = m.bone('lampe', (0, 55.5, -23), te)
    m.cube(la, 'lampe_verre', (-1.5, 54, -24), (3, 3, 2), FLAMME)
    m.cube(la, 'lampe_capot', (-2, 57, -24.5), (4, 1, 3), FER)
    ma = m.bone('machoire', (0, 46, -11), te)
    m.cube(ma, 'machoire_bloc', (-5, 42, -19), (10, 4, 8), ROCHE_SOMBRE, deco={'north': [BOUCHE]})
    m.cube(ma, 'menton_cristal', (-1, 41, -18), (2, 2, 2), AME, deco={'down': [glow_tip]})
    # bras droit enorme (tient la pioche), bras gauche plus court ; epaules herissees de petits cristaux
    for side, sx, big in (('droit', 1, True), ('gauche', -1, False)):
        k = 1.0 if big else 0.82
        b = m.bone(f'bras_{side}', (15 * sx, 48, -2), to)
        m.cube(b, f'bras_{side}_epaule', (15 * sx - 6, 41, -8), (12, 11, 13) if big else (10, 9, 11), ROCHE_FENDUE, mirror=sx < 0)
        crystal(m, f'cristal_epaule_{side}', b, 15 * sx + 2 * sx, 52 if big else 50, -2, 6 if big else 4, 2, -10, -20 * sx)
        m.cube(b, f'bras_{side}_haut', (15 * sx - 4, 31, -5), (8, 11, 8), ROCHE, mirror=sx < 0)
        ab = m.bone(f'avant_bras_{side}', (15 * sx, 32, -1), b)
        if big:
            m.cube(ab, f'avant_bras_{side}_bloc', (15 * sx - 5, 18, -6), (10, 15, 10), ROCHE)
            m.cube(ab, f'avant_bras_{side}_brassard', (15 * sx - 5.5, 22, -6.5), (11, 4, 11), FER_SOMBRE)
        else:
            m.cube(ab, f'avant_bras_{side}_bloc', (15 * sx - 4, 21, -5), (8, 12, 8), ROCHE_FENDUE)
            m.cube(ab, f'avant_bras_{side}_corde', (15 * sx - 4.5, 25, -5.5), (9, 2, 9), CORDE)
        mn = m.bone(f'main_{side}', (15 * sx, 19 if big else 22, -1), ab)
        if big:
            m.cube(mn, f'main_{side}_poing', (15 * sx - 5.5, 10, -7), (11, 9, 11), ROCHE_CLAIRE)
        else:
            m.cube(mn, f'main_{side}_paume', (15 * sx - 4, 15, -5), (8, 7, 8), ROCHE_CLAIRE)
            for j, oz in enumerate((-4, -1, 2)):
                m.cube(mn, f'main_{side}_doigt_{j}', (15 * sx - 1 + 1.5 * sx, 12, oz - 0.5), (2, 4, 2), ROCHE_SOMBRE, share='doigt')
    # la grande pioche : manche d'etai cercle de fer, fer de pioche incruste d'amethyste, pointes de quartz
    pi = m.bone('pioche', (15, 14.5, -1), 'main_droit')
    m.cube(pi, 'manche', (13.5, 13, -32), (3, 3, 34), BOIS, deco={'north': [stamp(['bb', 'bb'], C)]})
    for j, z in enumerate((-6, -18, -28)):
        m.cube(pi, f'manche_cercle_{j}', (13, 12.5, z), (4, 4, 2), FER_SOMBRE, share='cercle_manche')
    m.cube(pi, 'fer_oeil', (12, 10.5, -36), (6, 8, 6), FER)
    ph = m.bone('fer_haut', (15, 18, -33), pi, rot=(-14, 0, 0))
    m.cube(ph, 'fer_haut_lame', (13, 18, -35), (4, 9, 4), FER)
    m.cube(ph, 'fer_haut_pointe', (13.5, 27, -34.5), (3, 4, 3), QUARTZ, deco={'up': [glow_tip]})
    m.cube(ph, 'fer_haut_cristal', (16.5, 20, -34), (2, 5, 2), AME, deco={'up': [glow_tip]})
    pb = m.bone('fer_bas', (15, 11, -33), pi, rot=(14, 0, 0))
    m.cube(pb, 'fer_bas_lame', (13, 2, -35), (4, 9, 4), FER)
    m.cube(pb, 'fer_bas_pointe', (13.5, -2, -34.5), (3, 4, 3), QUARTZ, deco={'down': [glow_tip]})
    m.cube(pb, 'fer_bas_cristal', (11, 5, -34), (2, 4, 2), AME, deco={'up': [glow_tip]})
    m.cube(pi, 'fer_gemme', (11.5, 12.5, -35), (1, 3, 3), AME, deco={'*': [glow_tip]})
    return m


COLORS = {'racine': 0, 'corps': 1, 'torse': 1, 'tete': 2, 'machoire': 2, 'pioche': 3, 'bras_droit': 4, 'bras_gauche': 4, 'cristal_dos_0': 5}


def animations(m):
    M, SC = ek.M, ek.SC
    L = 'linear'
    ALL = BRAS + JAMBES + ['corps', 'torse', 'tete', 'machoire', 'pioche']
    # buste, tete, corps : x > 0 = pencher en AVANT dans les poses (le modele les penche en arriere : P inverse x).
    DOS = ('corps', 'torse', 'tete')

    def P(a, frames, channel='rotation', interp=None, bones=None):
        if channel == 'rotation':
            frames = [(f[0], {k: ((-v[0], v[1], v[2]) if k in DOS else v) for k, v in f[1].items()}) + tuple(f[2:]) for f in frames]
        return ek.key_poses(a, frames, channel, interp, bones)

    # garde : bossu, pioche tenue basse en avant (fer vers le sol), bras gauche pendant
    garde = {'torse': (16, 0, 0), 'tete': (-16, 0, 0), 'bras_droit': (22, 0, 6), 'avant_bras_droit': (44, 0, 0), 'pioche': (-2, 0, -8),
             'bras_gauche': (6, 0, -8), 'avant_bras_gauche': (14, 0, 0), 'cuisse_droite': (-6, 0, 0), 'cuisse_gauche': (-6, 0, 0),
             'jambe_droite': (6, 0, 0), 'jambe_gauche': (6, 0, 0)}

    def lamp(a, T, beats):
        P(a, [(t, {'lampe': (0, 0, v)}) for t, v in beats] + [(T, {'lampe': (0, 0, 0)})], bones=['lampe'])

    # --- repos (3,2 s) : respiration lourde (la bosse monte), la lampe se balance, il tourne la tete, fait rouler la pioche
    a = m.anim('repos', 3.2, 'loop')
    P(a, [(0, garde), (0.8, M(garde, {'tete': (2, 16, 0), 'torse': (-2, 0, 0), 'pioche': (6, 0, 0)})),
          (1.6, M(garde, {'torse': (-5, 0, 0), 'bras_droit': (-5, 0, 0), 'bras_gauche': (-4, 0, 0), 'machoire': (8, 0, 0)})),
          (2.4, M(garde, {'tete': (3, -16, 0), 'pioche': (-6, 0, 0)})), (3.2, garde)], bones=ALL)
    P(a, [(0, {}), (1.6, {'torse': (0, 1.0, 0)}), (3.2, {})], 'position', bones=['torse'])
    lamp(a, 3.2, [(0, 0), (0.8, 8), (1.6, -6), (2.4, 5)])
    ek.sway(a, CRISTAUX, 3.2, 1.5, axis=2, phase_step=0.17)

    # --- marche (1,5 s) : pas lourds, tout le corps tangue, la pioche balance au bout du bras
    a = m.anim('marche', 1.5, 'loop')
    frames = []
    for i in range(9):
        s = math.sin(2 * math.pi * i / 8)
        c = math.cos(2 * math.pi * i / 8)
        frames.append((1.5 * i / 8, M(garde, {'cuisse_droite': (-28 * s, 0, 0), 'jambe_droite': (max(0, 26 * c) * (s > 0), 0, 0),
                                               'cuisse_gauche': (28 * s, 0, 0), 'jambe_gauche': (max(0, 26 * -c) * (s < 0), 0, 0),
                                               'bras_droit': (14 * s, 0, 0), 'pioche': (-10 * s, 0, 0), 'bras_gauche': (-20 * s, 0, 0),
                                               'corps': (0, 0, 5 * s), 'torse': (0, 7 * s, 0), 'tete': (0, -5 * s, 0)}), 'catmullrom'))
    P(a, frames, bones=ALL)
    P(a, [(1.5 * i / 8, {'corps': (0, -1.6 * abs(math.cos(2 * math.pi * i / 8)) + 0.6, 0)}, 'catmullrom') for i in range(9)], 'position',
      bones=['corps'])
    lamp(a, 1.5, [(0, 6), (0.375, -6), (0.75, 6), (1.125, -6)])

    # --- coup (1,1 s, frappe 0,55) : arme la pioche par-dessus l'epaule droite en se cabrant, puis l'abat devant lui
    a = m.anim('coup', 1.1, 'once')
    arme = M(garde, {'bras_droit': (168, 0, -6), 'avant_bras_droit': (40, 0, 0), 'pioche': (30, 0, 0), 'torse': (-16, -24, 0), 'tete': (-6, 14, 0),
                     'bras_gauche': (30, 0, -30), 'cuisse_gauche': (-24, 0, 0), 'jambe_gauche': (18, 0, 0), 'machoire': (14, 0, 0)})
    abat = M(garde, {'bras_droit': (78, 0, 0), 'avant_bras_droit': (8, 0, 0), 'pioche': (-62, 0, 0), 'torse': (34, 12, 0), 'tete': (-24, -6, 0),
                     'bras_gauche': (-12, 0, -24), 'cuisse_droite': (-30, 0, 0), 'jambe_droite': (26, 0, 0), 'machoire': (4, 0, 0)})
    P(a, [(0, garde), (0.38, arme), (0.47, M(arme, {'torse': (-4, -6, 0)})), (0.55, abat, L), (0.63, M(abat, {'torse': (4, 0, 0), 'pioche': (-4, 0, 0)})),
          (0.82, abat), (1.1, garde)], bones=ALL)
    P(a, [(0, {}), (0.38, {'corps': (0, 1, 1)}), (0.55, {'corps': (0, -3, -2)}, L), (0.82, {'corps': (0, -3, -2)}), (1.1, {})], 'position',
      bones=['corps'])
    lamp(a, 1.1, [(0, 0), (0.38, -18), (0.55, 24), (0.7, -10)])

    # --- fendage (1,7 s, frappe 0,9) : saisit la pioche a deux mains, la hisse haut derriere la tete, s'accroupit et la
    #     plante dans le sol de tout son poids ; reste penche, fait levier, puis l'arrache
    a = m.anim('fendage', 1.7, 'once')
    hisse = M(garde, {'bras_droit': (176, 0, 18), 'avant_bras_droit': (36, 0, 0), 'bras_gauche': (172, 0, 34), 'avant_bras_gauche': (44, 0, 0),
                      'pioche': (40, 0, 0), 'torse': (-22, 0, 0), 'tete': (-10, 0, 0), 'cuisse_droite': (6, 0, 0), 'cuisse_gauche': (6, 0, 0),
                      'machoire': (16, 0, 0)})
    plante = M(garde, {'bras_droit': (96, 0, 20), 'avant_bras_droit': (10, 0, 0), 'bras_gauche': (92, 0, 36), 'avant_bras_gauche': (16, 0, 0),
                       'pioche': (-56, 0, 0), 'torse': (46, 0, 0), 'tete': (-34, 0, 0), 'cuisse_droite': (-42, 0, 0), 'jambe_droite': (46, 0, 0),
                       'cuisse_gauche': (-42, 0, 0), 'jambe_gauche': (46, 0, 0), 'machoire': (22, 0, 0)})
    levier = M(plante, {'torse': (-10, 0, 0), 'bras_droit': (-10, 0, 0), 'bras_gauche': (-10, 0, 0), 'pioche': (8, 0, 0)})
    P(a, [(0, garde), (0.25, M(garde, {'bras_gauche': (60, 0, 30), 'torse': (6, -10, 0)})), (0.62, hisse), (0.8, M(hisse, {'torse': (-5, 0, 0)})),
          (0.9, plante, L), (1.0, M(plante, {'torse': (4, 0, 0)})), (1.2, levier), (1.35, plante), (1.7, garde)], bones=ALL)
    P(a, [(0, {}), (0.62, {'corps': (0, 2, 1)}), (0.9, {'corps': (0, -7, -2)}, L), (1.35, {'corps': (0, -7, -2)}), (1.7, {})], 'position',
      bones=['corps'])
    lamp(a, 1.7, [(0, 0), (0.62, -20), (0.9, 26), (1.1, -12), (1.35, 6)])

    # --- eboulement (2,1 s, frappe 1,05) : s'accroupit, puis se detend et frappe la voute de bas en haut, pioche au bout
    #     des bras tendus, tete renversee ; il secoue la pioche coincee, puis revient en garde
    a = m.anim('eboulement', 2.1, 'once')
    ramasse = M(garde, {'bras_droit': (-46, 0, 22), 'avant_bras_droit': (30, 0, 0), 'pioche': (44, 0, 0), 'bras_gauche': (-30, 0, -10),
                        'torse': (36, 30, 0), 'tete': (-20, -20, 0), 'cuisse_droite': (-50, 0, 0), 'jambe_droite': (56, 0, 0),
                        'cuisse_gauche': (-50, 0, 0), 'jambe_gauche': (56, 0, 0)})
    voute = M(garde, {'bras_droit': (186, 0, -8), 'avant_bras_droit': (-6, 0, 0), 'pioche': (70, 0, 0), 'bras_gauche': (170, 0, 18),
                      'avant_bras_gauche': (20, 0, 0), 'torse': (-34, -6, 0), 'tete': (-30, 0, 0), 'cuisse_droite': (10, 0, 0),
                      'cuisse_gauche': (10, 0, 0), 'machoire': (26, 0, 0)})
    secoue = [(1.15 + 0.08 * k, M(voute, {'bras_droit': (0, 0, 6 if k % 2 else -6), 'tete': (0, 8 if k % 2 else -8, 0)}), L) for k in range(5)]
    P(a, [(0, garde), (0.55, ramasse), (0.82, M(ramasse, {'torse': (4, 0, 0)})), (1.05, voute, L)] + secoue + [(1.65, voute), (2.1, garde)],
      bones=ALL)
    P(a, [(0, {}), (0.55, {'corps': (0, -8, 1)}), (0.82, {'corps': (0, -9, 1)}), (1.05, {'corps': (0, 3, 0)}, L), (1.65, {'corps': (0, 2, 0)}),
          (2.1, {})], 'position', bones=['corps'])
    lamp(a, 2.1, [(0, 0), (0.55, 16), (1.05, -30), (1.3, 18), (1.6, -8)])

    # --- degats (0,5 s) : encaisse, la tete part en arriere, des cristaux tremblent
    a = m.anim('degats', 0.5, 'once')
    choc = M(garde, {'torse': (-10, 10, -6), 'tete': (-18, -14, 0), 'bras_gauche': (-20, 0, -20), 'machoire': (16, 0, 0)})
    P(a, [(0, garde), (0.07, choc, L), (0.2, M(choc, {'torse': (4, -14, 8)})), (0.5, garde)], bones=ALL)
    P(a, [(0, {c: SC(1) for c in CRISTAUX}), (0.07, {c: SC(1.12) for c in CRISTAUX}, L), (0.3, {c: SC(1) for c in CRISTAUX})], 'scale', bones=CRISTAUX)

    # --- mort (2,0 s, figee) : lache la pioche, tombe a genoux, puis s'ecroule face contre terre ; les cristaux s'eteignent
    a = m.anim('mort', 2.0, 'hold')
    genoux = M(garde, {'cuisse_droite': (-80, 0, 0), 'jambe_droite': (80, 0, 0), 'cuisse_gauche': (-80, 0, 0), 'jambe_gauche': (80, 0, 0),
                       'torse': (20, 0, 8), 'tete': (10, 0, 10), 'bras_droit': (-34, 0, 22), 'avant_bras_droit': (10, 0, 0), 'pioche': (40, 0, 0),
                       'bras_gauche': (-6, 0, -20), 'machoire': (20, 0, 0)})
    face = M(genoux, {'corps': (70, 0, 0), 'torse': (10, 0, -6), 'tete': (-30, 20, 0), 'bras_droit': (184, 0, 8), 'pioche': (50, 0, 0), 'bras_gauche': (140, 0, -40),
                      'avant_bras_droit': (-20, 0, 0), 'avant_bras_gauche': (-10, 0, 0), 'cuisse_droite': (40, 0, 0), 'cuisse_gauche': (40, 0, 0)})
    P(a, [(0, garde), (0.45, genoux), (0.6, M(genoux, {'torse': (-6, 0, 0)})), (1.15, face), (1.3, M(face, {'tete': (8, 0, 0), 'corps': (-4, 0, 0)})),
          (1.45, face), (2.0, face)], bones=ALL)
    P(a, [(0, {}), (0.45, {'corps': (0, -11, 0)}), (1.15, {'corps': (0, -18, -6)}), (2.0, {'corps': (0, -18, -6)})], 'position', bones=['corps'])
    P(a, [(0, {'pioche': (0, 0, 0)}), (0.4, {'pioche': (0, 0, 0)}), (0.6, {'pioche': (0, -6, -4)})], 'position', bones=['pioche'])
    P(a, [(0, {c: SC(1) for c in CRISTAUX}), (1.0, {c: SC(1) for c in CRISTAUX}), (2.0, {c: SC(0.55) for c in CRISTAUX})], 'scale', bones=CRISTAUX)
