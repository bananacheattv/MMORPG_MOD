"""Plan unique des deux mondes d'Aeloria (Sanctuary + The Shattered Realms).

Toutes les coordonnees sont en blocs Minecraft (X vers l'est, Z vers le sud ; Z negatif = nord).
Ce fichier est la seule source de verite : cartes, generateur et controles le lisent.
Lancer `python plan.py` pour verifier le plan (sortie PASS/FAIL).
"""
from __future__ import annotations

import json
import math
import sys

# ---------------------------------------------------------------- open world
WORLD_MIN, WORLD_MAX = -2500, 2499          # inclusif
SECTOR = 500
WARP = 90                                    # deformation max des frontieres (blocs), lue par les cartes et le terrain
GRID = 10                                    # 10 x 10 secteurs
COLS = "ABCDEFGHIJ"                          # colonne = X (ouest -> est), ligne 1..10 = Z (nord -> sud)

REGIONS = {
    # cle: (nom, niveaux, colonnes, lignes, couleur carte)
    "START":  ("Starting Lands",  "1-10",  range(4, 6), range(3, 7),  (126, 176, 84)),
    "GOBLIN": ("Goblin Territory", "10-20", range(0, 4), range(4, 6),  (120, 112, 58)),
    "ACID":   ("Acid Wastes",     "20-30", range(6, 10), range(4, 6), (150, 186, 40)),
    "BONE":   ("Bone Kingdom",    "25-35", range(6, 10), range(0, 4), (150, 146, 138)),
    "IGNIS":  ("Ignis",           "30-40", range(0, 4), range(6, 10), (176, 58, 34)),
    "FROST":  ("Frostheim",       "35-45", range(0, 4), range(0, 4),  (196, 222, 240)),
    "VOID":   ("The Void",        "45-50", range(6, 10), range(6, 10), (96, 52, 150)),
    "CROWN":  ("Crown Pass",      "35-40", range(4, 6), range(0, 3),  (110, 120, 132)),
    "CINDER": ("Cinder Rift",     "40-45", range(4, 6), range(7, 10), (122, 60, 96)),
}
PASSES = {"CROWN": ("FROST", "BONE"), "CINDER": ("IGNIS", "VOID")}

# Frontieres qui doivent etre fermees par le relief (la zone de depart ne doit pas donner
# directement sur des regions de haut niveau) et frontieres ouvertes (routes).
CLOSED_BORDERS = [("START", "FROST"), ("START", "BONE"), ("START", "IGNIS"), ("START", "VOID"),
                  ("GOBLIN", "FROST"), ("GOBLIN", "IGNIS"), ("ACID", "VOID")]
BORDER_FEATURE = {
    ("START", "FROST"): "crete rocheuse enneigee", ("START", "BONE"): "falaises et ravin",
    ("START", "IGNIS"): "coulee de basalte", ("START", "VOID"): "gouffre aux cristaux",
    ("GOBLIN", "FROST"): "chaine de montagnes (col ferme)", ("GOBLIN", "IGNIS"): "canyon de cendres",
    ("ACID", "VOID"): "falaises effondrees", ("ACID", "BONE"): "riviere morte (gue ouvert)",
    ("START", "GOBLIN"): "foret et riviere (pont)", ("START", "ACID"): "marais (chaussee)",
    ("START", "CROWN"): "contreforts (route du col)", ("START", "CINDER"): "plaine brulee (route)",
    ("CROWN", "FROST"): "col montagneux", ("CROWN", "BONE"): "col montagneux",
    ("CINDER", "IGNIS"): "falaises volcaniques", ("CINDER", "VOID"): "fissures lumineuses",
    ("FROST", "BONE"): None, ("IGNIS", "VOID"): None,
}

