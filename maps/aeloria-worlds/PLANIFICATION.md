# Aeloria — Phase 2 : planification

Controle automatique (`tools/aeloria_worlds/plan.py`) : **PASS** (100 secteurs, aucun chevauchement, chaque lieu dans sa region a au moins rayon + 100 blocs du bord, aucun lieu qui empiete sur un autre, passages entre les bonnes regions, tout dans les limites).

## The Shattered Realms : 5000 × 5000, X/Z −2500 a 2499

Colonnes A→J = ouest→est (X), lignes 1→10 = nord→sud (Z).

### Regions

| Region | Niveaux | X | Z | Secteurs |
|---|---|---|---|---|
| Starting Lands | 1-10 | -500 → 499 | -1000 → 999 | 8 : E4, F4, E5, F5, E6, F6, E7, F7 |
| Goblin Territory | 10-20 | -2500 → -501 | -500 → 499 | 8 : A5, B5, C5, D5, A6, B6, C6, D6 |
| Acid Wastes | 20-30 | 500 → 2499 | -500 → 499 | 8 : G5, H5, I5, J5, G6, H6, I6, J6 |
| Bone Kingdom | 25-35 | 500 → 2499 | -2500 → -501 | 16 : G1, H1, I1, J1, G2, H2, I2, J2, G3, H3, I3, J3, G4, H4, I4, J4 |
| Ignis | 30-40 | -2500 → -501 | 500 → 2499 | 16 : A7, B7, C7, D7, A8, B8, C8, D8, A9, B9, C9, D9, A10, B10, C10, D10 |
| Frostheim | 35-45 | -2500 → -501 | -2500 → -501 | 16 : A1, B1, C1, D1, A2, B2, C2, D2, A3, B3, C3, D3, A4, B4, C4, D4 |
| The Void | 45-50 | 500 → 2499 | 500 → 2499 | 16 : G7, H7, I7, J7, G8, H8, I8, J8, G9, H9, I9, J9, G10, H10, I10, J10 |
| Crown Pass | 35-40 | -500 → 499 | -2500 → -1001 | 6 : E1, F1, E2, F2, E3, F3 |
| Cinder Rift | 40-45 | -500 → 499 | 1000 → 2499 | 6 : E8, F8, E9, F9, E10, F10 |

### Grille des 100 secteurs

| | A | B | C | D | E | F | G | H | I | J |
|---|---|---|---|---|---|---|---|---|---|---|
| **1** (Z -2500) | Givre | Givre | Givre | Givre | Col | Col | Os | Os | Os | Os |
| **2** (Z -2000) | Givre | Givre | Givre | Givre | Col | Col | Os | Os | Os | Os |
| **3** (Z -1500) | Givre | Givre | Givre | Givre | Col | Col | Os | Os | Os | Os |
| **4** (Z -1000) | Givre | Givre | Givre | Givre | Start | Start | Os | Os | Os | Os |
| **5** (Z -500) | Gobelin | Gobelin | Gobelin | Gobelin | Start | Start | Acide | Acide | Acide | Acide |
| **6** (Z 0) | Gobelin | Gobelin | Gobelin | Gobelin | Start | Start | Acide | Acide | Acide | Acide |
| **7** (Z 500) | Ignis | Ignis | Ignis | Ignis | Start | Start | Néant | Néant | Néant | Néant |
| **8** (Z 1000) | Ignis | Ignis | Ignis | Ignis | Faille | Faille | Néant | Néant | Néant | Néant |
| **9** (Z 1500) | Ignis | Ignis | Ignis | Ignis | Faille | Faille | Néant | Néant | Néant | Néant |
| **10** (Z 2000) | Ignis | Ignis | Ignis | Ignis | Faille | Faille | Néant | Néant | Néant | Néant |

### Villes

| Nom | Region | X | Z | Secteur | Emprise (rayon) |
|---|---|---|---|---|---|
| Aetherfall | Starting Lands | 0 | 0 | F6 | 140 |
| Goblin Hold | Goblin Territory | -1700 | 0 | B6 | 130 |
| Acid Haven | Acid Wastes | 1600 | 0 | I6 | 130 |
| Necropolis | Bone Kingdom | 1700 | -1700 | I2 | 150 |
| Ignis Fortress | Ignis | -1700 | 1700 | B9 | 140 |
| Frostheim Citadel | Frostheim | -1700 | -1700 | B2 | 150 |
| Void Sanctuary | The Void | 1700 | 1700 | I9 | 150 |

### Villages et points secondaires

