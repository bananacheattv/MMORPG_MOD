# -*- coding: utf-8 -*-
"""Textures du boss Nihilarque, l'Archonte du Neant : oeuf d'apparition (les effets reprennent ceux de la famille :
taillade, vortex, failles, pointes, nova). Usage : python art/famille_end/textures_nihilarque.py"""
import os

from textures_commun import VIDE, OBSI, CHORUS, PIERRE, PURPUR, ITEM, oeuf

if __name__ == '__main__':
    os.makedirs(ITEM, exist_ok=True)
    # couronne de cristal, masque de pierre aux yeux de neant, coeur violet
    oeuf('nihilarque', OBSI[1:5], [PURPUR[4], VIDE[3]],
         [(5, 2, CHORUS[4]), (7, 1, CHORUS[5]), (8, 1, CHORUS[5]), (10, 2, CHORUS[4]), (6, 3, PIERRE[4]), (7, 3, PIERRE[4]), (8, 3, PIERRE[4]),
          (9, 3, PIERRE[4]), (6, 4, VIDE[5]), (9, 4, VIDE[5]), (7, 8, VIDE[5]), (8, 8, VIDE[5]), (7, 9, VIDE[4]), (8, 9, VIDE[4]),
          (4, 11, VIDE[3]), (11, 11, VIDE[3])])
