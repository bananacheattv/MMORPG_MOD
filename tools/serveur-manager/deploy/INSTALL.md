# Installer le panel sur deux machines Linux

- **Machine des serveurs** (`server.js` en mode agent) : lance Velocity et les serveurs de jeu.
- **Machine du panel** (`web.js`) : connexion admin et pages web. Elle relaie tout à l'agent.

Les serveurs de jeu continuent de tourner si la machine du panel s'arrête. MariaDB n'est pas gérée ici : elle a sa propre machine et son service système.

Remplacer `IP-VM-SERVEURS`, `IP-PANEL` et `IP-ADMIN` par les adresses réelles. Les commandes sont à lancer en root (ou avec `sudo`), sur Debian 13.

## 0. Récupérer les fichiers (sur les deux machines)

```bash
apt update && apt install -y nodejs git openssl
git clone --depth 1 -b feat/panel-agent-distant https://github.com/bananacheattv/MMORPG_MOD /tmp/mod
```

## 1. Machine des serveurs : l'agent

Java et l'utilisateur `minecraft` (dossier `/opt/minecraft`) doivent déjà exister.

```bash
mkdir -p /opt/minecraft/panel
cd /tmp/mod/tools/serveur-manager
cp server.js auth.js http-util.js /opt/minecraft/panel/
cp deploy/config.agent.example.json /opt/minecraft/panel/config.json
TOKEN=$(openssl rand -hex 32)
sed -i "s/\"agentToken\": \"\"/\"agentToken\": \"$TOKEN\"/" /opt/minecraft/panel/config.json
chown -R minecraft:minecraft /opt/minecraft/panel
chmod 600 /opt/minecraft/panel/config.json
cp deploy/aeloria-agent.service /etc/systemd/system/
systemctl daemon-reload && systemctl enable --now aeloria-agent
echo "Jeton à recopier sur la machine du panel : $TOKEN"
```

Pare-feu : autoriser le port **8090 TCP uniquement depuis `IP-PANEL`**.

## 2. Machine du panel : l'interface

```bash
useradd --system --home /opt/aeloria-panel --shell /usr/sbin/nologin panel
mkdir -p /opt/aeloria-panel
cd /tmp/mod/tools/serveur-manager
cp -r web.js auth.js http-util.js public /opt/aeloria-panel/
cp web.example.json /opt/aeloria-panel/web.json
nano /opt/aeloria-panel/web.json     # agentUrl = http://IP-VM-SERVEURS:8090, agentToken = le jeton
chown -R panel:panel /opt/aeloria-panel
chmod 600 /opt/aeloria-panel/web.json
cp deploy/aeloria-web.service /etc/systemd/system/
systemctl daemon-reload && systemctl enable --now aeloria-web
```

Pare-feu : autoriser le port **8090 TCP uniquement depuis `IP-ADMIN`** (et le sous-réseau VPN si besoin). Ne jamais l'ouvrir sur Internet.

Ouvrir ensuite `http://IP-PANEL:8090` **tout de suite** : le premier visiteur choisit le mot de passe admin.

## Vérifier

- `systemctl status aeloria-agent` et `journalctl -u aeloria-web -n 20`.
- Le tableau de bord affiche les 5 services. « serveurs injoignables » : vérifier `agentUrl`, le jeton et le pare-feu.

Chaque service démarre seulement si son dossier contient le serveur installé.

## 3. Installer les serveurs Minecraft

Sur la machine des serveurs, en root, après l'étape 1 (Java 25 et l'utilisateur `minecraft` présents) :

```bash
apt install -y curl jq
git -C /tmp/mod pull || git clone --depth 1 -b feat/panel-agent-distant https://github.com/bananacheattv/MMORPG_MOD /tmp/mod
bash /tmp/mod/tools/serveur-manager/deploy/install-serveurs.sh
```

Le script installe Velocity et quatre serveurs (hub d'arrivée, spawn, openworld, donjons ; pas de mines ni de plaines), puis les déclare à l'agent. Il demande l'acceptation de l'EULA et, en option, l'accès MariaDB. Démarrer ensuite tout depuis le panel.
