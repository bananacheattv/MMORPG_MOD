#!/usr/bin/env python3
"""Apparence d'armure armure_braise (cosmetique, categorie Armures) : voir kit_armure_skin."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from kit_armure_skin import armure


def build():
    return armure('armure_braise', 703, ('metal', 'obsidienne'), ('metal', 'or'), ('uni', 'lueur_rouge'), ('metal', 'dragon_rouge'), 'braise', 'Armure de braise : apparence.', cloth='membrane_braise', emblem=['....R....', '...RRR...', '..RYYYR..', '.RYbbbYR.', 'RYbwwwbYR', '.RYbbbYR.', '..RYYYR..', '...RRR...', '....R....'])
