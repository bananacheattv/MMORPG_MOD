#!/usr/bin/env bash
# Apercu local des portails (sans jeu) : ./apercu.sh DOSSIER [id ...]  -> DOSSIER/<id>.png (face, trois-quarts) + planche.png
set -eu
H="$(cd "$(dirname "$0")" && pwd)"; R="$H/../donjons/rendu"; OUT="$1"; shift
mkdir -p "$OUT"; gcc -O2 -o /tmp/rendu_portail "$R/rendu.c" -lm -lpthread
node "$H/build.cjs" "$@" --rendu "$OUT" || true
for j in "$OUT"/*.json; do [[ "$j" == *.meta.json ]] && continue; id=$(basename "$j" .json); [ $# -gt 0 ] && [[ " $* " != *" $id "* ]] && continue
  python3 "$R/bake.py" "$j" "$OUT/$id.bin"
  printf "%s_face 0.5 6 -21 0 6 55\n%s_biais -13 8 -16 -40 12 58\n" "$id" "$id" > "$OUT/$id.vues"
  MOOD="0.62 0.64 0.70 1 0.9 0.7 0.58 0.70 0.86 60 200" /tmp/rendu_portail "$OUT/$id.bin" 640 400 "$OUT/$id.vues" "$OUT"
done
python3 - "$OUT" <<'PY'
import sys, glob, os
from PIL import Image
d = sys.argv[1]
for p in glob.glob(d + "/*.ppm"):
    Image.open(p).save(p[:-4] + ".png"); os.remove(p)
PY
