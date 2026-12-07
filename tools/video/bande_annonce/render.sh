#!/usr/bin/env bash
# bande_annonce/render.sh h|v : grande bande-annonce 84 s en 16:9 (h, plans tournes en 1920x1080 extraits dans frames/w_<plan>) ou 9:16 (v)
cd "$(dirname "$0")/.." && mkdir -p sortie && python3 bande_annonce/build.py $1 \
 && (cd montage && nice -n 5 node render.js ../bande_annonce/tl_$1.json /tmp/trailer_$1.mp4) \
 && python3 mixage_voix.py bande_annonce/tl_$1.json /tmp/trailer_$1.mp4 sortie/aeloria_bande_annonce_$1.mp4 && echo ok $1
