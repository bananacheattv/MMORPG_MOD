# -*- coding: utf-8 -*-
"""Corps commun des gobelins (bipede vouté, grosse tete, longues oreilles, bras longs, grands pieds) et animations
communes (repos, course, degats, mort). Chaque gobelin ajoute son equipement et ses attaques.

Os : racine > bassin > (pagne, jambe_x > tibia_x > pied_x, torse > (tete > machoire, oreille_x ; bras_x > avant_bras_x > main_x)).
Le cote DROIT de la creature est en +X, elle regarde vers -Z. Tenue d'arme : rotations de repos des os (rest), pour que
toutes les animations restent des ecarts a la meme pose de garde."""
import entity_kit as ek
from style import PEAU, PEAU_SOMBRE, CUIR, TISSU, OS, face, mouth_teeth, ear_inner, wraps, border, P_TISSU

SIDES = (('droite', 'droit', 1), ('gauche', 'gauche', -1))
JAMBES = ['jambe_droite', 'tibia_droit', 'pied_droit', 'jambe_gauche', 'tibia_gauche', 'pied_gauche']
BRAS = ['bras_droit', 'avant_bras_droit', 'main_droite', 'bras_gauche', 'avant_bras_gauche', 'main_gauche']
OREILLES = ['oreille_droite', 'oreille_gauche']


def body(m, rest=None, skin=PEAU, war=None, ears=1.0, hunch=-12):
    """Construit le corps nu. rest : {os: (x, y, z)} rotations de repos (tenue d'arme). ears : longueur des oreilles."""
    rest = rest or {}
    R = lambda n, d=(0, 0, 0): tuple(rest.get(n, d))  # noqa: E731
    m.bone('racine', (0, 0, 0))
    m.bone('bassin', (0, 12, 0), 'racine', rot=R('bassin'))
    m.cube('bassin', 'hanches', (-6, 10, -4), (12, 5, 8), CUIR, deco={'sides': [border((40, 26, 16), 't')]})
    pg = m.bone('pagne', (0, 11, -4.2), 'bassin', rot=R('pagne'))
    m.cube(pg, 'pagne_tissu', (-4, 4, -4.8), (8, 7, 1), TISSU, deco={'sides': [border(P_TISSU[0], 'b'), ek.tatter(2, seed=0.4)]})
    for side, foot, sx in SIDES:
        lg = m.bone(f'jambe_{side}', (3.5 * sx, 11, 0), 'bassin', rot=R(f'jambe_{side}'))
        m.cube(lg, f'cuisse_{side}', (1 if sx > 0 else -6, 6, -2.5), (5, 6, 5), skin, share='cuisse', mirror=sx < 0)
        tb = m.bone(f'tibia_{foot}', (3.5 * sx, 6.5, 0), lg, rot=R(f'tibia_{foot}'))
        m.cube(tb, f'tibia_{side}_peau', (1.5 if sx > 0 else -5.5, 2, -2), (4, 5, 4), PEAU_SOMBRE, deco={'sides': [wraps]},
               share='tibia', mirror=sx < 0)
        ft = m.bone(f'pied_{foot}', (3.5 * sx, 2, 0), tb, rot=R(f'pied_{foot}'))
        m.cube(ft, f'pied_{side}_cube', (1 if sx > 0 else -6, 0, -5.5), (5, 2, 8), skin, share='pied', mirror=sx < 0,
               deco={'north': [ek.stamp(['k.k.k'], {'k': (30, 24, 18)}, ay='b')]})
        m.cube(ft, f'orteil_{side}', (2 if sx > 0 else -5, 0, -7.5), (3, 1, 2), skin, share='orteil', mirror=sx < 0)

    to = m.bone('torse', (0, 15, 0), 'bassin', rot=R('torse', (hunch, 0, 0)))
    m.cube(to, 'ventre', (-6, 15, -4.5), (12, 10, 9), skin)
    m.cube(to, 'cou', (-3, 25, -4), (6, 2, 5), PEAU_SOMBRE)
    he = m.bone('tete', (0, 26, -2), to, rot=R('tete', (-hunch, 0, 0)))
    m.cube(he, 'crane', (-6, 26, -9), (12, 10, 10), skin, deco={'north': [face(war) if war else face()]})
    m.cube(he, 'arcade', (-6, 32, -10), (12, 2, 1), PEAU_SOMBRE, deco={'north': [border((24, 32, 12), 'b')]})
    m.cube(he, 'nez', (-1.5, 28, -12), (3, 4, 3), skin)
    m.cube(he, 'nez_pointe', (-1, 28, -14), (2, 2, 2), skin)
    ja = m.bone('machoire', (0, 27, -3), he, rot=R('machoire'))
    m.cube(ja, 'machoire_bas', (-5, 24, -9.5), (10, 3, 8), PEAU_SOMBRE, deco={'north': [mouth_teeth]})
    for sx in (1, -1):
        m.cube(ja, f'defense_{"d" if sx > 0 else "g"}', (2.5 * sx - 0.5, 26.5, -10), (1, 3, 1), OS, share='defense')
    for side, _, sx in SIDES:
        b = m.bone(f'oreille_{side}', (6 * sx, 31, -4), he, rot=R(f'oreille_{side}', (0, -20 * sx, 16 * sx)))
        for part, x_in, w, y0, h in (('base', 6, round(5 * ears), 29, 4), ('milieu', 6 + round(5 * ears), round(4 * ears), 30, 3),
                                      ('pointe', 6 + round(5 * ears) + round(4 * ears), round(4 * ears), 31, 1)):
            x0 = x_in if sx > 0 else -x_in - w
            m.cube(b, f'oreille_{side}_{part}', (x0, y0, -4.5), (w, h, 1), skin,
                   deco={'north': [ear_inner]} if part != 'pointe' else None, share=f'oreille_{part}', mirror=sx < 0)
    for side, foot, sx in SIDES:
        main = 'main_droite' if sx > 0 else 'main_gauche'
        ba = m.bone(f'bras_{foot}', (7 * sx, 24, -1), to, rot=R(f'bras_{foot}', (0, 0, 6 * sx)))
        m.cube(ba, f'bras_{side}_peau', (6 if sx > 0 else -10, 17, -3), (4, 8, 4), skin, share='bras', mirror=sx < 0)
        fa = m.bone(f'avant_bras_{foot}', (8 * sx, 17.5, -1), ba, rot=R(f'avant_bras_{foot}'))
        m.cube(fa, f'avant_bras_{side}_peau', (6.5 if sx > 0 else -9.5, 10, -2.5), (3, 8, 3), skin, share='avant_bras', mirror=sx < 0)
        mh = m.bone(main, (8 * sx, 10, -1), fa, rot=R(main))
        m.cube(mh, f'poing_{side}', (6 if sx > 0 else -10, 7, -3), (4, 3, 4), skin, share='poing', mirror=sx < 0,
               deco={'north': [ek.stamp(['k.k.', '....'], {'k': (30, 40, 16)}, ay='t')]})
    return m


