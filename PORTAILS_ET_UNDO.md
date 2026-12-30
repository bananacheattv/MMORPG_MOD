# Portails d'aventure et annulation

Commandes réservées aux opérateurs (permission maître du jeu). L'arche apparaît **quatre blocs devant le joueur**, tournée selon son regard. Prévoir un sol plat, avec un espace vide de **5 blocs de large sur 5 de haut**. La commande ne remplace ni terrain, ni coffre : si la place manque, elle refuse sans modifier le monde.

| Commande | Résultat |
| --- | --- |
| `/portail openworld` | Grand portail (9 de large, 9 de haut) vers le serveur Openworld, à l'entrée de sa carte (Overworld, 0 84 0) |
| `/portail mine 1` | Accès direct à la première mine (numéros 1 à 5) |
| `/portail plaines 1` | Accès direct à la première plaine (numéros 1 à 6) |
| `/portail donjon crypte_gobeline` | **Arche stylée** de la Crypte Gobeline : la traverser ouvre la fiche du donjon (choix de la difficulté) |
| `/portail donjon crypte_gobeline heroique` | Même donjon en héroïque |
| `/portail donjon crypte_gobeline mythique` | Même donjon en mythique |
| `/portail galerie` | Pose les 20 arches de donjon côte à côte (16 blocs d'écart), du plus facile au plus dur |
| `/portail liste` | Liste des portails enregistrés, identifiants, dimensions et coordonnées |
| `/portail supprimer` | Supprime le portail situé à moins de 8 blocs le plus proche |

Le niveau est toujours fixé à la pose : région des mines/plaines (numéro obligatoire), donjon et difficulté. Le choix libre (menus mine, plaines, donjons) n'est plus posable ; les anciens portails restent valables. `/portail bloc` et `/portail zone` acceptent aussi `openworld`, et l'outil portail propose « Monde ouvert ». Utiliser les suggestions de commande pour les autres identifiants de donjon. Sans difficulté précisée, le donjon est normal. Les arches utilisent les blocs de marbre et cristaux du mod ; leurs particules sont orange pour les mines, vertes pour les plaines et violettes pour les donjons. Le nom de la destination s'affiche en s'approchant.

Traverser l'ouverture active le portail une seule fois ; il faut ressortir pour le réactiver. Revenir d'une instance à l'intérieur de son portail d'entrée ne relance pas immédiatement une nouvelle instance. Une arche dont le cadre a été cassé devient inactive ; elle peut toujours être supprimée par commande. Au premier passage d'un joueur après chaque démarrage du serveur, les blocs **manquants** (air) du cadre d'un portail enregistré sont reposés ; un bloc différent n'est jamais remplacé.

Les niveaux, difficultés, choix de classe et découvertes des mines/plaines sont contrôlés côté serveur. Un portail vers une région avancée ne la débloque pas. Les essais, cinématiques et combats PvP empêchent l'entrée. Les voyages utilisent les mécanismes existants (écran de chargement, instance personnelle/de groupe et, en réseau, transfert vers le serveur approprié). Les arches et leurs destinations sont sauvegardées dans les données du monde et conservées au redémarrage.

En réseau, le portail « Monde ouvert » utilise la destination Velocity configurée par `openworld` dans `network.json` (par défaut `openworld`, port local `25576`). À l'arrivée, le rôle `OPENWORLD` place le joueur à l'entrée `(0.5, 84, 0.5)` de son Overworld. Une reconnexion ordinaire conserve ensuite sa position d'exploration. En partie solo, le portail utilise l'Overworld local.

## Annuler

- `/undoportail` annule la dernière pose **ou suppression** de portail effectuée par cet administrateur.
- `/undoportail 2` annule ses deux dernières modifications. La limite est de 20 opérations.
- `/undo` et `/undo 2` sont des alias si aucune autre extension n'a déjà enregistré `/undo`. Avec WorldEdit, utiliser `/undoportail` pour ces portails.

Annuler une pose retire le cadre et son activation, et remet les blocs touchés dans leur état exact d'avant la commande. Le terrain voisin et le sol ne sont pas modifiés par la pose. Annuler une suppression rétablit le cadre et la destination. Si un bloc a été changé depuis par un bâtisseur, l'annulation refuse de l'écraser et conserve l'opération dans l'historique : remettre ce bloc dans l'état attendu permet de réessayer.

L'historique est propre à chaque administrateur et reste en mémoire jusqu'à l'arrêt du serveur ; **les anciens portails restent sauvegardés, mais l'historique d'annulation n'est pas conservé après un redémarrage**. Cet historique couvre uniquement les poses et suppressions de portails réalisées par ces commandes, pas les autres constructions du mod ou les opérations WorldEdit.

## Tests

La suite `gradlew.bat runServer -PnetworkChecks build` comprend désormais les vérifications `[CODEX CHECKS] PORTALS PASS` : deux orientations, commandes et alias, destinations persistantes, refus des chevauchements/coffres, annulation de pose et de suppression, retour exact du terrain, protection des modifications ultérieures, contrôle des accès et prévention du rebond au retour d'un donjon. Utiliser exclusivement le monde de développement pour cette suite, comme expliqué dans `RESEAU_AELORIA.md`.

## Bloc portail (sans arche)
Viser un bloc existant (6 blocs max), puis : `/portail bloc <hub|spawn|mine [n]|plaines [n]|donjon [type [normal|heroique|mythique]]>`.
Le bloc devient le portail : marcher dessus ou contre lui téléporte. Le bloc n'est jamais modifié. Retirer : `/portail supprimer` (à moins de 8 blocs) ; annuler : `/undoportail`. Sauvegarde persistante comme les arches (`/portail liste`).

## Zone portail
Baguette de zone (onglet créatif) : clic droit sur 2 coins, puis `/portail zone <hub|spawn|mine [n]|plaines [n]|donjon [type [difficulté]]>` (40 blocs max par côté). Entrer dans la zone téléporte. Retirer : `/portail supprimer` (à moins de 8 blocs de la zone), annuler : `/undoportail`.

## Retour devant le portail
En franchissant un portail d'aventure (donjon, mine, plaines, monde ouvert, menu des donjons), le joueur mémorise un point **2,5 blocs devant le portail**, du côté par lequel il est entré (pour un bloc ou une zone portail : sa position d'entrée). Ce point est sauvegardé avec ses données (il suit aussi les transferts Velocity). À la sortie (arche de retour des mines/plaines, fin ou sortie de donjon, portail « spawn » du monde ouvert) et au respawn après une mort en zone d'aventure, le joueur est replacé à ce point, face à l'extérieur. Sans point connu, ou si l'endroit est obstrué, le repli habituel (spawn) s'applique. `/spawn` et `/hub` effacent le point.

