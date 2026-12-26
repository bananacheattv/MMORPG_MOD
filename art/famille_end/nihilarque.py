# -*- coding: utf-8 -*-
"""Nihilarque, l'Archonte du Neant : boss FINAL de la famille de l'End (souverain du Dracith, du Necrith, du Golith, du
Javelith et du Fendith). Colosse cosmique d'une dizaine de blocs : pas de jambes, le bas du corps se defait en un
tourbillon de neant autour duquel orbitent des debris d'obsidienne ; cuirasse de purpur et d'or dont les deux plastrons
s'ouvrent comme des portes sur le COEUR DU NEANT (le point faible) ; QUATRE bras : la paire haute manie une immense glaive
a double lame, la paire basse modele les orbes ; heaume cornu au masque de vide et aux trois yeux, couronne d'eclats
flottants, grand halo d'eclipse a rayons qui tourne dans son dos, cape etoilee dechiquetee. Dans sa derniere forme, des
ailes de cristal se deploient (cachees par le rendu tant que la forme n'est pas atteinte).

Attaques : fauchage, orbes, failles, pics, appel, singularite, rayon (rayon de neant du troisieme oeil), meteores (pluie
d'etoiles), ultime (effondrement stellaire). Mecaniques : egide (il s'eleve, invulnerable, nourri par des cristaux
d'ancrage), effondrement (les ancres brisees, il s'ecrase et ouvre sa cuirasse : le coeur est expose), releve,
transformation (derniere forme)."""
import math

import entity_kit as ek
from entity_kit import stamp, tatter
from style import (C, P_OBSI, P_VIDE, P_CHORUS, OBSI, OBSI_FENDUE, OBSI_SOMBRE, PURPUR, PURPUR_SOMBRE, CHORUS, VIDE, OR, CREUX,
                   void_tip, void_veins, crystal, gold_trim, rune_band, plates, stars)

KEY = 'nihilarque'
TITLE = "Nihilarque, l'Archonte du Néant"
CLS = 'Nihilarque'
ENTITY_CLASS = 'NihilarqueEntity'
VISIBLE_BOX = (4, 10, 0)
VIEW_SCALE = 2.0
SHEET_SCALE = 1.15
GIF_SCALE = 1.3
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
    'rayon': (1, "Le troisième œil lance un rayon de néant", 'The third eye fires a void beam'),
    'meteores': (1, 'Des étoiles tombent du ciel', 'Stars fall from the sky'),
    'impact_etoile': (2, "Une étoile s'écrase", 'A star crashes down'),
    'egide': (1, "Une égide de néant l'enveloppe", 'A void aegis surrounds it'),
    'egide_coup': (2, "L'égide absorbe le coup", 'The aegis absorbs the blow'),
    'ancre': (1, "Un cristal d'ancrage s'élève", 'An anchor crystal rises'),
    'ancre_brisee': (1, "Un cristal d'ancrage se brise", 'An anchor crystal shatters'),
    'effondrement': (1, "L'Archonte s'effondre, le cœur à nu", 'The Archon collapses, heart exposed'),
    'coeur': (2, 'Le cœur du Néant est touché', 'The Void heart is struck'),
    'cataclysme': (1, 'Le cataclysme déferle', 'The cataclysm unleashes'),
    'transformation': (1, "L'Archonte révèle sa forme ultime", 'The Archon reveals its final form'),
    'ultime': (1, "L'effondrement stellaire s'abat", 'The stellar collapse strikes'),
    'flottement': (2, "Le tourbillon de l'Archonte gronde", "The Archon's vortex rumbles"),
    'cri': (2, "L'Archonte gronde de douleur", 'The Archon growls in pain'),
    'mort': (1, "L'Archonte du Néant se disloque", 'The Void Archon breaks apart'),
    'ambiance': (2, "L'Archonte murmure dans le vide", 'The Archon whispers into the void'),
}
FRAPPES = {'eveil': 2.0, 'fauchage': 0.8, 'orbes': 0.9, 'failles': 1.0, 'pics': 0.85, 'appel': 1.3, 'singularite': 2.2, 'rayon': 1.0,
           'meteores': 1.2, 'egide': 1.0, 'effondrement': 1.0, 'releve': 1.4, 'transformation': 2.4, 'ultime': 2.6}

UP_ARMS = ['bras_droit', 'avant_bras_droit', 'main_droite', 'bras_gauche', 'avant_bras_gauche', 'main_gauche']
LOW_ARMS = ['bras_bas_droit', 'avant_bras_bas_droit', 'main_bas_droite', 'bras_bas_gauche', 'avant_bras_bas_gauche', 'main_bas_gauche']
CAPE = ['cape_droite', 'cape_milieu', 'cape_gauche', 'pan_avant', 'pan_arriere']
TAIL = ['tourbillon', 'tourbillon_1', 'tourbillon_2', 'tourbillon_3', 'tourbillon_4']
DEBRIS = [f'debris_{k}' for k in range(6)]
DEBRIS_AT = [(22 * math.cos(2 * math.pi * k / 6 + 0.4), 14 + 4 * (k % 3), 22 * math.sin(2 * math.pi * k / 6 + 0.4)) for k in range(6)]

# masque de vide : deux yeux en fente, troisieme oeil vertical au front, grille de bouche
MASQUE = stamp(['................',
                '.......aa.......',
                '......aGGa......',
                '......gGGg......',
                '.......aa.......',
                '................',
                '..aggGG..GGgga..',
                '...aagG..Gaa....',
                '................',
                '................',
                '...k.k.k.k.k.k..',
                '...k.k.k.k.k.k..'], C, glow='Gga', ay='t', dy=1)
SCEAU = stamp(['...G...', '..gAg..', '.gAKAg.', 'GAKGKAG', '.gAKAg.', '..gAg..', '...G...'], C, glow='GgA', ay='c')


def cavity(f):
    """Fond de la cavite du coeur : vide profond constelle, cercles de runes lumineux autour du coeur."""
    if f.name != 'north':
        return
    for y in range(f.h):
        for x in range(f.w):
            f.px(x, y, (6, 4, 10))
            if f.rng.random() < 0.05:
                f.px(x, y, P_VIDE[5] if f.rng.random() < 0.4 else P_CHORUS[3], glow=True)
    cx, cy = f.w / 2, f.h / 2 - 0.5
    for r in (9.5, 12.5):
        for k in range(64):
            a = 2 * math.pi * k / 64
            if k % 4 == 3:
                continue
            f.px(cx + r * math.cos(a), cy + r * math.sin(a), P_VIDE[3], glow=True)


def ribs(f):
    """Cotes d'obsidienne du ventre : bandes horizontales sombres et fissures de neant entre elles."""
    if not f.side:
        return
    for y in range(1, f.h, 3):
        for x in range(f.w):
            f.px(x, y, P_OBSI[0])
            if (x * 5 + y) % 9 == 0:
                f.px(x, y, P_VIDE[3], glow=True)


def plastron_front(side):
    """Face avant d'un plastron : liseres d'or, moitie du grand sceau du neant le long du bord interieur."""
    def d(f):
        if f.name != 'north':
            return
        for x in range(f.w):
            f.px(x, 0, (246, 228, 138))
            f.px(x, 1, (184, 149, 46))
            f.px(x, f.h - 1, (94, 71, 24))
        inner = f.w - 1 if side == 'droit' else 0          # colonne 0 = cote droit de la creature
        for y in range(f.h):
            f.px(inner, y, P_VIDE[4], glow=True)
        cy = f.h // 2
        for k in range(9):
            for dy in (-k, k):
                x = inner - (9 - k) if side == 'droit' else inner + (9 - k)
                f.px(x, cy + dy, P_VIDE[3] if k % 2 else P_VIDE[4], glow=True)
    return d