# ============================================================================================== animations communes
P, M, SC = ek.key_poses, ek.M, ek.SC


def repos(m, T=2.4, extra=None, extra_bones=()):
    """Respiration, oreilles qui frémissent, regard qui balaie. extra : pose ajoutee (inspiration)."""
    a = m.anim('repos', T, 'loop')
    inspi = M({'torse': (2, 0, 0), 'tete': (-2, 6, 0), 'machoire': (-4, 0, 0), 'bras_droit': (0, 0, 2), 'bras_gauche': (0, 0, -2),
               'avant_bras_droit': (3, 0, 0), 'avant_bras_gauche': (4, 0, 0), 'pagne': (3, 0, 0)}, extra or {})
    expi = {'tete': (1, -5, 0)}
    P(a, [(0, {}), (T * 0.5, inspi), (T * 0.8, expi), (T, {})], bones=sorted(set(inspi) | set(expi) | set(extra_bones)))
    P(a, [(0, {}), (T * 0.5, {'torse': (0, 0.4, 0)}), (T, {})], 'position', bones=['torse'])
    L = 'linear'
    a.rot('oreille_droite', [(0, 0, 0, 0), (T * 0.4, 0, 0, 0, L), (T * 0.45, 0, 0, 10, L), (T * 0.52, 0, 0, 0, L), (T, 0, 0, 0)])
    a.rot('oreille_gauche', [(0, 0, 0, 0), (T * 0.8, 0, 0, 0, L), (T * 0.85, 0, 0, -10, L), (T * 0.92, 0, 0, 0, L), (T, 0, 0, 0)])
    return a


