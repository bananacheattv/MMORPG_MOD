#!/usr/bin/env bash
# shorts/render_all.sh [noms...] : image (Playwright) puis son (voix + musique + bruitages) pour chaque short -> sortie/shorts/
cd "$(dirname "$0")/.." && mkdir -p sortie/shorts
for x in ${@:-01_hub 02_classes 03_boss 04_mage 05_montures 06_caisses 07_armures 08_bestiaire 09_style 10_tout}; do
  (cd montage && nice -n 5 node render.js ../shorts/tl/$x.json /tmp/sv_$x.mp4) && python3 mixage_voix.py shorts/tl/$x.json /tmp/sv_$x.mp4 sortie/shorts/$x.mp4 && echo "ok $x"
done