def build():
    m = ek.Model(KEY, TITLE)
    m.bone('racine', (0, 0, 0))
    co = m.bone('corps', (0, 56, 0), 'racine')
    # ---- tourbillon de neant (le bas du corps) : cinq anneaux qui se tordent et retrecissent jusqu'a une pointe
    tb = m.bone('tourbillon', (0, 46, 0), co)
    m.cube(tb, 'tourbillon_c', (-15, 36, -12), (30, 10, 24), OBSI_FENDUE, deco={'sides': [rune_band]})
    t1 = m.bone('tourbillon_1', (0, 37, 0), tb)
    m.cube(t1, 'tourbillon_1_c', (-11, 27, -9), (22, 10, 18), OBSI)
    t2 = m.bone('tourbillon_2', (0, 28, 0), t1)
    m.cube(t2, 'tourbillon_2_c', (-7, 18, -6), (14, 10, 12), OBSI_FENDUE)
    t3 = m.bone('tourbillon_3', (0, 19, 0), t2)
    m.cube(t3, 'tourbillon_3_c', (-4, 10, -4), (8, 9, 8), VIDE, deco={'*': [void_tip]})
    t4 = m.bone('tourbillon_4', (0, 11, 0), t3)
    m.cube(t4, 'tourbillon_4_c', (-2, 3, -2), (4, 8, 4), VIDE, deco={'*': [void_tip]})
    for k, (x, y, z) in enumerate(DEBRIS_AT):
        b = m.bone(f'debris_{k}', (x, y, z), co)
        s = (6, 5, 5) if k % 2 == 0 else (4, 6, 4)
        m.cube(b, f'debris_{k}_c', (x - s[0] / 2, y - s[1] / 2, z - s[2] / 2), s, OBSI_FENDUE if k % 2 == 0 else CHORUS,
               deco={'sides': [crystal]} if k % 2 else {}, share=f'debris_{k % 2}')
    # ---- bassin, ceinture, pans
    m.cube(co, 'bassin', (-18, 44, -12), (36, 12, 24), PURPUR_SOMBRE, deco={'sides': [rune_band]})
    m.cube(co, 'ceinture', (-19, 52, -13), (38, 3, 26), OR, deco={'sides': [gold_trim]})
    m.cube(co, 'ceinture_sceau', (-3.5, 49, -14), (7, 7, 1), VIDE, deco={'north': [SCEAU]})
    pa = m.bone('pan_avant', (0, 46, -12.5), co)
    m.cube(pa, 'pan_avant_c', (-10, 20, -13), (20, 26, 1), PURPUR, deco={'*': [tatter(6, 1.3)], 'sides': [plates]})
    pr = m.bone('pan_arriere', (0, 50, 12.5), co)
    m.cube(pr, 'pan_arriere_c', (-14, 14, 12), (28, 36, 1), OBSI_SOMBRE, deco={'*': [tatter(7, 2.2), stars(0.05)]})
    # ---- torse : ventre a cotes, dos de cuirasse, cavite du coeur, plastrons qui s'ouvrent
    to = m.bone('torse', (0, 56, 0), co)
    m.cube(to, 'ventre', (-14, 55, -10), (28, 13, 20), OBSI_FENDUE, deco={'sides': [ribs]})
    m.cube(to, 'cuirasse_dos', (-25, 68, -6), (50, 30, 21), PURPUR, deco={'sides': [plates], 'north': [cavity]})
    m.cube(to, 'cadre_droit', (22, 68, -10), (3, 30, 4), OR, share='cadre')
    m.cube(to, 'cadre_gauche', (-25, 68, -10), (3, 30, 4), OR, share='cadre')
    m.cube(to, 'cadre_haut', (-22, 94, -10), (44, 4, 4), OR, deco={'sides': [gold_trim]})
    m.cube(to, 'cadre_bas', (-22, 68, -10), (44, 3, 4), OR)
    cr = m.bone('coeur', (0, 82, -8), to)
    m.cube(cr, 'coeur_gemme', (-5, 77, -10), (10, 10, 4), VIDE, deco={'*': [void_tip]})
    m.cube(cr, 'coeur_noyau', (-2, 80, -11), (4, 4, 1), VIDE)
    for side, sx in (('droit', 1), ('gauche', -1)):
        pl = m.bone(f'plastron_{side}', (25 * sx, 83, -10), to)
        m.cube(pl, f'plastron_{side}_c', (0 if sx > 0 else -25, 68, -14), (25, 30, 4), PURPUR, deco={'sides': [plates], 'north': [plastron_front(side)]})
    m.cube(to, 'col', (-15, 98, -11), (30, 6, 22), OBSI, deco={'sides': [rune_band]})
    # ---- epaulieres colossales herissees de cristaux
    for side, sx in (('droite', 1), ('gauche', -1)):
        ep = m.bone(f'epauliere_{side}', (31 * sx, 100, 0), to)
        m.cube(ep, f'epauliere_{side}_c', (31 * sx - 11, 93, -15), (22, 13, 30), OBSI, deco={'sides': [rune_band], 'up': [plates]}, share='epauliere',
               mirror=sx < 0)
        m.cube(ep, f'epauliere_{side}_bord', (31 * sx - 11.5, 92, -15.5), (23, 2, 31), OR, deco={'sides': [gold_trim]}, share='epauliere_bord')
        for k, (dx, dz, h, rz, rx) in enumerate(((3, -7, 26, 12, -8), (8, 2, 20, 32, 4), (0, 9, 15, 6, 16))):
            cb = m.bone(f'cristal_{side}_{k}', (31 * sx + dx * sx, 106, dz), ep, rot=(rx, 0, -rz * sx))
            m.cube(cb, f'cristal_{side}_{k}_c', (31 * sx + dx * sx - 2.5, 106, dz - 2.5), (5, h, 5), CHORUS, deco={'sides': [crystal], 'up': [void_tip]},
                   share=f'cristal_{k}')
    # ---- tete : heaume cornu, masque de vide aux trois yeux, machoire, cornes, couronne d'eclats flottants
    te = m.bone('tete', (0, 104, -2), to)
    m.cube(te, 'heaume', (-11, 104, -13), (22, 22, 22), OBSI, deco={'sides': [rune_band]})
    m.cube(te, 'masque', (-8, 109, -14), (16, 14, 1), CREUX, deco={'north': [MASQUE]})
    m.cube(te, 'visiere', (-12, 123, -15), (24, 4, 4), OBSI_FENDUE)
    m.cube(te, 'crete', (-2, 126, -13), (4, 4, 24), OR, deco={'sides': [gold_trim]})
    mc = m.bone('machoire', (0, 108, -6), te)
    m.cube(mc, 'machoire_c', (-8, 102, -15), (16, 7, 12), OBSI_SOMBRE, deco={'north': [stamp(['.k.k.k.k.k.k.k.k'], C)]})
    for side, sx in (('droite', 1), ('gauche', -1)):
        c0 = m.bone(f'corne_{side}_0', (10 * sx, 118, 0), te, rot=(20, 0, -62 * sx))
        m.cube(c0, f'corne_{side}_0_c', (10 * sx - 3.5, 118, -3.5), (7, 14, 7), OBSI, deco={'sides': [rune_band]}, share='corne_0')
        c1 = m.bone(f'corne_{side}_1', (10 * sx, 131, 0), c0, rot=(10, 0, 40 * sx))
        m.cube(c1, f'corne_{side}_1_c', (10 * sx - 2.5, 131, -2.5), (5, 13, 5), OBSI, deco={'sides': [gold_trim]}, share='corne_1')
        c2 = m.bone(f'corne_{side}_2', (10 * sx, 143, 0), c1, rot=(-20, 0, 28 * sx))
        m.cube(c2, f'corne_{side}_2_c', (10 * sx - 1.5, 143, -1.5), (3, 12, 3), CHORUS, deco={'sides': [crystal], 'up': [void_tip]}, share='corne_2')
    cn = m.bone('couronne', (0, 134, -2), te)
    for k in range(7):
        a = math.pi * (0.1 + 0.8 * k / 6)
        x, z = round(13 * math.cos(a)), round(-2 - 9 * math.sin(a))
        h = 7 + 4 * (3 - abs(k - 3))
        p = m.bone(f'eclat_couronne_{k}', (x, 131, z), cn, rot=(-10, 0, -(x * 1.6)))
        m.cube(p, f'eclat_couronne_{k}_c', (x - 1, 131, z - 1), (2, h, 2), CHORUS, deco={'sides': [crystal], 'up': [void_tip]}, share=f'eclat_couronne_{h}')
    # ---- halo d'eclipse dans le dos : anneau d'or et de neant, rayons, anneau interieur
    ha = m.bone('halo', (0, 126, 30), to)
    for k in range(24):
        a = 2 * math.pi * k / 24
        x, y = round(40 * math.cos(a)), round(126 + 40 * math.sin(a))
        if k % 2:
            m.cube(ha, f'halo_{k}', (x - 4, y - 4, 29), (8, 8, 3), VIDE, deco={'*': [void_tip]}, share='halo_v')
        else:
            m.cube(ha, f'halo_{k}', (x - 4.5, y - 4.5, 29), (9, 9, 3), OR, deco={'sides': [gold_trim]}, share='halo_o')
    for k in range(8):
        a = 2 * math.pi * k / 8 + math.pi / 8
        x, y = round(48 * math.cos(a)), round(126 + 48 * math.sin(a))
        r = m.bone(f'rayon_halo_{k}', (x, y, 30), ha, rot=(0, 0, math.degrees(a) - 90))
        m.cube(r, f'rayon_halo_{k}_c', (x - 2, y - 4, 29), (4, 18, 3), CHORUS, deco={'sides': [crystal], 'up': [void_tip]}, share='rayon_halo')
    hi = m.bone('halo_interieur', (0, 126, 32), to)
    for k in range(16):
        a = 2 * math.pi * k / 16
        x, y = round(29 * math.cos(a)), round(126 + 29 * math.sin(a))
        m.cube(hi, f'halo_interieur_{k}', (x - 2, y - 2, 31), (4, 4, 2), CHORUS, deco={'*': [void_tip]}, share='halo_i')
    # ---- cape etoilee en trois lés
    for nom, x0, w, top, h, seed in (('cape_droite', 8, 18, 100, 62, 3.1), ('cape_milieu', -9, 18, 100, 72, 4.4), ('cape_gauche', -26, 18, 100, 62, 5.7)):
        cb = m.bone(nom, (x0 + w / 2, top, 16), to)
        m.cube(cb, nom + '_c', (x0, top - h, 15.5), (w, h, 1), OBSI_SOMBRE, deco={'*': [tatter(8, seed, holes=0.04), stars(0.06)]})
    # ---- ailes de cristal (derniere forme ; le rendu les cache avant)
    al = m.bone('ailes', (0, 96, 16), to)
    for side, sx in (('droite', 1), ('gauche', -1)):
        aw = m.bone(f'aile_{side}', (14 * sx, 96, 18), al, rot=(-12, 18 * sx, 0))
        for k in range(5):
            h = 34 + 7 * k if k < 3 else 48 - 6 * (k - 3)
            pb = m.bone(f'plume_{side}_{k}', (14 * sx, 96, 18), aw, rot=(0, 0, -(28 + 17 * k) * sx))
            m.cube(pb, f'plume_{side}_{k}_c', (14 * sx - 2, 96, 17), (4, h, 3), CHORUS, deco={'sides': [crystal, void_veins(3)], 'up': [void_tip]},
                   share=f'plume_{h}')
    # ---- bras hauts : epaule, gantelet, main griffue ; la glaive a double lame dans la droite
    for side, sx in (('droit', 1), ('gauche', -1)):
        fem = 'droite' if sx > 0 else 'gauche'
        b = m.bone(f'bras_{side}', (32 * sx, 96, 0), to)
        m.cube(b, f'bras_{side}_c', (32 * sx - 6, 72, -6), (12, 24, 12), PURPUR_SOMBRE, deco={'sides': [plates]}, share='bras_haut', mirror=sx < 0)
        ab = m.bone(f'avant_bras_{side}', (32 * sx, 72, 0), b)
        m.cube(ab, f'avant_bras_{side}_c', (32 * sx - 7, 48, -7), (14, 24, 14), OBSI, deco={'sides': [rune_band]}, share='gantelet', mirror=sx < 0)
        m.cube(ab, f'avant_bras_{side}_garde', (32 * sx - 7.5, 66, -7.5), (15, 3, 15), OR, deco={'sides': [gold_trim]}, share='gantelet_or')
        m.cube(ab, f'avant_bras_{side}_aileron', (32 * sx + (7 if sx > 0 else -10), 50, -2), (3, 16, 4), CHORUS, deco={'sides': [crystal]}, share='aileron')
        mn = m.bone(f'main_{fem}', (32 * sx, 48, 0), ab)
        m.cube(mn, f'main_{fem}_c', (32 * sx - 6, 38, -6), (12, 10, 12), OBSI_SOMBRE, share='main')
        for k, dx in enumerate((-4.5, -1.5, 1.5, 4.5)):
            m.cube(mn, f'main_{fem}_griffe_{k}', (32 * sx + dx - 1, 32, -6.5), (2, 6, 2), CHORUS, deco={'*': [void_tip]}, share='griffe')
    gl = m.bone('glaive', (32, 43, 0), 'main_droite')
    m.cube(gl, 'glaive_hampe', (31, 42, -70), (2, 2, 130), OBSI_SOMBRE, deco={'sides': [rune_band]})
    m.cube(gl, 'glaive_garde', (28, 40, -74), (8, 6, 4), OR, deco={'sides': [gold_trim]})
    m.cube(gl, 'glaive_gemme', (30, 41, -75), (4, 4, 1), VIDE)
    m.cube(gl, 'glaive_lame', (31, 38, -98), (2, 10, 24), OBSI, deco={'sides': [rune_band]})
    m.cube(gl, 'glaive_fil', (31, 35, -96), (2, 3, 22), VIDE)
    m.cube(gl, 'glaive_crochet', (31, 48, -88), (2, 8, 10), OBSI_FENDUE)
    m.cube(gl, 'glaive_pointe', (31, 37, -106), (2, 8, 8), VIDE, deco={'*': [void_tip]})
    m.cube(gl, 'glaive_garde_2', (28, 40, 58), (8, 6, 3), OR, share='garde_2')
    m.cube(gl, 'glaive_lame_2', (31, 39, 61), (2, 8, 20), OBSI, deco={'sides': [rune_band]})
    m.cube(gl, 'glaive_fil_2', (31, 36, 63), (2, 3, 18), VIDE)
    m.cube(gl, 'glaive_pointe_2', (31, 38, 81), (2, 6, 6), VIDE, deco={'*': [void_tip]})
    # ---- bras bas : plus fins, ils modelent les orbes de neant
    for side, sx in (('droit', 1), ('gauche', -1)):
        fem = 'droite' if sx > 0 else 'gauche'
        b = m.bone(f'bras_bas_{side}', (22 * sx, 64, -2), to)
        m.cube(b, f'bras_bas_{side}_c', (22 * sx - 4, 48, -6), (8, 16, 8), PURPUR_SOMBRE, deco={'sides': [plates]}, share='bras_bas', mirror=sx < 0)
        ab = m.bone(f'avant_bras_bas_{side}', (22 * sx, 48, -2), b)
        m.cube(ab, f'avant_bras_bas_{side}_c', (22 * sx - 4.5, 33, -6.5), (9, 15, 9), OBSI, deco={'sides': [rune_band]}, share='gantelet_bas', mirror=sx < 0)
        m.cube(ab, f'avant_bras_bas_{side}_garde', (22 * sx - 5, 44, -7), (10, 2, 10), OR, share='gantelet_bas_or')
        mn = m.bone(f'main_bas_{fem}', (22 * sx, 33, -2), ab)
        m.cube(mn, f'main_bas_{fem}_c', (22 * sx - 4, 26, -6), (8, 7, 8), OBSI_SOMBRE, share='main_bas')
        for k, dx in enumerate((-3, 0, 3)):
            m.cube(mn, f'main_bas_{fem}_griffe_{k}', (22 * sx + dx - 0.5, 22, -6.5), (1, 4, 1), CHORUS, deco={'*': [void_tip]}, share='griffe_bas')
        ob = m.bone(f'orbe_{fem}', (22 * sx, 17, -4), mn)
        m.cube(ob, f'orbe_{fem}_c', (22 * sx - 4, 13, -8), (8, 8, 8), VIDE, deco={'*': [void_tip]}, share='orbe')
    return m