def course(m, T=0.6, leg=32, arm=26, lean=-10, bob=1.2, extra=None, arms=True):
    """Course de gobelin : penche en avant, genoux hauts, bras qui balancent, oreilles qui battent."""
    a = m.anim('course', T, 'loop')
    h, q = T / 2, T / 4
    base = extra or {}

    def pose(sgn, contact):
        p = {'jambe_droite': (leg * sgn, 0, 0), 'jambe_gauche': (-leg * sgn, 0, 0),
             'tibia_droit': (-28 if sgn < 0 else -6, 0, 0), 'tibia_gauche': (-28 if sgn > 0 else -6, 0, 0),
             'pied_droit': (-leg * sgn * 0.5 + (16 if sgn < 0 else 0), 0, 0), 'pied_gauche': (leg * sgn * 0.5 + (16 if sgn > 0 else 0), 0, 0),
             'torse': (lean, -6 * sgn, 0), 'tete': (-lean * 0.6 + (2 if contact else -2), 5 * sgn, 0),
             'oreille_droite': (0, 0, -10 if contact else 6), 'oreille_gauche': (0, 0, 10 if contact else -6),
             'pagne': (-18 if contact else -6, 0, 0), 'machoire': (0, 0, 0) if contact else (-6, 0, 0)}
        if arms:
            p.update({'bras_droit': (-arm * sgn, 0, 0), 'bras_gauche': (arm * sgn, 0, 0),
                      'avant_bras_droit': (20, 0, 0), 'avant_bras_gauche': (20, 0, 0)})
        return M(p, base)
    P(a, [(0, pose(1, True)), (q, pose(0.1, False)), (h, pose(-1, True)), (h + q, pose(-0.1, False)), (T, pose(1, True))])
    P(a, [(0, {'bassin': (0, -bob, 0)}), (q, {'bassin': (0, bob * 0.6, 0)}), (h, {'bassin': (0, -bob, 0)}),
          (h + q, {'bassin': (0, bob * 0.6, 0)}), (T, {'bassin': (0, -bob, 0)})], 'position')
    return a


def degats(m, T=0.45, extra=None):
    """Coup recu : tete et torse rejetes en arriere, oreilles plaquees, bras ecartes."""
    a = m.anim('degats', T, 'once')
    choc = M({'torse': (16, 0, 4), 'tete': (18, 0, -6), 'machoire': (-14, 0, 0), 'bras_droit': (-16, 0, 14), 'bras_gauche': (-12, 0, -16),
              'oreille_droite': (0, 0, -24), 'oreille_gauche': (0, 0, 24), 'jambe_droite': (-6, 0, 0), 'jambe_gauche': (8, 0, 0),
              'pagne': (-10, 0, 0)}, extra or {})
    P(a, [(0, {}), (0.07, choc, 'linear'), (0.18, M(choc, {'tete': (-8, 0, 8)})), (T, {})])
    P(a, [(0, {}), (0.07, {'racine': (0, 0, 1.2)}, 'linear'), (T, {})], 'position', bones=['racine'])
    return a


def mort(m, T=1.6, extra_fall=None, drop=None):
    """Mort : recul, genoux qui lachent, chute sur le dos ; drop : {os: (rot)} objets lâchés (arme) ajoutes a la chute."""
    a = m.anim('mort', T, 'hold')
    recul = {'torse': (18, 0, 0), 'tete': (24, 0, 0), 'machoire': (-22, 0, 0), 'bras_droit': (-30, 0, 30), 'bras_gauche': (-25, 0, -34),
             'oreille_droite': (0, 0, -20), 'oreille_gauche': (0, 0, 20)}
    genoux = M(ek.crouch(4.0), {'torse': (8, 0, 6), 'tete': (14, 0, 8), 'machoire': (-16, 0, 0), 'bras_droit': (-10, 0, 20),
                                'bras_gauche': (-6, 0, -24), 'oreille_droite': (0, 0, -26), 'oreille_gauche': (0, 0, 26)})
    sol = M({'racine': (82, 0, 0), 'torse': (6, 0, 0), 'tete': (-10, 14, 0), 'machoire': (-20, 0, 0), 'bras_droit': (-40, 0, 60),
             'bras_gauche': (-40, 0, -60), 'avant_bras_droit': (-20, 0, 0), 'avant_bras_gauche': (-20, 0, 0),
             'jambe_droite': (40, 0, 8), 'jambe_gauche': (24, 0, -8), 'tibia_droit': (-50, 0, 0), 'tibia_gauche': (-20, 0, 0),
             'oreille_droite': (0, 0, -30), 'oreille_gauche': (0, 0, 30), 'pagne': (30, 0, 0)}, extra_fall or {}, drop or {})
    rebond = M(sol, {'racine': (-6, 0, 0), 'tete': (-8, 0, 0)})
    P(a, [(0, {}), (0.25, recul), (0.6, genoux), (0.95, sol, 'linear'), (1.08, rebond), (1.22, sol), (T, sol)])
    P(a, [(0, {}), (0.6, {'bassin': (0, -4, 0)}), (0.95, {'bassin': (0, -4, 0)}, 'linear'), (T, {'bassin': (0, -4, 0)})], 'position',
      bones=['bassin'])
    for t in (0.95, 1.08, 1.22, T):
        ek.settle(m, a, t, ['racine'], ground=0.3)
    return a
