"""Verifie que chaque bloc de la palette existe : vanilla (blockstates du jar client 26.3) ou mod (assets/mmorpg/blockstates)."""
from __future__ import annotations

import glob
import os
import zipfile

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..")
JAR = os.path.expanduser("~/.gradle/caches/neoformruntime/artifacts/minecraft_26.3_client.jar")


def known_blocks(jar=JAR):
    names = set()
    if os.path.exists(jar):
        with zipfile.ZipFile(jar) as z:
            for n in z.namelist():
                if n.startswith("assets/minecraft/blockstates/") and n.endswith(".json"):
                    names.add("minecraft:" + os.path.basename(n)[:-5])
    for f in glob.glob(os.path.join(ROOT, "src/main/resources/assets/mmorpg/blockstates/*.json")):
        names.add("mmorpg:" + os.path.basename(f)[:-5])
    names.add("minecraft:air")
    return names


def check(states, jar=JAR):
    """Renvoie la liste des blocs inconnus (vide si tout existe) ; None si le jar vanilla est absent."""
    if not os.path.exists(jar):
        return None
    k = known_blocks(jar)
    return sorted({s.split("[")[0] for s in states} - k)