COLORS = {'racine': 0, 'corps': 1, 'torse': 1, 'coeur': 5, 'tete': 2, 'couronne': 3, 'halo': 5, 'halo_interieur': 5, 'glaive': 3, 'ailes': 4,
          'tourbillon': 6, 'orbe_droite': 5, 'orbe_gauche': 5}


def animations(m):
    M, SC = ek.M, ek.SC
    L = 'linear'
    DOS = ('corps', 'torse', 'tete')
    BODY = UP_ARMS + LOW_ARMS + ['corps', 'torse', 'tete', 'machoire', 'glaive', 'plastron_droit', 'plastron_gauche']

    def P(a, frames, channel='rotation', interp=None, bones=None):
        if channel == 'rotation':
            frames = [(f[0], {k: ((-v[0], v[1], v[2]) if k in DOS else v) for k, v in f[1].items()}) + tuple(f[2:]) for f in frames]
        return ek.key_poses(a, frames, channel, interp, bones)

    hidden = {'orbe_droite': SC(0.001), 'orbe_gauche': SC(0.001)}

    def orbs(a, T, keys=None):
        P(a, keys or [(0, hidden), (T, hidden)], 'scale', bones=['orbe_droite', 'orbe_gauche'])

    def halo(a, T, turns=0.5):
        n = 8
        P(a, [(T * i / n, {'halo': (0, 0, 360.0 * turns * i / n), 'halo_interieur': (0, 0, -540.0 * turns * i / n)}, L) for i in range(n + 1)],
          bones=['halo', 'halo_interieur'])

    def tail(a, T, turns=1.0, sway=6.0, tilt=None):
        """Le tourbillon tourne sur lui-meme (chaque anneau plus vite que le precedent) et ondule."""
        n = 8
        for k, b in enumerate(TAIL):
            frames = []
            for i in range(n + 1):
                t = T * i / n
                tx = (tilt(t) if tilt else 0.0) * (1 if k == 0 else 0.35)
                frames.append((t, {b: (tx + sway * math.sin(2 * math.pi * i / n + k * 0.9), 360.0 * turns * (0.35 + 0.18 * k) * i / n,
                                       sway * 0.6 * math.cos(2 * math.pi * i / n + k * 0.9))}, L))
            P(a, frames, bones=[b])

    def debris(a, T, turns=0.5, r_scale=None, lift=None):
        for k, (x0, y0, z0) in enumerate(DEBRIS_AT):
            a0 = math.atan2(z0, x0)
            pos, rot = [], []
            for i in range(9):
                t = T * i / 8
                rs = r_scale(t) if r_scale else 1.0
                ang = a0 + 2 * math.pi * turns * i / 8
                dy = (lift(t) if lift else 0.0) + 3 * math.sin(2 * math.pi * i / 8 * 2 + k)
                pos.append((t, {f'debris_{k}': (22 * rs * math.cos(ang) - x0, dy, 22 * rs * math.sin(ang) - z0)}, 'catmullrom'))
                rot.append((t, {f'debris_{k}': (30 * math.sin(i + k), -math.degrees(ang - a0), 25 * math.cos(i))}, 'catmullrom'))
            P(a, pos, 'position', bones=[f'debris_{k}'])
            P(a, rot, bones=[f'debris_{k}'])

    def heart(a, T, beats):
        P(a, [(t, {'coeur': SC(v)}) for t, v in beats] + [(T, {'coeur': SC(1)})], 'scale', bones=['coeur'])

    def bob(a, T, amp=2.5, base=0.0):
        P(a, [(T * i / 8, {'corps': (0, base + amp * math.sin(2 * math.pi * i / 8), 0)}, 'catmullrom') for i in range(9)], 'position', bones=['corps'])

    CAPE_BASE = {'cape_droite': (-8, 0, 4), 'cape_milieu': (-6, 0, 0), 'cape_gauche': (-8, 0, -4), 'pan_avant': (4, 0, 0), 'pan_arriere': (-6, 0, 0)}

    def cape(a, T, amp=(6, 7, 6, 4, 5), base=None):
        ek.sway(a, CAPE, T, amp, axis=0, phase_step=0.22, base=base or CAPE_BASE)

    def crown(a, T, keys=None):
        P(a, keys or [(0, {'couronne': (0, 0, 0)}), (T, {'couronne': (0, 0, 0)})], 'position', bones=['couronne'])

    def ambient(a, T, halo_turns=0.5, tail_turns=1.0, debris_turns=0.5, capeamp=None, capebase=None, tilt=None):
        halo(a, T, halo_turns)
        tail(a, T, tail_turns, tilt=tilt)
        debris(a, T, debris_turns)
        cape(a, T, capeamp or (6, 7, 6, 4, 5), capebase)

    # garde : glaive debout dans la main haute droite, main haute gauche ouverte en avant, bras bas prets, buste fier
    garde = {'bras_droit': (18, 0, 14), 'avant_bras_droit': (72, 0, 0), 'glaive': (4, 0, 0),
             'bras_gauche': (14, 0, -16), 'avant_bras_gauche': (40, 0, 0), 'main_gauche': (10, 0, 0),
             'bras_bas_droit': (8, 0, 20), 'avant_bras_bas_droit': (34, 0, 0), 'bras_bas_gauche': (8, 0, -20), 'avant_bras_bas_gauche': (34, 0, 0),
             'torse': (4, 0, 0), 'tete': (-6, 0, 0)}

    # ================================================================ repos (3 s) : il flotte, la tete balaie l'arene, tout tourne
    a = m.anim('repos', 3.0, 'loop')
    P(a, [(0, garde), (0.75, M(garde, {'tete': (0, 16, 0), 'torse': (-2, 5, 0), 'bras_bas_gauche': (10, 0, 0)})),
          (1.5, M(garde, {'torse': (-3, 0, 0), 'bras_gauche': (6, 0, 0), 'bras_bas_droit': (10, 0, 0)})),
          (2.25, M(garde, {'tete': (0, -16, 0), 'torse': (-2, -5, 0)})), (3.0, garde)], bones=BODY)
    ambient(a, 3.0)
    bob(a, 3.0)
    heart(a, 3.0, [(0, 1), (0.25, 1.2), (0.5, 1), (1.5, 1), (1.75, 1.2), (2.0, 1)])
    orbs(a, 3.0)
    crown(a, 3.0, [(0, {}), (1.5, {'couronne': (0, 2, 0)}), (3.0, {})])

    # ================================================================ vol (2 s) : glisse en avant, buste penche, cape tiree en arriere
    a = m.anim('vol', 2.0, 'loop')
    vol = M(garde, {'torse': (12, 0, 0), 'corps': (8, 0, 0), 'tete': (-10, 0, 0), 'bras_gauche': (-14, 0, -10), 'bras_droit': (-6, 0, 0),
                    'bras_bas_droit': (-16, 0, 0), 'bras_bas_gauche': (-16, 0, 0)})
    P(a, [(0, vol), (1.0, M(vol, {'corps': (0, 0, 3), 'torse': (0, 5, 0)})), (2.0, vol)], bones=BODY)
    ambient(a, 2.0, 0.5, 1.5, 0.5, (6, 9, 6, 6, 8), {'cape_droite': (-26, 0, 4), 'cape_milieu': (-30, 0, 0), 'cape_gauche': (-26, 0, -4),
                                                     'pan_avant': (-12, 0, 0), 'pan_arriere': (-24, 0, 0)}, tilt=lambda t: -18)
    bob(a, 2.0, 2.0, 1.0)
    orbs(a, 2.0)

    # ================================================================ eveil (3 s, rugit a 2,0) : recroqueville sous terre, il jaillit et rugit
    a = m.anim('eveil', 3.0, 'once')
    replie = M(garde, {'torse': (45, 0, 0), 'tete': (30, 0, 0), 'bras_droit': (40, 0, -24), 'avant_bras_droit': (40, 0, 0), 'bras_gauche': (50, 0, 24),
                       'avant_bras_gauche': (80, 0, 0), 'bras_bas_droit': (60, 0, -20), 'bras_bas_gauche': (60, 0, 20), 'avant_bras_bas_droit': (60, 0, 0),
                       'avant_bras_bas_gauche': (60, 0, 0)})
    ouvre = M(garde, {'torse': (-20, 0, 0), 'tete': (-28, 0, 0), 'machoire': (28, 0, 0), 'bras_droit': (-20, 0, 72), 'avant_bras_droit': (30, 0, 0),
                      'bras_gauche': (-20, 0, -74), 'avant_bras_gauche': (20, 0, 0), 'main_gauche': (-30, 0, 0), 'bras_bas_droit': (-10, 0, 60),
                      'bras_bas_gauche': (-10, 0, -60), 'avant_bras_bas_droit': (10, 0, 0), 'avant_bras_bas_gauche': (10, 0, 0)})
    P(a, [(0, replie), (0.8, replie), (1.6, M(garde, {'torse': (8, 0, 0)})), (1.85, M(ouvre, {'torse': (8, 0, 0)})), (2.0, ouvre, L),
          (2.6, M(ouvre, {'torse': (-4, 0, 0)})), (3.0, garde)], bones=BODY)
    P(a, [(0, {'corps': (0, -40, 0)}), (0.8, {'corps': (0, -40, 0)}), (1.6, {'corps': (0, 3, 0)}), (2.0, {'corps': (0, 8, 0)}), (3.0, {})], 'position',
      bones=['corps'])
    P(a, [(0, {'couronne': SC(0.2), 'halo': SC(0.001), 'halo_interieur': SC(0.001)}), (0.8, {'couronne': SC(0.2), 'halo': SC(0.001), 'halo_interieur': SC(0.001)}),
          (1.6, {'couronne': SC(0.9), 'halo': SC(0.5), 'halo_interieur': SC(0.7)}), (2.0, {'couronne': SC(1.3), 'halo': SC(1.25), 'halo_interieur': SC(1.3)}, L),
          (2.6, {}), (3.0, {})], 'scale', bones=['couronne', 'halo', 'halo_interieur'])
    halo(a, 3.0, 1.0)
    tail(a, 3.0, 2.0)
    debris(a, 3.0, 1.0, r_scale=lambda t: 0.2 + 0.8 * min(1.0, max(0.0, (t - 0.8) / 1.2)), lift=lambda t: -30 * max(0.0, 1 - t / 1.6))
    cape(a, 3.0, (10, 12, 10, 8, 8))
    heart(a, 3.0, [(0, 0.3), (0.8, 0.3), (1.9, 1.5), (2.0, 0.9), (2.3, 1.2)])
    orbs(a, 3.0)

    # ================================================================ fauchage (1,6 s, frappe 0,8) : arme la glaive loin a droite et fauche
    a = m.anim('fauchage', 1.6, 'once')
    arme = M(garde, {'torse': (-6, -40, 0), 'tete': (0, 28, 0), 'bras_droit': (60, 0, 70), 'avant_bras_droit': (30, 0, 0), 'glaive': (-10, 0, 0),
                     'bras_gauche': (30, 0, -30), 'bras_bas_gauche': (-30, 0, -30), 'bras_bas_droit': (20, 0, 40)})
    fauche = M(garde, {'torse': (14, 50, 0), 'tete': (-6, -28, 0), 'bras_droit': (85, 0, -20), 'avant_bras_droit': (10, 0, 0), 'glaive': (-20, 0, 0),
                       'bras_gauche': (-20, 0, -50), 'bras_bas_gauche': (30, 0, -40), 'bras_bas_droit': (-20, 0, 30)})
    P(a, [(0, garde), (0.55, arme), (0.7, M(arme, {'torse': (0, -6, 0)})), (0.8, fauche, L), (0.92, M(fauche, {'torse': (0, 6, 0)})), (1.15, fauche),
          (1.6, garde)], bones=BODY)
    P(a, [(0, {}), (0.55, {'corps': (0, 4, 2)}), (0.8, {'corps': (0, -2, -6)}, L), (1.15, {'corps': (0, -2, -6)}), (1.6, {})], 'position', bones=['corps'])
    ambient(a, 1.6, 0.3, 1.2, 0.4)
    orbs(a, 1.6)

    # ================================================================ orbes (1,8 s, frappe 0,9) : les bras bas modelent deux orbes et les lancent
    a = m.anim('orbes', 1.8, 'once')
    charge = M(garde, {'bras_bas_droit': (60, 0, -10), 'avant_bras_bas_droit': (70, 0, 0), 'bras_bas_gauche': (60, 0, 10), 'avant_bras_bas_gauche': (70, 0, 0),
                       'bras_gauche': (30, 0, -40), 'torse': (-8, 0, 0), 'tete': (8, 0, 0)})
    lance = M(garde, {'bras_bas_droit': (92, 0, 14), 'avant_bras_bas_droit': (4, 0, 0), 'bras_bas_gauche': (92, 0, -14), 'avant_bras_bas_gauche': (4, 0, 0),
                      'main_bas_droite': (-20, 0, 0), 'main_bas_gauche': (-20, 0, 0), 'bras_gauche': (60, 0, -20), 'torse': (14, 0, 0), 'tete': (-4, 0, 0)})
    P(a, [(0, garde), (0.6, charge), (0.8, M(charge, {'torse': (-4, 0, 0)})), (0.9, lance, L), (1.25, lance), (1.8, garde)], bones=BODY)
    orbs(a, 1.8, [(0, hidden), (0.2, {'orbe_droite': SC(0.3), 'orbe_gauche': SC(0.3)}), (0.8, {'orbe_droite': SC(1.6), 'orbe_gauche': SC(1.6)}),
                  (0.9, {'orbe_droite': SC(2.0), 'orbe_gauche': SC(2.0)}, L), (0.95, hidden, L), (1.8, hidden)])
    ambient(a, 1.8, 0.4, 1.2, 0.8)
    heart(a, 1.8, [(0, 1), (0.8, 1.4), (0.9, 0.8)])
    bob(a, 1.8, 1.5)

    # ================================================================ failles (1,8 s, frappe 1,0) : les quatre bras au ciel puis paumes au sol
    a = m.anim('failles', 1.8, 'once')
    leve = M(garde, {'bras_droit': (160, 0, 24), 'avant_bras_droit': (10, 0, 0), 'bras_gauche': (165, 0, -24), 'avant_bras_gauche': (10, 0, 0),
                     'bras_bas_droit': (120, 0, 30), 'bras_bas_gauche': (120, 0, -30), 'torse': (-18, 0, 0), 'tete': (-22, 0, 0), 'glaive': (40, 0, 0),
                     'machoire': (20, 0, 0)})
    plaque = M(garde, {'bras_droit': (40, 0, 40), 'avant_bras_droit': (20, 0, 0), 'bras_gauche': (40, 0, -40), 'avant_bras_gauche': (20, 0, 0),
                       'main_gauche': (60, 0, 0), 'bras_bas_droit': (30, 0, 50), 'bras_bas_gauche': (30, 0, -50), 'main_bas_droite': (60, 0, 0),
                       'main_bas_gauche': (60, 0, 0), 'torse': (30, 0, 0), 'tete': (-20, 0, 0)})
    P(a, [(0, garde), (0.65, leve), (0.85, M(leve, {'torse': (-4, 0, 0)})), (1.0, plaque, L), (1.1, M(plaque, {'torse': (4, 0, 0)})), (1.35, plaque),
          (1.8, garde)], bones=BODY)
    P(a, [(0, {}), (0.65, {'corps': (0, 10, 0)}), (1.0, {'corps': (0, -8, 0)}, L), (1.35, {'corps': (0, -8, 0)}), (1.8, {})], 'position', bones=['corps'])
    ambient(a, 1.8, 0.6, 1.4, 0.6)
    heart(a, 1.8, [(0, 1), (0.85, 1.5), (1.0, 0.8)])
    orbs(a, 1.8)

    # ================================================================ pics (1,6 s, frappe 0,85) : hisse la glaive a deux mains et la plante
    a = m.anim('pics', 1.6, 'once')
    hisse = M(garde, {'bras_droit': (150, 0, -6), 'avant_bras_droit': (30, 0, 0), 'glaive': (-40, 0, 0), 'bras_gauche': (150, 0, 18),
                      'avant_bras_gauche': (30, 0, 0), 'torse': (-14, 0, 0), 'tete': (-10, 0, 0), 'bras_bas_droit': (-20, 0, 30), 'bras_bas_gauche': (-20, 0, -30)})
    plante = M(garde, {'bras_droit': (70, 0, -12), 'avant_bras_droit': (40, 0, 0), 'glaive': (60, 0, 0), 'bras_gauche': (70, 0, 26),
                       'avant_bras_gauche': (40, 0, 0), 'torse': (26, 0, 0), 'tete': (-16, 0, 0), 'bras_bas_droit': (20, 0, 40), 'bras_bas_gauche': (20, 0, -40)})
    P(a, [(0, garde), (0.55, hisse), (0.72, M(hisse, {'torse': (-4, 0, 0)})), (0.85, plante, L), (0.95, M(plante, {'torse': (4, 0, 0)})), (1.2, plante),
          (1.6, garde)], bones=BODY)
    P(a, [(0, {}), (0.55, {'corps': (0, 6, 0)}), (0.85, {'corps': (0, -8, -3)}, L), (1.2, {'corps': (0, -8, -3)}), (1.6, {})], 'position', bones=['corps'])
    ambient(a, 1.6, 0.3, 1.0, 0.4)
    heart(a, 1.6, [(0, 1), (0.7, 1.4), (0.85, 0.8)])
    orbs(a, 1.6)

    # ================================================================ appel (2,2 s, frappe 1,3) : brandit la glaive au ciel, rugit, ses serviteurs accourent
    a = m.anim('appel', 2.2, 'once')
    brandit = M(garde, {'bras_droit': (170, 0, 10), 'avant_bras_droit': (-10, 0, 0), 'glaive': (-60, 0, 0), 'bras_gauche': (-10, 0, -60),
                        'avant_bras_gauche': (30, 0, 0), 'bras_bas_droit': (-20, 0, 50), 'bras_bas_gauche': (-20, 0, -50), 'torse': (-22, 0, 0),
                        'tete': (-34, 0, 0), 'machoire': (30, 0, 0)})
    P(a, [(0, garde), (0.7, M(brandit, {'torse': (10, 0, 0), 'bras_droit': (-30, 0, 0), 'machoire': (-30, 0, 0)})), (1.1, brandit),
          (1.3, M(brandit, {'torse': (-6, 0, 0)}), L), (1.8, brandit), (2.2, garde)], bones=BODY)
    P(a, [(0, {}), (1.1, {'corps': (0, 10, 0)}), (1.3, {'corps': (0, 12, 0)}), (1.8, {'corps': (0, 10, 0)}), (2.2, {})], 'position', bones=['corps'])
    P(a, [(0, {}), (1.1, {'couronne': SC(1.1), 'halo': SC(1.1)}), (1.3, {'couronne': SC(1.35), 'halo': SC(1.3)}, L),
          (1.8, {'couronne': SC(1.15), 'halo': SC(1.15)}), (2.2, {})], 'scale', bones=['couronne', 'halo'])
    ambient(a, 2.2, 1.0, 1.5, 1.0)
    heart(a, 2.2, [(0, 1), (1.2, 1.5), (1.3, 0.9), (1.5, 1.3)])
    orbs(a, 2.2)

    # ================================================================ singularite (3,0 s, frappe 2,2) : bras ouverts, tout converge vers le coeur, il referme tout
    a = m.anim('singularite', 3.0, 'once')
    ecarte = M(garde, {'bras_droit': (40, 0, 90), 'avant_bras_droit': (20, 0, 0), 'bras_gauche': (40, 0, -90), 'avant_bras_gauche': (20, 0, 0),
                       'bras_bas_droit': (30, 0, 80), 'bras_bas_gauche': (30, 0, -80), 'main_gauche': (-20, 0, 0), 'torse': (-14, 0, 0), 'tete': (-20, 0, 0),
                       'plastron_droit': (0, -35, 0), 'plastron_gauche': (0, 35, 0)})
    ferme = M(garde, {'bras_droit': (90, 0, -30), 'avant_bras_droit': (30, 0, 0), 'bras_gauche': (90, 0, 30), 'avant_bras_gauche': (30, 0, 0),
                      'bras_bas_droit': (80, 0, -30), 'bras_bas_gauche': (80, 0, 30), 'torse': (24, 0, 0), 'tete': (-10, 0, 0)})
    P(a, [(0, garde), (0.6, ecarte), (1.2, M(ecarte, {'torse': (-4, 0, 0)})), (1.9, M(ecarte, {'bras_droit': (0, 0, 10), 'bras_gauche': (0, 0, -10),
                                                                                                    'torse': (-6, 0, 0)})),
          (2.2, ferme, L), (2.35, M(ferme, {'torse': (6, 0, 0)})), (2.6, ferme), (3.0, garde)], bones=BODY)
    P(a, [(0, {}), (0.6, {'corps': (0, 12, 0)}), (1.9, {'corps': (0, 16, 0)}), (2.2, {'corps': (0, 6, 0)}, L), (2.6, {'corps': (0, 6, 0)}), (3.0, {})],
      'position', bones=['corps'])
    debris(a, 3.0, 2.0, r_scale=lambda t: max(0.15, 1.0 - 0.85 * min(1.0, t / 2.1)) if t < 2.2 else 1.0)
    heart(a, 3.0, [(0, 1), (0.6, 1.4), (1.5, 1.8), (2.1, 2.3), (2.2, 0.6), (2.5, 1.2)])
    halo(a, 3.0, 1.5)
    tail(a, 3.0, 3.0)
    cape(a, 3.0, (12, 14, 12, 8, 10))
    orbs(a, 3.0)

    # ================================================================ rayon (3,2 s, frappe 1,0) : le troisieme oeil charge et crache un rayon qu'il balaie
    a = m.anim('rayon', 3.2, 'once')
    vise = M(garde, {'tete': (16, 0, 0), 'torse': (10, 0, 0), 'machoire': (24, 0, 0), 'bras_droit': (-10, 0, 40), 'bras_gauche': (-10, 0, -50),
                     'bras_bas_droit': (40, 0, 40), 'bras_bas_gauche': (40, 0, -40)})
    P(a, [(0, garde), (0.7, M(garde, {'tete': (-24, 0, 0), 'torse': (-12, 0, 0), 'bras_gauche': (30, 0, -20)})), (1.0, vise, L),
          (1.8, M(vise, {'torse': (0, -24, 0), 'tete': (0, -10, 0)})), (2.6, M(vise, {'torse': (0, 24, 0), 'tete': (0, 10, 0)})), (2.85, vise),
          (3.2, garde)], bones=BODY)
    P(a, [(0, {}), (0.7, {'corps': (0, 6, 0)}), (1.0, {'corps': (0, 4, -2)}, L), (2.85, {'corps': (0, 4, -2)}), (3.2, {})], 'position', bones=['corps'])
    ambient(a, 3.2, 0.8, 1.6, 0.6)
    heart(a, 3.2, [(0, 1), (0.9, 1.5), (1.0, 1.1)])
    orbs(a, 3.2)

    # ================================================================ meteores (2,4 s, frappe 1,2) : les quatre bras au ciel, le halo s'embrase, les etoiles tombent
    a = m.anim('meteores', 2.4, 'once')
    ciel = M(garde, {'bras_droit': (175, 0, 30), 'avant_bras_droit': (-6, 0, 0), 'glaive': (-30, 0, 0), 'bras_gauche': (175, 0, -30),
                     'avant_bras_gauche': (-6, 0, 0), 'main_gauche': (-30, 0, 0), 'bras_bas_droit': (150, 0, 40), 'bras_bas_gauche': (150, 0, -40),
                     'torse': (-24, 0, 0), 'tete': (-36, 0, 0), 'machoire': (26, 0, 0)})
    P(a, [(0, garde), (0.6, M(ciel, {'torse': (10, 0, 0)})), (1.0, ciel), (1.2, M(ciel, {'torse': (-6, 0, 0), 'bras_droit': (0, 0, 10),
                                                                                     'bras_gauche': (0, 0, -10)}), L),
          (1.9, ciel), (2.4, garde)], bones=BODY)
    P(a, [(0, {}), (1.0, {'corps': (0, 12, 0)}), (1.9, {'corps': (0, 12, 0)}), (2.4, {})], 'position', bones=['corps'])
    P(a, [(0, {}), (1.0, {'halo': SC(1.2), 'halo_interieur': SC(1.3)}), (1.2, {'halo': SC(1.45), 'halo_interieur': SC(1.6)}, L),
          (1.9, {'halo': SC(1.2), 'halo_interieur': SC(1.3)}), (2.4, {})], 'scale', bones=['halo', 'halo_interieur'])
    ambient(a, 2.4, 1.5, 1.5, 1.0)
    orbs(a, 2.4)

    # ================================================================ egide (1,4 s, frappe 1,0) : il s'eleve, croise les quatre bras, l'egide se ferme
    a = m.anim('egide', 1.4, 'once')
    croise = M(garde, {'bras_droit': (70, 0, -40), 'avant_bras_droit': (70, 0, 0), 'glaive': (20, 0, 0), 'bras_gauche': (70, 0, 40),
                       'avant_bras_gauche': (70, 0, 0), 'bras_bas_droit': (50, 0, -30), 'avant_bras_bas_droit': (70, 0, 0), 'bras_bas_gauche': (50, 0, 30),
                       'avant_bras_bas_gauche': (70, 0, 0), 'torse': (10, 0, 0), 'tete': (14, 0, 0)})
    P(a, [(0, garde), (0.6, M(garde, {'bras_droit': (-20, 0, 70), 'bras_gauche': (-20, 0, -70), 'bras_bas_droit': (-10, 0, 60), 'bras_bas_gauche': (-10, 0, -60),
                                       'torse': (-16, 0, 0), 'tete': (-24, 0, 0), 'machoire': (24, 0, 0)})), (1.0, croise, L), (1.4, croise)], bones=BODY)
    halo(a, 1.4, 1.0)
    tail(a, 1.4, 1.2)
    debris(a, 1.4, 0.6)
    cape(a, 1.4, (10, 12, 10, 8, 8))
    heart(a, 1.4, [(0, 1), (1.0, 0.7)])
    orbs(a, 1.4)

    # ================================================================ egide_maintien (2 s, boucle) : suspendu, bras croises, tout tourne vite
    a = m.anim('egide_maintien', 2.0, 'loop')
    P(a, [(0, croise), (1.0, M(croise, {'torse': (-3, 0, 0), 'tete': (-4, 0, 0)})), (2.0, croise)], bones=BODY)
    ambient(a, 2.0, 1.5, 2.0, 1.0, (8, 9, 8, 6, 6))
    bob(a, 2.0, 1.5)
    heart(a, 2.0, [(0, 0.7), (1.0, 0.8)])
    orbs(a, 2.0)

    # ================================================================ effondrement (2 s, frappe 1,0, fige) : s'ecrase, s'affale en avant, la cuirasse s'ouvre
    a = m.anim('effondrement', 2.0, 'hold')
    affale = M(garde, {'torse': (-16, 0, 0), 'tete': (34, 0, 0), 'machoire': (18, 0, 0), 'bras_droit': (-10, 0, 34), 'avant_bras_droit': (-60, 0, 0),
                       'glaive': (80, 0, 0), 'bras_gauche': (-14, 0, -30), 'avant_bras_gauche': (-30, 0, 0), 'main_gauche': (30, 0, 0),
                       'bras_bas_droit': (-30, 0, 30), 'avant_bras_bas_droit': (-30, 0, 0), 'bras_bas_gauche': (-30, 0, -30), 'avant_bras_bas_gauche': (-30, 0, 0),
                       'plastron_droit': (0, -80, 0), 'plastron_gauche': (0, 80, 0)})
    P(a, [(0, croise), (0.4, M(croise, {'torse': (-20, 0, 0), 'tete': (-30, 0, 0)})), (1.0, M(affale, {'torse': (10, 0, 0), 'plastron_droit': (0, 40, 0),
                                                                                                       'plastron_gauche': (0, -40, 0)}), L),
          (1.2, M(affale, {'torse': (-6, 0, 0), 'plastron_droit': (0, 30, 0), 'plastron_gauche': (0, -30, 0)})), (1.6, affale), (2.0, affale)], bones=BODY)
    P(a, [(0, {}), (0.4, {'corps': (0, 6, 0)}), (1.0, {'corps': (0, -30, -6)}, L), (1.2, {'corps': (0, -26, -6)}), (2.0, {'corps': (0, -28, -6)})],
      'position', bones=['corps'])
    halo(a, 2.0, 0.2)
    tail(a, 2.0, 0.4, sway=3, tilt=lambda t: -30 * min(1.0, t / 1.0))
    debris(a, 2.0, 0.2, lift=lambda t: -20 * min(1.0, t / 1.0))
    cape(a, 2.0, (4, 4, 4, 3, 3), {'cape_droite': (10, 0, 14), 'cape_milieu': (14, 0, 0), 'cape_gauche': (10, 0, -14), 'pan_avant': (30, 0, 0),
                                   'pan_arriere': (-20, 0, 0)})
    heart(a, 2.0, [(0, 0.8), (1.0, 1.9), (1.3, 1.5), (1.6, 1.8), (2.0, 1.7)])
    P(a, [(0, {}), (1.0, {'halo': SC(0.8), 'couronne': (0, 0, 0)}), (2.0, {'halo': SC(0.8)})], 'scale', bones=['halo'])
    orbs(a, 2.0)

    # ================================================================ releve (2 s, frappe 1,4) : se redresse, referme la cuirasse et rugit
    a = m.anim('releve', 2.0, 'once')
    P(a, [(0, affale), (0.6, M(affale, {'torse': (14, 0, 0)})), (1.1, M(garde, {'torse': (-10, 0, 0), 'plastron_droit': (0, -10, 0), 'plastron_gauche': (0, 10, 0)})),
          (1.4, M(ouvre, {'torse': (6, 0, 0)}), L), (1.7, ouvre), (2.0, garde)], bones=BODY)
    P(a, [(0, {'corps': (0, -28, -6)}), (0.6, {'corps': (0, -26, -6)}), (1.1, {'corps': (0, 4, 0)}), (1.4, {'corps': (0, 8, 0)}), (2.0, {})], 'position',
      bones=['corps'])
    P(a, [(0, {'halo': SC(0.8)}), (1.1, {'halo': SC(1.0)}), (1.4, {'halo': SC(1.3), 'couronne': SC(1.3)}, L), (2.0, {})], 'scale', bones=['halo', 'couronne'])
    halo(a, 2.0, 1.0)
    tail(a, 2.0, 1.5, tilt=lambda t: -30 * max(0.0, 1 - t / 1.1))
    debris(a, 2.0, 0.8, lift=lambda t: -20 * max(0.0, 1 - t / 1.1))
    cape(a, 2.0, (10, 12, 10, 8, 8))
    heart(a, 2.0, [(0, 1.3), (1.1, 0.8), (1.4, 1.3)])
    orbs(a, 2.0)

    # ================================================================ transformation (3,6 s, frappe 2,4) : se replie, la cuirasse craque, les ailes jaillissent
    a = m.anim('transformation', 3.6, 'once')
    boule = M(garde, {'torse': (40, 0, 0), 'tete': (40, 0, 0), 'bras_droit': (80, 0, -40), 'avant_bras_droit': (90, 0, 0), 'bras_gauche': (80, 0, 40),
                      'avant_bras_gauche': (90, 0, 0), 'bras_bas_droit': (80, 0, -30), 'avant_bras_bas_droit': (90, 0, 0), 'bras_bas_gauche': (80, 0, 30),
                      'avant_bras_bas_gauche': (90, 0, 0)})
    eclate = M(garde, {'torse': (-28, 0, 0), 'tete': (-36, 0, 0), 'machoire': (34, 0, 0), 'bras_droit': (-30, 0, 100), 'avant_bras_droit': (10, 0, 0),
                       'bras_gauche': (-30, 0, -100), 'avant_bras_gauche': (10, 0, 0), 'main_gauche': (-40, 0, 0), 'bras_bas_droit': (-20, 0, 80),
                       'bras_bas_gauche': (-20, 0, -80), 'plastron_droit': (0, -40, 0), 'plastron_gauche': (0, 40, 0)})
    P(a, [(0, garde), (0.8, boule), (1.6, M(boule, {'torse': (6, 0, 0)})), (2.1, M(boule, {'torse': (-4, 0, 0), 'bras_droit': (0, 0, 10), 'bras_gauche': (0, 0, -10)})),
          (2.4, eclate, L), (2.6, M(eclate, {'torse': (-6, 0, 0)})), (3.1, eclate), (3.6, garde)], bones=BODY)
    P(a, [(0, {}), (0.8, {'corps': (0, -6, 0)}), (2.1, {'corps': (0, -8, 0)}), (2.4, {'corps': (0, 14, 0)}, L), (3.1, {'corps': (0, 12, 0)}), (3.6, {})],
      'position', bones=['corps'])
    P(a, [(0, {'ailes': SC(0.001)}), (2.1, {'ailes': SC(0.001)}), (2.4, {'ailes': SC(1.25), 'halo': SC(1.5), 'halo_interieur': SC(1.6)}, L),
          (2.8, {'ailes': SC(0.95), 'halo': SC(1.1)}), (3.6, {})], 'scale', bones=['ailes', 'halo', 'halo_interieur'])
    halo(a, 3.6, 2.0)
    tail(a, 3.6, 3.0)
    debris(a, 3.6, 1.5, r_scale=lambda t: 0.3 if t < 2.3 else 1.3)
    cape(a, 3.6, (12, 14, 12, 8, 10))
    heart(a, 3.6, [(0, 1), (1.6, 1.8), (2.3, 2.4), (2.4, 1.0), (2.8, 1.3)])
    orbs(a, 3.6)

    # ================================================================ ultime (3,4 s, frappe 2,6) : la glaive hissee a deux mains, les etoiles convergent, il l'abat
    a = m.anim('ultime', 3.4, 'once')
    hisse2 = M(garde, {'bras_droit': (175, 0, -4), 'avant_bras_droit': (10, 0, 0), 'glaive': (-60, 0, 0), 'bras_gauche': (175, 0, 14),
                       'avant_bras_gauche': (10, 0, 0), 'bras_bas_droit': (60, 0, 90), 'bras_bas_gauche': (60, 0, -90), 'main_bas_droite': (-40, 0, 0),
                       'main_bas_gauche': (-40, 0, 0), 'torse': (-26, 0, 0), 'tete': (-30, 0, 0), 'machoire': (30, 0, 0),
                       'plastron_droit': (0, -30, 0), 'plastron_gauche': (0, 30, 0)})
    abat = M(garde, {'bras_droit': (75, 0, -14), 'avant_bras_droit': (30, 0, 0), 'glaive': (70, 0, 0), 'bras_gauche': (75, 0, 28),
                     'avant_bras_gauche': (30, 0, 0), 'bras_bas_droit': (20, 0, 60), 'bras_bas_gauche': (20, 0, -60), 'torse': (34, 0, 0), 'tete': (-20, 0, 0)})
    P(a, [(0, garde), (1.0, hisse2), (2.2, M(hisse2, {'torse': (-6, 0, 0)})), (2.45, M(hisse2, {'torse': (-10, 0, 0)})), (2.6, abat, L),
          (2.75, M(abat, {'torse': (5, 0, 0)})), (3.0, abat), (3.4, garde)], bones=BODY)
    P(a, [(0, {}), (1.0, {'corps': (0, 18, 0)}), (2.45, {'corps': (0, 22, 0)}), (2.6, {'corps': (0, -6, -6)}, L), (3.0, {'corps': (0, -6, -6)}), (3.4, {})],
      'position', bones=['corps'])
    P(a, [(0, {}), (1.0, {'halo': SC(1.3), 'halo_interieur': SC(1.4)}), (2.45, {'halo': SC(1.6), 'halo_interieur': SC(1.8)}), (2.6, {'halo': SC(1.0)}, L),
          (3.4, {})], 'scale', bones=['halo', 'halo_interieur'])
    halo(a, 3.4, 2.5)
    tail(a, 3.4, 3.0)
    debris(a, 3.4, 2.0, r_scale=lambda t: 1.0 + 0.6 * min(1.0, t / 2.4) if t < 2.6 else 1.0, lift=lambda t: 30 * min(1.0, t / 2.4) if t < 2.6 else 0.0)
    cape(a, 3.4, (12, 14, 12, 8, 10))
    heart(a, 3.4, [(0, 1), (2.4, 2.0), (2.6, 0.8)])
    orbs(a, 3.4)

    # ================================================================ degats (0,5 s) : encaisse, le buste recule
    a = m.anim('degats', 0.5, 'once')
    choc = M(garde, {'torse': (-14, 10, 0), 'tete': (-12, -16, 0), 'bras_droit': (-20, 0, 24), 'bras_gauche': (-20, 0, -26), 'bras_bas_droit': (-20, 0, 20),
                     'bras_bas_gauche': (-20, 0, -20), 'machoire': (16, 0, 0)})
    P(a, [(0, garde), (0.1, choc, L), (0.25, M(choc, {'torse': (4, 0, 0)})), (0.5, garde)], bones=BODY)
    heart(a, 0.5, [(0, 1), (0.1, 0.5), (0.3, 1.3)])
    orbs(a, 0.5)

    # ================================================================ mort (3,6 s, figee) : la couronne eclate, il se tord, s'effondre ; halo et ailes s'eteignent
    a = m.anim('mort', 3.6, 'hold')
    tord = M(garde, {'torse': (-30, 20, 0), 'tete': (-40, 0, 0), 'machoire': (34, 0, 0), 'bras_droit': (-30, 0, 80), 'bras_gauche': (-30, 0, -80),
                     'bras_bas_droit': (-20, 0, 60), 'bras_bas_gauche': (-20, 0, -60), 'plastron_droit': (0, -60, 0), 'plastron_gauche': (0, 60, 0)})
    fin = M(garde, {'torse': (70, 0, 0), 'tete': (30, 0, 0), 'bras_droit': (10, 0, 40), 'avant_bras_droit': (-60, 0, 0), 'glaive': (90, 0, 0),
                    'bras_gauche': (10, 0, -40), 'bras_bas_droit': (0, 0, 30), 'bras_bas_gauche': (0, 0, -30), 'plastron_droit': (0, -80, 0),
                    'plastron_gauche': (0, 80, 0)})
    P(a, [(0, garde), (0.5, tord), (1.2, M(tord, {'torse': (-6, 0, 0)})), (2.1, fin, L), (2.3, M(fin, {'torse': (-6, 0, 0)})), (3.6, fin)], bones=BODY)
    P(a, [(0, {}), (0.5, {'corps': (0, 10, 0)}), (2.1, {'corps': (0, -38, 0)}, L), (3.6, {'corps': (0, -40, 0)})], 'position', bones=['corps'])
    P(a, [(0, {}), (0.4, {'couronne': SC(1.4), 'halo': SC(1.4), 'coeur': SC(1.6)}), (0.55, {'couronne': SC(0.001), 'halo': SC(1.6), 'coeur': SC(1.4)}, L),
          (1.8, {'couronne': SC(0.001), 'halo': SC(0.001), 'halo_interieur': SC(0.001), 'coeur': SC(0.6), 'ailes': SC(0.001)}),
          (3.6, {'couronne': SC(0.001), 'halo': SC(0.001), 'halo_interieur': SC(0.001), 'coeur': SC(0.05), 'ailes': SC(0.001), 'tourbillon': SC(0.3)})],
      'scale', bones=['couronne', 'halo', 'halo_interieur', 'coeur', 'ailes', 'tourbillon'])
    debris(a, 3.6, 0.3, lift=lambda t: -40 * min(1.0, t / 2.0))
    cape(a, 3.6, (3, 3, 3, 2, 2))
    orbs(a, 3.6)
