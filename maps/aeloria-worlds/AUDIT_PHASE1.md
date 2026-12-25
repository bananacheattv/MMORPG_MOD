# Aeloria — Phase 1 : audit (25/12/2026)

## 1. Versions détectées
- Minecraft Java **26.3**, NeoForge **26.3.0.39-beta**, Java 25 (`gradle.properties` du dépôt bananacheattv/MMORPG_MOD, main `05c1dcb`). DataVersion des cartes : 5023.
- Ton PC : Windows x64, Node 24 dans Claude Desktop.

## 2. Mods disponibles
- **Un seul mod : `mmorpg` (Aeloria MMORPG)**, plus le pilote MariaDB intégré. Aucun mod de blocs tiers (ni dans `build.gradle`, ni dans `Downloads\serv\MMORPG_MOD\run\mods`, qui est vide).
- La doc du serveur mentionne WorldEdit sur les serveurs de jeu ; je n'ai pas accès au dossier du vrai serveur (les scripts parlent de `C:/Users/Grand/Desktop/serveur manager`). Pas nécessaire pour construire ; utile seulement pour l'installation finale.

## 3. Ressources de construction
Catalogue complet, identifiants vérifiés : `catalogue_blocs.md` (224 blocs `mmorpg:`).
- **Matériaux (45)** : marbre / marbre poli / marbre doré / colonne de marbre, pierre azur, pierre solaire, roche céleste, fer noirci, or ouvragé, bois ancien, tuiles azur / pourpre / écarlate / sylve / givre (+ escaliers et dalles), dalle runique (lumière 7), cristaux azur / arcanique / ambre (lumière 13).
- **Décor monumental (81)** : portails runique et monumental, pylône arcane, phare arcane, lustre de cristal, trônes, fontaines, statues, herse, créneaux, baliste, tentes, étals de marché…
- **Décor cathédrale (40)** : rosace, vitrail, orgue, gargouille, gisant, contrefort, flèche… → idéal pour Necropolis et les cathédrales sombres.
- **Services MMO (11)** : banque, HDV, forge arcanique, panneau de quêtes, téléporteur, coffre de donjon… → réservés aux emplacements PNJ/services.
- La palette demandée (améthyste, bleu magique, pierre ancienne, or, argent, cristaux) est bien couverte par le mod ; le vanilla complète (deepslate, blackstone, améthyste, glace, boue, cuivre, mousse).

## 4. Outils de génération disponibles
- **Générateur Python du dépôt** (`tools/openworld_map`) : terrain, biomes, routes, constructions, PNJ, contrôle automatique, aperçu. Il a produit la carte 1600×1600 actuelle.
- **`/aeloriaimport`** : import natif des secteurs `.schem` dans un monde, sans WorldEdit.
- **Serveur NeoForge 26.3 + client** installables dans mon conteneur : je peux tester les mondes et prendre des captures.
- **Atelier d'architecte** (outil de construction en jeu) ; panneau WorldEdit du serveur.
- **MCP sur ton PC : Blockbench seulement** (pour le décor ; pas de créatures, comme demandé).

## 5. Statut de Moxel
**Absent** (ni connecteur, ni MCP local). Guide officiel : `inspection_et_moxel.md`. Je ne le considère pas comme opérationnel tant que tu ne me confirmes pas l'installation.
Limites de la version gratuite (doc officielle) : 1 M de blocs/jour, 150 appels/jour ; blocs moddés non documentés. Il servira donc aux bâtiments phares (exports `.schem` 26.3), dont je remplacerai les blocs par ceux d'Aeloria dans notre pipeline.

