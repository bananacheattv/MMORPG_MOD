# Cadre commun des interfaces

Toutes les interfaces du mod (classe `MmoScreen`) ont le même cadre que l'inventaire élargi : `UiFrame.width/height` = `min(fenêtre − 12, 900)` × `min(fenêtre − 12, 430)`.

- Chaque écran déclare sa hauteur de conception (`designHeight()`, 272 par défaut) ; le contenu est mis à l'échelle (`uiScale`) pour que le cadre garde la taille de l'inventaire. La souris est convertie par `MmoScreenMouseMixin`.
- `compact()` : petite fenêtre de dialogue qui garde sa taille (ex. prêt d'arène, réglage de téléporteur).
- `backdrop()` : illustration d'ambiance du pack d'art (`textures/gui/illustrations/<nom>.png`), peinte discrètement derrière le contenu.
- Inventaire : Attributs à gauche, inventaire au centre, statistiques à droite.
- QA : `-Pshowcase=ui_frames` capture chaque écran ; `-Dmmorpg.noblur=true` désactive le flou (rendu logiciel).

## Textes affichés à l'écran

Tous les titres et annonces passent par `TitleCard` (`client/hud/`), dans le style du carton d'apparition des boss : bande sombre, deux filets dorés ou colorés avec losanges, lettres espacées qui se posent une à une.

- Zone, entrée de donjon, salle de boss, vague, phase, victoire : `AreaEntryClient` (charge utile `AreaEntry`).
- Annonces (niveau, évolution, quête, butin…) : `Notify`, dessinées par `MmoHud.banner` ; elles attendent la fin d'un carton plein écran.
- Titres `/title` et message d'action vanilla : redessinés par `ScreenTexts`. Une alerte courte se dessine avec `ScreenTexts.ribbon`.
- Aussi : écran de chargement, mort, histoire, cinématique du hub, objet forgé, pêche, essai de classe, alerte d'arène.
- Horloge : `ShowClock.nanos()`, jamais `System.nanoTime()`, pour que les vidéos ralenties restent justes.
- QA : `tools/screens/capture.sh textes`.
