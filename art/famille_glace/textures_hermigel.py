#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Oeuf d'apparition de l'Hermigel.
Usage : python art/famille_glace/textures_hermigel.py"""
import os

from textures_commun import GIVRE, GLACE, FOURRURE, PEAU, ITEM, oeuf, planche

if __name__ == '__main__':
    os.makedirs(ITEM, exist_ok=True)
    oeuf('hermigel', FOURRURE[3:7], [GLACE[3], GIVRE[3]],
         [(5, 2, GLACE[4]), (7, 1, GLACE[5]), (9, 2, GLACE[4]), (11, 3, GLACE[3]), (6, 7, GIVRE[4]), (9, 7, GIVRE[4]),
          (7, 9, PEAU[0]), (8, 9, PEAU[0]), (7, 10, PEAU[1]), (8, 10, PEAU[1])])
    planche('hermigel', [os.path.join(ITEM, 'hermigel_spawn_egg.png')])