## 6. Problèmes techniques
1. **Les boss du cahier des charges n'existent pas.** Tous les monstres et boss ont été supprimés aujourd'hui. Il existe seulement : `mmorpg:pallastre`, `ailestre`, `bourdastre`, `scolastre`, `veneflore` (famille acide → Acid Wastes) et `mmorpg:chacalos` (squelettes du désert) ; les gobelins sont en cours. Gardien des ruines, Goblin Warlord, Acid Colossus, Skeleton King, Ignis Demon Lord, Frost Titan et Void Dragon : **aucun identifiant**. Les arènes seront dimensionnées largement (rayon ≥ 30 blocs, hauteur ≥ 25), sans invoquer personne.
2. **Le monde actuel sera remplacé.** L'Openworld 1600×1600 (5 régions différentes) ne correspond pas au nouveau découpage. Je garde ses fichiers ; remplacer le monde sur le serveur demandera ton accord.
3. **Spawn actuel** : le hub et le spawn sont construits par le code du mod dans les dimensions `mmorpg:hub` / `mmorpg:spawn`. Aeloria Sanctuary sera un nouveau monde ; je t'expliquerai les conséquences de son branchement avant de le faire.
4. **Taille** : 5000×5000 = 25 M de colonnes (~9,6 milliards de positions de blocs). L'import `.schem` actuel prendrait des heures ; je testerai l'écriture directe des fichiers de région Java au prototype. L'archive ZIP fera probablement plusieurs Go.
5. **Frontières** : la zone de départ (niv. 1-10) touche en coin Frostheim, Bone, Ignis et The Void (niv. 25-50). Je les sépare par des reliefs (crêtes, rivière, falaises) et ne laisse des accès ouverts que vers Goblin et Acid.

## 7. Installer Moxel (à faire par toi)
1. Crée un compte sur https://moxel.gg
2. Dans Claude Desktop : **Customize → Connectors** → ajouter un connecteur personnalisé `Moxel`, adresse `https://moxel.gg/mcp`.
3. Connecte-toi et clique **Allow**, puis active le connecteur.
4. Dis-moi « Moxel prêt ». Option locale (Node + clé API) détaillée dans `inspection_et_moxel.md`.

## 8. Architecture des deux mondes (recommandation)
Ton réseau sépare déjà les mondes **par serveur** derrière Velocity (hub, serveur, openworld, donjons…).

| Solution | NeoForge 26.3 | Stabilité / maintenance | Perf. | Données |
|---|---|---|---|---|
| **A. Deux serveurs du réseau (conseillée)** : Sanctuary = monde du serveur spawn, Shattered Realms = monde du serveur `openworld` | déjà en place | chaque monde a son dossier, sa sauvegarde, son redémarrage | charge répartie | un monde ne peut pas abîmer l'autre |
| B. Dimension personnalisée du mod (comme `mmorpg:spawn`) | datapack + code existant | un seul serveur, simple à tester | tout sur une machine | sauvegarde commune |
| C. Mod de gestion de mondes tiers | à vérifier pour 26.3 (rien d'installé) | dépendance externe | — | risque à chaque mise à jour |

Je livrerai deux mondes Java complets, utilisables avec A (et convertibles en B si tu préfères). Je ne change rien au serveur sans ton accord.

## 9. Plan concret
**Grille proposée (10×10 secteurs de 500 blocs, X/Z −2500 à 2499 ; ligne 0 = nord, Z −2500)** — vérifiée : 100 secteurs, aucun chevauchement, les 21 lieux du cahier des charges sont dans leur région, à ≥ 200 blocs de leur bord. Aucune correction de coordonnées nécessaire.

```
F F F F c c B B B B     F = Frostheim (16)     B = Bone Kingdom (16)
F F F F c c B B B B     c = Crown Pass (6)     r = Cinder Rift (6)
F F F F c c B B B B     S = Starting Lands (8) 
F F F F S S B B B B     G = Goblin (8)         A = Acid Wastes (8)
G G G G S S A A A A     I = Ignis (16)         V = The Void (16)
G G G G S S A A A A
I I I I S S V V V V
I I I I r r V V V V
I I I I r r V V V V
I I I I r r V V V V
```
Les frontières suivent la grille pour l'organisation, mais le terrain les déforme (montagnes, rivières, failles) pour qu'elles ne soient pas droites.

Étapes suivantes :
1. **Phase 2 (maintenant)** : carte générale en image, carte des régions, liste des coordonnées des villes / donjons / passages, contrôle automatique.
2. **Phase 3** : prototype du secteur de Riverwatch (X 0→499, Z 0→499) : terrain, village, routes, blocs Aeloria ; test en jeu, captures, mesure de performance.
3. **Phases 4 à 8** : Sanctuary, puis l'open world région par région, puis les donjons et les arènes, puis les exports ZIP + schematics, puis les tests sur un serveur NeoForge 26.3.
