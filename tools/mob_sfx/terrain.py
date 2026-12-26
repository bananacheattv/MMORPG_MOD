# -*- coding: utf-8 -*-
"""2e passe « prises de terrain » : sons refaits a partir de vrais enregistrements Freesound CC0 (tools/fetch_freesound_cc0.py).

Principe : la prise reelle reste au premier plan, presque brute. Peu de couches (2 ou 3), transposition legere pour la
taille de la creature, filtres doux ; pas de saturation, de doublage ni de resonance artificielle (ce qui faisait « IA »).
Les recettes de ce fichier remplacent celles du meme mob dans les autres fichiers (build.py les charge en dernier).
"""
from engine import cut, env, fade, glide, hit, hp, layer, lp, region, semis, swell, write, write_loop

FS = 'freesound/'


def fs(grp, sid):
    return FS + 'pallastre_%s/%s.mp3' % (grp, sid)


def take(grp, sid, start, dur, st=0.0, a=0.004, r=0.06):
    """Un passage d'une prise reelle, transpose de st demi-tons."""
    return semis(cut(region(fs(grp, sid), start, dur + 0.05), 0, dur, a, r), st)


# ------------------------------------------------------------------------------------------------ Pallastre

def pallastre(rng):
    m = 'pallastre'
    # charge (1,08 s) : vrai gargarisme qui monte dans la gorge, bouillonnement de boue dessous, coupe nette au crachat
    garg = swell(take('gargle', 378617, 0.7, 1.08, -4), 0.9)
    mudb = swell(take('mud', 456806, 2.0, 1.08, -2), 1.0)
    write(m, 'charge', fade(layer((0, garg, 0), (0, mudb, -11))[:int(1.08 * 44100)], 0.003, 0.02), 'charge')

    # crachat (3) : vrais crachats (bouche), un peu plus graves, et le paquet de bave qui part
    spits = [take('spit_mouth', 676316, 0.15, 0.75, -3), take('spit', 712867, 0.3, 0.45, -3), take('spit_mouth', 88459, 0.68, 0.32, -2)]
    for v, sp in enumerate(spits):
        glob_ = take('goo', 433839, 0.03, 0.4, -4 - v)
        write(m, f'crachat{v + 1}', layer((0, sp, 0), (0.08, glob_, -9)), 'attaque')

    # impact (2) : la flaque s'ecrase (vraie eclaboussure visqueuse) puis l'acide grésille en retombant
    splats = [take('goo', 445997, 0.0, 0.62, -2), take('slime', 811858, 0.78, 0.45, -3)]
    for v, sp in enumerate(splats):
        sizzle = env(hp(take('sizzle', 382680, 3.0 + 2 * v, 0.9), 1500), 0.03, 0.2, 0.6)
        write(m, f'impact{v + 1}', layer((0, sp, 0), (0.06, sizzle, -9)), 'impact')

    # flaque (boucle) : vraie friture qui grésille sur de la boue chaude qui bouillonne
    x = layer((0, take('sizzle', 382680, 6.0, 2.4, 0, 0.05, 0.05), -4), (0, take('mud', 456806, 5.0, 2.4, -3, 0.05, 0.05), -2))
    write_loop(m, 'flaque', x[:int(2.25 * 44100)])

    # bulle (4) : vraies bulles de boue qui crevent
    for v in range(4):
        b = semis(hit(fs('mud', 783118), 6 + v * 3, maxlen=0.4, delta=0.1), -2 - v)
        write(m, f'bulle{v + 1}', b, 'detail')

    # mort : long rale grave qui se noie dans un gargouillis, puis le corps qui s'affaisse (eclaboussure lourde)
    groan = glide(take('groan', 594010, 0.0, 1.3, -3, 0.01, 0.4), 1.0, 0.9)
    gurg = take('gurgle', 476437, 0.3, 1.0, -3, 0.02, 0.4)
    fall = take('goo', 445997, 0.0, 0.62, -6)
    write(m, 'mort', layer((0, groan, 0), (0.45, gurg, -5), (0.95, fall, -4)), 'mort')

    # cri (2) : vrai grognement de douleur, humide
    for v, (a, d) in enumerate(((0.0, 0.62), (0.9, 0.62))):
        write(m, f'cri{v + 1}', layer((0, take('groan', 345734, a, d, -3, 0.005, 0.15), 0), (0.05, take('growl', 483813, 0.0, 0.3, -4), -12)), 'voix')

    # ambiance (2) : souffle lent et ronflant de la bete, petit bouillonnement
    for v, a in enumerate((0.2, 7.0)):
        sn = lp(take('snore', 760036, a, 1.5, -4, 0.15, 0.4), 3000)
        write(m, f'ambiance{v + 1}', layer((0, sn, 0), (0.3, env(take('mud', 783118, 5.0 + v, 1.0, -2), 0.2, 0.3, 0.4), -12)), 'ambiance')


# Pallastre : l'utilisateur prefere la 1re version (acide.py) ; cette recette reste comme exemple, non branchee.
MOBS = {}
