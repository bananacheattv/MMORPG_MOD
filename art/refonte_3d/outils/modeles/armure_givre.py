#!/usr/bin/env python3
"""Apparence d'armure armure_givre (cosmetique, categorie Armures) : voir kit_armure_skin."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from kit_armure_skin import armure


def build():
    return armure('armure_givre', 707, ('metal', 'acier_bleu'), ('metal', 'argent'), ('uni', 'lueur_bleue'), ('metal', 'givre_bleu'), 'givre', 'Armure de la sentinelle de givre : apparence.', cloth='givre_bleu', emblem=['....C....', '.C..C..C.', '..CBCBC..', '...BCB...', 'CCCCDCCCC', '...BCB...', '..CBCBC..', '.C..C..C.', '....C....'])