| Nom | Region | X | Z | Secteur | Emprise (rayon) |
|---|---|---|---|---|---|
| Greenhaven | Starting Lands | -300 | -250 | E5 | 70 |
| Riverwatch | Starting Lands | 300 | 250 | F6 | 70 |
| Village de chasseurs | Goblin Territory | -1100 | 300 | C6 | 70 |
| Camp militaire | Goblin Territory | -2200 | -200 | A5 | 80 |
| Raffinerie | Acid Wastes | 2100 | -250 | J5 | 80 |
| Marais | Acid Wastes | 1000 | 250 | H6 | 80 |
| Cimetiere | Bone Kingdom | 1100 | -1100 | H3 | 80 |
| Forteresse osseuse | Bone Kingdom | 2200 | -1900 | J2 | 90 |
| Forge demoniaque | Ignis | -1100 | 1200 | C8 | 80 |
| Forteresse gelee | Frostheim | -2200 | -1400 | A3 | 90 |

### Donjons

| Nom | Region | X | Z | Secteur | Emprise (rayon) |
|---|---|---|---|---|---|
| Premier donjon : Crypte des Ruines | Starting Lands | 220 | -780 | F4 | 70 |
| Mine abandonnee | Goblin Territory | -800 | -300 | D5 | 60 |
| Grotte des chamans | Goblin Territory | -1400 | -320 | C5 | 60 |
| Forteresse des clans | Goblin Territory | -2050 | 300 | A6 | 90 |
| Laboratoire oublie | Acid Wastes | 1250 | -300 | H5 | 60 |
| Egouts toxiques | Acid Wastes | 1650 | 300 | I6 | 60 |
| Nid des mutants | Acid Wastes | 2250 | 250 | J6 | 70 |
| Catacombes royales | Bone Kingdom | 1500 | -2150 | I1 | 80 |
| Crypte des chevaliers | Bone Kingdom | 900 | -1700 | G2 | 60 |
| Ossuaire | Bone Kingdom | 1950 | -1050 | I3 | 60 |
| Temple de lave | Ignis | -2150 | 1000 | A8 | 60 |
| Forge des damnes | Ignis | -850 | 1850 | D9 | 60 |
| Antre du dragon | Ignis | -1400 | 2250 | C10 | 70 |
| Temple gele | Frostheim | -2150 | -2200 | A1 | 60 |
| Cavernes cristallines | Frostheim | -900 | -1250 | D3 | 70 |
| Tombe du titan | Frostheim | -1450 | -2280 | C1 | 80 |
| Temple du neant | The Void | 2150 | 1000 | J8 | 60 |
| Labyrinthe dimensionnel | The Void | 900 | 2100 | G10 | 80 |
| Sanctuaire du dragon | The Void | 1650 | 2250 | I10 | 80 |

### Arenes de boss

| Nom | Region | X | Z | Secteur | Emprise (rayon) |
|---|---|---|---|---|---|
| Arene du Gardien des ruines | Starting Lands | 220 | -860 | F4 | 30 |
| Arene du Goblin Warlord (dans la forteresse) | Goblin Territory | -2050 | 330 | A6 | 35 |
| Arene de l'Acid Colossus | Acid Wastes | 2250 | 150 | J6 | 40 |
| Arene royale du Skeleton King | Bone Kingdom | 1500 | -2260 | I1 | 45 |
| Arene volcanique de l'Ignis Demon Lord (caldeira) | Ignis | -2100 | 2200 | A10 | 50 |
| Arene geante du Frost Titan | Frostheim | -1450 | -2280 | C1 | 60 |
| Arene finale du Void Dragon | The Void | 1650 | 2250 | I10 | 70 |

### Passages

| Nom | Region | X | Z | Secteur | Emprise (rayon) |
|---|---|---|---|---|---|
| Crown Pass : Fort de la Couronne | Crown Pass | 0 | -1750 | F2 | 70 |
| Cinder Rift : Pont des Cendres | Cinder Rift | 0 | 1750 | F9 | 70 |

### Points d'interet

| Nom | Region | X | Z | Secteur | Emprise (rayon) |
|---|---|---|---|---|---|
| Ruines anciennes | Starting Lands | -180 | -640 | E4 | 50 |
| Volcan | Ignis | -2100 | 2200 | A10 | 120 |
| Glacier | Frostheim | -1100 | -2000 | C2 | 110 |
| Temple flottant | The Void | 1100 | 1200 | H8 | 80 |
| Grande faille | The Void | 2200 | 1700 | J9 | 120 |
| Crown Pass : tour de garde ouest | Crown Pass | -330 | -1850 | E2 | 25 |
| Crown Pass : tour de garde est | Crown Pass | 330 | -1650 | F2 | 25 |
| Crown Pass : pont du ravin | Crown Pass | -60 | -2150 | E1 | 30 |
| Cinder Rift : ruines anciennes | Cinder Rift | -300 | 1500 | E9 | 40 |
| Cinder Rift : fissure lumineuse | Cinder Rift | 280 | 2050 | F10 | 40 |

### Mines

| Nom | Region | X | Z | Secteur | Emprise (rayon) |
|---|---|---|---|---|---|
| Petite mine | Starting Lands | -320 | 520 | E7 | 40 |

