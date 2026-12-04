# Aéloria — Les Cinq Horizons (1600 × 1600)

Carte Minecraft Java **26.3** de **1600 × 1600 blocs** (deux fois plus large et plus longue que l'ancienne carte 800), X/Z **−800 à 799**, arrivée **0.5 / 84 / 0.5**, bordure **1600**.

| Région | Paysage | Lieux d'origine | Nouveaux lieux |
| --- | --- | --- | --- |
| Sylveronce et Brumevert | Forêt, prairie, gorge, marais | Clairbois, Brumevert, arbre-sanctuaire | Haut-Perchoir (village dans les arbres), Cabane de la Sorcière (îlot du marais), Cromlech des Anciens |
| Val des Cryptes | Lande sombre, arbres morts | Veillepierre, abbaye et crypte | Cimetière des Brumes (mausolées, ange pleureur), Manoir de Valmort (manoir hanté en ruine) |
| Hauts de Boréalis | Montagnes, sapins, lac gelé | Boréalis, citadelle, mine du Givre | Château de glace d'Aelwyn, village d'igloos de Givrebord, mammouth gelé |
| Dunes d'Ignis | Désert, reliefs rouges, volcan | Sahr-Éclat, temple solaire, caldeira | Squelette du Léviathan des sables (dinosaure), Tombeau du Pharaon doré (pyramide), Oasis du Mirage, Allée des obélisques |
| Éclats d'Astréon | Terres astrales, cristaux | Astréon, observatoire, géode | Anneau stellaire, Cratère de la Comète, Jardin des Éclats |

## Ce qui a changé par rapport à la carte 800

- **Taille ×2** : tout le relief d'origine est étiré (mêmes montagnes, rivière, lac, marais, volcan), avec un bruit fin ajouté pour garder du détail. Villages, monuments, haltes, mines et jardins gardent leur taille et sont placés aux coordonnées ×2 ; les routes sont redessinées.
- **Transitions douces** : les frontières de régions ondulent (déformation multi-échelle) et les surfaces, la végétation et les biomes se mêlent progressivement sur environ 200 blocs (tirage pondéré par case). Chaque lisière a son **biome de transition** (taïga, savane, forêt sombre, jardin pâle, pentes enneigées, badlands érodées) et ses blocs de lisière (podzol, terre stérile, gravier, mousse…).
- **15 constructions de biome** inspirées des constructions classiques de la communauté (squelette fossile dans le désert, château de glace dans la neige, etc.), toutes générées par le code du dépôt (aucun schématic tiers copié).
- **Rien n'est posé au hasard** : `tools/openworld_map/validate_map.py` vérifie que chaque construction est au cœur de sa région (≥ 85 %), sur un socle plat hors de l'eau (sauf l'îlot du marais, voulu), reliée par un sentier, avec panneau, sans chevauchement avec les autres lieux ; que les lieux d'origine sont restés dans leur région ; que chaque repère repose sur un sol plein ; que l'arrivée est libre ; que chaque lisière a son biome de transition ; et que les **72 PNJ de quêtes** (replacés par `place_npcs.py`) sont sur un sol libre, hors eau et hors bâtiment. Résultat : `VERIFICATION_PLACEMENT.md`.

## Fichiers

- `schematics/` : **400 secteurs** de 80 × 320 × 80 (Sponge v3, DataVersion 5023, biomes inclus) et `importation.csv`.
- `map.json` : palette, repères, panneaux, villages, hauteurs des socles.
- `general-openworld-fragment.json` : champ `openWorld` (rayon 800, zones protégées des villages et hameaux) à fusionner dans `general.json` du serveur Openworld seulement.
- `native-checks.json` : contrôles relus dans le monde sauvegardé (`-Dmmorpg.openworldMapChecks=…`).
- `carte-openworld.png` / `carte-sans-legende.png` : carte 1 pixel = 1 bloc, couleurs des textures 26.3, calculée depuis les blocs (pas une capture du client).

## Génération

```powershell
python -m pip install numpy pillow nbtlib
python tools/openworld_map/generate.py --out SORTIE              # ~1 min, ~4 Go de RAM
python tools/openworld_map/place_npcs.py --out SORTIE            # replace les PNJ de quêtes (world_npcs.json)
python tools/openworld_map/generate.py --out SORTIE              # 2e passe : la végétation évite les PNJ
python tools/openworld_map/package_metadata.py SORTIE
python tools/openworld_map/validate_map.py --out SORTIE --report SORTIE/VERIFICATION_PLACEMENT.md
python tools/openworld_map/preview.py --out SORTIE --jar CHEMIN_CLIENT_26_3.jar
```

Les constructions de biome sont dans `sites_*.py`, leur implantation dans `layout.py` (une seule table, lue par le terrain, les routes, les constructeurs et le contrôle).

## Installation

Comme avant, mais **dans un nouveau monde vide** (`/aeloriaimport` ignore l'air) : 400 secteurs, puis `/aeloriaimport verify`, bordure `1600`. `native_import.cjs` fait tout sur un serveur isolé (port 25686). Fusionner `general-openworld-fragment.json` dans `general.json` du serveur Openworld. **Le monde actuel du serveur doit être remplacé** : les anciennes coordonnées ne correspondent plus.

Références consultées pour les idées de constructions (aucun fichier repris) : [squelette fossile de titan](https://builtbybit.com/resources/minecraft-fossilized-titan-skeleton.107267/), [crâne de tyrannosaure](https://www.mcbuild.org/schematics/18668:tyrannosaurus-skull), [tour de palais de glace](https://www.mc-mod.net/schematics/ice-palace-tower/), [château de glace](https://feedback.minecraft.net/hc/en-us/community/posts/360043149992-The-Ice-Castle), [idées de constructions enneigées](https://www.sportskeeda.com/minecraft/10-best-minecraft-snowy-build-ideas).
