# -*- coding: utf-8 -*-
"""Style des mobs du Manoir des Soupirs : velours prune, redingote noire, bois de noyer, or terni, porcelaine et lueur
spectrale. Le bal ne s'est jamais arrete : tout est poudreux, fane, et brille d'une clarte d'outre-tombe."""
import entity_kit as ek
from entity_kit import pal, Mat, rivets, scratches, cracks, blotches

P_PRUNE = pal('#140a18', '#241030', '#38184a', '#4e2466', '#683484', '#8a4ea4', '#b07cc4')       # velours prune
P_NOIR = pal('#08070a', '#100e14', '#1a1720', '#25212e', '#332e3e', '#474052')                   # redingote
P_BLANC = pal('#57566a', '#7c7c92', '#a2a4b8', '#c4c8d8', '#e0e4ee', '#f6f8ff')                  # linge, porcelaine
P_SPECTRE = pal('#1c3a48', '#2c6070', '#46908e', '#6ec4b4', '#a4ecd8', '#e6fff6')                # ectoplasme
P_OR = pal('#241804', '#44300a', '#6c5012', '#96761e', '#c2a030', '#e8cc5c', '#fff0a8')          # or terni
P_BOIS = pal('#120804', '#221008', '#341a0c', '#4a2812', '#603818', '#7a4c24')                   # noyer
P_ACIER = pal('#15171c', '#252932', '#383e4a', '#515a68', '#707a8a', '#98a2b0', '#c8d0da')       # armure
P_CRISTAL = pal('#4a6a8c', '#6c94b4', '#94bcd4', '#bcdcea', '#def2fa', '#ffffff')                # pampilles

POUSSIERE = blotches(1.6, (pal('#8a849a')[0], pal('#6c6680')[0]), (0.6, 1.0))

PRUNE = Mat(P_PRUNE, level=0.52, noise=0.14, scale=(2, 4), grad=0.35, up=0.22, down=-0.3, rim=0.16, decos=[scratches(2, P_PRUNE[5])])
NOIR = Mat(P_NOIR, level=0.55, noise=0.14, scale=(2, 4), grad=0.3, up=0.25, down=-0.3, rim=0.2)
BLANC = Mat(P_BLANC, level=0.66, noise=0.1, scale=2.0, grad=0.3, up=0.2, down=-0.25, rim=0.12)
SPECTRE = Mat(P_SPECTRE, level=0.62, noise=0.3, scale=(2, 5), grad=0.45, up=0.2, rim=0.2, glow=True)
PALE = Mat(P_SPECTRE, level=0.55, noise=0.18, scale=2.0, grad=0.25, up=0.2, rim=0.18)
OR = Mat(P_OR, level=0.55, noise=0.16, scale=2.0, grad=0.3, up=0.3, down=-0.3, rim=0.24, decos=[rivets(P_OR[6], P_OR[0])])
BOIS = Mat(P_BOIS, level=0.55, noise=0.22, scale=(1, 5), grad=0.3, up=0.22, down=-0.3, rim=0.18, decos=[scratches(3, P_BOIS[5])])
ACIER = Mat(P_ACIER, level=0.55, noise=0.14, scale=(3, 2), grad=0.35, up=0.3, down=-0.3, rim=0.24, decos=[scratches(3, P_ACIER[6]), POUSSIERE])
CRISTAL = Mat(P_CRISTAL, level=0.65, noise=0.35, scale=1.5, grad=0.25, up=0.2, rim=0.2, glow=True)
CIRE = Mat(P_BLANC, level=0.75, noise=0.1, scale=(1, 4), grad=0.2, up=0.15)
FLAMME = Mat(pal('#2c6070', '#46908e', '#6ec4b4', '#a4ecd8', '#e6fff6', '#ffffff'), level=0.7, noise=0.4, scale=1.2, grad=0.4, glow=True)


# ------------------------------------------------------------------------------------------ aides d'animation

def S(base, d):
    """Pose de base dont certaines valeurs sont remplacees."""
    out = dict(base)
    out.update(d)
    return out


def poser(dos):
    """Cles de pose : pour les os du dos, x > 0 = se penche en avant."""
    def P(a, frames, channel='rotation', interp=None, bones=None):
        if channel == 'rotation':
            frames = [(f[0], {k: ((-v[0], v[1], v[2]) if k in dos else v) for k, v in f[1].items()}) + tuple(f[2:]) for f in frames]
        return ek.key_poses(a, frames, channel, interp, bones)
    return P


def hauteur(P, a, bone, keys):
    """Hauteur (pixels) d'un os au fil du temps."""
    P(a, [(t, {bone: (0, y, 0)}) for t, y in keys], 'position', bones=[bone])
