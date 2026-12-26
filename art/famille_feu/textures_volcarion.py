#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Oeuf d'apparition du Volcarion (ses effets reutilisent les textures du Djinnar et les particules communes).
Usage : python art/famille_feu/textures_volcarion.py"""
import os

from textures_commun import MAGMA, BASALTE, OBSI, ITEM, PART, oeuf

if __name__ == '__main__':
    os.makedirs(PART, exist_ok=True)
    os.makedirs(ITEM, exist_ok=True)
    oeuf('volcarion', [BASALTE[1], BASALTE[2], BASALTE[3], BASALTE[1]], [MAGMA[4], MAGMA[3]],
         [(7, 6, MAGMA[5]), (8, 6, MAGMA[5]), (7, 7, MAGMA[5]), (8, 7, MAGMA[5]), (6, 6, OBSI[3]), (9, 6, OBSI[3]), (6, 7, OBSI[3]), (9, 7, OBSI[3]),
          (5, 2, OBSI[4]), (10, 2, OBSI[4]), (7, 2, MAGMA[5]), (8, 1, MAGMA[5]), (4, 11, MAGMA[3]), (11, 11, MAGMA[3]), (7, 12, MAGMA[4])])
