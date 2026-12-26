#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Oeuf d'apparition de Borealis (boss).
Usage : python art/famille_glace/textures_borealis.py"""
import os

from textures_commun import GIVRE, GLACE, FOURRURE, PEAU, ITEM, oeuf, planche

if __name__ == '__main__':
    os.makedirs(ITEM, exist_ok=True)
    oeuf('borealis', FOURRURE[2:6], [GLACE[4], GIVRE[3]],
         [(4, 2, GLACE[4]), (6, 1, GLACE[5]), (8, 1, GLACE[5]), (10, 2, GLACE[4]), (5, 7, GIVRE[4]), (10, 7, GIVRE[4]),
          (5, 10, GLACE[5]), (5, 11, GLACE[4]), (10, 10, GLACE[5]), (10, 11, GLACE[4]), (7, 9, PEAU[0]), (8, 9, PEAU[0])])
    planche('borealis', [os.path.join(ITEM, 'borealis_spawn_egg.png')])
