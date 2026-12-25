"""Ecrit la documentation de planification : python docs.py DOSSIER_SORTIE"""
import json
import os
import sys

import plan

TYPES = [("ville", "Villes"), ("village", "Villages et points secondaires"), ("donjon", "Donjons"),
         ("arene", "Arenes de boss"), ("passage", "Passages"), ("poi", "Points d'interet"),
         ("mine", "Mines"), ("grotte", "Grottes")]


def main(out):
    os.makedirs(out, exist_ok=True)
    errs, notes = plan.validate()
    with open(os.path.join(out, "plan.json"), "w", encoding="utf-8") as f:
        json.dump(plan.to_json(), f, ensure_ascii=False, indent=1)
    L = ["# Aeloria — Phase 2 : planification", "",
         f"Controle automatique (`tools/aeloria_worlds/plan.py`) : **{'PASS' if not errs else 'FAIL'}**"
         " (100 secteurs, aucun chevauchement, chaque lieu dans sa region a au moins rayon + "
         f"{plan.WARP + 10} blocs du bord, aucun lieu qui empiete sur un autre, passages entre les bonnes regions, tout dans les limites).", ""]
    for e in errs:
        L.append(f"- ERREUR : {e}")
    L += ["## The Shattered Realms : 5000 × 5000, X/Z −2500 a 2499", "",
          "Colonnes A→J = ouest→est (X), lignes 1→10 = nord→sud (Z).", "",
          "### Regions", "", "| Region | Niveaux | X | Z | Secteurs |", "|---|---|---|---|---|"]
    js = plan.to_json()
    for k, r in js["regions"].items():
        secs = [s["secteur"] for s in js["secteurs"] if s["region"] == k]
        L.append(f"| {r['nom']} | {r['niveaux']} | {r['x'][0]} → {r['x'][1]} | {r['z'][0]} → {r['z'][1]} | {len(secs)} : {', '.join(secs)} |")
    L += ["", "### Grille des 100 secteurs", "", "| | " + " | ".join(plan.COLS) + " |", "|---" * 11 + "|"]
    g = plan.grid()
    short = {"START": "Start", "GOBLIN": "Gobelin", "ACID": "Acide", "BONE": "Os", "IGNIS": "Ignis",
             "FROST": "Givre", "VOID": "Néant", "CROWN": "Col", "CINDER": "Faille"}
    for r in range(10):
        L.append(f"| **{r + 1}** (Z {plan.WORLD_MIN + r * 500}) | " + " | ".join(short[g[r][c]] for c in range(10)) + " |")
    for t, title in TYPES:
        rows = [p for p in plan.POIS if p[2] == t]
        if not rows:
            continue
        L += ["", f"### {title}", "", "| Nom | Region | X | Z | Secteur | Emprise (rayon) |", "|---|---|---|---|---|---|"]
        for k, n, _, reg, x, z, rad in rows:
            c, rr = (x - plan.WORLD_MIN) // 500, (z - plan.WORLD_MIN) // 500
            L.append(f"| {n} | {plan.REGIONS[reg][0]} | {x} | {z} | {plan.sector_name(c, rr)} | {rad} |")
    L += ["", "### Transitions naturelles", "", "| Frontiere | Relief | Passage |", "|---|---|---|"]
    for (a, b), f in plan.BORDER_FEATURE.items():
        if f:
            closed = (a, b) in plan.CLOSED_BORDERS
            L.append(f"| {plan.REGIONS[a][0]} / {plan.REGIONS[b][0]} | {f} | {'fermee par le relief' if closed else 'route ouverte'} |")
    L += ["", "Les frontieres suivent la grille pour l'organisation, mais le terrain les deforme de ±"
          f"{plan.WARP} blocs (bruit multi-echelle) : aucune ligne droite visible.",
          "", "### Coordonnees ajoutees (non fixees par le cahier des charges)", "",
          "Les 21 positions du cahier des charges sont gardees telles quelles : aucune correction necessaire. "
          "J'ai place moi-meme les donjons, les arenes, les mines/grottes de depart et les reperes des passages (tableaux ci-dessus).",
          "", "### Arenes", "",
          "Les boss cites n'existent plus dans le mod (supprimes le 25/12). Les arenes sont dimensionnees par rang : "
          "mini-boss rayon 30, boss de region 35 a 50, titan 60, dragon final 70 (hauteur libre ≥ 25 a 45 blocs). "
          "Aucune creature n'est invoquee ; un repere (panneau + bloc technique) marque le point d'apparition prevu.",
          "", "## Aeloria Sanctuary : 500 × 500, X/Z −250 a 249", "",
          "| Zone | X | Z | Taille |", "|---|---|---|---|"]
    for k, n, x, z, hx, hz in plan.SANCTUARY:
        L.append(f"| {n} | {x} | {z} | {2 * hx} × {2 * hz} |")
    L += ["", "| Portail | X | Z |", "|---|---|---|"]
    for r, x, z in plan.PORTALS:
        L.append(f"| {plan.REGIONS[r][0]} | {x} | {z} |")
    L += ["", plan.PORTAL_NOTE, "",
          "Emplacements reserves (PNJ, marchands, quetes, services) : marques par des panneaux dans chaque batiment, "
          "sans systeme technique nouveau.", "",
          "## Plan de construction", "",
          "1. **Prototype (phase 3)** : secteur F6 (X 0→499, Z 0→499 : Riverwatch, sortie est d'Aetherfall) ; "
          "terrain + village + routes, test en jeu NeoForge 26.3, captures, mesure de temps et de taille.",
          "2. **Sanctuary (phase 4)** : terrain plat travaille, chateau, place, quartiers, portails.",
          "3. **Open world (phase 5)** : terrain complet puis region par region : Starting Lands, Goblin, Acid, Bone, Crown Pass, Frostheim, Ignis, Cinder Rift, The Void.",
          "4. **Donjons et arenes (phase 6)**, **exports (phase 7)**, **tests (phase 8)**.", ""]
    with open(os.path.join(out, "PLANIFICATION.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(L))
    print("PASS" if not errs else "FAIL")


if __name__ == "__main__":
    main(sys.argv[1])