# Points d'interet : (cle, nom, type, region, x, z, rayon au sol)
# type : ville, village, poi, donjon, arene, passage, mine, grotte
POIS = [
    # Starting Lands
    ("aetherfall", "Aetherfall", "ville", "START", 0, 0, 140),
    ("greenhaven", "Greenhaven", "village", "START", -300, -250, 70),
    ("riverwatch", "Riverwatch", "village", "START", 300, 250, 70),
    ("ruines_anciennes", "Ruines anciennes", "poi", "START", -180, -640, 50),
    ("petite_mine", "Petite mine", "mine", "START", -320, 520, 40),
    ("grotte_apprentissage", "Grotte d'apprentissage", "grotte", "START", 250, 660, 50),
    ("donjon_ruines", "Premier donjon : Crypte des Ruines", "donjon", "START", 220, -780, 70),
    ("arene_gardien", "Arene du Gardien des ruines", "arene", "START", 220, -860, 30),
    # Goblin Territory
    ("goblin_hold", "Goblin Hold", "ville", "GOBLIN", -1700, 0, 130),
    ("village_chasseurs", "Village de chasseurs", "village", "GOBLIN", -1100, 300, 70),
    ("camp_militaire", "Camp militaire", "village", "GOBLIN", -2200, -200, 80),
    ("mine_abandonnee", "Mine abandonnee", "donjon", "GOBLIN", -800, -300, 60),
    ("grotte_chamans", "Grotte des chamans", "donjon", "GOBLIN", -1400, -320, 60),
    ("forteresse_clans", "Forteresse des clans", "donjon", "GOBLIN", -2050, 300, 90),
    ("arene_warlord", "Arene du Goblin Warlord (dans la forteresse)", "arene", "GOBLIN", -2050, 330, 35),
    # Acid Wastes
    ("acid_haven", "Acid Haven", "ville", "ACID", 1600, 0, 130),
    ("raffinerie", "Raffinerie", "village", "ACID", 2100, -250, 80),
    ("marais", "Marais", "village", "ACID", 1000, 250, 80),
    ("laboratoire_oublie", "Laboratoire oublie", "donjon", "ACID", 1250, -300, 60),
    ("egouts_toxiques", "Egouts toxiques", "donjon", "ACID", 1650, 300, 60),
    ("nid_mutants", "Nid des mutants", "donjon", "ACID", 2250, 250, 70),
    ("arene_colossus", "Arene de l'Acid Colossus", "arene", "ACID", 2250, 150, 40),
    # Bone Kingdom
    ("necropolis", "Necropolis", "ville", "BONE", 1700, -1700, 150),
    ("cimetiere", "Cimetiere", "village", "BONE", 1100, -1100, 80),
    ("forteresse_osseuse", "Forteresse osseuse", "village", "BONE", 2200, -1900, 90),
    ("catacombes_royales", "Catacombes royales", "donjon", "BONE", 1500, -2150, 80),
    ("crypte_chevaliers", "Crypte des chevaliers", "donjon", "BONE", 900, -1700, 60),
    ("ossuaire", "Ossuaire", "donjon", "BONE", 1950, -1050, 60),
    ("arene_skeleton_king", "Arene royale du Skeleton King", "arene", "BONE", 1500, -2260, 45),
    # Ignis
    ("ignis_fortress", "Ignis Fortress", "ville", "IGNIS", -1700, 1700, 140),
    ("volcan", "Volcan", "poi", "IGNIS", -2100, 2200, 120),
    ("forge_demoniaque", "Forge demoniaque", "village", "IGNIS", -1100, 1200, 80),
    ("temple_lave", "Temple de lave", "donjon", "IGNIS", -2150, 1000, 60),
    ("forge_damnes", "Forge des damnes", "donjon", "IGNIS", -850, 1850, 60),
    ("antre_dragon", "Antre du dragon", "donjon", "IGNIS", -1400, 2250, 70),
    ("arene_demon_lord", "Arene volcanique de l'Ignis Demon Lord (caldeira)", "arene", "IGNIS", -2100, 2200, 50),
    # Frostheim
    ("frostheim_citadel", "Frostheim Citadel", "ville", "FROST", -1700, -1700, 150),
    ("glacier", "Glacier", "poi", "FROST", -1100, -2000, 110),
    ("forteresse_gelee", "Forteresse gelee", "village", "FROST", -2200, -1400, 90),
    ("temple_gele", "Temple gele", "donjon", "FROST", -2150, -2200, 60),
    ("cavernes_cristallines", "Cavernes cristallines", "donjon", "FROST", -900, -1250, 70),
    ("tombe_titan", "Tombe du titan", "donjon", "FROST", -1450, -2280, 80),
    ("arene_frost_titan", "Arene geante du Frost Titan", "arene", "FROST", -1450, -2280, 60),
    # The Void
    ("void_sanctuary", "Void Sanctuary", "ville", "VOID", 1700, 1700, 150),
    ("temple_flottant", "Temple flottant", "poi", "VOID", 1100, 1200, 80),
    ("grande_faille", "Grande faille", "poi", "VOID", 2200, 1700, 120),
    ("temple_neant", "Temple du neant", "donjon", "VOID", 2150, 1000, 60),
    ("labyrinthe", "Labyrinthe dimensionnel", "donjon", "VOID", 900, 2100, 80),
    ("sanctuaire_dragon", "Sanctuaire du dragon", "donjon", "VOID", 1650, 2250, 80),
    ("arene_void_dragon", "Arene finale du Void Dragon", "arene", "VOID", 1650, 2250, 70),
    # Passages
    ("fort_couronne", "Crown Pass : Fort de la Couronne", "passage", "CROWN", 0, -1750, 70),
    ("tour_couronne_o", "Crown Pass : tour de garde ouest", "poi", "CROWN", -330, -1850, 25),
    ("tour_couronne_e", "Crown Pass : tour de garde est", "poi", "CROWN", 330, -1650, 25),
    ("pont_couronne", "Crown Pass : pont du ravin", "poi", "CROWN", -60, -2150, 30),
    ("pont_cendres", "Cinder Rift : Pont des Cendres", "passage", "CINDER", 0, 1750, 70),
    ("ruines_cendres", "Cinder Rift : ruines anciennes", "poi", "CINDER", -300, 1500, 40),
    ("fissure_lumineuse", "Cinder Rift : fissure lumineuse", "poi", "CINDER", 280, 2050, 40),
]
# Les arenes peuvent etre DANS leur donjon (meme centre) : on ne controle pas leur ecart.
ARENA_IN = {"arene_gardien": "donjon_ruines", "arene_warlord": "forteresse_clans", "arene_colossus": "nid_mutants",
            "arene_skeleton_king": "catacombes_royales", "arene_demon_lord": "volcan",
            "arene_frost_titan": "tombe_titan", "arene_void_dragon": "sanctuaire_dragon"}

