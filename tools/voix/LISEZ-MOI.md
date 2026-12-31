# Voix automatiques des PNJ

Le texte écrit en jeu (Sceptre des quêtes : dialogue d'un PNJ, lore d'une quête) est dit à voix haute par le PNJ.

1. Copier ce dossier sur la machine du serveur Minecraft (Windows ou Linux, 12 Go de mémoire libres, 10 Go de disque).
2. Installer Python 3.10 à 3.13 (sous Windows : https://www.python.org, cocher « Add to PATH »).
3. Lancer `voix_serveur.bat` (Windows) ou `bash voix_serveur.sh` (Linux ; sur Debian/Ubuntu, d'abord `sudo apt install python3-venv unzip`). Le premier lancement télécharge environ 6 Go.
4. Quand la fenêtre affiche `PRET`, la laisser ouverte. C'est tout.

En jeu : enregistrer un texte → « voix en préparation… » → « Voix prête ». `/mmorpg voix` donne l'état, `/mmorpg voix refaire <pnj>`
refait une voix. Programme fermé : les PNJ restent muets pour les nouveaux textes, les voix déjà faites continuent de marcher.

La voix suit le nom du PNJ (les 20 personnages), sinon son apparence. Les fichiers sont dans `config/mmorpg/voix` du serveur.

Machine différente du serveur : `voix_serveur.bat --adresse 0.0.0.0 --cle UN_MOT_DE_PASSE`, puis dans `config/mmorpg/general.json` du
serveur : `"voiceServer": "http://IP_DE_LA_MACHINE:8765"`, `"voiceKey": "UN_MOT_DE_PASSE"`. Machine peu puissante : `--modele 0.6B`.

Modèle : Qwen3-TTS (Apache 2.0), gratuit, tout reste sur la machine.
