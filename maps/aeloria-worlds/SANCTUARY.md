# Aeloria Sanctuary (spawn 500 x 500) — refait avec Moxel (26/12)

Généré par `python tools/aeloria_worlds/sanctuary.py DOSSIER_MONDE` (~17 s) : écrit r.-1.-1, r.0.-1, r.-1.0, r.0.0 dans la dimension **mmorpg:spawn** (celle où `/spawn`, `/marche` et les portails envoient les joueurs) et `dimensions/minecraft/overworld/data/mmorpg/spawn.dat` (SpawnData : layout `PREBUILT`, arrivée 0.5 71 40.5, regard vers le château). `--overworld` : ancienne sortie dans l'overworld (tests seulement).

## Installer sur le serveur spawn
- Le plus simple : utiliser le monde du zip tel quel (dossier du monde du serveur).
- Dans un monde existant : copier `dimensions/mmorpg/spawn/region/*.mca` (remplace l'ancien marché) **et** `dimensions/minecraft/overworld/data/mmorpg/spawn.dat`, serveur arrêté. Sans ce fichier, le mod reconstruit son ancien marché automatique par-dessus.
- Avec `layout = PREBUILT` le mod traite le spawn comme manuel (même sans `manualBuild` dans config/mmorpg/spawn.json) : pas de construction automatique, pas de portail du marché, protection de tout le spawn pour les non-OP.

## Méthode Moxel
- Chaque zone est un script de construction JS : `tools/aeloria_worlds/moxel/zones/*.js`, avec la bibliothèque commune `moxel/lib.js` (toits, tours, maisons à colombages, arbres, fontaines, matériaux mélangés).
- Le même script tourne dans Moxel (`run_script`, carte Moxel « aeloria-sanctuary », bibliothèques `aeloria` + `aeloria_fix`) pour l'aperçu, et en local (`node moxel/run.cjs`) pour le monde : tout le hasard est haché par position, donc les blocs sont identiques.
- `gen/moxel.py` estampille le résultat dans le terrain (cache `.cache_moxel/`). Les exports Moxel (lien moxel.gg) ne sont pas nécessaires.
- Terrain : cuvette verte, montagnes de bord boisées (plus de terrasses). Château sur un plateau à y 82, grand escalier vers la place (y 70).
- Intérieurs meublés (lits, tables, chaises, coffres, fours, bibliothèques, tapis, lanternes, échelles entre étages) ; aucun bloc flottant (`gen/gravity.py`).
Monde indépendant : X/Z −250..249, bordure 500 centrée (0, 0), spawn (0, 71, 40). Implantation unique : `plan.SANCTUARY` (`python plan.py` → PASS, quartiers hors de la ceinture de montagnes de 34 blocs).

## Zones

| Zone | Centre (x, z) | Taille |
|---|---|---|
| Chateau d'Aeloria (point central) | 0, -150 | 151 × 131 |
| Statue monumentale (allee du chateau) | 0, -62 | 17 × 17 |
| Grande place principale | 0, 5 | 91 × 81 |
| Quartier marchand | 140, 5 | 131 × 111 |
| Guilde des aventuriers | -140, 5 | 111 × 101 |
| Cercle des portails (7 portails) | 0, 140 | 149 × 149 |
| Sanctuaire magique (centre du cercle) | 0, 140 | 77 × 77 |
| Quartier residentiel | -160, 150 | 111 × 125 |
| Jardins et fontaines | 160, 150 | 111 × 125 |
| Amphitheatre de rassemblement | -160, -155 | 101 × 101 |
| Caserne et ecuries (decor) | 160, -155 | 101 × 101 |

## Portails (arches, voile de verre à la couleur de la région, panneau « à relier »)

| Région | x | z |
|---|---|---|
| Goblin Territory (10-20) | -57 | 107 |
| Ignis (30-40) | -65 | 151 |
| Cinder Rift (40-45) | -42 | 191 |
| The Void (45-50) | 42 | 191 |
| Acid Wastes (20-30) | 65 | 151 |
| Starting Lands (1-10) | 57 | 107 |
| Crown Pass (35-40) | 0 | 206 |

Les portails ne téléportent pas encore : le bloc `mmorpg:teleporteur` est une multistructure à poser en jeu (pas en écriture directe).

## Emplacements PNJ / services (aucun système technique créé)

| Rôle | x | y | z |
|---|---|---|---|
| Souverain d'Aeloria (salle du trone) | 0 | 86 | -186 |
| Garde du chatelet | 4 | 83 | -80 |
| Banque (suggestion) | 30 | 71 | -30 |
| Hotel des ventes (suggestion) | -30 | 71 | -30 |
| Maitre de la guilde | -140 | 71 | -33 |
| Tableau des quetes | -140 | 71 | -8 |
| Instructeur d'entrainement | -140 | 71 | 45 |
| Gardien du sanctuaire (autel) | 0 | 73 | 132 |
| Crieur de la grande place | 6 | 73 | 20 |
| Capitaine de la caserne | 160 | 71 | -167 |
| Orateur de l'amphitheatre | -160 | 74 | -113 |
| Jardinier | 160 | 71 | 136 |
| Marchand de la halle 1 | 132 | 71 | 3 |
| Marchand de la halle 2 | 140 | 71 | 3 |
| Marchand de la halle 3 | 148 | 71 | 3 |
| Marchand de la halle 4 | 132 | 71 | 8 |
| Marchand de la halle 5 | 148 | 71 | 8 |
| Passeur du portail Goblin Territory | -53 | 71 | 110 |
| Passeur du portail Ignis | -60 | 71 | 150 |
| Passeur du portail Cinder Rift | -39 | 71 | 187 |
| Passeur du portail The Void | 39 | 71 | 187 |
| Passeur du portail Acid Wastes | 60 | 71 | 150 |
| Passeur du portail Starting Lands | 53 | 71 | 110 |
| Passeur du portail Crown Pass | 0 | 71 | 201 |

## Test (26/12, version Moxel)

- Serveur NeoForge 26.3.0.39-beta : 1024 tronçons chargés, 0 erreur ; 437 états de blocs vérifiés (jar client), 0 bloc mmorpg.
- Client (Xvfb + Mesa) : captures dans project-files mondes/moxel_spawn.
- Aucune créature posée.