# Routes principales (suivront le relief ; ici, etapes de passage)
ROUTES = [
    ("aetherfall", "greenhaven"), ("aetherfall", "riverwatch"), ("aetherfall", "village_chasseurs"),
    ("village_chasseurs", "goblin_hold"), ("goblin_hold", "camp_militaire"), ("aetherfall", "marais"),
    ("marais", "acid_haven"), ("acid_haven", "raffinerie"), ("aetherfall", "fort_couronne"),
    ("fort_couronne", "frostheim_citadel"), ("fort_couronne", "necropolis"), ("aetherfall", "pont_cendres"),
    ("pont_cendres", "ignis_fortress"), ("pont_cendres", "void_sanctuary"), ("acid_haven", "cimetiere"),
    ("cimetiere", "necropolis"), ("goblin_hold", "forteresse_gelee"), ("goblin_hold", "temple_lave"),
    ("temple_lave", "ignis_fortress"), ("forteresse_gelee", "frostheim_citadel"), ("acid_haven", "temple_neant"),
    ("temple_neant", "void_sanctuary"),
]

# ---------------------------------------------------------------- spawn (monde 1)
SANCTUARY_MIN, SANCTUARY_MAX = -250, 249
SANCTUARY_RIM = 34          # ceinture de montagnes qui ferme le spawn (aucun quartier dedans)
SANCTUARY = [
    # cle, nom, x, z, demi-largeur, demi-profondeur
    ("chateau", "Chateau d'Aeloria (point central)", 0, -150, 75, 65),
    ("statue_n", "Statue monumentale (allee du chateau)", 0, -62, 8, 8),
    ("place", "Grande place principale", 0, 5, 45, 40),
    ("marchand", "Quartier marchand", 140, 5, 65, 55),
    ("guilde", "Guilde des aventuriers", -140, 5, 55, 50),
    ("portails", "Cercle des portails (7 portails)", 0, 140, 74, 74),
    ("sanctuaire", "Sanctuaire magique (centre du cercle)", 0, 140, 38, 38),
    ("residentiel", "Quartier residentiel", -160, 150, 55, 62),
    ("jardins", "Jardins et fontaines", 160, 150, 55, 62),
    ("rassemblement", "Amphitheatre de rassemblement", -160, -155, 50, 50),
    ("caserne", "Caserne et ecuries (decor)", 160, -155, 50, 50),
]
SANCTUARY_NESTED = {("sanctuaire", "portails")}
# 7 portails sur un cercle de 66 blocs autour du sanctuaire (0, 140), l'arc nord reste libre pour l'allee de la place.
PORTALS = [(_r, round(66 * math.sin(math.radians(a))), 140 + round(66 * math.cos(math.radians(a))))
           for _r, a in zip(["GOBLIN", "IGNIS", "CINDER", "VOID", "ACID", "START", "CROWN"], (-120, -80, -40, 40, 80, 120, 0))]
