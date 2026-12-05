# Coffres, Lucky Blocks et boutique

[Accueil du wiki](README.md) · [Commandes et aide](commandes-aide.md)

Les coffres utilisent leurs clés correspondantes. L’interface indique les clés possédées ; ouvrir consomme la clé puis lance une roulette d’objets au-dessus du coffre. Les objets et le gain sont placés assez haut pour rester visibles lorsque le couvercle est ouvert.

Le butin d’un coffre est déterminé et versé par le serveur au début de l’ouverture ; l’animation montre ensuite le résultat. Les clés, tables de butin et récompenses dépendent du type de coffre. Le nom de la caisse permet de les distinguer.

Les cinq Lucky Blocks sont **Céleste, Sylvestre, Infernal, Givre et Néant**. Chacun possède son aspect et ses couleurs. Au tirage, trois rouleaux de cases défilent comme une machine à sous (les objets restent droits dans leurs cases), ralentissent l’un après l’autre et s’arrêtent sur le lot. Utilise **Ouvrir le Lucky Block** pour lancer le tirage. Les probabilités ne sont pas affichées dans l’interface ; le calcul reste côté serveur.

La boutique premium utilise des crédits. Elle peut proposer des clés, charmes, une rune de changement de classe, des potions, Lucky Blocks, argiles d’alchimie et grades. Les achats en argent réel restent désactivés pour le moment.

Le grade de base est **Aelorien**.

## Grille d’alchimie

L’**argile d’alchimie** est vendue uniquement en boutique (onglet **Alchimie**, 60 crédits ou 540 les dix). Clic droit avec l’argile : la grille s’ouvre. Elle montre cinq essais de huit récompenses chacun, de plus en plus précieuses.

- **Utiliser une argile** consomme une argile et lance une tentative (une place libre dans l’inventaire est requise).
- **Essai N** : chances de réussite 100 %, 80 %, 65 %, 50 % puis 35 %. Chaque essai réussi tire une case de sa ligne (surlignée en or).
- **Encaisser** donne la case tirée sur la dernière ligne atteinte. Un échec fait retomber d’une ligne : on reçoit la case de la ligne précédente. Réussir l’essai 5 donne directement la meilleure récompense.
- Une tentative interrompue (déconnexion) est encaissée automatiquement.

Le tableau des récompenses et les chances sont dans `com.mmorpg.alchemy.Alchemy` (GRID, CHANCE) ; le prix se règle dans `commerce/boutique.json` (produits `argile_alchimie` et `argile_alchimie_x10`, ajoutés automatiquement aux catalogues existants).
