#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Oeuf d'apparition du Serpyre (ses effets reutilisent les textures du Djinnar et les particules communes).
Usage : python art/famille_feu/textures_serpyre.py"""
import os

from textures_commun import MAGMA, BASALTE, OBSI, ITEM, PART, oeuf

if __name__ == '__main__':
    os.makedirs(PART, exist_ok=True)
    os.makedirs(ITEM, exist_ok=True)
    oeuf('serpyre', [BASALTE[1], BASALTE[2], BASALTE[3], BASALTE[4]], [MAGMA[3], MAGMA[2]],
         [(4, 4, MAGMA[4]), (5, 5, MAGMA[4]), (6, 6, MAGMA[3]), (7, 7, MAGMA[4]), (8, 8, MAGMA[3]), (9, 9, MAGMA[4]), (10, 10, MAGMA[3]),
          (11, 11, MAGMA[4]), (6, 3, MAGMA[5]), (9, 3, MAGMA[5]), (7, 12, OBSI[3]), (8, 13, OBSI[3])])
