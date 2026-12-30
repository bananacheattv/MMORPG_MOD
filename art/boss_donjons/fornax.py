# -*- coding: utf-8 -*-
"""Fornax, le Colosse des Profondeurs : boss de la Forge des Profondeurs. Les marteaux battent toujours, mais plus aucun nain
ne les tient : le dernier roi a laisse son grand automate de forge garder le Coeur de la Montagne. Fornax est un colosse de
fonte trapu et massif, une chaudiere sur deux jambes en piliers : son poitrail est un foyer dont la grille laisse voir les
braises, une cheminee lui sort du dos et fume, deux soufflets de cuir pompent sur ses flancs. Sa tete est un heaume nain
a visiere rougeoyante, avec une barbe de chaines tressees ; ses epaulieres de cuivre portent des runes naines qui rougeoient.
De sa main droite il tient un marteau de forge enorme ; de la gauche, de grandes tenailles qui serrent un lingot chauffe a
blanc.

Attaques : marteau (abat le marteau devant lui : choc et failles de lave), tenailles (balaie en grand arc avec les
tenailles), coulee (ouvre son foyer et crache une coulee de metal en fusion qui avance au sol), etincelles (frappe le lingot
sur son poing : gerbe de rivets chauffes a blanc), soufflet (les soufflets pompent : onde de chaleur a sauter), enclumes
(leve le marteau : des enclumes tombent sur ses cibles), fournaise (s'agenouille et frappe trois fois le sol : failles de
lave en etoile), forge (au changement de phase : les enclumes runiques de la salle s'eveillent, leurs marteaux battent
tout seuls ; une enclume n'est vulnerable que rouge, juste apres le coup de son marteau)."""
import entity_kit as ek
from entity_kit import stamp
from style import (C_FOR, GLOW_FOR, FONTE, FONTE_NUE, FONTE_RUNES, CUIVRE, CUIVRE_BAGUES, BRAISE, FOYER, CUIR, CUIR_NU, CHAINE)

KEY = 'fornax'
TITLE = 'Fornax, le Colosse des Profondeurs'
CLS = 'Fornax'
ENTITY_CLASS = 'FornaxEntity'
VISIBLE_BOX = (2.4, 4.4, 0)
VIEW_SCALE = 2.2
SHEET_SCALE = 1.3
GIF_SCALE = 1.4
NOMS = ('Fornax, le Colosse des Profondeurs', 'Fornax, the Colossus of the Deep')
SONS = {
    'eveil': (1, 'Le foyer du colosse s’embrase', 'The colossus’s furnace roars to life'),
    'cri': (2, 'Fornax grince', 'Fornax grinds'),
    'rugissement': (2, 'Fornax rugit comme un haut fourneau', 'Fornax roars like a blast furnace'),
    'marteau': (1, 'Le grand marteau s’abat', 'The great hammer slams down'),
    'tenailles': (1, 'Les tenailles fendent l’air', 'The tongs sweep'),
    'coulee': (1, 'Le métal en fusion se déverse', 'Molten metal pours out'),
    'etincelles': (1, 'Une gerbe de rivets ardents', 'A spray of red-hot rivets'),
    'rivet': (3, 'Un rivet ardent frappe', 'A red-hot rivet strikes'),
    'soufflet': (1, 'Les soufflets rugissent', 'The bellows roar'),
    'enclume': (3, 'Une enclume s’écrase', 'An anvil crashes down'),
    'fournaise': (1, 'La montagne tremble', 'The mountain shakes'),
    'forge': (1, 'Les enclumes runiques s’éveillent', 'The runic anvils awaken'),
    'frappe_runique': (3, 'Un marteau runique frappe', 'A runic hammer strikes'),
    'enclume_brisee': (1, 'Une enclume runique se brise', 'A runic anvil shatters'),
    'pas': (4, 'Des pas de fonte font trembler le sol', 'Cast-iron footsteps shake the ground'),
    'mort': (1, 'Le foyer de Fornax s’éteint', 'Fornax’s furnace goes cold'),
    'ambiance': (2, 'La forge gronde, des marteaux au loin', 'The forge rumbles, distant hammers'),
}
FRAPPES = {'eveil': 3.0, 'marteau': 0.7, 'tenailles': 0.6, 'coulee': 0.9, 'etincelles': 0.6, 'soufflet': 0.8, 'enclumes': 0.9,
           'fournaise': 1.3, 'forge': 1.2}

