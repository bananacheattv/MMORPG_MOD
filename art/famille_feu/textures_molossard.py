#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Oeuf d'apparition du Molossard (ses effets reutilisent les textures du Djinnar et les particules communes).
Usage : python art/famille_feu/textures_molossard.py"""
import os

from textures_commun import MAGMA, BASALTE, OBSI, ITEM, PART, oeuf

if __name__ == '__main__':
    os.makedirs(PART, exist_ok=True)
    os.makedirs(ITEM, exist_ok=True)
    oeuf('molossard', [OBSI[2], BASALTE[2], BASALTE[3], OBSI[3]], [MAGMA[3], MAGMA[4]],
         [(5, 3, MAGMA[5]), (6, 3, MAGMA[4]), (7, 2, MAGMA[5]), (8, 3, MAGMA[4]), (9, 2, MAGMA[5]), (10, 3, MAGMA[4]),
          (6, 7, MAGMA[5]), (9, 7, MAGMA[5]), (7, 10, BASALTE[4]), (8, 10, BASALTE[4]), (5, 12, MAGMA[3]), (10, 12, MAGMA[3])])
