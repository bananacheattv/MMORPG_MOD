# Phase 3 : prototype du secteur F6 (X 0 → 499, Z 0 → 499)

Généré par `python tools/aeloria_worlds/prototype.py MONDE` (écrit `dimensions/minecraft/overworld/region/r.0.0.mca`).

## Méthode retenue
- **Écriture directe du monde Java 26.3** (fichiers de région), pas de `.schem` ni de WorldEdit : format relevé sur une sauvegarde
  du serveur NeoForge 26.3.0.39-beta (DataVersion 5023, dimension overworld du mod : `min_y` −304, hauteur 1312).
- Relief **global et continu** (`gen/terrain.py`) : chaque tuile de 512 se raccorde à la suivante sans couture ;
  les régions sont fondues sur ~50 blocs à travers des frontières déformées (±90 blocs) ; crêtes sur les frontières fermées.
- La lumière est recalculée par le jeu au chargement ; barrières, vitres et murets sont connectés par le générateur.
- Chaque bloc de la palette est contrôlé contre le jar 26.3 et le mod avant écriture (un bloc renommé, `chain` → `iron_chain`, a été détecté ainsi).

## Contenu
- Terrain des Starting Lands : collines douces, **rivière de l'Aube** (méandres, berges, fond de sable/argile), début des marais d'Acid Wastes à l'est, crête de séparation vers The Void au sud-est.
- **Riverwatch** : place dallée (anneau de dalles runiques, puits couvert, 5 étals, lampadaires), 19 maisons à colombages toutes différentes
  (gabarit, 1 à 2 étages, encorbellement, croix de Saint-André, toits en tuiles Aeloria azur / sylve / pourpre, cheminées fumantes, jardinières, intérieurs meublés),
  auberge à 3 étages, chapelle en marbre (rosace de cristal arcanique, clocher, autel), tour de guet ronde (pierre azur, toit conique, feu de veille en cristal), pont de pierre en dos d'âne, quais, potagers.
- Campagne : 5 champs irrigués, moulin à vent, tour en ruine sur une butte, autel de carrefour, bosquets, rochers, souches, prairies fleuries.
- Routes : vers Aetherfall (zone réservée, rayon 140, pour la phase 5), vers le Marais (Acid Wastes) par le pont.
- Emplacements réservés (aucun PNJ invoqué) : marchand, aubergiste, garde, passeur, prêtresse, fermier, panneau de quêtes.

## Mesures
| Mesure | Valeur |
|---|---|
| Génération de la tuile 512 × 512 | 34 s (dont 32 s de relief), 1 cœur |
| Taille du fichier de région | 4,0 Mo |
| Chargement serveur des 1024 tronçons (lumière comprise) | < 45 s, 0 erreur |
| États de blocs distincts | 239, dont 24 blocs `mmorpg:` |
| Estimation monde complet (100 tuiles) | ≈ 1 h de génération, ≈ 0,4 à 1 Go de régions |

## Vérifié en jeu
Client 26.3 (Xvfb + Mesa) sur la sauvegarde générée, mode `-Pshowcase=tour` (`DevTourShowcase`) : captures dans `project-files/mondes/phase3`.

## Limites connues (à traiter dans les phases suivantes)
- Les gros décors 3D du mod (`deco_*`, `decob_*`) sont des blocs à entité : ils seront posés par le serveur après chargement (commande), pas écrits directement.
- Le rendu logiciel du conteneur ne permet pas de mesurer des FPS représentatifs : à vérifier sur ta machine.