VISIERE = stamp(['KKKKKKKKKKKK', 'KbfFFffFFfbK', 'KKKKKKKKKKKK'], C_FOR, glow=GLOW_FOR, ay='c', dy=0)
BARBES = [f'barbe_{k}' for k in range(3)]
SOUFFLETS = ['soufflet_d', 'soufflet_g']
JAMBES = ['jambe_d', 'tibia_d', 'pied_d', 'jambe_g', 'tibia_g', 'pied_g']
BRAS_D = ['bras_d', 'avant_bras_d', 'main_d', 'marteau']
BRAS_G = ['bras_g', 'avant_bras_g', 'main_g', 'tenailles', 'mors_h', 'mors_b']
HAUT = ['bassin', 'torse', 'tete', 'porte', 'cheminee']


def build():
    m = ek.Model(KEY, TITLE)
    m.bone('racine', (0, 0, 0))
    ba = m.bone('bassin', (0, 34, 0), 'racine')
    # bassin : jupe de plaques de fonte, ceinture de cuivre a grosse boucle runique
    m.cube(ba, 'bassin_c', (-15, 28, -10), (30, 10, 20), FONTE)
    m.cube(ba, 'ceinture', (-16, 34, -11), (32, 4, 22), CUIVRE)
    m.cube(ba, 'boucle', (-5, 31, -12.5), (10, 9, 2), FONTE_RUNES)
    for s, sx in (('d', 1), ('g', -1)):
        m.cube(ba, f'tasse_{s}', (9 * sx - 6, 22, -11), (12, 10, 2), FONTE, rot=(-8, 0, 0), origin=(9 * sx, 32, -10), share='tasse',
               mirror=sx < 0)
    # jambes : piliers de fonte, genouilleres de cuivre, gros sabots rivetes
    for s, sx in (('d', 1), ('g', -1)):
        x = 9 * sx
        j = m.bone(f'jambe_{s}', (x, 30, 0), ba)
        m.cube(j, f'cuisse_{s}', (x - 6, 18, -6), (12, 14, 12), FONTE_NUE, share='cuisse', mirror=sx < 0)
        t = m.bone(f'tibia_{s}', (x, 18, 0), j)
        m.cube(t, f'genou_{s}', (x - 5, 16, -9), (10, 7, 4), CUIVRE, share='genou', mirror=sx < 0)
        m.cube(t, f'tibia_{s}_c', (x - 7, 5, -7), (14, 14, 14), FONTE, share='tibia', mirror=sx < 0)
        p = m.bone(f'pied_{s}', (x, 5, 0), t)
        m.cube(p, f'sabot_{s}', (x - 8, 0, -11), (16, 6, 19), FONTE, share='sabot', mirror=sx < 0)
        m.cube(p, f'sabot_{s}_bout', (x - 7, 0, -13), (14, 4, 3), CUIVRE, share='sabot_bout', mirror=sx < 0)
    # torse : chaudiere de fonte, foyer en poitrail (porte a grille), cerclages de cuivre, cheminee et soufflets dans le dos
    to = m.bone('torse', (0, 38, 0), ba)
    m.cube(to, 'chaudiere', (-17, 38, -12), (34, 30, 24), FONTE)
    m.cube(to, 'cercle_bas', (-18, 42, -13), (36, 3, 26), CUIVRE)
    m.cube(to, 'cercle_haut', (-18, 62, -13), (36, 3, 26), CUIVRE)
    m.cube(to, 'foyer', (-8, 46, -13), (16, 14, 1), BRAISE)
    po = m.bone('porte', (-9, 53, -13), to)
    m.cube(po, 'porte_grille', (-9, 46, -14), (18, 14, 1), FOYER)
    m.cube(po, 'porte_cadre', (-10, 45, -14.5), (20, 2, 2), CUIVRE)
    m.cube(po, 'porte_cadre_h', (-10, 59, -14.5), (20, 2, 2), CUIVRE)
    m.cube(po, 'porte_poignee', (5, 51, -16), (3, 4, 2), CUIVRE)
    m.cube(to, 'col', (-12, 67, -10), (24, 4, 18), FONTE_NUE)
    m.cube(to, 'plastron', (-15, 63, -13.5), (30, 5, 2), FONTE_RUNES)
    for s, sx in (('d', 1), ('g', -1)):
        m.cube(to, f'tuyau_{s}', (14 * sx - 1.5, 52, 12), (3, 18, 3), CUIVRE, rot=(0, 0, -20 * sx), origin=(14 * sx, 52, 13), share='tuyau',
               mirror=sx < 0)
    ch = m.bone('cheminee', (0, 66, 12), to)
    m.cube(ch, 'cheminee_pied', (-6, 60, 10), (12, 8, 8), FONTE_NUE)
    m.cube(ch, 'cheminee_c', (-4, 66, 12), (8, 30, 8), CUIVRE_BAGUES)
    m.cube(ch, 'cheminee_chapeau', (-6, 95, 10), (12, 3, 12), FONTE)
    m.cube(ch, 'cheminee_braise', (-3, 96, 13), (6, 3, 6), BRAISE)
    for s, sx in (('d', 1), ('g', -1)):
        sf = m.bone(f'soufflet_{s}', (11 * sx, 58, 13), to)
        m.cube(sf, f'soufflet_{s}_c', (11 * sx - 5, 44, 12), (10, 16, 7), CUIR, share='soufflet', mirror=sx < 0)
        m.cube(sf, f'soufflet_{s}_plaque', (11 * sx - 5.5, 58, 11.5), (11, 3, 8), FONTE_NUE, share='soufflet_plaque')
        m.cube(sf, f'soufflet_{s}_bec', (11 * sx - 1.5, 40, 14), (3, 5, 3), CUIVRE, share='soufflet_bec')
    # epaulieres de cuivre a runes, rivets
    for s, sx in (('d', 1), ('g', -1)):
        e = m.bone(f'epaule_{s}', (20 * sx, 66, 0), to, rot=(0, 0, -14 * sx))
        m.cube(e, f'epaule_{s}_c', (20 * sx - 9, 60, -10), (18, 11, 20), FONTE_RUNES, share='epaule', mirror=sx < 0)
        m.cube(e, f'epaule_{s}_bord', (20 * sx - 9.5, 59, -10.5), (19, 2, 21), CUIVRE, share='epaule_bord')
    # tete : heaume nain a visiere de braise, cimier de cuivre, barbe de chaines tressees
    te = m.bone('tete', (0, 70, -4), to)
    m.cube(te, 'heaume', (-9, 70, -14), (18, 16, 16), FONTE, deco={'north': [VISIERE]})
    m.cube(te, 'heaume_bord', (-10, 70, -15), (20, 3, 18), CUIVRE)
    m.cube(te, 'nasal', (-1.5, 72, -15.5), (3, 9, 2), CUIVRE)
    for s, sx in (('d', 1), ('g', -1)):
        m.cube(te, f'joue_{s}', (9 * sx - 2, 66, -15), (4, 10, 12), FONTE_NUE, rot=(0, 0, 8 * sx), origin=(9 * sx, 76, -9), share='joue',
               mirror=sx < 0)
    m.cube(te, 'cimier', (-2, 85, -15), (4, 5, 18), CUIVRE)
    m.cube(te, 'cornes_d', (9, 79, -9), (7, 4, 4), CUIVRE, rot=(0, 0, 28), origin=(9, 81, -7))
    m.cube(te, 'cornes_g', (-16, 79, -9), (7, 4, 4), CUIVRE, rot=(0, 0, -28), origin=(-9, 81, -7), mirror=True)
    m.cube(te, 'barbe_haut', (-8, 64, -15), (16, 7, 4), CHAINE)
    for k, x in enumerate((-5, 0, 5)):
        b = m.bone(f'barbe_{k}', (x, 65, -14), te)
        ln = 12 if k == 1 else 9
        m.cube(b, f'barbe_{k}_c', (x - 1.5, 65 - ln, -15), (3, ln, 3), CHAINE, share=f'barbe_{ln}')
        m.cube(b, f'barbe_{k}_anneau', (x - 2, 65 - ln - 1, -15.5), (4, 3, 4), CUIVRE, share='barbe_anneau')
    # bras : epaules a pistons, avant-bras de fonte, gros poings ; marteau a droite, tenailles a gauche
    for s, sx in (('d', 1), ('g', -1)):
        x = 26 * sx
        b = m.bone(f'bras_{s}', (x, 64, 0), to, rot=(0, 0, 6 * sx))
        m.cube(b, f'bras_{s}_c', (x - 5, 48, -5), (10, 16, 10), CUIVRE_BAGUES, share='bras', mirror=sx < 0)
        ab = m.bone(f'avant_bras_{s}', (x, 49, 0), b)
        m.cube(ab, f'coude_{s}', (x - 6, 46, -6), (12, 5, 12), CUIVRE, share='coude')
        m.cube(ab, f'avant_bras_{s}_c', (x - 7, 32, -7), (14, 15, 14), FONTE, share='avant_bras', mirror=sx < 0)
        mn = m.bone(f'main_{s}', (x, 32, 0), ab)
        m.cube(mn, f'poing_{s}', (x - 6, 22, -6), (12, 11, 12), FONTE_NUE, share='poing', mirror=sx < 0)
        m.cube(mn, f'phalanges_{s}', (x - 6.5, 22, -7), (13, 4, 4), CUIVRE, share='phalanges')
    # marteau de forge : manche bague qui part vers l'avant, enorme tete de fonte a runes, bandes de cuivre
    ma = m.bone('marteau', (26, 27, 0), 'main_d')
    m.cube(ma, 'manche', (24.5, 25.5, -36), (3, 3, 40), CUIVRE_BAGUES)
    m.cube(ma, 'tete_marteau', (19, 15, -50), (14, 24, 16), FONTE_RUNES)
    m.cube(ma, 'tete_bande_h', (18.5, 34, -50.5), (15, 3, 17), CUIVRE)
    m.cube(ma, 'tete_bande_b', (18.5, 17, -50.5), (15, 3, 17), CUIVRE)
    m.cube(ma, 'tete_face', (20, 11, -49), (12, 4, 14), FONTE_NUE)
    # tenailles : deux mors de fonte qui serrent un lingot chauffe a blanc
    tn = m.bone('tenailles', (-26, 27, 0), 'main_g')
    m.cube(tn, 'tenailles_manche', (-27.5, 25.5, -26), (3, 3, 30), FONTE_NUE)
    m.cube(tn, 'tenailles_pivot', (-29, 24, -28), (6, 6, 4), CUIVRE)
    mh = m.bone('mors_h', (-26, 28, -27), tn)
    m.cube(mh, 'mors_h_c', (-27.5, 28, -44), (3, 3, 17), FONTE_NUE, rot=(-6, 0, 0), origin=(-26, 28, -27))
    mb = m.bone('mors_b', (-26, 26, -27), tn)
    m.cube(mb, 'mors_b_c', (-27.5, 23, -44), (3, 3, 17), FONTE_NUE, rot=(6, 0, 0), origin=(-26, 26, -27))
    m.cube(tn, 'lingot', (-30, 24, -46), (8, 5, 10), BRAISE)
    return m


