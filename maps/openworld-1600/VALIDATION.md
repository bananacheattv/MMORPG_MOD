# Validation du 4 décembre 2026 (carte 1600 × 1600)

- Minecraft Java 26.3, NeoForge 26.3.0.39-beta, Java 25.
- 400 fichiers Sponge v3, DataVersion 5023, empreintes SHA-256, dimensions et palettes contrôlées (palette max 93 états).
- `validate_map.py` : **PASS**. Chaque construction de biome est au cœur de sa région, sur un socle plat, reliée à un sentier et signalée par un panneau. Aucun chevauchement. Chaque lisière a son biome de transition. Les 72 PNJ sont sur un sol libre. Détail dans `VERIFICATION_PLACEMENT.md`.
- Import natif terminé : **400/400 secteurs**. Comparaison exhaustive des blocs et des cellules de biome : **0 différence**.
- Monde sauvegardé puis serveur redémarré (`-Dmmorpg.openworldMapChecks`) : **PASS**. Arrivée libre et solide, bordure de 1600, 104 échantillons de bâtiments et repères, 22 échantillons de biomes, **125 panneaux en français**.
- Construction Gradle et **65 tests unitaires** réussis.
- Client réel (Xvfb + Mesa) connecté au serveur importé : captures des 15 constructions et des lisières.

Le premier import de la grande carte a montré 219 941 différences sur 11 secteurs de montagne. Un chunk pouvait être déchargé entre deux ticks en plein collage : la moitié collée était enregistrée, et la suite partait dans une copie morte. L'importeur garde maintenant les chunks du secteur chargés par un ticket dédié (`mmorpg:aeloria_import`). Si un chunk a quand même été rechargé, il reprend son collage depuis le début. Après réimport complet : 0 différence.

Les captures en jeu ont aussi montré des zones noires : le collage direct ne recalcule pas la lumière. L'importeur enregistre maintenant chaque chunk collé comme « à rééclairer » (`isLightOn=false`) et le jeu recalcule sa lumière au prochain chargement. Après réimport et redémarrage, les constructions sont correctement éclairées.
