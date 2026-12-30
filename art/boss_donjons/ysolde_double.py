# -*- coding: utf-8 -*-
"""Double spectral d'Ysolde : point faible du bal des spectres. Exactement la meme comtesse (meme modele, meme texture) :
c'est a l'oeil des joueurs de trouver la vraie parmi celles qui valsent. Pas d'oeuf ni de nom propre (RESSOURCES = False).
Clips (ordre des points faibles) : repos = la valse sans fin, apparition (surgit de la brume), degats (frappee : elle se
dechire en hurlant), mort (se dissout en brume)."""
import entity_kit as ek
import ysolde

KEY = 'ysolde_double'
TITLE = 'Double d’Ysolde'
CLS = 'YsoldeDouble'
ENTITY_CLASS = 'DungeonWeakPoint'
VISIBLE_BOX = ysolde.VISIBLE_BOX
VIEW_SCALE = ysolde.VIEW_SCALE
SHEET_SCALE = ysolde.SHEET_SCALE
GIF_SCALE = ysolde.GIF_SCALE
RESSOURCES = False
FRAPPES = {}
COLORS = ysolde.COLORS


def build():
    m = ysolde.build()
    m.key, m.title = KEY, TITLE
    return m


def animations(m):
    ysolde.animations(m)
    keep = {a.name: a for a in m.animations}
    m.animations[:] = []
    rep = keep['tourne']
    rep.name = 'repos'
    rep.loop = 'loop'
    m.animations.append(rep)
    SC = ek.SC
    L = 'linear'
    P = ek.key_poses
    # --- apparition (1,2 s) : surgit de la brume en tournoyant, la robe se deploie
    a = m.anim('apparition', 1.2, 'once')
    P(a, [(0, {'racine': SC(0.05)}), (0.5, {'racine': SC(0.7)}), (0.9, {'racine': SC(1.06)}), (1.2, {'racine': SC(1)})], 'scale', bones=['racine'])
    P(a, [(0, {'racine': (0, 0, 0)}, L), (1.2, {'racine': (0, 540, 0)})], bones=['racine'])
    # --- degats (0,6 s) : frappee, la fausse comtesse se cabre et se dechire (le visage se tord, les bras s'ouvrent)
    a = m.anim('degats', 0.6, 'once')
    cri = {'torse': (24, 0, 0), 'tete': (40, 0, 0), 'menton': (36, 0, 0), 'bras_d': (130, 0, 80), 'bras_g': (130, 0, -80)}
    P(a, [(0, {}), (0.1, cri, L), (0.4, cri), (0.6, {})], bones=list(cri))
    P(a, [(0, {'racine': SC(1)}), (0.1, {'racine': SC(1.12)}, L), (0.6, {'racine': SC(1)})], 'scale', bones=['racine'])
    # --- mort (1,0 s, figee) : se dissout en brume, tournoie en retrecissant
    a = m.anim('mort', 1.0, 'hold')
    P(a, [(0, {'racine': SC(1)}), (0.3, {'racine': SC(1.1)}), (1.0, {'racine': SC(0.01)})], 'scale', bones=['racine'])
    P(a, [(0, {'racine': (0, 0, 0)}), (1.0, {'racine': (0, 360, 0)}, L)], bones=['racine'])