COLORS = {'racine': 0, 'bassin': 0, 'torse': 1, 'tete': 2, 'porte': 3, 'cheminee': 5, 'bras_d': 4, 'bras_g': 4, 'marteau': 3, 'tenailles': 3}


def animations(m):
    import math
    SC = ek.SC

    def M(*ds):                                     # poses absolues : la derniere valeur de chaque os l'emporte
        out = {}
        for d in ds:
            out.update(d)
        return out
    L = 'linear'
    P = ek.key_poses
    ALL = HAUT + BRAS_D + BRAS_G + JAMBES
    # garde : jambes flechies, buste penche, marteau tenu devant a droite, tenailles levees a gauche
    pose = {'bassin': (0, 0, 0), 'torse': (-6, 0, 0), 'tete': (4, 0, 0), 'porte': (0, 0, 0), 'cheminee': (0, 0, 0),
            'bras_d': (24, 0, 8), 'avant_bras_d': (18, 0, 0), 'main_d': (-18, 0, 0), 'marteau': (-20, 0, 0),
            'bras_g': (20, 0, -8), 'avant_bras_g': (30, 0, 0), 'main_g': (-10, 0, 0), 'tenailles': (-10, 0, 0), 'mors_h': (0, 0, 0),
            'mors_b': (0, 0, 0), 'jambe_d': (-8, 0, 4), 'tibia_d': (14, 0, 0), 'pied_d': (-6, 0, -4), 'jambe_g': (-8, 0, -4),
            'tibia_g': (14, 0, 0), 'pied_g': (-6, 0, 4)}
    low = {'bassin': (0, -1.5, 0)}

    def beard(a, dur, amp=6):
        ek.sway(a, BARBES, dur, amp, axis=0, phase_step=0.21)

    def bellows(a, dur, n=1, deep=0.25):
        ts = [dur * k / (2 * n) for k in range(2 * n + 1)]
        P(a, [(t, {k: SC(1.0 - deep if i % 2 else 1.0) for k in SOUFFLETS}) for i, t in enumerate(ts)], 'scale', bones=SOUFFLETS)

    def body(a, frames):
        P(a, frames, 'position', bones=['bassin'])

    # --- repos (4 s) : respire comme une machine, les soufflets pompent, la tete scrute, la barbe de chaines oscille
    a = m.anim('repos', 4.0, 'loop')
    P(a, [(0, pose), (1.0, M(pose, {'torse': (-4, 6, 0), 'tete': (2, -10, 0)})), (2.0, M(pose, {'torse': (-8, 0, 0), 'main_g': (-16, 0, 0)})),
          (3.0, M(pose, {'torse': (-4, -6, 0), 'tete': (2, 10, 0)})), (4.0, pose)], bones=ALL)
    body(a, [(0, low), (1.0, {'bassin': (0, -0.5, 0)}), (2.0, low), (3.0, {'bassin': (0, -0.5, 0)}), (4.0, low)])
    bellows(a, 4.0, 2, 0.2)
    beard(a, 2.0, 5)

    # --- marche (2 s) : pas lourds de colosse, le corps roule d'un pied sur l'autre, le marteau balance
    a = m.anim('marche', 2.0, 'loop')
    fr, pr = [], []
    for i in range(9):
        ph = i / 8
        s, c = math.sin(2 * math.pi * ph), math.cos(2 * math.pi * ph)
        fr.append((2.0 * ph, M(pose, {'torse': (-10, 6 * s, 3 * s), 'tete': (6, -6 * s, 0), 'bras_d': (24 - 10 * s, 0, 8), 'bras_g': (20 + 10 * s, 0, -8),
                                      'jambe_d': (-8 - 24 * s, 0, 4), 'tibia_d': (14 + 18 * max(0, c), 0, 0), 'pied_d': (-6 + 10 * s, 0, -4),
                                      'jambe_g': (-8 + 24 * s, 0, -4), 'tibia_g': (14 + 18 * max(0, -c), 0, 0), 'pied_g': (-6 - 10 * s, 0, 4)}),
                   'catmullrom'))
        pr.append((2.0 * ph, {'bassin': (0, -1.5 + 1.5 * abs(c), 0)}, 'catmullrom'))
    P(a, fr, bones=ALL)
    P(a, pr, 'position', bones=['bassin'])
    bellows(a, 2.0, 2, 0.15)
    beard(a, 1.0, 9)

    # --- eveil (4,4 s, frappe 3,0) : agenouille, eteint ; le foyer s'embrase, il se releve, leve le marteau et l'abat
    a = m.anim('eveil', 4.4, 'once')
    genou = M(pose, {'torse': (-22, 0, 0), 'tete': (-24, 0, 0), 'bras_d': (-10, 0, 20), 'avant_bras_d': (0, 0, 0), 'marteau': (40, 0, 0),
                     'bras_g': (-10, 0, -20), 'avant_bras_g': (10, 0, 0), 'jambe_d': (-70, 0, 6), 'tibia_d': (90, 0, 0), 'pied_d': (-20, 0, 0),
                     'jambe_g': (-20, 0, -6), 'tibia_g': (100, 0, 0), 'pied_g': (10, 0, 0)})
    debout = M(pose, {'torse': (10, 0, 0), 'tete': (14, 0, 0), 'bras_d': (60, 0, 30), 'bras_g': (60, 0, -30)})
    leve = M(pose, {'torse': (16, 0, 0), 'tete': (10, 0, 0), 'bras_d': (175, 0, 10), 'avant_bras_d': (10, 0, 0), 'marteau': (-10, 0, 0),
                    'bras_g': (40, 0, -40)})
    abat = M(pose, {'torse': (-30, 0, 0), 'tete': (-10, 0, 0), 'bras_d': (60, 0, 10), 'avant_bras_d': (10, 0, 0), 'marteau': (10, 0, 0),
                    'bras_g': (-10, 0, -40), 'jambe_d': (-30, 0, 4), 'tibia_d': (40, 0, 0), 'jambe_g': (10, 0, -4), 'tibia_g': (20, 0, 0)})
    P(a, [(0, genou), (1.2, M(genou, {'torse': (-18, 0, 0)})), (2.0, debout), (2.7, leve), (3.0, abat, L), (3.15, M(abat, {'torse': (-26, 0, 0)}), L),
          (3.8, abat), (4.4, pose)], bones=ALL)
    body(a, [(0, {'bassin': (0, -14, 0)}), (1.2, {'bassin': (0, -13, 0)}), (2.0, {}), (2.7, {'bassin': (0, 1, 0)}), (3.0, {'bassin': (0, -5, 0)}, L),
             (3.8, {'bassin': (0, -4, 0)}), (4.4, low)])
    P(a, [(0, {'porte': (0, 0, 0)}), (1.0, {'porte': (0, -70, 0)}), (1.6, {'porte': (0, -80, 0)}), (2.0, {'porte': (0, 0, 0)}, L)], bones=['porte'])
    bellows(a, 1.0, 2, 0.35)
    beard(a, 0.8, 10)

    # --- marteau (1,4 s, frappe 0,7) : leve le marteau par-dessus l'epaule et l'abat devant lui
    a = m.anim('marteau', 1.4, 'once')
    arme = M(pose, {'torse': (14, 16, 0), 'tete': (6, -10, 0), 'bras_d': (170, 0, 20), 'avant_bras_d': (20, 0, 0), 'marteau': (-30, 0, 0),
                    'bras_g': (40, 0, -30)})
    frappe = M(pose, {'torse': (-34, -10, 0), 'tete': (-14, 6, 0), 'bras_d': (70, 0, 0), 'avant_bras_d': (10, 0, 0), 'marteau': (20, 0, 0),
                      'bras_g': (-10, 0, -30), 'jambe_d': (-34, 0, 4), 'tibia_d': (40, 0, 0), 'pied_d': (-6, 0, 0)})
    P(a, [(0, pose), (0.5, arme), (0.7, frappe, L), (0.8, M(frappe, {'torse': (-30, -10, 0)}), L), (1.1, frappe), (1.4, pose)], bones=ALL)
    body(a, [(0, low), (0.5, {'bassin': (0, 1, 0)}), (0.7, {'bassin': (0, -5, 0)}, L), (1.1, {'bassin': (0, -4, 0)}), (1.4, low)])
    beard(a, 0.5, 12)

    # --- tenailles (1,2 s, frappe 0,6) : arme les tenailles a droite et balaie en grand arc vers la gauche
    a = m.anim('tenailles', 1.2, 'once')
    arme = M(pose, {'torse': (0, -40, 0), 'tete': (0, 24, 0), 'bras_g': (80, 0, 40), 'avant_bras_g': (10, 0, 0), 'mors_h': (-14, 0, 0),
                    'mors_b': (14, 0, 0)})
    balaie = M(pose, {'torse': (-10, 44, 0), 'tete': (-4, -20, 0), 'bras_g': (80, 0, -70), 'avant_bras_g': (0, 0, 0), 'mors_h': (0, 0, 0),
                      'mors_b': (0, 0, 0), 'bras_d': (10, 0, 30)})
    P(a, [(0, pose), (0.45, arme), (0.6, balaie, L), (0.9, balaie), (1.2, pose)], bones=ALL)
    beard(a, 0.6, 12)

    # --- coulee (1,8 s, frappe 0,9) : se penche, ouvre la porte du foyer, le metal en fusion se deverse
    a = m.anim('coulee', 1.8, 'once')
    penche = M(pose, {'torse': (-36, 0, 0), 'tete': (14, 0, 0), 'bras_d': (-20, 0, 40), 'bras_g': (-20, 0, -40), 'avant_bras_d': (40, 0, 0),
                      'avant_bras_g': (40, 0, 0), 'jambe_d': (-30, 0, 6), 'tibia_d': (34, 0, 0), 'jambe_g': (-30, 0, -6), 'tibia_g': (34, 0, 0)})
    P(a, [(0, pose), (0.7, penche), (0.9, M(penche, {'torse': (-40, 0, 0)}), L), (1.5, penche), (1.8, pose)], bones=ALL)
    P(a, [(0, {'porte': (0, 0, 0)}), (0.7, {'porte': (0, 0, 0)}), (0.9, {'porte': (0, -100, 0)}, L), (1.5, {'porte': (0, -95, 0)}),
          (1.8, {'porte': (0, 0, 0)})], bones=['porte'])
    body(a, [(0, low), (0.9, {'bassin': (0, -4, 0)}), (1.5, {'bassin': (0, -4, 0)}), (1.8, low)])
    bellows(a, 0.6, 3, 0.35)

    # --- etincelles (1,2 s, frappe 0,6) : tend le lingot et le frappe du plat du marteau : gerbe de rivets
    a = m.anim('etincelles', 1.2, 'once')
    tend = M(pose, {'torse': (-8, 20, 0), 'tete': (-6, -10, 0), 'bras_g': (80, 0, 10), 'avant_bras_g': (10, 0, 0), 'bras_d': (120, 0, -10),
                    'avant_bras_d': (40, 0, 0), 'marteau': (-40, 0, 0)})
    tape = M(tend, {'bras_d': (60, 0, -30), 'avant_bras_d': (30, 0, 0), 'marteau': (10, 0, 0), 'torse': (-14, 26, 0)})
    P(a, [(0, pose), (0.45, tend), (0.6, tape, L), (0.75, M(tape, {'bras_d': (80, 0, -30)}), L), (0.9, tape), (1.2, pose)], bones=ALL)
    beard(a, 0.5, 8)

    # --- soufflet (1,6 s, frappe 0,8) : se gonfle, bras ecartes ; les soufflets ecrasent : onde de chaleur
    a = m.anim('soufflet', 1.6, 'once')
    gonfle = M(pose, {'torse': (14, 0, 0), 'tete': (16, 0, 0), 'bras_d': (40, 0, 60), 'bras_g': (40, 0, -60), 'avant_bras_d': (10, 0, 0),
                      'avant_bras_g': (10, 0, 0)})
    souffle = M(pose, {'torse': (-20, 0, 0), 'tete': (-6, 0, 0), 'bras_d': (20, 0, 30), 'bras_g': (20, 0, -30)})
    P(a, [(0, pose), (0.6, gonfle), (0.8, souffle, L), (1.2, souffle), (1.6, pose)], bones=ALL)
    P(a, [(0, {k: SC(1) for k in SOUFFLETS}), (0.6, {k: SC(1.25) for k in SOUFFLETS}), (0.8, {k: SC(0.6) for k in SOUFFLETS}, L),
          (1.2, {k: SC(0.7) for k in SOUFFLETS}), (1.6, {k: SC(1) for k in SOUFFLETS})], 'scale', bones=SOUFFLETS)
    P(a, [(0, {'cheminee': SC(1)}), (0.8, {'cheminee': SC(1.15)}, L), (1.1, {'cheminee': SC(1)})], 'scale', bones=['cheminee'])

    # --- enclumes (1,8 s, frappe 0,9) : brandit le marteau vers la voute et appelle les enclumes
    a = m.anim('enclumes', 1.8, 'once')
    brandit = M(pose, {'torse': (20, 0, 0), 'tete': (30, 0, 0), 'bras_d': (180, 0, -10), 'avant_bras_d': (0, 0, 0), 'marteau': (-90, 0, 0),
                       'bras_g': (60, 0, -50)})
    P(a, [(0, pose), (0.7, brandit), (0.9, M(brandit, {'torse': (24, 0, 0)}), L)] +
      [(0.9 + 0.1 * k, M(brandit, {'bras_d': (180, 0, -10 + (6 if k % 2 else -6))}), L) for k in range(1, 6)] + [(1.5, brandit), (1.8, pose)],
      bones=ALL)
    body(a, [(0, low), (0.7, {'bassin': (0, 2, 0)}), (1.5, {'bassin': (0, 2, 0)}), (1.8, low)])

    # --- fournaise (2,6 s, frappe 1,3) : s'agenouille et frappe trois fois le sol a deux mains (marteau et poing)
    a = m.anim('fournaise', 2.6, 'once')
    haut = M(pose, {'torse': (10, 0, 0), 'tete': (10, 0, 0), 'bras_d': (175, 0, 10), 'bras_g': (175, 0, -10), 'avant_bras_d': (10, 0, 0),
                    'avant_bras_g': (10, 0, 0), 'marteau': (-20, 0, 0), 'jambe_d': (-60, 0, 6), 'tibia_d': (80, 0, 0), 'jambe_g': (-10, 0, -6),
                    'tibia_g': (90, 0, 0)})
    bas = M(haut, {'torse': (-50, 0, 0), 'tete': (-20, 0, 0), 'bras_d': (40, 0, 10), 'bras_g': (40, 0, -10), 'marteau': (30, 0, 0)})
    fr = [(0, pose), (0.9, haut)]
    for k in range(3):
        t0 = 1.3 + 0.4 * k
        fr += [(t0, bas, L), (t0 + 0.2, M(haut, {'torse': (-10, 0, 0)}))]
    fr += [(2.3, bas), (2.6, pose)]
    P(a, fr, bones=ALL)
    body(a, [(0, low), (0.9, {'bassin': (0, -10, 0)}), (2.3, {'bassin': (0, -10, 0)}), (2.6, low)])
    P(a, [(0, {'porte': (0, 0, 0)}), (1.2, {'porte': (0, -60, 0)}), (2.3, {'porte': (0, -60, 0)}), (2.6, {'porte': (0, 0, 0)})], bones=['porte'])
    beard(a, 0.4, 14)

    # --- forge (2,6 s, frappe 1,2) : plante le marteau devant lui, bras leves ; le foyer flamboie, les soufflets s'emballent
    a = m.anim('forge', 2.6, 'once')
    appel = M(pose, {'torse': (16, 0, 0), 'tete': (24, 0, 0), 'bras_d': (150, 0, 40), 'bras_g': (150, 0, -40), 'avant_bras_d': (20, 0, 0),
                     'avant_bras_g': (20, 0, 0), 'marteau': (-60, 0, 0)})
    P(a, [(0, pose), (0.9, appel), (1.2, M(appel, {'torse': (20, 0, 0)}), L), (2.6, appel)], bones=ALL)
    P(a, [(0, {'porte': (0, 0, 0)}), (1.0, {'porte': (0, -100, 0)}), (2.6, {'porte': (0, -100, 0)})], bones=['porte'])
    bellows(a, 2.6, 6, 0.4)

    # --- foyer (1,8 s) : pendant la forge, se cambre bras ecartes et ouvre grand la porte du foyer (le seul moment ou on peut
    #     le frapper), les soufflets s'emballent, puis la porte claque
    a = m.anim('foyer', 1.8, 'once')
    offre = M(pose, {'torse': (14, 0, 0), 'tete': (20, 0, 0), 'bras_d': (30, 0, 70), 'bras_g': (30, 0, -70), 'avant_bras_d': (30, 0, 0),
                     'avant_bras_g': (30, 0, 0), 'marteau': (-30, 0, 0)})
    P(a, [(0, pose), (0.3, offre), (1.45, M(offre, {'torse': (12, 0, 0)})), (1.65, M(pose, {'torse': (-10, 0, 0)}), L), (1.8, pose)], bones=ALL)
    P(a, [(0, {'porte': (0, 0, 0)}), (0.25, {'porte': (0, -105, 0)}, L), (1.5, {'porte': (0, -100, 0)}), (1.62, {'porte': (0, 0, 0)}, L),
          (1.8, {'porte': (0, 0, 0)})], bones=['porte'])
    bellows(a, 1.8, 6, 0.3)

    # --- degats (0,5 s) : encaisse, recule d'un pas, la tete part en arriere
    a = m.anim('degats', 0.5, 'once')
    choc = M(pose, {'torse': (10, 8, 0), 'tete': (16, -10, 4), 'bras_d': (10, 0, 16), 'bras_g': (10, 0, -16)})
    P(a, [(0, pose), (0.08, choc, L), (0.25, M(choc, {'torse': (-2, -4, 0)})), (0.5, pose)], bones=ALL)

    # --- mort (3,6 s, figee) : le foyer flambe une derniere fois, il tombe a genoux puis s'ecroule en avant sur son marteau
    a = m.anim('mort', 3.6, 'hold')
    genou = M(pose, {'torse': (-20, 0, 0), 'tete': (-10, 0, 0), 'bras_d': (30, 0, 20), 'bras_g': (30, 0, -20), 'jambe_d': (-80, 0, 6),
                     'tibia_d': (100, 0, 0), 'pied_d': (-20, 0, 0), 'jambe_g': (-80, 0, -6), 'tibia_g': (100, 0, 0), 'pied_g': (-20, 0, 0)})
    tombe = M(genou, {'torse': (-70, 0, -6), 'tete': (-30, 10, 0), 'bras_d': (100, 0, 30), 'bras_g': (90, 0, -40), 'avant_bras_d': (0, 0, 0)})
    P(a, [(0, pose), (0.5, M(pose, {'torse': (20, 0, 0), 'tete': (30, 0, 0), 'bras_d': (40, 0, 40), 'bras_g': (40, 0, -40)})),
          (1.3, genou, L), (1.45, M(genou, {'torse': (-16, 0, 0)}), L), (2.2, M(genou, {'torse': (-26, 0, 0)})), (2.7, tombe, L),
          (2.85, M(tombe, {'torse': (-64, 0, -6)}), L), (3.6, tombe)], bones=ALL)
    body(a, [(0, low), (1.3, {'bassin': (0, -13, 0)}, L), (2.7, {'bassin': (0, -15, 0)}), (3.6, {'bassin': (0, -15, 0)})])
    P(a, [(0, {'porte': (0, 0, 0)}), (0.5, {'porte': (0, -80, 0)}), (2.7, {'porte': (0, -30, 0)}), (3.6, {'porte': (0, -20, 0)})], bones=['porte'])
    P(a, [(0, {k: SC(1) for k in SOUFFLETS}), (1.3, {k: SC(0.6) for k in SOUFFLETS}), (3.6, {k: SC(0.6) for k in SOUFFLETS})], 'scale',
      bones=SOUFFLETS)