PORTAL_NOTE = ("7 portails : zone de depart, Goblin, Acid, Ignis, The Void, Crown Pass (vers Frostheim et Bone Kingdom) "
               "et Cinder Rift (vers Ignis et The Void). Les regions de haut niveau se rejoignent aussi par la route.")


def region_of(x: int, z: int) -> str | None:
    if not (WORLD_MIN <= x <= WORLD_MAX and WORLD_MIN <= z <= WORLD_MAX):
        return None
    c, r = (x - WORLD_MIN) // SECTOR, (z - WORLD_MIN) // SECTOR
    for k, (_, _, cols, rows, _) in REGIONS.items():
        if c in cols and r in rows:
            return k
    return None


def sector_name(c: int, r: int) -> str:
    return f"{COLS[c]}{r + 1}"


def sector_bounds(c: int, r: int):
    x0, z0 = WORLD_MIN + c * SECTOR, WORLD_MIN + r * SECTOR
    return x0, z0, x0 + SECTOR - 1, z0 + SECTOR - 1


def grid():
    return [[region_of(WORLD_MIN + c * SECTOR, WORLD_MIN + r * SECTOR) for c in range(GRID)] for r in range(GRID)]


def edge_distance(x, z, reg):
    """Distance (Chebyshev, pas de 5) au bord de la region ou du monde."""
    for d in range(0, 1200, 5):
        for dx, dz in ((d, 0), (-d, 0), (0, d), (0, -d), (d, d), (-d, d), (d, -d), (-d, -d)):
            if region_of(x + dx, z + dz) != reg:
                return d
    return 1200


def adjacent(a, b):
    g = grid()
    for r in range(GRID):
        for c in range(GRID):
            if g[r][c] != a:
                continue
            for dc, dr in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                cc, rr = c + dc, r + dr
                if 0 <= cc < GRID and 0 <= rr < GRID and g[rr][cc] == b:
                    return True
    return False


def validate():
    errors, notes = [], []
    g = grid()
    cells = [g[r][c] for r in range(GRID) for c in range(GRID)]
    if None in cells:
        errors.append("secteur sans region")
    if len(cells) != 100:
        errors.append("la grille n'a pas 100 secteurs")
    # chevauchement : un secteur ne peut appartenir qu'a une region
    seen = {}
    for k, (_, _, cols, rows, _) in REGIONS.items():
        for c in cols:
            for r in rows:
                if (c, r) in seen:
                    errors.append(f"chevauchement {sector_name(c, r)} : {seen[(c, r)]} et {k}")
                seen[(c, r)] = k
    for p, (a, b) in PASSES.items():
        if not (adjacent(p, a) and adjacent(p, b)):
            errors.append(f"le passage {p} ne relie pas {a} et {b}")
    for key, name, typ, reg, x, z, rad in POIS:
        got = region_of(x, z)
        if got is None:
            errors.append(f"{name} hors du monde ({x},{z})")
            continue
        if got != reg:
            errors.append(f"{name} ({x},{z}) est en {got}, attendu {reg}")
        e = edge_distance(x, z, reg)
        if e < rad + WARP + 10:
            errors.append(f"{name} : emprise {rad} trop pres du bord ({e} blocs)")
    main = [p for p in POIS if p[0] not in ARENA_IN]
    for i, a in enumerate(main):
        for b in main[i + 1:]:
            d = math.hypot(a[4] - b[4], a[5] - b[5])
            if d < a[6] + b[6] + 30:
                errors.append(f"{a[1]} et {b[1]} se chevauchent ({d:.0f} blocs)")
    for arena, host in ARENA_IN.items():
        a = next(p for p in POIS if p[0] == arena)
        h = next(p for p in POIS if p[0] == host)
        if math.hypot(a[4] - h[4], a[5] - h[5]) + a[6] > h[6] + a[6] + 120:
            errors.append(f"{a[1]} trop loin de {h[1]}")
    keys = {p[0] for p in POIS}
    for a, b in ROUTES:
        if a not in keys or b not in keys:
            errors.append(f"route vers un lieu inconnu {a}-{b}")
    for a, b in CLOSED_BORDERS:
        if not adjacent(a, b) and not _touch_corner(a, b):
            notes.append(f"frontiere fermee {a}/{b} : pas de contact")
    # spawn
    for key, name, x, z, hx, hz in SANCTUARY:
        m = SANCTUARY_RIM
        if not (SANCTUARY_MIN + m <= x - hx and x + hx <= SANCTUARY_MAX - m and SANCTUARY_MIN + m <= z - hz and z + hz <= SANCTUARY_MAX - m):
            errors.append(f"Sanctuary : {name} empiete sur la ceinture de montagnes ({m} blocs) ou sort des 500x500")
    for i, a in enumerate(SANCTUARY):
        for b in SANCTUARY[i + 1:]:
            if (a[0], b[0]) in SANCTUARY_NESTED or (b[0], a[0]) in SANCTUARY_NESTED:
                continue
            if abs(a[2] - b[2]) < a[4] + b[4] + 6 and abs(a[3] - b[3]) < a[5] + b[5] + 6:
                if not (a[0] == "portails" or b[0] == "portails") or _rect_hits_circle(a if b[0] == "portails" else b):
                    errors.append(f"Sanctuary : {a[1]} et {b[1]} se chevauchent")
    for reg, x, z in PORTALS:
        if reg not in REGIONS:
            errors.append(f"portail vers region inconnue {reg}")
        if not (SANCTUARY_MIN + 10 <= z <= SANCTUARY_MAX - 10):
            errors.append(f"portail {reg} trop pres du bord")
    return errors, notes