### Grottes

| Nom | Region | X | Z | Secteur | Emprise (rayon) |
|---|---|---|---|---|---|
| Grotte d'apprentissage | Starting Lands | 250 | 660 | F7 | 50 |

### Transitions naturelles

| Frontiere | Relief | Passage |
|---|---|---|
| Starting Lands / Frostheim | crete rocheuse enneigee | fermee par le relief |
| Starting Lands / Bone Kingdom | falaises et ravin | fermee par le relief |
| Starting Lands / Ignis | coulee de basalte | fermee par le relief |
| Starting Lands / The Void | gouffre aux cristaux | fermee par le relief |
| Goblin Territory / Frostheim | chaine de montagnes (col ferme) | fermee par le relief |
| Goblin Territory / Ignis | canyon de cendres | fermee par le relief |
| Acid Wastes / The Void | falaises effondrees | fermee par le relief |
| Acid Wastes / Bone Kingdom | riviere morte (gue ouvert) | route ouverte |
| Starting Lands / Goblin Territory | foret et riviere (pont) | route ouverte |
| Starting Lands / Acid Wastes | marais (chaussee) | route ouverte |
| Starting Lands / Crown Pass | contreforts (route du col) | route ouverte |
| Starting Lands / Cinder Rift | plaine brulee (route) | route ouverte |
| Crown Pass / Frostheim | col montagneux | route ouverte |
| Crown Pass / Bone Kingdom | col montagneux | route ouverte |
| Cinder Rift / Ignis | falaises volcaniques | route ouverte |
| Cinder Rift / The Void | fissures lumineuses | route ouverte |

Les frontieres suivent la grille pour l'organisation, mais le terrain les deforme de ±90 blocs (bruit multi-echelle) : aucune ligne droite visible.

### Coordonnees ajoutees (non fixees par le cahier des charges)

Les 21 positions du cahier des charges sont gardees telles quelles : aucune correction necessaire. J'ai place moi-meme les donjons, les arenes, les mines/grottes de depart et les reperes des passages (tableaux ci-dessus).

### Arenes

Les boss cites n'existent plus dans le mod (supprimes le 25/12). Les arenes sont dimensionnees par rang : mini-boss rayon 30, boss de region 35 a 50, titan 60, dragon final 70 (hauteur libre ≥ 25 a 45 blocs). Aucune creature n'est invoquee ; un repere (panneau + bloc technique) marque le point d'apparition prevu.

## Aeloria Sanctuary : 500 × 500, X/Z −250 a 249

| Zone | X | Z | Taille |
|---|---|---|---|
| Chateau d'Aeloria (point central) | 0 | -150 | 150 × 130 |
| Statue monumentale (allee du chateau) | 0 | -62 | 16 × 16 |
| Grande place principale | 0 | 5 | 90 × 80 |
| Quartier marchand | 140 | 5 | 130 × 110 |
| Guilde des aventuriers | -140 | 5 | 110 × 100 |
| Cercle des portails (7 portails) | 0 | 155 | 170 × 170 |
| Sanctuaire magique (centre du cercle) | 0 | 155 | 76 × 76 |
| Quartier residentiel | -170 | 165 | 124 × 150 |
| Jardins et fontaines | 170 | 165 | 124 × 150 |
| Amphitheatre de rassemblement | -170 | -160 | 110 × 110 |
| Caserne et ecuries (decor) | 170 | -160 | 110 × 110 |

| Portail | X | Z |
|---|---|---|
| Goblin Territory | -57 | 122 |
| Ignis | -65 | 166 |
| Cinder Rift | -42 | 206 |
| The Void | 42 | 206 |
| Acid Wastes | 65 | 166 |
| Starting Lands | 57 | 122 |
| Crown Pass | 0 | 221 |

7 portails : zone de depart, Goblin, Acid, Ignis, The Void, Crown Pass (vers Frostheim et Bone Kingdom) et Cinder Rift (vers Ignis et The Void). Les regions de haut niveau se rejoignent aussi par la route.

Emplacements reserves (PNJ, marchands, quetes, services) : marques par des panneaux dans chaque batiment, sans systeme technique nouveau.

## Plan de construction

1. **Prototype (phase 3)** : secteur F6 (X 0→499, Z 0→499 : Riverwatch, sortie est d'Aetherfall) ; terrain + village + routes, test en jeu NeoForge 26.3, captures, mesure de temps et de taille.
2. **Sanctuary (phase 4)** : terrain plat travaille, chateau, place, quartiers, portails.
3. **Open world (phase 5)** : terrain complet puis region par region : Starting Lands, Goblin, Acid, Bone, Crown Pass, Frostheim, Ignis, Cinder Rift, The Void.
4. **Donjons et arenes (phase 6)**, **exports (phase 7)**, **tests (phase 8)**.
