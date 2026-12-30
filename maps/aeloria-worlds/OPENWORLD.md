# The Shattered Realms (open world 5000 x 5000) — lieux faits avec Moxel (26/12)

Généré par `python tools/aeloria_worlds/openworld.py DOSSIER_MONDE --jobs 3` (100 tuiles de 512, ~75 min ; niveaux des lieux en cache dans `openworld_niveaux.json`).
X/Z −2500..2499, spawn (0, 74, 30) à Aetherfall. Sortie : `dimensions/minecraft/overworld/region` (100 fichiers), `carte_openworld.png`, `openworld.json`.

## Méthode
- Terrain, sols, flore et routes : Python (`gen/terrain.py`, `gen/surface.py`, `gen/flora.py`, `gen/vegetation.py`).
- Tous les lieux (villes, villages, donjons, arènes, forts, tours, ruines, mines, grottes, temple flottant, pont) : script Moxel `tools/aeloria_worlds/moxel/poi.js` (+ `lib.js`), un style par région (pierres, toits, bois, lanternes, bannières). Variables `KEY`, `KIND`, `REGION`, `RAD` puis `poiBuild()`.
- Même script dans Moxel (carte « aeloria-shattered-realms », bibliothèques `aeloria`, `aeloria_bois`, `poi`, `poi_cathedrale`) et en local (`node moxel/run.cjs moxel/poi.js SORTIE.json '{"KEY":...}'`) : blocs identiques.
- Volcan, glacier, grande faille, fissure lumineuse : relief seul (pas de bâtiment).
- Bâtiments meublés (`furnishRoom` dans lib.js : pièce à vivre, chambres, bibliothèque, chambrées, réserve, forge, chapelle) avec échelles entre étages et lanternes.
- Aucun bloc qui vole : `gen/gravity.py` ancre au sol troncs, racines et piliers et retire tout groupe relié à rien (sauf l'île voulue du temple flottant). Contrôle : `python tools/aeloria_worlds/audit.py "x0,z0;..."`.
- Arrivée du portail (0, 84, 0) : sur la place d'Aetherfall, devant la cathédrale.

## Test (26/12)
- 100 tuiles écrites, 3,48 M blocs de lieux, tous les états vérifiés sur le jar client 26.3 (+ `mmorpg:cristal_arcane` pour la flore du Void).
- Client NeoForge 26.3 (Xvfb + Mesa) : 11 vues (Aetherfall, Greenhaven, Goblin Hold, Ignis Fortress, Void Sanctuary, Frostheim, Forteresse gelée, Acid Haven, Necropolis, paysage) — captures dans project-files mondes/moxel_openworld.
- Aucune créature ni PNJ posé.