def _rect_hits_circle(rect):
    ring = next(s for s in SANCTUARY if s[0] == "portails")
    cx, cz, rad = ring[2], ring[3], ring[4]
    nx = min(max(cx, rect[2] - rect[4]), rect[2] + rect[4])
    nz = min(max(cz, rect[3] - rect[5]), rect[3] + rect[5])
    return math.hypot(nx - cx, nz - cz) < rad + 4


def _touch_corner(a, b):
    g = grid()
    for r in range(GRID - 1):
        for c in range(GRID - 1):
            q = {g[r][c], g[r][c + 1], g[r + 1][c], g[r + 1][c + 1]}
            if a in q and b in q:
                return True
    return False


def to_json():
    g = grid()
    return {
        "monde": {"nom": "Aeloria: The Shattered Realms", "min": WORLD_MIN, "max": WORLD_MAX, "secteur": SECTOR},
        "regions": {k: {"nom": v[0], "niveaux": v[1],
                        "x": [WORLD_MIN + v[2].start * SECTOR, WORLD_MIN + v[2].stop * SECTOR - 1],
                        "z": [WORLD_MIN + v[3].start * SECTOR, WORLD_MIN + v[3].stop * SECTOR - 1]}
                    for k, v in REGIONS.items()},
        "secteurs": [{"secteur": sector_name(c, r), "region": g[r][c],
                      "x": [sector_bounds(c, r)[0], sector_bounds(c, r)[2]],
                      "z": [sector_bounds(c, r)[1], sector_bounds(c, r)[3]]}
                     for r in range(GRID) for c in range(GRID)],
        "lieux": [{"cle": k, "nom": n, "type": t, "region": r, "x": x, "z": z, "rayon": rad}
                  for k, n, t, r, x, z, rad in POIS],
        "routes": ROUTES,
        "frontieres": [{"a": a, "b": b, "relief": f} for (a, b), f in BORDER_FEATURE.items() if f],
        "sanctuary": {"min": SANCTUARY_MIN, "max": SANCTUARY_MAX,
                      "zones": [{"cle": k, "nom": n, "x": x, "z": z, "demi_x": hx, "demi_z": hz}
                                for k, n, x, z, hx, hz in SANCTUARY],
                      "portails": [{"region": r, "x": x, "z": z} for r, x, z in PORTALS], "note": PORTAL_NOTE},
    }


if __name__ == "__main__":
    errs, notes = validate()
    for n in notes:
        print("NOTE", n)
    for e in errs:
        print("ERREUR", e)
    if len(sys.argv) > 1:
        with open(sys.argv[1], "w", encoding="utf-8") as f:
            json.dump(to_json(), f, ensure_ascii=False, indent=1)
    print("PASS" if not errs else f"FAIL ({len(errs)})")
    sys.exit(1 if errs else 0)