## Arches de donjon (une par style)
Chaque donjon a sa propre arche (mine étayée et géodes, tertre gobelin, proue de galion, champignons géants, pergola fleurie, pylône égyptien, portail gothique, porte naine, porche hanté, torii de jade, sas d'alchimiste, porte infernale, temple de prismarine, piles de grimoires, arc de triomphe, palais de glace, cadran d'horloge, marbre flottant, cité antique, citadelle de l'End) et un **voile lumineux animé** à sa couleur (bloc `mmorpg:voile_donjon`, traversable, incassable en survie).

- Pose : `/portail donjon <type>` (sans difficulté), 4 blocs devant soi, tournée selon le regard. Il faut environ 15 de large × 9 de profondeur × 20 de haut d'air et un sol solide sous le seuil ; rien n'est remplacé sinon. `/undoportail` annule, `/portail supprimer` retire.
- Traverser le voile ouvre la **fiche d'entrée** du donjon (style HDV) : illustration du donjon, gardien en 3D, créatures, butin, groupe (niveaux), puis Normal / Héroïque / Mythique avec « Entrer » ou « Reprendre ». Le serveur revérifie niveau et proximité de l'arche.
- L'arche reste active tant que son voile est entier et qu'au moins 90 % du décor est en place (une bougie volée ne l'éteint pas). Les blocs d'air manquants sont reposés au premier passage après un redémarrage.
- Avec une difficulté (`/portail donjon <type> heroique`), l'ancienne arche de marbre qui envoie directement dans l'instance reste disponible.
- Fabrication : scripts `tools/aeloria_worlds/moxel/portails/styles/<donjon>.js` (mêmes primitives que Moxel) → `node build.cjs` (contrôles : ouverture, passage libre, objets posés, ancrage au sol) → `data/mmorpg/portails/<donjon>.json`. Aperçu sans jeu : `./apercu.sh DOSSIER`. Voiles : `python3 voiles.py`. Illustrations des fiches : `python3 illustrations.py` (rendu local de la plus grande salle de chaque donjon).
- Vitrine en jeu : `tools/screens/capture.sh portails` (20 arches, traversée réelle, fiche en 1280×720 et 854×480, suppression/annulation ; journal `[PORTAILS] PASS`).
