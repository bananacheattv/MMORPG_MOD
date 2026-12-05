#!/usr/bin/env python3
"""Apparence d'armure armure_paladin_solaire (cosmetique, categorie Armures) : voir kit_armure_skin."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from kit_armure_skin import armure


def build():
    return armure('armure_paladin_solaire', 701, ('metal', 'orchidee'), ('metal', 'argent'), ('uni', 'lueur_or'), ('metal', 'argent'), 'paladin', 'Armure du Paladin solaire : apparence detaillee (essai de style).', cloth='rar_mythique')
