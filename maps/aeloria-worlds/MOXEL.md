# Aeloria — Inspection et guide Moxel (25/12/2026)

## 1. Inspection (dépôt bananacheattv/MMORPG_MOD, main 05c1dcb)
- Minecraft Java **26.3** ; NeoForge **26.3.0.39-beta** ; Java 25 (gradle.properties).
- Mods dans le build : seulement le mod `mmorpg` (+ pilote MariaDB). Aucun autre mod déclaré.
- PC (`Downloads\serv`) : copies de dev (MMORPG_MOD, aeloria-import-wt, limace-bb, mineraiders-build, refonte_3d). `run/mods` et `run/saves` vides : aucun serveur de jeu avec mods ni monde sauvegardé dans ce dossier.
- Dimensions du mod : hub, spawn, donjons, guildes, competitions (+ overworld = Openworld).
- Monde existant : `maps/openworld-1600` — « Les Cinq Horizons », 1600×1600, 400 secteurs .schem (Sponge v3, DataVersion 5023), 5 régions (Sylveronce/Brumevert, Val des Cryptes, Hauts de Boréalis, Dunes d'Ignis, Éclats d'Astréon), 15 constructions de biome, 72 PNJ placés, contrôle `validate_map.py`.
- Outils de construction disponibles : générateur Python `tools/openworld_map` (terrain, sites, routes, PNJ, validation, aperçu), commande `/aeloriaimport` (import natif sans WorldEdit), Atelier d'architecte (baguette en jeu façon Axiom), panneau web WorldEdit (`tools/panel-worldedit`), modèles Blockbench (`bbmodels/`).
- MCP sur ton PC (Claude Desktop) : un seul serveur local actif, **blockbench**. Aucun Moxel ni MCP Minecraft.

## 2. Moxel : NON disponible ici
Je ne peux pas l'utiliser tant que tu ne l'as pas connecté.

Ce que dit la doc officielle (moxel.gg) :
- Serveur MCP distant : `https://moxel.gg/mcp` (HTTP, connexion OAuth au compte Moxel).
- 55 outils : terrain, biomes, place_blocks, roof, arch, tree, render, import/export_schematic…
- Exports : .schem (Sponge v3), .litematic, .nbt, .mcfunction, monde Java zippé, Bedrock.
- Version : 26.2 par défaut, **26.3 si on le demande**.
- Gratuit : 150 Mo, 150 appels d'outils/jour, 1 M de blocs/jour (remis à zéro à 00:00 UTC).
- Blocs moddés (`mmorpg:*`) : la doc n'en parle pas → non garanti.

### Option A (conseillée) : connecteur distant
1. Crée un compte gratuit sur https://moxel.gg
2. Claude Desktop (ou claude.ai) → **Customize → Connectors** → ajouter un connecteur personnalisé nommé `Moxel`, adresse `https://moxel.gg/mcp`.
3. Connecte-toi à Moxel et clique **Allow**.
4. Active le connecteur dans la conversation.

### Option B : MCP local (Node)
1. Installer Node.js 20+ (https://nodejs.org), vérifier : `node -v`
2. Télécharger https://moxel.gg/download/moxel-worlds-mcp.mjs dans un dossier fixe, ex. `C:/Outils/moxel/`
3. Créer une clé API : https://moxel.gg/account#keys (affichée une seule fois, à garder secrète).
4. Claude Desktop → menu Claude → Settings… → Developer → **Edit Config**. Fichier : `%APPDATA%\Claude\claude_desktop_config.json`
5. Contenu (barres obliques `/` sous Windows) :
```json
{
  "mcpServers": {
    "moxel-worlds": {
      "command": "node",
      "args": ["C:/Outils/moxel/moxel-worlds-mcp.mjs"],
      "env": { "MOXEL_API_KEY": "mx_live_TA_CLE" }
    }
  }
}
```
6. Quitter complètement Claude Desktop (icône de la barre des tâches → Quitter), relancer.
7. Vérifier : icône outils en bas à droite de la zone de saisie → les outils Moxel apparaissent ; ou https://moxel.gg/connect affiche « connecté ». Logs : `%APPDATA%\Claude\logs\mcp-server-moxel-worlds.log`.

Claude Code : `claude mcp add --transport http --scope user moxel-worlds https://moxel.gg/mcp` puis `claude mcp login moxel-worlds` ; vérifier avec `claude mcp list`.

### Usage prévu une fois connecté
Le quota gratuit (1 M blocs/jour) ne suffit pas pour une carte 1600×1600 : Moxel servira aux bâtiments/lieux phares, exportés en .schem 26.3 puis placés par notre pipeline (`/aeloriaimport`).

Sources : https://moxel.gg/connect/claude · https://moxel.gg/docs · https://moxel.gg/connect · https://moxel.gg/ai · https://modelcontextprotocol.io/docs/develop/connect-local-servers
