#!/usr/bin/env bash
# Installe le réseau Aeloria sur la machine des serveurs (voir RESEAU_AELORIA.md) :
# Velocity + lobby, hub, serveur, mines, plaines, donjons, openworld, puis les déclare à l'agent du panel.
# À lancer en root. Relançable : un serveur qui a déjà un monde n'est pas reconfiguré.
set -euo pipefail

BASE=${BASE:-/opt/minecraft}
NEO=${NEO:-26.3.0.39-beta}
VELOCITY=${VELOCITY:-4.3.0}
REPO=${REPO:-bananacheattv/MMORPG_MOD}
NEO_URL=${NEO_URL:-https://maven.neoforged.net/releases/net/neoforged/neoforge/$NEO/neoforge-$NEO-installer.jar}
PAPER_API=${PAPER_API:-https://fill.papermc.io/v3/projects/velocity}
UA="aeloria-install/1.0 (https://github.com/$REPO)"
MC_USER=${MC_USER:-minecraft}

# id : rôle : port : mémoire min : mémoire max : distance de vue : simulation
SERVERS="lobby:LOBBY:25575:512M:1G:2:2
hub:HUB:25571:2G:4G:10:6
serveur:MAIN:25570:4G:6G:12:8
mines:MINES:25572:1G:3G:8:6
plaines:PLAINS:25573:1G:3G:10:6
donjons:DUNGEONS:25574:1G:4G:6:4
openworld:OPENWORLD:25576:4G:10G:12:8"

die() { echo "ERREUR : $*" >&2; exit 1; }
[ "${SKIP_ROOT_CHECK:-}" = 1 ] || [ "$(id -u)" = 0 ] || die "à lancer en root (sudo -i)"
command -v java >/dev/null || die "Java 25 introuvable"
for c in curl jq sha256sum; do command -v $c >/dev/null || die "$c manquant : apt install -y curl jq"; done

if [ "${ACCEPT_EULA:-}" != oui ]; then
  echo "Les serveurs exigent d'accepter l'EULA de Minecraft : https://aka.ms/MinecraftEULA"
  read -rp "Tape oui pour l'accepter : " ACCEPT_EULA
  [ "$ACCEPT_EULA" = oui ] || die "EULA non acceptée"
fi

if [ -z "${DB_HOST+x}" ]; then
  read -rp "Adresse de MariaDB (Entrée = sans base pour l'instant) : " DB_HOST
fi
if [ -n "$DB_HOST" ] && [ -z "${DB_PASSWORD+x}" ]; then
  read -rsp "Mot de passe de l'utilisateur SQL aeloria : " DB_PASSWORD; echo
fi

TMP=$(mktemp -d); trap 'rm -rf "$TMP"' EXIT
fetch() { curl -fsSL --retry 3 -A "$UA" -o "$2" "$1" || die "téléchargement impossible : $1"; }
check() { echo "$2  $1" | sha256sum -c --quiet || die "empreinte incorrecte : $(basename "$1")"; }

echo "== Mod Aeloria (dernière release)"
fetch "https://api.github.com/repos/$REPO/releases/tags/latest" "$TMP/release.json"
read -r JAR JAR_URL JAR_SHA < <(jq -r '.assets[] | select(.name|test("^aeloria-.*\\.jar$")) | "\(.name) \(.browser_download_url) \(.digest // "")"' "$TMP/release.json")
[ -n "${JAR:-}" ] || die "aucun jar aeloria dans la release latest"
fetch "$JAR_URL" "$TMP/$JAR"
[ -z "$JAR_SHA" ] || check "$TMP/$JAR" "${JAR_SHA#sha256:}"

echo "== NeoForge $NEO"
fetch "$NEO_URL" "$TMP/neoforge-installer.jar"
mkdir -p "$TMP/neo"
(cd "$TMP/neo" && java -jar "$TMP/neoforge-installer.jar" --installServer . > "$TMP/neo.log" 2>&1) || { tail -20 "$TMP/neo.log"; die "installation de NeoForge échouée"; }
[ -f "$TMP/neo/libraries/net/neoforged/neoforge/$NEO/unix_args.txt" ] || die "unix_args.txt absent après installation"

echo "== Velocity $VELOCITY"
fetch "$PAPER_API/versions/$VELOCITY/builds/latest" "$TMP/velocity.json"
fetch "$(jq -r '.downloads["server:default"].url' "$TMP/velocity.json")" "$TMP/velocity.jar"
check "$TMP/velocity.jar" "$(jq -r '.downloads["server:default"].checksums.sha256' "$TMP/velocity.json")"

SHARED="$BASE/shared"
mkdir -p "$SHARED/players" "$BASE/velocity"

setprop() { # fichier clé valeur
  touch "$1"
  if grep -q "^$2=" "$1"; then sed -i "s|^$2=.*|$2=$3|" "$1"; else echo "$2=$3" >> "$1"; fi
}

while IFS=: read -r id role port xms xmx view sim; do
  dir="$BASE/$id"
  mkdir -p "$dir/mods" "$dir/config/mmorpg"
  # Le mod et NeoForge sont toujours mis à jour ; les mondes et réglages existants sont gardés.
  cp -a "$TMP/neo/libraries" "$dir/"
  find "$dir/mods" -maxdepth 1 \( -name 'aeloria-*.jar' -o -name 'mmorpg-*.jar' \) -delete
  cp "$TMP/$JAR" "$dir/mods/"
  if [ -d "$dir/world" ]; then echo "== $id : monde existant, réglages conservés"; continue; fi
  echo "== $id ($role, port $port, $xmx)"
  echo "eula=true" > "$dir/eula.txt"
  printf -- '-Xms%s\n-Xmx%s\n' "$xms" "$xmx" > "$dir/user_jvm_args.txt"
  P="$dir/server.properties"
  setprop "$P" server-ip 127.0.0.1
  setprop "$P" server-port "$port"
  setprop "$P" online-mode false          # l'authentification est faite par Velocity
  setprop "$P" enforce-secure-profile false
  setprop "$P" enable-rcon false
  setprop "$P" enable-query false
  setprop "$P" pause-when-empty-seconds 0
  setprop "$P" view-distance "$view"
  setprop "$P" simulation-distance "$sim"
  setprop "$P" motd "Aeloria - $id"
  if [ "$role" = LOBBY ]; then
    setprop "$P" level-type minecraft:flat
    setprop "$P" gamemode adventure
    setprop "$P" spawn-protection 0
    setprop "$P" spawn-monsters false
  fi
  if [ "$role" = DUNGEONS ]; then
    cat > "$dir/config/mmorpg/general.json" <<JSON
{ "hubCinematic": false, "openClassSelectionOnJoin": false, "customSpawning": false, "scaleVanillaMobs": false }
JSON
  fi
  jq -n --arg role "$role" --arg shared "$SHARED/players" '{enabled:true, role:$role, sharedDirectory:$shared,
    hub:"hub", main:"serveur", mines:"mines", plains:"plaines", dungeons:"donjons", lobby:"lobby", openworld:"openworld",
    dungeonMaxInstancesPerPool:8, dungeonBuildBudgetMs:8}' > "$dir/config/mmorpg/network.json"
done <<< "$SERVERS"

# Base de données : écrite pour chaque serveur, y compris ceux déjà installés.
if [ -n "$DB_HOST" ]; then
  while IFS=: read -r id _; do
    f="$BASE/$id/config/mmorpg/database.json"
    jq -n --arg h "$DB_HOST" --arg p "$DB_PASSWORD" --arg id "$id" \
      '{enabled:true, host:$h, port:3306, database:"aeloria", user:"aeloria", password:$p, serverId:$id}' > "$f"
    chmod 600 "$f"
  done <<< "$SERVERS"
fi

echo "== Velocity"
cp "$TMP/velocity.jar" "$BASE/velocity/velocity.jar"
if [ ! -f "$BASE/velocity/velocity.toml" ]; then
  [ -f "$BASE/velocity/forwarding.secret" ] || head -c 24 /dev/urandom | base64 > "$BASE/velocity/forwarding.secret"
  {
    cat <<'TOML'
config-version = "2.7"
bind = "0.0.0.0:25565"
motd = "Aeloria"
show-max-players = 100
online-mode = true
force-key-authentication = true
player-info-forwarding-mode = "none"
forwarding-secret-file = "forwarding.secret"

[servers]
TOML
    while IFS=: read -r id _ port _; do echo "$id = \"127.0.0.1:$port\""; done <<< "$SERVERS"
    cat <<'TOML'
try = ["lobby", "hub"]

[forced-hosts]

[advanced]
bungee-plugin-message-channel = true
login-ratelimit = 3000
TOML
  } > "$BASE/velocity/velocity.toml"
fi

echo "== Panel"
CFG="$BASE/panel/config.json"
if [ -f "$CFG" ]; then
  svc() { # id nom type ordre commande port arrêt délai
    jq -n --arg id "$1" --arg name "$2" --arg type "$3" --argjson order "$4" --arg dir "$BASE/$1" --arg cmd "$5" \
      --argjson port "$6" --arg stop "$7" --argjson to "$8" \
      '{id:$id,name:$name,type:$type,order:$order,dir:$dir,command:$cmd,port:$port,stopCommand:$stop,stopExec:"",stopTimeout:$to,autoRestart:true,dailyRestart:($type=="game")}'
  }
  GAME="java @user_jvm_args.txt @libraries/net/neoforged/neoforge/$NEO/unix_args.txt nogui"
  { n=1
    while IFS=: read -r id _ port _; do svc "$id" "${id^}" game $n "$GAME" "$port" stop 90; n=$((n+1)); done <<< "$SERVERS"
    svc velocity "Proxy (Velocity)" proxy $n "java -Xms256M -Xmx512M -jar velocity.jar" 25565 end 30
  } | jq -s . > "$TMP/services.json"
  cp "$CFG" "$CFG.bak"
  jq --slurpfile s "$TMP/services.json" '.services = $s[0] | .panel.modUpdate.targets = [$s[0][] | select(.type=="game") | .id]' "$CFG.bak" > "$CFG"
  chmod 600 "$CFG" "$CFG.bak"
fi

# Anciens dossiers vides préparés à la main : supprimés seulement s'ils sont vraiment vides.
rmdir "$BASE/spawn" "$BASE/mine" 2>/dev/null || true

if [ "${SKIP_ROOT_CHECK:-}" != 1 ]; then
  chown -R "$MC_USER:$MC_USER" "$BASE"
  if [ -f /etc/systemd/system/aeloria-agent.service ]; then
    # 8 services à arrêter un par un : laisser le temps avant que systemd ne force.
    mkdir -p /etc/systemd/system/aeloria-agent.service.d
    printf '[Service]\nTimeoutStopSec=900\n' > /etc/systemd/system/aeloria-agent.service.d/delai.conf
    systemctl daemon-reload
    systemctl restart aeloria-agent
  fi
fi
echo "Terminé. Démarre les services depuis le panel (« Tout démarrer »)."
